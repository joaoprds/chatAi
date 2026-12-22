from functools import lru_cache

from openai import OpenAI

from app.ai.embeddings import Embedder, OpenAIEmbedder
from app.ai.gateway import LLMGateway
from app.ai.openai_gateway import OpenAIGateway
from app.core.config import settings


@lru_cache(maxsize=1)
def _get_client() -> OpenAI:
    """Construct the default provider lazily and reuse its connection pool."""
    return OpenAI(api_key=settings.openai_api_key, timeout=settings.openai_timeout_seconds)


@lru_cache(maxsize=1)
def get_gateway() -> LLMGateway:
    return OpenAIGateway(_get_client(), settings.openai_model)


@lru_cache(maxsize=1)
def get_embedder() -> Embedder:
    return OpenAIEmbedder(_get_client())
