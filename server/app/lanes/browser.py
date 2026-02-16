import logging
import sys

# Configure logging
logging.basicConfig(stream=sys.stdout, level=logging.DEBUG)
logging.getLogger("browser_use").setLevel(logging.DEBUG)

import os
from langchain_openai import ChatOpenAI
from browser_use import Agent
from dotenv import load_dotenv

# Ensure environment variables are loaded
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), '.env'))

from app.core.llm import PatchedChatOpenAI, BrowserUseLLMAdapter
from browser_use import Browser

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
        
        # Check for Comet Mode (Connect to Host Chrome)
        connect_to_chrome = os.getenv("CONNECT_TO_CHROME", "false").lower() == "true"
        cdp_url = "http://127.0.0.1:9222" if connect_to_chrome else None
        
        if connect_to_chrome:
            print(f"☄️ Comet Mode Activated: Attaching to Host Chrome at {cdp_url}")

        # Initialize persistent browser
        self.browser = Browser(
            headless=False,
            keep_alive=True,
            cdp_url=cdp_url
        )

    async def execute(self, prompt: str, browser_type: str = "chromium") -> str:
        if browser_type != "chromium":
            return f"⚠️ **Browser Limitation:** FreeClaw currently only supports Chromium-based browsers (Chrome, Edge, Brave, etc.) due to its advanced CDP integration. Firefox/WebKit support is planned."

        # Initialize the agent with our permissive LLM AND persistent browser
        # CRITICAL FIX: Wrap LLM in Adapter to handle browser-use's specific interface
        adapter = BrowserUseLLMAdapter(self.llm)
        
        agent = Agent(
            task=prompt,
            llm=adapter,
            browser=self.browser,
            use_vision=False, # Disable vision to prevent Llama 3.1 text-model crash
            extend_system_message="IMPORTANT: You are a text-only browser agent. You cannot see the screen. Rely on the text representation. If the current URL is 'about:blank' or the page is empty, you MUST use the 'navigate' tool to go to the target URL (e.g., 'https://www.google.com'). Do not call 'done' until you have actually performed the task."
        )
        
        # Run the agent
        try:
            history = await agent.run()
            # Extract the final result
            return history.final_result() or "Task completed (No text output)"
        except Exception as e:
            return f"Browser Error: {e}"
