import browser_use
print(dir(browser_use))
try:
    from browser_use.browser.context import BrowserContextConfig
    print("BrowserContextConfig found")
except ImportError:
    print("BrowserContextConfig NOT found")

try:
    from browser_use.browser.browser import Browser
    print("Browser found")
except ImportError:
    print("Browser NOT found")
