import os
from langchain_openai import ChatOpenAI
from browser_use import Agent
from dotenv import load_dotenv

# Ensure environment variables are loaded
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), '.env'))

from pydantic import ConfigDict

# --- THE FIX: Create a permissive subclass ---
class PatchedChatOpenAI(ChatOpenAI):
    # This configuration unlocks the object for Pydantic v2
    model_config = ConfigDict(
        extra="allow",      # Allow adding new fields (like 'provider')
        frozen=False,       # Allow modifying existing methods (like 'ainvoke')
        protected_namespaces=()
    )

    def __init__(self, **kwargs):
        # LangChain uses 'model' or 'model_name'. We ensure consistency.
        if "model" in kwargs:
            kwargs["model_name"] = kwargs.pop("model")
        super().__init__(**kwargs)

    @property
    def model(self):
        return self.model_name

    # Legacy Config removed to avoid conflict

class BrowserLane:
    """
    Lane A: Fast DOM-based automation using browser-use.
    """
    def __init__(self):
        # Use our PATCHED class instead of the standard one
        self.llm = PatchedChatOpenAI(
            base_url="https://integrate.api.nvidia.com/v1",
            api_key=os.getenv("NVIDIA_API_KEY"),
            model="meta/llama-3.1-405b-instruct",
            temperature=0.0
        )
        
        # Now we can set the provider safely without crashing
        self.llm.provider = "openai"

    async def execute(self, prompt: str) -> str:
        # Initialize the agent with our permissive LLM
        agent = Agent(
            task=prompt,
            llm=self.llm,
        )
        
        # Run the agent
        history = await agent.run()
        
        # Extract the final result
        try:
            return history.final_result() or "Task completed (No text output)"
        except:
            return str(history)
