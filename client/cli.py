import httpx
import sys

# Configuration
SERVER_URL = "http://localhost:8000/task"

def main():
    print("FreeClaw CLI Mode (No Hotkeys)")
    print("Type 'exit' or 'quit' to stop.")
    print("-" * 30)
    
    while True:
        try:
            user_prompt = input("\nFreeClaw Agent > ")
            if user_prompt.lower() in ['exit', 'quit']:
                break
            if not user_prompt.strip():
                continue
                
            print(f"Processing task: '{user_prompt}'...")
            
            try:
                response = httpx.post(SERVER_URL, json={"prompt": user_prompt}, timeout=120.0) # Increased timeout
                if response.status_code == 200:
                    data = response.json()
                    lane = data.get('lane', 'Unknown')
                    result = data.get('result', 'No result')
                    
                    print(f"\n[Lane: {lane}]")
                    
                    if lane == "Client":
                        print(f"Executing OS Command: {result}")
                        try:
                            import subprocess
                            subprocess.Popen(result, shell=True)
                            print("Command sent to shell.")
                        except Exception as e:
                            print(f"Failed to execute command: {e}")
                    else:
                        print(f"Result: {result}")
                else:
                    print(f"Error ({response.status_code}): {response.text}")
            except httpx.ConnectError:
                print("Error: Could not connect to FreeClaw server. Is it running?")
            except httpx.ReadTimeout:
                print("Error: Server timed out. The task might still be running in the background.")
                
        except KeyboardInterrupt:
            print("\nExiting...")
            break

if __name__ == "__main__":
    main()
