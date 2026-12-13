"""Per-class counts against a reference label.

Macro-F1 is reported and is not used to rank judges. A judge that cannot emit
a label will show zero recall on that label when the reference contains it.
"""

from __future__ import annotations

from llmeval.schemas import LABELS


def confusion(predicted: list[str], reference: list[str]) -> dict[str, dict[str, int]]:
    """Rows are reference labels. Columns are predicted labels."""

    table = {label: {other: 0 for other in LABELS} for label in LABELS}
    for guess, truth in zip(predicted, reference, strict=True):
        table[truth][guess] += 1
    return table


def class_scores(
    predicted: list[str], reference: list[str]
) -> dict[str, dict[str, float | int | None]]:
    """Precision, recall, and F1 for each label. A 0/0 rate is None."""

    scores: dict[str, dict[str, float | int | None]] = {}
    for label in LABELS:
        true_positive = sum(
            guess == label and truth == label
            for guess, truth in zip(predicted, reference, strict=True)
        )
        false_positive = sum(
            guess == label and truth != label
            for guess, truth in zip(predicted, reference, strict=True)
        )
        false_negative = sum(
            guess != label and truth == label
            for guess, truth in zip(predicted, reference, strict=True)
        )
        precision = _rate(true_positive, true_positive + false_positive)
        recall = _rate(true_positive, true_positive + false_negative)
        if precision is None or recall is None or precision + recall == 0:
            f1 = None if precision is None and recall is None else 0.0
        else:
            f1 = 2 * precision * recall / (precision + recall)
        scores[label] = {
            "tp": true_positive,
            "fp": false_positive,
            "fn": false_negative,
            "precision": precision,
            "recall": recall,
            "f1": f1,
        }
    return scores


def macro_f1(scores: dict[str, dict[str, float | int | None]]) -> float | None:
    """Mean F1 over labels that have a defined F1. None when none are defined."""

    values = [row["f1"] for row in scores.values() if isinstance(row["f1"], float)]
    if not values:
        return None
    return sum(values) / len(values)


def balanced_accuracy(scores: dict[str, dict[str, float | int | None]]) -> float | None:
    """Mean recall over labels that appear in the reference."""

    values = [row["recall"] for row in scores.values() if isinstance(row["recall"], float)]
    if not values:
        return None
    return sum(values) / len(values)


def _rate(numerator: int, denominator: int) -> float | None:
    if denominator == 0:
        return None
    return numerator / denominator
