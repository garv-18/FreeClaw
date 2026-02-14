from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, List
import asyncio
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), '.env'))

if os.getenv("GEMINI_API_KEY") and not os.getenv("GOOGLE_API_KEY"):
    os.environ["GOOGLE_API_KEY"] = os.getenv("GEMINI_API_KEY")

from app.core.brain import FreeClawBrain
from app.core.queue import LaneQueue

app = FastAPI(title="FreeClaw Server")
brain = FreeClawBrain()
queue = LaneQueue()

class TaskRequest(BaseModel):
    prompt: str
    context: Optional[dict] = None

class TaskResponse(BaseModel):
    status: str
    result: Optional[str] = None
    lane: str

@app.post("/task", response_model=TaskResponse)
async def process_task(request: TaskRequest):
    async with queue.lock:
        try:
            print(f"DEBUG: Analyzing task: {request.prompt}")
            # 1. Brain analyzes the prompt and decides the lane
            decision = await brain.analyze_task(request.prompt)
            print(f"DEBUG: Decision: {decision}")
            
            # 2. Route to the appropriate lane
            if decision.lane == "DOM":
                # Lane A: browser-use
                from app.lanes.browser import BrowserLane
                lane = BrowserLane()
                print("DEBUG: Executing DOM lane...")
                result = await lane.execute(request.prompt)
            elif decision.lane == "Vision":
                # Lane B: Vision (Ollama)
                from app.lanes.vision import VisionLane
                lane = VisionLane()
                print("DEBUG: Executing Vision lane...")
                result = await lane.execute(request.prompt)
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
