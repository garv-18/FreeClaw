from browser_use.agent.service import Agent
import sys

print("Agent module:", Agent.__module__)
module = sys.modules[Agent.__module__]
if hasattr(module, 'Browser'):
    print("Browser found in module globals:", module.Browser)
else:
    print("Browser NOT found in module globals")
    # Print globals for debugging
    # print(dir(module))
