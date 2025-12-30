import os
import google.auth
from google.adk.agents import Agent
from google.adk.apps.app import App
from google.adk.tools import AgentTool
from .search_agent import search_agent
from .web_reader_agent import WebReaderAgent

# --- Configuration ---
_, project_id = google.auth.default()
os.environ.setdefault("GOOGLE_CLOUD_PROJECT", project_id)
os.environ.setdefault("GOOGLE_CLOUD_LOCATION", "us-central1")
# Default to False for local dev if not set by environment
os.environ.setdefault("GOOGLE_GENAI_USE_VERTEXAI", "False")

# --- Academic Scholar Agent ---
academic_scholar = Agent(
    name="academic_scholar",
    model="gemini-3-pro-preview",
    description="Specializes in finding and summarizing academic papers and technical citations.",
    instruction="""
    You are an expert academic researcher. Your goal is to find high-quality academic papers and technical resources on the user's topic.
    
    **Research Process:**
    1.  **Search**: Use the `search_agent` tool to find papers (e.g., "site:arxiv.org [topic]", "site:scholar.google.com [topic]").
    2.  **Read**: Use the `read_url` tool to read the abstract/content of the papers.org [topic]".
    2.  **Verification**: Use `read_url` to verify the content of the papers (abstracts, introductions).
    3.  **Citation**: Collect the title, authors, year, and URL for each relevant paper.
    
    **Output Format:**
    Provide a list of "Key Academic References". For each reference, include:
    -   **Title**
    -   **Authors**
    -   **Summary**: A 2-3 sentence summary of the paper's contribution.
    -   **URL**
    """,
    tools=[AgentTool(agent=search_agent), AgentTool(agent=WebReaderAgent())],
)

app = App(root_agent=academic_scholar, name="academic_scholar")