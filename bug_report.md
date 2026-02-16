# Bug Report: Asyncio NotImplementedError

## Symptoms
The server crashes with a `NotImplementedError` when `browser-use` attempts to launch a Chrome subprocess.

```python
File "C:\...\asyncio\base_events.py", line 502, in _make_subprocess_transport
    raise NotImplementedError
```

## Diagnosis
User is running on **Windows** with Python 3.11.
The error occurs in `_make_subprocess_transport`, which means the current **Event Loop** does not support subprocesses.
This happens when the `SelectorEventLoop` is active. Windows requires the `ProactorEventLoop` for subprocess support.
Although Python 3.8+ defaults to Proactor, something (likely `uvicorn` or the environment) is defaulting to Selector or not initializing the policy correctly for the subprocess.

## Proposed Fix
We need to explicitly force the `WindowsProactorEventLoopPolicy` at the very start of `server/app/main.py`.

### Code Change
Add this **before** `app = FastAPI(...)`:

```python
import sys
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
```

## Plan
1. Edit `server/app/main.py` to include this fix.
2. Restart the server.
