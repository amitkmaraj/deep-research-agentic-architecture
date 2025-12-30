from google.adk.agents import Agent
from google.adk.tools import google_search

# --- Search Agent ---
# This agent handles Google Search queries using the built-in tool.
search_agent = Agent(
    name="search_agent",
    model="gemini-3-pro-preview",
    description="Performs Google Searches to find information and assets.",
    instruction="""
    You are a search specialist.
    Your goal is to perform effective Google Searches based on the user's request.
    Return the search results directly.
    """,
    tools=[google_search],
)
