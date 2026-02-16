import httpx
import os
import json

class VisionLane:
    """
    Lane B: Visual/Pixel-based automation using Ollama (Llava/Moondream).
    """
    def __init__(self):
        self.ollama_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        # Default to a generic vision model if not specified, but usually users interpret 'llava' or 'moondream'
        self.model = os.getenv("VISION_MODEL", "llava")

    async def execute(self, prompt: str, image_data: str = None) -> str:
        """
        Executes a vision task using Ollama.
        :param prompt: User's question or command.
        :param image_data: Base64 encoded image string.
        """
        if not image_data:
            return "⚠️ Error: Vision Lane requires image inputs. None provided."

        print(f"👀 Vision Lane Analyzing with model {self.model}...")
        
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                payload = {
                    "model": self.model,
                    "prompt": prompt,
                    "images": [image_data],
                    "stream": False
                }
                
                response = await client.post(f"{self.ollama_url}/api/generate", json=payload)
                response.raise_for_status()
                
                result = response.json()
                analysis = result.get("response", "").strip()
                
                return f"👁️ **Vision Analysis**:\n{analysis}"
                
        except Exception as e:
            return f"❌ Vision Error (Ollama): {str(e)}"
