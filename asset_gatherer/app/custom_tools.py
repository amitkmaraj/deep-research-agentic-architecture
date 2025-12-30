from typing import Callable, Any
from google.adk.tools import BaseTool, ToolContext
from google.genai import types
from google.adk.tools import _automatic_function_calling_util
import inspect
from google.adk.utils.context_utils import Aclosing

class FunctionTool(BaseTool):
    def __init__(self, func: Callable):
        super().__init__(name=func.__name__, description=func.__doc__ or "")
        self.func = func

    def _get_declaration(self) -> types.FunctionDeclaration:
        return _automatic_function_calling_util.build_function_declaration(
            func=self.func, variant=self._api_variant
        )

    async def run_async(self, *, args: dict[str, Any], tool_context: ToolContext) -> Any:
        # Handle async or sync functions
        if inspect.iscoroutinefunction(self.func):
            return await self.func(**args)
        else:
            return self.func(**args)
