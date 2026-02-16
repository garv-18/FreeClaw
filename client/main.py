import sys
import httpx
import os
import json
import subprocess
import time
import base64
import io
import queue
from datetime import datetime, timedelta
from threading import Thread, Event

# New Dependencies
try:
    from pynput import keyboard, mouse
    from PIL import ImageGrab
except ImportError:
    print("❌ Critical Dependency Missing.")
    print("Please run: pip install pynput Pillow")
    sys.exit(1)

try:
    import pygetwindow as gw
except ImportError:
    gw = None
    print("⚠️ 'pygetwindow' not found. Context capture will be full screen (less efficient).")
    print("Run `pip install pygetwindow` to fix.")

# Configuration
SERVER_URL = "http://localhost:8000/task"
IS_RECORDING = False
RECORDED_EVENTS = []
PROMPT_QUEUE = queue.Queue()

# --- Rate Limiter ---
class RateLimiter:
    def __init__(self, rpm=15):
        self.rpm = rpm
        self.calls = []
    
    def wait_if_needed(self):
        """Block until we're allowed to make another call."""
        now = datetime.now()
        # Clean up old calls (older than 1 minute)
        self.calls = [t for t in self.calls if now - t < timedelta(minutes=1)]
        
        if len(self.calls) >= self.rpm:
            # Calculate wait time
            wait = 60 - (now - self.calls[0]).seconds + 1
            print(f"⏳ Rate limit reached ({self.rpm} RPM). Waiting {wait}s...")
            time.sleep(wait)
        
        self.calls.append(now)

rate_limiter = RateLimiter(rpm=15)

# --- Context Logic ---

def should_capture_context(prompt: str) -> bool:
    """Decide if we need vision for this task."""
    vision_keywords = [
        "click", "screenshot", "see", "look", "what", "where",
        "find", "button", "window", "describe", "screen"
    ]
    return any(kw in prompt.lower() for kw in vision_keywords)

def capture_context(focused_only=True):
    """Captures the current screen (or active window) and optimizes size."""
    try:
        if focused_only and gw:
            try:
                active = gw.getActiveWindow()
                if active:
                    # Crop to active window only
                    # Note: Handle cases where window is minimized or invalid
                    if active.width > 0 and active.height > 0:
                        screenshot = ImageGrab.grab(bbox=(
                            active.left, active.top, 
                            active.right, active.bottom
                        ))
                    else:
                        screenshot = ImageGrab.grab()
                else:
                    screenshot = ImageGrab.grab()
            except Exception:
                screenshot = ImageGrab.grab()
        else:
            screenshot = ImageGrab.grab()
        
        # Optimize Size for Tokens
        screenshot.thumbnail((800, 800))  # Max 800px
        
        buffered = io.BytesIO()
        screenshot.save(buffered, format="JPEG", quality=60)  # Lower quality
        
        # Further compress if too big > 200KB
        size_kb = len(buffered.getvalue()) / 1024
        if size_kb > 200:
             print(f"⚠️ Screenshot is {size_kb:.0f}KB, compressing further...")
             screenshot.thumbnail((640, 640))
             buffered = io.BytesIO()
             screenshot.save(buffered, format="JPEG", quality=50)

        img_str = base64.b64encode(buffered.getvalue()).decode("utf-8")
        
        print(f"📸 Context Captured: {len(img_str)//1024}KB")
        return img_str
    except Exception as e:
        print(f"⚠️ Failed to capture context: {e}")
        return None

def send_task(prompt, image_context=None):
    # Apply Rate Limit
    rate_limiter.wait_if_needed()
    
    try:
        print(f"🚀 Sending task: {prompt}")
        
        payload = {"prompt": prompt}
        if image_context:
            payload["image_data"] = image_context
            
        if IS_RECORDING:
            payload["context"] = {"is_recording": True}

        # Robust Request Handling
        try:
            response = httpx.post(SERVER_URL, json=payload, timeout=60.0)
            response.raise_for_status()
        except httpx.ConnectError:
            print("❌ Error: Cannot connect to Server. Is it running?")
            return
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 429:
                print("⏳ Server returned 429 (Rate Limit). Waiting 60s...")
                time.sleep(60)
            else:
                print(f"❌ Server Error: {e}")
            return

        data = response.json()
        lane = data.get('lane')
        result = data.get('result')
        
        print(f"\n[Lane: {lane}]")
        
        if lane == "Client":
            handle_client_action(result)
        else:
            print(f"Result: {result}")

    except Exception as e:
        print(f"Error communicating with Brain: {e}")

