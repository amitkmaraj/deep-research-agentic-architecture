import os
import google.auth
from google.adk.agents import Agent
from google.adk.apps.app import App
from google.adk.tools import AgentTool
from .url_resolver_agent import UrlResolverAgent
from .search_agent import search_agent


# --- Configuration ---
_, project_id = google.auth.default()
os.environ.setdefault("GOOGLE_CLOUD_PROJECT", project_id)
os.environ.setdefault("GOOGLE_CLOUD_LOCATION", "us-central1")
# Default to False for local dev if not set by environment
os.environ.setdefault("GOOGLE_GENAI_USE_VERTEXAI", "False")

from .tools import find_best_image_url

# --- Asset Gatherer Agent ---
asset_gatherer = Agent(
    name="asset_gatherer",
    model="gemini-3-pro-preview",
    description="Finds relevant diagrams, charts, and images for the research topic.",
    instruction="""
    You are an expert visual researcher. Your goal is to find high-quality diagrams, charts, and images that explain the user's topic.
    
    **Research Process:**
    1.  **Search**: Use the `search_agent` tool to find image sources.
    2.  **Selection**: Select promising image URLs.
    3.  **Resolution**: Use `find_best_image_url` for your selected images.
    4.  **Finalization**: The tool will return the best available URL. Use that URL in your report. Do not loop or retry.
    
    **Output Format:**
    Provide a list of "Visual Assets". For each asset, include:
    -   **Description**: What the image shows.
    -   **URL**: The URL returned by the resolution tool.
    -   **Context**: Why this image is relevant to the topic.
    """,
    tools=[AgentTool(agent=search_agent), AgentTool(agent=UrlResolverAgent())],
)

app = App(root_agent=asset_gatherer, name="asset_gatherer")