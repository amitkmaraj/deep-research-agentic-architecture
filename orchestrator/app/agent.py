import os
import json
import warnings
from typing import AsyncGenerator, Any
import google.auth
from google.adk.agents import BaseAgent, LoopAgent, SequentialAgent, ParallelAgent

# Suppress experimental warnings for A2A components
warnings.filterwarnings("ignore", message=".*\[EXPERIMENTAL\].*", category=UserWarning)

from google.adk.apps.app import App
from google.adk.events import Event, EventActions
from google.adk.agents.invocation_context import InvocationContext
from google.adk.agents.remote_a2a_agent import RemoteA2aAgent
from google.adk.agents.callback_context import CallbackContext

# --- Configuration ---
_, project_id = google.auth.default()
os.environ.setdefault("GOOGLE_CLOUD_PROJECT", project_id)
os.environ.setdefault("GOOGLE_CLOUD_LOCATION", "us-central1")
# Default to False for local dev if not set by environment
os.environ.setdefault("GOOGLE_GENAI_USE_VERTEXAI", "False")

# --- Callbacks ---
# --- Callbacks ---
def save_research_to_state(*args, **kwargs):
    """Saves researcher output to session state."""
    # Handle both positional and keyword args for robustness
    ctx = kwargs.get('callback_context')
    if not ctx and args:
        ctx = args[0]
    
    if not ctx:
        print("[researcher] Error: No callback_context found in args")
        return

    for event in reversed(ctx.session.events):
        if event.author == ctx.agent_name and event.content and event.content.parts:
            text = event.content.parts[0].text or ""
            print(f"[researcher] Output received: {text[:100]}...")
            ctx.state['research_notes'] = text
            print(f"[researcher] Saved output to state['research_notes']")
            return

def save_scholar_to_state(*args, **kwargs):
    """Saves academic scholar output to session state."""
    ctx = kwargs.get('callback_context')
    if not ctx and args:
        ctx = args[0]
        
    if not ctx:
        print("[academic_scholar] Error: No callback_context found in args")
        return

    for event in reversed(ctx.session.events):
        if event.author == ctx.agent_name and event.content and event.content.parts:
            text = event.content.parts[0].text or ""
            print(f"[academic_scholar] Output received: {text[:100]}...")
            ctx.state['academic_findings'] = text
            print(f"[academic_scholar] Saved output to state['academic_findings']")
            return

def save_assets_to_state(*args, **kwargs):
    """Saves asset gatherer output to session state."""
    ctx = kwargs.get('callback_context')
    if not ctx and args:
        ctx = args[0]

    if not ctx:
        print("[asset_gatherer] Error: No callback_context found in args")
        return

    for event in reversed(ctx.session.events):
        if event.author == ctx.agent_name and event.content and event.content.parts:
            text = event.content.parts[0].text or ""
            print(f"[asset_gatherer] Output received: {text[:100]}...")
            ctx.state['visual_assets'] = text
            print(f"[asset_gatherer] Saved output to state['visual_assets']")
            return

def save_judge_to_state(*args, **kwargs):
    """Saves judge output to session state."""
    ctx = kwargs.get('callback_context')
    if not ctx and args:
        ctx = args[0]

    if not ctx:
        print("[judge] Error: No callback_context found in args")
        return

    for event in reversed(ctx.session.events):
        if event.author == ctx.agent_name and event.content and event.content.parts:
            text = event.content.parts[0].text or ""
            print(f"[judge] Output received: {text[:100]}...")
            try:
                # Clean up the text to ensure it's valid JSON if possible
                clean_text = text.replace("```json", "").replace("```", "").strip()
                if clean_text.startswith("{"):
                     ctx.state['judge_feedback'] = json.loads(clean_text)
                else:
                     ctx.state['judge_feedback'] = clean_text
                print(f"[judge] Saved output to state['judge_feedback']")
            except Exception as e:
                 print(f"[judge] Error saving output: {e}")
                 ctx.state['judge_feedback'] = text
            return

# --- Remote Agents ---
# These agents are running in their own containers. We connect to them via A2A.

# Default URLs assume local running on different ports if env vars are not set.
researcher_url = os.environ.get("RESEARCHER_AGENT_CARD_URL", "http://localhost:8001/.well-known/agent.json")
researcher = RemoteA2aAgent(
    name="researcher",
    agent_card=researcher_url,
    description="Gathers information on a topic using Google Search.",
    after_agent_callback=save_research_to_state
)

judge_url = os.environ.get("JUDGE_AGENT_CARD_URL", "http://localhost:8002/.well-known/agent.json")
judge = RemoteA2aAgent(
    name="judge",
    agent_card=judge_url,
    description="Evaluates research findings for completeness and accuracy.",
    after_agent_callback=save_judge_to_state
)

content_builder_url = os.environ.get("CONTENT_BUILDER_AGENT_CARD_URL", "http://localhost:8003/.well-known/agent.json")
content_builder = RemoteA2aAgent(
    name="report_generator",
    agent_card=content_builder_url,
    description="Transforms research findings into a comprehensive research report."
)

academic_scholar_url = os.environ.get("ACADEMIC_SCHOLAR_AGENT_CARD_URL", "http://localhost:8004/.well-known/agent.json")
academic_scholar = RemoteA2aAgent(
    name="academic_scholar",
    agent_card=academic_scholar_url,
    description="Finds and summarizes academic papers.",
    after_agent_callback=save_scholar_to_state
)

asset_gatherer_url = os.environ.get("ASSET_GATHERER_AGENT_CARD_URL", "http://localhost:8005/.well-known/agent.json")
asset_gatherer = RemoteA2aAgent(
    name="asset_gatherer",
    agent_card=asset_gatherer_url,
    description="Finds relevant images and diagrams.",
    after_agent_callback=save_assets_to_state
)

# --- Local Orchestration Agents ---

class EscalationChecker(BaseAgent):
    """Checks the judge's feedback and escalates (breaks the loop) if it passed."""

    async def _run_async_impl(
        self, ctx: InvocationContext
    ) -> AsyncGenerator[Event, None]:
        feedback = ctx.session.state.get("judge_feedback")

        # Debug log to see what we got from the remote agent
        print(f"[EscalationChecker] Feedback received: {feedback}")

        if feedback and isinstance(feedback, dict) and feedback.get("status") == "pass":
            yield Event(author=self.name, actions=EventActions(escalate=True))
        elif isinstance(feedback, str) and '"status": "pass"' in feedback:
             yield Event(author=self.name, actions=EventActions(escalate=True))
        else:
            yield Event(author=self.name)

escalation_checker = EscalationChecker(name="escalation_checker")

# --- Orchestration ---

# Parallelize the research phase to reduce latency
research_squad = ParallelAgent(
    name="research_squad",
    description="Runs the researcher, academic scholar, and asset gatherer in parallel.",
    sub_agents=[researcher, academic_scholar, asset_gatherer],
)

research_loop = LoopAgent(
    name="research_loop",
    description="Iteratively researches and judges until quality standards are met for a deep research report.",
    sub_agents=[research_squad, judge, escalation_checker],
    max_iterations=1,
)

root_agent = SequentialAgent(
    name="deep_research_pipeline",
    description="A pipeline that conducts deep research on a topic and generates a comprehensive report.",
    sub_agents=[research_loop, content_builder],
)

app = App(root_agent=root_agent, name="orchestrator_app")
