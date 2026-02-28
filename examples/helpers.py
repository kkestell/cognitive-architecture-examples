import os

from dotenv import load_dotenv
from pydantic_ai.models.openrouter import OpenRouterModel
from pydantic_ai.providers.openrouter import OpenRouterProvider

load_dotenv()

if "OPENROUTER_API_KEY" not in os.environ:
    raise ValueError("OPENROUTER_API_KEY must have a value")

model = OpenRouterModel(
    os.environ.get("OPENROUTER_MODEL", "mistralai/ministral-3b-2512"),
    provider=OpenRouterProvider(api_key=os.environ["OPENROUTER_API_KEY"]),
)
