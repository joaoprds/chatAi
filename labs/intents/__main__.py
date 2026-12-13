import json
import sys
from statistics import mean, pstdev
from time import perf_counter

from .model import Classifier, LABELS, REVIEW, examples, rules

SEEDS = (7, 17, 27, 37, 47)
THRESHOLDS = (0.35, 0.45, 0.55, 0.65)


def ratio(n, d):
    return n / d if d else 0.0


def evaluate(rows, predict):
    matrix = {y: dict.fromkeys((*LABELS, REVIEW), 0) for y in LABELS}
    errors = []
    for text, y in rows:
        pred = predict(text)
        matrix[y][pred] += 1
        if pred != y:
            errors.append([text, y, pred])
    scores = {}
    for y in LABELS:
        tp = matrix[y][y]
        predicted = sum(row[y] for row in matrix.values())
        actual = sum(matrix[y].values())
        scores[y] = dict(precision=ratio(tp, predicted), recall=ratio(tp, actual),
                         f1=ratio(2 * tp, predicted + actual))
    return dict(accuracy=1 - len(errors) / len(rows),
                coverage=1 - sum(row[REVIEW] for row in matrix.values()) / len(rows),
                macro_f1=mean(s["f1"] for s in scores.values()),
                matrix=matrix, by_class=scores, errors=errors)


def choose_threshold(model, validation):
    # Penalize a wrong automatic route more than an abstention.
    def utility(t):
        score = 0
        for text, y in validation:
            pred = model.predict(text, t)
            if pred != REVIEW:
                score += 1 if pred == y else -2
        return score
    return max(THRESHOLDS, key=lambda t: (utility(t), t))


def main():
    data = examples()
    results = []
    start = perf_counter()
    for seed in SEEDS:
        model = Classifier(data["train"], seed)
        threshold = choose_threshold(model, data["validation"])
        if len(sys.argv) > 1:
            text = " ".join(sys.argv[1:])
            print(json.dumps(dict(seed=seed, threshold=threshold,
                                  **model.inspect(text, threshold)), ensure_ascii=False, indent=2))
            return
        test = evaluate(data["test"], lambda x: model.predict(x, threshold))
        results.append(dict(seed=seed, threshold=threshold, accuracy=test["accuracy"],
                            macro_f1=test["macro_f1"], coverage=test["coverage"]))
        if seed == SEEDS[0]:
            reference = test
            no_threshold = evaluate(data["test"], lambda x: model.predict(x, 0))
    values = [run["macro_f1"] for run in results]
    print(json.dumps(dict(splits={k: len(v) for k, v in data.items()},
                          baseline=evaluate(data["test"], rules), model_seed_7=reference,
                          no_threshold_seed_7=no_threshold,
                          runs=results, mean_f1=mean(values), std_f1=pstdev(values),
                          seconds=perf_counter() - start), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
