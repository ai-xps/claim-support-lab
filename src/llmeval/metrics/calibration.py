"""Multiclass Brier score. Used only when a judge supplied a valid probability vector.

Offline judges omit probabilities. Filling 1 and 0 is not done here, because
that would look like certainty that was never measured.
"""

from __future__ import annotations

from llmeval.schemas import LABELS


def brier_score(probabilities: list[dict[str, float]], reference: list[str]) -> float | None:
    """Mean squared error of the four-class vector against a one-hot reference.

    None when there are no items. The caller must already have dropped invalid vectors.
    """

    if len(probabilities) != len(reference):
        raise ValueError("Brier score inputs must have the same length")
    if not probabilities:
        return None
    total = 0.0
    for vector, truth in zip(probabilities, reference, strict=True):
        for label in LABELS:
            target = 1.0 if label == truth else 0.0
            total += (vector[label] - target) ** 2
    return total / len(probabilities)


def selective_coverage(abstained: list[bool]) -> float | None:
    """Fraction of items the judge did not abstain on. None when there are no items."""

    if not abstained:
        return None
    return sum(1 for flag in abstained if not flag) / len(abstained)


def selective_risk(correct: list[bool], abstained: list[bool]) -> tuple[int, int] | None:
    """Errors among items the judge did not abstain on. None when coverage is zero."""

    judged = [(ok, flag) for ok, flag in zip(correct, abstained, strict=True) if not flag]
    if not judged:
        return None
    errors = sum(1 for ok, _flag in judged if not ok)
    return errors, len(judged)
