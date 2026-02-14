import httpx
import time

url = "http://127.0.0.1:8000/task"
# Test simple chat interaction
payload = {"prompt": "hi"}

print(f"Sending request: {payload}")
try:
    start = time.time()
    response = httpx.post(url, json=payload, timeout=60.0)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.text}")
    print(f"Time: {time.time() - start:.2f}s")
except Exception as e:
    print(f"Error: {e}")
