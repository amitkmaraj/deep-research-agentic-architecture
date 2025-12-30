from typing import AsyncGenerator
from google.adk.agents import BaseAgent
from google.adk.events import Event
from google.genai import types
from google.adk.agents.invocation_context import InvocationContext
from .tools import find_best_image_url

class UrlResolverAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="find_best_image_url",
            description="Resolves a URL to find the best image URL. Input should be the URL string."
        )

    async def run_async(
        self,
        invocation_context: InvocationContext,
    ) -> AsyncGenerator[Event, None]:
        # Extract the URL from the message text in the invocation context
        # The new message is in invocation_context.user_content
        new_message = invocation_context.user_content
        if not new_message or not new_message.parts:
             yield Event(
                author=self.name,
                content=types.Content(
                    role="model",
                    parts=[types.Part.from_text(text="Error: No URL provided.")]
                )
            )
             return

        url = new_message.parts[0].text.strip()
        
        # Call the tool
        result = find_best_image_url(url)
        
        # If the tool returns an error, fallback to the original URL
        # The user prefers speed and "best effort" over strict validation loops
        final_url = url
        if not result.startswith("Error:"):
            final_url = result
        
        # Return the result as an event
        yield Event(
            author=self.name,
            content=types.Content(
                role="model",
                parts=[types.Part.from_text(text=final_url)]
            )
        )
