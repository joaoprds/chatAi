from functools import lru_cache

from openai import OpenAI

from app.ai.gateway import LLMGateway
from app.ai.openai_gateway import OpenAIGateway
from app.core.config import settings


@lru_cache(maxsize=1)
def get_gateway() -> LLMGateway:
    """Construct the default provider lazily and reuse its connection pool."""
    client = OpenAI(api_key=settings.openai_api_key, timeout=settings.openai_timeout_seconds)
    return OpenAIGateway(client, settings.openai_model)
