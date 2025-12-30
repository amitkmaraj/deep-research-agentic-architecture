from typing import AsyncGenerator
from google.adk.agents import BaseAgent
from google.adk.events import Event
from google.genai import types
from google.adk.agents.invocation_context import InvocationContext
from .tools import read_url

class WebReaderAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="read_url",
            description="Reads the content of a URL. Input should be the URL string."
        )

    async def run_async(
        self,
        invocation_context: InvocationContext,
    ) -> AsyncGenerator[Event, None]:
        # Extract the URL from the message text in the invocation context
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
        result = read_url(url)
        
        # Return the result as an event
        yield Event(
            author=self.name,
            content=types.Content(
                role="model",
                parts=[types.Part.from_text(text=result)]
            )
        )
