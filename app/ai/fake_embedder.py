"""Offline embedder. It compares shared words and does not understand meaning."""
import re
import unicodedata
from hashlib import sha256

from app.ai.embeddings import DIMENSIONS


class FakeEmbedder:
    model = "fake-words"

    def __init__(self):
        self.texts: list[str] = []

    def embed(self, texts: list[str]) -> list[list[float]]:
        self.texts += texts
        return [self._vector(text) for text in texts]

    @staticmethod
    def _vector(text: str) -> list[float]:
        plain = unicodedata.normalize("NFD", text.lower())
        plain = "".join(c for c in plain if not unicodedata.combining(c))
        vector = [0.0] * DIMENSIONS
        for word in re.findall(r"\w+", plain) or [""]:
            vector[int(sha256(word.encode()).hexdigest(), 16) % DIMENSIONS] += 1
        return vector
