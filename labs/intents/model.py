"""Classificação supervisionada local, sem dependências externas."""
import csv
import math
import random
import re
import unicodedata
from pathlib import Path

LABELS = ("estoque", "pedidos", "alteracao", "outro")
REVIEW = "revisar"


def examples():
    parts = {"train": [], "validation": [], "test": []}
    with Path(__file__).with_name("messages.csv").open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            parts[row["split"]].append((row["text"], row["label"]))
    return parts


def tokenize(text):
    plain = unicodedata.normalize("NFD", text.lower())
    plain = "".join(c for c in plain if not unicodedata.combining(c))
    words = re.findall(r"[a-z]+-\d+|[a-z]+|\d+", plain)
    return ["<sku>" if "-" in w else "<num>" if w.isdigit() else w for w in words]


def rules(text):
    tokens = set(tokenize(text))
    if tokens & {"cancelar", "cancele", "compre", "comprar", "reserve", "reservar",
                 "altere", "alterar", "remova", "adicione", "atualize", "troque", "criar"}:
        return "alteracao"
    if tokens & {"estoque", "saldo", "disponivel", "unidades", "preco", "custa"}:
        return "estoque"
    if tokens & {"pedidos", "pedido", "compras", "compra", "encomenda", "entrega"}:
        return "pedidos"
    return "outro"


def vector(text, vocab):
    active = set(tokenize(text)) & vocab
    # Sparse binary features divided by their Euclidean norm.
    return {word: 1 / math.sqrt(len(active)) for word in sorted(active)}


def dot(x, weights):
    return sum(value * weights.get(word, 0) for word, value in x.items())


class Classifier:
    def __init__(self, train, seed):
        self.vocab = {t for text, _ in train for t in tokenize(text)}
        self.weights = {label: {} for label in LABELS}
        self.rows = [(vector(text, self.vocab), text, y) for text, y in train]
        rng = random.Random(seed)
        batch = self.rows.copy()
        for _ in range(35):
            rng.shuffle(batch)
            for x, _, target in batch:
                for label, prob in self.probabilities(x).items():
                    # Gradient of cross-entropy with softmax, learning rate 0.25.
                    delta = 0.25 * ((label == target) - prob)
                    w = self.weights[label]
                    for token, value in x.items():
                        w[token] = w.get(token, 0) + delta * value

    def probabilities(self, x):
        logits = {label: dot(x, w) for label, w in self.weights.items()}
        peak = max(logits.values())
        exp = {k: math.exp(v - peak) for k, v in logits.items()}
        total = sum(exp.values())
        return {k: v / total for k, v in exp.items()}

    def predict(self, text, threshold):
        x = vector(text, self.vocab)
        probs = self.probabilities(x)
        best = max(probs, key=probs.get)
        if not x or probs[best] < threshold:
            return REVIEW
        return best

    def inspect(self, text, threshold):
        x = vector(text, self.vocab)
        nearest = max(self.rows, key=lambda row: dot(x, row[0]))
        return {
            "tokens": tokenize(text),
            "known": list(x),
            "scores": {k: round(v, 3) for k, v in self.probabilities(x).items()},
            "nearest": nearest[1] if x else None,
            "cosine": round(dot(x, nearest[0]), 3),
            "rules": rules(text),
            "prediction": self.predict(text, threshold),
        }
