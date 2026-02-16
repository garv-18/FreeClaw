import browser_use
import inspect
from browser_use.agent.service import Agent

sig = inspect.signature(Agent.__init__)
print("Agent input args:", sig.parameters.keys())
if 'browser' in sig.parameters:
    browser_param = sig.parameters['browser']
    print("Browser param annotation:", browser_param.annotation)
    # If it's a class, print its module
    if hasattr(browser_param.annotation, '__module__'):
        print("Browser class module:", browser_param.annotation.__module__)
        print("Browser class name:", browser_param.annotation.__name__)
else:
    print("Agent does not accept 'browser' argument?")
