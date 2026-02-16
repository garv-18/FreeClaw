import psutil
import subprocess
import time
import requests
import os
import sys

def check_chrome_processes():
    chromes = [p for p in psutil.process_iter(['name', 'cmdline']) if 'chrome' in p.info['name'].lower()]
    print(f"Found {len(chromes)} Chrome processes.")
    return chromes

def kill_chrome():
    print("Killing Chrome processes...")
    chromes = check_chrome_processes()
    for p in chromes:
        try:
            p.kill()
            print(f"Killed PID {p.pid}")
        except Exception as e:
            print(f"Failed to kill PID {p.pid}: {e}")
    
    # Wait for them to die
    time.sleep(2)
    remaining = check_chrome_processes()
    if remaining:
        print("WARNING: Some Chrome processes remain!")
        for p in remaining:
            print(f" - PID {p.pid}: {p.info['cmdline']}")
    else:
        print("All Chrome processes terminated.")

def launch_chrome_debug():
    chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    if not os.path.exists(chrome_path):
        print(f"ERROR: Chrome not found at {chrome_path}")
        # Try local app data
        chrome_path = os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe")
        if not os.path.exists(chrome_path):
            print("Could not find chrome.exe")
            return False

    print(f"Launching Chrome from: {chrome_path}")
    cmd = [
        chrome_path,
        "--remote-debugging-port=9222",
        "--user-data-dir=c:\\temp\\chrome_debug",
        "--no-first-run",
        "about:blank"
    ]
    
    try:
        proc = subprocess.Popen(cmd)
        print(f"Launched Chrome (PID {proc.pid})")
        return True
    except Exception as e:
        print(f"Failed to launch Chrome: {e}")
        return False

def check_port():
    print("Checking port 9222...")
    for i in range(10):
        try:
            response = requests.get("http://127.0.0.1:9222/json/version", timeout=1)
            if response.status_code == 200:
                print("✅ SUCCESS! Port 9222 is open.")
                print(response.json())
                return True
        except requests.exceptions.ConnectionError:
            print(f"Attempt {i+1}: Port closed...")
            time.sleep(1)
    
    print("❌ FAILURE: Could not connect to port 9222 after 10 seconds.")
    return False

if __name__ == "__main__":
    kill_chrome()
    if launch_chrome_debug():
        time.sleep(3)
        check_port()
