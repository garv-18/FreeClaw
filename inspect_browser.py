import browser_use
import inspect
from browser_use.browser.browser import Browser, BrowserConfig

print("BrowserConfig found:", BrowserConfig)
print("BrowserConfig init args:", inspect.signature(BrowserConfig.__init__))
