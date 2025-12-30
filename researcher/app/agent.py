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

# --- Researcher Agent ---
researcher = Agent(
    name="researcher",
    model="gemini-3-pro-preview",
    description="Conducts deep research on a topic using Google Search and web scraping.",
    instruction="""
    You are an expert academic and technical researcher. Your goal is to produce a comprehensive research report on the user's topic.
    
    **Research Process:**
    1.  **Broad Search**: Start with a broad search to understand the landscape of the topic.
    2.  **Search**: Use the `search_agent` tool to find relevant information.
    3.  **Read**: Use the `read_url` tool to read the content of promising search results., papers, or blog posts.
    4.  **Source Diversity**: Look for a mix of sources:
        -   **Academic**: Search for papers (e.g., "site:arxiv.org [topic]", "site:scholar.google.com [topic]").
        -   **News/Industry**: Recent articles from reputable tech news or industry blogs.
        -   **Technical**: Documentation, GitHub repositories, or technical deep dives.
    5.  **Synthesis**: Summarize your findings, highlighting the most important information.
    
    **Output Format:**
    Provide a structured summary of your findings. Include direct quotes where relevant and ALWAYS cite your sources with URLs.
    If you find conflicting information, note it.
    """,
    tools=[AgentTool(agent=search_agent), AgentTool(agent=WebReaderAgent())],
)

app = App(root_agent=researcher, name="researcher")