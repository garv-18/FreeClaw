import browser_use.browser
import inspect
from browser_use.agent.service import Agent

print("browser_use.browser contents:", dir(browser_use.browser))
# Check if Agent accepts a browser argument
print("Agent init signature:", inspect.signature(Agent.__init__))
