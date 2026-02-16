from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, List
import asyncio
import sys
from dotenv import load_dotenv
import os

# FIX: Windows requires ProactorEventLoop for subprocesses (browser-use)
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

# Load environment variables
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), '.env'))

if os.getenv("GEMINI_API_KEY") and not os.getenv("GOOGLE_API_KEY"):
    os.environ["GOOGLE_API_KEY"] = os.getenv("GEMINI_API_KEY")

from app.core.brain import FreeClawBrain
from app.core.queue import LaneQueue

# App Initialization
app = FastAPI(title="FreeClaw Server")

# Global Lanes (Singleton)
brain = FreeClawBrain()
queue = LaneQueue()

# Initialize Lanes (Lazy loaded or global)
# We initialize BrowserLane globally to persist the browser session
from app.lanes.browser import BrowserLane
browser_lane = BrowserLane()

class TaskRequest(BaseModel):
    prompt: str
    context: Optional[dict] = None
    image_data: Optional[str] = None # Base64 encoded image

class TaskResponse(BaseModel):
    status: str
    result: Optional[str] = None
    lane: str

@app.post("/task", response_model=TaskResponse)
async def process_task(request: TaskRequest):
    async with queue.lock:
        try:
            print(f"DEBUG: Analyzing task: {request.prompt}")
            
            # Check if we have visual context
            has_image = request.image_data is not None
            
            # 1. Brain analyzes the prompt and decides the lane
            decision = await brain.analyze_task(request.prompt, has_image=has_image)
            print(f"DEBUG: Decision: {decision}")
            
            # 2. Route to the appropriate lane
            if decision.lane == "DOM":
                # Lane A: browser-use (Persistent)
                print(f"DEBUG: Executing DOM lane... (Browser: {decision.browser})")
                result = await browser_lane.execute(request.prompt, browser_type=decision.browser)
            elif decision.lane == "Vision":
                # Lane B: Vision (Ollama)
                from app.lanes.vision import VisionLane
                lane = VisionLane()
                print("DEBUG: Executing Vision lane...")
                result = await lane.execute(request.prompt, image_data=request.image_data)
            elif decision.lane == "Chat":
                # Lane C: Pure Chat (Brain)
                print("DEBUG: Executing Chat lane...")
                result = await brain.execute_chat(request.prompt)
            elif decision.lane == "Client":
                # Lane D: Client OS Command (Native)
                print("DEBUG: Executing Client lane...")
                result = await brain.execute_client(request.prompt)
            else:
                raise HTTPException(status_code=400, detail="Invalid lane decision")
                
            return TaskResponse(status="success", result=result, lane=decision.lane)
        except Exception as e:
            import traceback
            traceback.print_exc()
            raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health():
    return {"status": "healthy"}
