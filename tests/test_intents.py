from collections import Counter
from math import isclose

from labs.intents.__main__ import choose_threshold, evaluate
from labs.intents.model import Classifier, LABELS, REVIEW, dot, examples, tokenize, vector


def test_partitions_are_balanced_and_disjoint_after_normalization():
    seen = set()
    for name, rows in examples().items():
        count = {"train": 16, "validation": 4, "test": 6}[name]
        assert Counter(y for _, y in rows) == {y: count for y in LABELS}
        for text, _ in rows:
            key = tuple(tokenize(text))
            assert key and key not in seen, text
            seen.add(key)


def test_tokens_preserve_identifier_kind():
    assert tokenize("Há PROD-009? Cliente 78") == ["ha", "<sku>", "cliente", "<num>"]


def test_unit_vectors_and_cosine():
    vocab = {"pedido", "cancelar"}
    x = vector("pedido", vocab)
    y = vector("cancelar pedido", vocab)
    assert isclose(dot(y, y), 1)
    assert isclose(dot(x, y), 2 ** -0.5)
    assert dot(x, vector("cancelar", vocab)) == 0


def test_inference_uses_only_training_vocabulary():
    model = Classifier(examples()["train"], 7)
    assert "cafe" not in model.vocab
    for text in ("", "???", "café"):
        result = model.inspect(text, 0)
        assert result["prediction"] == REVIEW
        assert result["nearest"] is None


def test_training_reproducible_and_threshold_respected():
    data = examples()
    a, b = (Classifier(data["train"], 7) for _ in range(2))
    assert a.weights == b.weights
    limit = choose_threshold(a, data["validation"])
    assert a.predict("Tem PROD-001 em estoque?", limit) == "estoque"
    assert a.predict("Quero comprar PROD-001", limit) == "alteracao"
    assert a.predict("Quero comprar PROD-001", 1) == REVIEW
    assert isclose(sum(a.probabilities(vector("pedido", a.vocab)).values()), 1)


def test_abstentions_count_as_misses():
    metrics = evaluate([("a", "pedidos"), ("b", "pedidos"), ("c", "outro")],
                       {"a": "pedidos", "b": REVIEW, "c": "pedidos"}.__getitem__)
    assert metrics["matrix"]["pedidos"][REVIEW] == 1
    assert isclose(metrics["coverage"], 2 / 3)
    assert isclose(metrics["accuracy"], 1 / 3)
    assert metrics["by_class"]["pedidos"] == {"precision": 0.5, "recall": 0.5, "f1": 0.5}
