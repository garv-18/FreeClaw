import os
from typing import Literal
from pydantic import BaseModel
from app.lanes.browser import PatchedChatOpenAI
import os

class BrainDecision(BaseModel):
    lane: Literal["DOM", "Vision", "Chat", "Client"]
    reasoning: str

class FreeClawBrain:
    def __init__(self):
        # NVIDIA NIM for fast reasoning & memory (Replacing Gemini)
        self.nim = PatchedChatOpenAI(
            base_url="https://integrate.api.nvidia.com/v1",
            api_key=os.getenv("NVIDIA_API_KEY"),
            model="meta/llama-3.1-405b-instruct",
            temperature=0.0
        )

    async def analyze_task(self, prompt: str) -> BrainDecision:
        """
        Analyzes the prompt to decide if it's a DOM-based task, Vision-based task, Client task, or simple Chat.
        """
        system_prompt = (
            "You are the Brain of FreeClaw. Classify the user task into one of FOUR categories:\n"
            "1. 'DOM': For web browsing, searching, scraping, clicking, forms, or actions on websites.\n"
            "2. 'Vision': For tasks explicitly mentioning 'look at', 'video', 'image', 'canvas', or visual analysis.\n"
            "3. 'Client': For tasks involving opening local applications (notepad, calc, spotify) or OS-level commands.\n"
            "4. 'Chat': For greetings, general questions, or code generation.\n\n"
            "Return ONLY a JSON object with keys: 'lane' (one of names above) and 'reasoning'."
        )
        
        try:
            # Use the LLM to decide (Routing)
            response = await self.nim.ainvoke([
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ])
            
            # Simple parsing of the response (assuming strict JSON or close to it)
            # In production, use a JSON parser or structured output.
            content = response.content.strip()
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].strip()
            
            import json
            data = json.loads(content)
            return BrainDecision(**data)
        except Exception as e:
            print(f"Routing Error: {e}. Defaulting to DOM.")
            # Fallback heuristics
            lower_prompt = prompt.lower()
            if any(w in lower_prompt for w in ["hi", "hello", "who are you", "what is"]):
                return BrainDecision(lane="Chat", reasoning="Fallback heuristic: Chat detected.")
            if any(w in lower_prompt for w in ["open ", "start ", "run "]) and "http" not in lower_prompt:
                return BrainDecision(lane="Client", reasoning="Fallback heuristic: OS Command detected.")
            return BrainDecision(lane="DOM", reasoning="Fallback: Defaulting to DOM.")

    async def execute_chat(self, prompt: str) -> str:
        """Executes a simple chat response using the Brain's LLM."""
        response = await self.nim.ainvoke([
            {"role": "system", "content": "You are FreeClaw, a helpful AI agent."},
            {"role": "user", "content": prompt}
        ])
        return response.content

    async def execute_client(self, prompt: str) -> str:
        """Generates a Windows shell command for the client to execute."""
        response = await self.nim.ainvoke([
            {"role": "system", "content": "You are a Windows Command Generator. Return ONLY the shell command to execute the user's request. No markdown, no explanation. Example: 'notepad.exe', 'start https://google.com', 'calc'"},
            {"role": "user", "content": prompt}
        ])
        return response.content.strip().replace("`", "")

    async def get_memory_context(self):
        """Reads SOUL.md to provide context to the agent."""
        if os.path.exists("/app/SOUL.md"):
            with open("/app/SOUL.md", "r") as f:
                return f.read()
        return ""
