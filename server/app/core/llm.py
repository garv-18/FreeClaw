from langchain_openai import ChatOpenAI
from pydantic import ConfigDict

# --- THE FIX: Create a Pydantic V1/V2 Compatible Subclass ---
class PatchedChatOpenAI(ChatOpenAI):
    # Pydantic V1 compat
    class Config:
        extra = "allow"
        frozen = False
        arbitrary_types_allowed = True
    
    def __init__(self, **kwargs):
        # LangChain uses 'model' or 'model_name'. We ensure consistency.
        if "model" in kwargs:
            kwargs["model_name"] = kwargs.pop("model")
        super().__init__(**kwargs)

    @property
    def model(self):
        return self.model_name

from browser_use.llm.views import ChatInvokeCompletion

class BrowserUseLLMAdapter:
    """
    Adapts a standard LangChain ChatModel to the browser-use BaseChatModel interface.
    This handles the critical mismatch where browser-use expects 'output_format' in ainvoke.
    """
    def __init__(self, llm: ChatOpenAI):
        self.llm = llm
        
    @property
    def model(self):
        return self.llm.model_name

    @property
    def provider(self):
        return "openai" # browser-use requires this specific string for some logic

    @property
    def model_name(self):
        return self.llm.model_name
        
    async def ainvoke(self, messages, output_format=None, **kwargs):
        """
        The bridge:
        1. Takes browser-use's (messages, output_format)
        2. Converts output_format -> structured_output
        3. Calls LangChain's ainvoke
        4. Wraps result in browser-use's ChatInvokeCompletion
        """
        # If output_format is provided, we MUST use structured output
        if output_format:
            structured_llm = self.llm.with_structured_output(output_format)
            result = await structured_llm.ainvoke(messages, **kwargs)
            # browser-use expects the parsed object in .completion
            return ChatInvokeCompletion(completion=result, usage=None) # We lose usage stats here but function works
        else:
            # Standard text response
            result = await self.llm.ainvoke(messages, **kwargs)
            return ChatInvokeCompletion(completion=result.content, usage=None)