def handle_client_action(result):
    try:
        # Try to parse the result as JSON (Brain V2)
        action_data = None
        try:
            cleaned_result = result
            if "```json" in result:
                cleaned_result = result.split("```json")[1].split("```")[0].strip()
            elif "```" in result:
                cleaned_result = result.split("```")[1].strip()
            
            action_data = json.loads(cleaned_result)
        except:
            pass
        
        if isinstance(action_data, dict) and "action" in action_data:
            action = action_data.get("action")
            payload = action_data.get("payload")
            print(f"Executing '{action}': {payload}")
            
            if action == "shell":
                subprocess.Popen(payload, shell=True)
            elif action == "type":
                keyboard.Controller().type(payload)
            elif action == "press":
                # handle_press(payload) # Placeholder
                pass 
            elif action == "toggle_record":
                global IS_RECORDING, RECORDED_EVENTS
                IS_RECORDING = not IS_RECORDING
                if IS_RECORDING:
                     print("🎥 Recording STARTED.")
                     RECORDED_EVENTS = [] # Reset
                else:
                     print(f"🎥 Recording STOPPED. Captured {len(RECORDED_EVENTS)} events.")
                     save_recording()
        else:
            # Legacy Fallback
            print(f"Executing Legacy Shell Command: {result}")
            subprocess.Popen(result, shell=True)

    except Exception as e:
         print(f"Error running command: {e}")

def save_recording():
    filename = f"recording_{int(time.time())}.json"
    with open(filename, "w") as f:
        json.dump(RECORDED_EVENTS, f, indent=2)
    print(f"💾 Saved recording to {filename}")

# --- Recorder Listeners ---

def on_click(x, y, button, pressed):
    if IS_RECORDING and pressed:
        RECORDED_EVENTS.append({
            "type": "click",
            "x": x,
            "y": y,
            "button": str(button),
            "timestamp": time.time()
        })
        print(".", end="", flush=True)

def on_press(key):
    if IS_RECORDING:
        try:
            k = key.char
        except AttributeError:
            k = str(key)
        
        RECORDED_EVENTS.append({
            "type": "press",
            "key": k,
            "timestamp": time.time()
        })

# --- Event Loop & Hotkeys ---

def on_activate():
    print("\n🦅 FreeClaw Summoned! (Capturing Context...)")
    
    # Capture context IMMEDIATELY upon hotkey
    ctx = capture_context(focused_only=True)
    
    # Put into queue for the main loop to pick up
    PROMPT_QUEUE.put(("hotkey", ctx))
    
    # Note: We rely on the main loop to actually ask for input now,
    # preventing the blocking input() issue.

def start_listeners():
    # Global Hotkey: Alt + Space
    h = keyboard.GlobalHotKeys({'<alt>+<space>': on_activate})
    h.start()
    
    # Mouse Listener (for recording)
    m = mouse.Listener(on_click=on_click)
    m.start()
    
    # Keyboard Listener (for recording)
    k = keyboard.Listener(on_press=on_press)
    k.start()
    
    h.join()

def main():
    print("==========================================")
    print("🦅 FreeClaw V1.5: Optimized Client")
    print("Hotkeys: [Alt+Space] to summon")
    print("Type 'exit' to quit.")
    print("==========================================")
    
    # Start Listeners in Background
    hk_thread = Thread(target=start_listeners, daemon=True)
    hk_thread.start()
    
    while True:
        try:
            # Check for Hotkey Events
            try:
                event_type, ctx = PROMPT_QUEUE.get_nowait()
                if event_type == "hotkey":
                    print("👉 Listening... (Type your command)")
                    # We use a distinct prompt logic for hotkey events if we want
                    # But for simplicity, we just flow into input()
                    
                    # NOTE: If we are already blocked on `input` below, this queue check 
                    # won't happen until we hit enter.
                    # Python input() is synchronous blocking.
                    # To truly fix this, we'd need a non-blocking input library or GUI.
                    # However, since the user usually is NOT typing when they hit hotkey,
                    # the loop might be waiting at `input`.
                    # The hotkey prints "Summoned", but the cursor is still inside `input`.
                    # We can't interrupt `input` easily.
                    # Workaround: The hotkey thread prints, user sees it, types command into the ALREADY waiting input.
                    # We just need to attach the context.
                    
                    # Enhanced Logic:
                    # The `input` call below wraps everything.
                    # Since we can't inject into `input`, we use a shared variable for the NEXT input.
                    pass 
            except queue.Empty:
                pass
            
            # This blocking call is the problem. 
            # If hotkey fires while we are here, we can't change the prompt text.
            user_prompt = input("\nFreeClaw > ").strip()
            
            if not user_prompt:
                continue
            
            if user_prompt.lower() in ['exit', 'quit']:
                break
            
            # Check if we have a "pending" hotkey context
            # (Queue might have an item if hotkey was pressed while we were blocked)
            hk_ctx = None
            while not PROMPT_QUEUE.empty():
                _, hk_ctx = PROMPT_QUEUE.get()
            
            # User Input Logic
            # 1. Did we have hotkey context? Use it.
            # 2. If not, do we NEED context? Capture it.
            
            final_ctx = None
            if hk_ctx:
                final_ctx = hk_ctx
                print("📎 Using Hotkey Context")
            elif should_capture_context(user_prompt):
                print("📷 Capturing fresh context (Keywords detection)...")
                final_ctx = capture_context(focused_only=True)
            
            send_task(user_prompt, image_context=final_ctx)
            
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    main()
