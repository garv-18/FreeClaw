import sys
import httpx
from pynput import keyboard
import os

# Configuration
SERVER_URL = "http://localhost:8000/task"

def on_activate():
    print('Alt+Space detected! Opening FreeClaw input...')
    user_prompt = input("FreeClaw Agent > ")
    if user_prompt:
        send_task(user_prompt)

def send_task(prompt):
    try:
        response = httpx.post(SERVER_URL, json={"prompt": prompt}, timeout=60.0)
        data = response.json()
        lane = data.get('lane')
        result = data.get('result')
        
        print(f"Agent Response ({lane}): {result}")
        
        if lane == "Client":
             import subprocess
             try:
                 subprocess.Popen(result, shell=True)
             except Exception as e:
                 print(f"Error running command: {e}")

    except Exception as e:
        print(f"Error communicating with Brain: {e}")

# The key combination to check
COMBINATIONS = [
    {keyboard.Key.alt, keyboard.KeyCode(char=' ')},
    {keyboard.Key.alt_l, keyboard.KeyCode(char=' ')},
    {keyboard.Key.alt_r, keyboard.KeyCode(char=' ')}
]

current = set()

def on_press(key):
    if any([key in comb for comb in COMBINATIONS]):
        current.add(key)
        if any(all(k in current for k in comb) for comb in COMBINATIONS):
            on_activate()

def on_release(key):
    if any([key in comb for comb in COMBINATIONS]):
        current.remove(key)

print("FreeClaw Client Started. Press Alt+Space to trigger.")
with keyboard.Listener(on_press=on_press, on_release=on_release) as listener:
    listener.join()
