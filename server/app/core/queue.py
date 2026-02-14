import asyncio

class LaneQueue:
    """
    Ensures serial execution of tasks to prevent race conditions 
    on the browser or screen, mimicking OpenClaw's Lane Queue.
    """
    def __init__(self):
        self.lock = asyncio.Lock()
