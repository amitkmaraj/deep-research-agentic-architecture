from google.adk.agents import Agent
from google.adk.tools import google_search

# --- Search Agent ---
search_agent = Agent(
    name="search_agent",
    model="gemini-3-pro-preview",
    description="Performs Google Searches to find academic papers and resources.",
    instruction="""
    You are an academic search specialist.
    Your goal is to perform effective Google Searches to find academic papers, PDFs, and technical articles.
    Return the search results directly.
    """,
    tools=[google_search],
)
