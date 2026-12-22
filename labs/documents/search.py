"""Compare questions with the sample policy, in memory.

The default embedder is offline. --openai makes one small paid request.
"""
import argparse
import math
from pathlib import Path

from app.ai.embeddings import OpenAIEmbedder
from app.ai.fake_embedder import FakeEmbedder
from app.domain.document_parser import parse_document


QUESTIONS = [
    "Qual é o prazo para solicitar a troca?",
    "Em quantos dias posso devolver um produto?",
    "A loja abre no domingo?",
]


def cosine(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b, strict=True))
    return dot / (math.hypot(*a) * math.hypot(*b))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--openai", action="store_true")
    if parser.parse_args().openai:
        from openai import OpenAI

        from app.core.config import settings

        embedder = OpenAIEmbedder(OpenAI(
            api_key=settings.openai_api_key, timeout=settings.openai_timeout_seconds,
        ))
    else:
        embedder = FakeEmbedder()

    passages = parse_document(Path(__file__).with_name("politica.json").read_bytes())
    vectors = embedder.embed([p.text for p in passages] + QUESTIONS)
    for question, vector in zip(QUESTIONS, vectors[len(passages):], strict=True):
        print(f"\n{question}  [{embedder.model}]")
        ranked = sorted(
            ((cosine(vector, v), p) for v, p in zip(vectors, passages)), reverse=True,
        )
        for score, passage in ranked:
            print(f"  {score:.3f}  p. {passage.page} §{passage.paragraph}  {passage.text}")


if __name__ == "__main__":
    main()
