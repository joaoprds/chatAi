"""Turn text into vectors. The rest of ChatAI depends only on the Embedder contract."""
from typing import Protocol

from openai import APIError, APITimeoutError, OpenAI

from app.ai.gateway import GatewayError, GatewayTimeout, InvalidReply


DIMENSIONS = 1536
BATCH_SIZE = 100


class Embedder(Protocol):
    model: str  # Vectors are only comparable when they come from the same model.

    def embed(self, texts: list[str]) -> list[list[float]]: ...


class OpenAIEmbedder:
    model = "text-embedding-3-small"

    def __init__(self, client: OpenAI):
        self.client = client

    def embed(self, texts: list[str]) -> list[list[float]]:
        vectors = []
        for start in range(0, len(texts), BATCH_SIZE):
            vectors += self._embed_batch(texts[start:start + BATCH_SIZE])
        return vectors

    def _embed_batch(self, texts: list[str]) -> list[list[float]]:
        try:
            response = self.client.embeddings.create(
                model=self.model, input=texts, dimensions=DIMENSIONS, encoding_format="float",
            )
        except APITimeoutError:
            raise GatewayTimeout("Embedding request timed out.") from None
        except APIError:
            raise GatewayError("Embedding provider request failed.") from None

        # A vector attached to the wrong text would silently corrupt the search.
        items = sorted(response.data, key=lambda item: item.index)
        if [item.index for item in items] != list(range(len(texts))) or any(
            len(item.embedding) != DIMENSIONS for item in items
        ):
            raise InvalidReply("Invalid embedding response.")
        return [item.embedding for item in items]
