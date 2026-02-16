import browser_use
import inspect

print("Agent found:", browser_use.Agent)
print("Agent module:", browser_use.Agent.__module__)
print("Agent file:", inspect.getfile(browser_use.Agent))

try:
    import browser_use.browser
    print("browser_use.browser contents:", dir(browser_use.browser))
except ImportError as e:
    print("Import browser_use.browser failed:", e)
