import pydantic
import langchain_openai
import langchain_core
from langchain_openai import ChatOpenAI
from pydantic import ConfigDict

print(f"Pydantic version: {pydantic.VERSION}")
print(f"Langchain OpenAI version: {langchain_openai.__version__}")
print(f"Langchain Core version: {langchain_core.__version__}")

class PatchedChatOpenAI(ChatOpenAI):
    model_config = ConfigDict(
        extra="allow",
        frozen=False,
        protected_namespaces=()
    )

try:
    llm = PatchedChatOpenAI(model="gpt-4o", api_key="test")
    print("PatchedChatOpenAI initialized successfully")
    llm.provider = "openai"
    print(f"Set provider: {llm.provider}")
except Exception as e:
    print(f"Error initializing PatchedChatOpenAI: {e}")
    import traceback
    traceback.print_exc()

# Check if ChatOpenAI is v1 or v2
try:
    print(f"ChatOpenAI is subclass of pydantic.BaseModel: {issubclass(ChatOpenAI, pydantic.BaseModel)}")
    # If v2, it should have model_config
    if hasattr(ChatOpenAI, 'model_config'):
        print("ChatOpenAI has model_config (Pydantic v2 style)")
    else:
        print("ChatOpenAI does NOT have model_config (likely Pydantic v1 style)")
except Exception as e:
    print(f"Error checking ChatOpenAI: {e}")
