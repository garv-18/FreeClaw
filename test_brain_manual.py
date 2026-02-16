import asyncio
import os
from dotenv import load_dotenv

# Load env from .env file
load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))

# Verify API keys
print(f"GOOGLE_API_KEY present: {bool(os.getenv('GOOGLE_API_KEY'))}")
print(f"NVIDIA_API_KEY present: {bool(os.getenv('NVIDIA_API_KEY'))}")

import sys
sys.path.append(os.path.join(os.path.dirname(__file__), 'server'))

from app.core.brain import FreeClawBrain

async def main():
    print("Initializing Brain...")
    try:
        brain = FreeClawBrain()
        print("Brain initialized.")
        
        print("\nTesting analyze_task (Routing)...")
        decision = await brain.analyze_task("Open google.com in chrome")
        print(f"Decision: {decision}")
        
        print("\nTesting execute_chat (Chat)...")
        response = await brain.execute_chat("Hello, are you Gemini?")
        print(f"Chat Response: {response}")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
