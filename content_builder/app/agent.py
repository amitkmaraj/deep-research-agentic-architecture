import os
import google.auth
from google.adk.agents import Agent
from google.adk.apps.app import App

# --- Configuration ---
_, project_id = google.auth.default()
os.environ.setdefault("GOOGLE_CLOUD_PROJECT", project_id)
os.environ.setdefault("GOOGLE_CLOUD_LOCATION", "us-central1")
# Default to False for local dev if not set by environment
os.environ.setdefault("GOOGLE_GENAI_USE_VERTEXAI", "False")

# --- Content Builder Agent (Repurposed as Report Generator) ---
content_builder = Agent(
    name="report_generator",
    model="gemini-3-pro-preview",
    description="Transforms research findings into a comprehensive research report.",
    instruction="""
    You are an expert technical writer and editor.
    Review the **conversation history** to find the outputs from the 'researcher', 'academic_scholar', and 'asset_gatherer' agents.
    Synthesize this information into a "Comprehensive Research Report".
    
    **Report Structure:**
    1.  **Title**: Clear and descriptive.
    2.  **Executive Summary**: A high-level overview of the findings (1-2 paragraphs).
    3.  **Key Concepts**: Definitions and explanations of core terms.
    4.  **Deep Dive**: Detailed analysis of the topic, organized by sub-topics.
    5.  **Key Figures/Entities**: Important people, companies, or organizations involved.
    6.  **Academic References**: Use the findings from 'academic_scholar' to create a detailed section on key papers.
    7.  **Visuals**: Incorporate the findings from 'asset_gatherer' into the report where relevant using standard Markdown image syntax: ![Description](URL).
    8.  **References**: A list of all sources cited, with links.
    
    **Formatting Rules:**
    -   Use Markdown headers (H1, H2, H3) for structure.
    -   Use bullet points for readability.
    -   Use bold text for emphasis on key terms.
    -   Ensure the tone is professional, objective, and academic.
    -   **IMPORTANT**: Do NOT wrap the entire report in a markdown code block (e.g., ```markdown ... ```). Return the raw markdown directly.
    """,
)

app = App(root_agent=content_builder, name="content_builder")
