"""Chance-corrected agreement, Wilson intervals, and the false-acceptance count.

A zero denominator is undefined. It is not reported as zero. Wilson intervals
use z = 1.96 and the item as the unit. They are not a sample of clinical practice.
"""

from __future__ import annotations

import math

from llmeval.schemas import LABELS


def wilson_interval(successes: int, n: int, z: float = 1.96) -> tuple[float, float] | None:
    """Two-sided Wilson interval. Returns None when n is 0."""

    if n <= 0:
        return None
    probability = successes / n
    denominator = 1 + z**2 / n
    centre = probability + z**2 / (2 * n)
    margin = z * math.sqrt(probability * (1 - probability) / n + z**2 / (4 * n**2))
    low = (centre - margin) / denominator
    high = (centre + margin) / denominator
    return (max(0.0, low), min(1.0, high))


def false_acceptance(
    predicted_positive: list[bool],
    reference_supported: list[bool],
    counted: list[bool],
) -> tuple[int, int] | None:
    """Return (accepted unsupported claims, unsupported claims the judge judged).

    counted is false for abstentions, malformed outputs, and ambiguous or
    not-assessable items. None means the denominator is empty, so the rate
    is undefined.
    """

    if not (len(predicted_positive) == len(reference_supported) == len(counted)):
        raise ValueError("false acceptance inputs must have the same length")
    denominator = 0
    numerator = 0
    for positive, supported, include in zip(
        predicted_positive, reference_supported, counted, strict=True
    ):
        if not include or supported:
            continue
        denominator += 1
        if positive:
            numerator += 1
    if denominator == 0:
        return None
    return numerator, denominator


def cohens_kappa(labels_a: list[str], labels_b: list[str]) -> float | None:
    """Unweighted Cohen's kappa on the four labels. None when there are no pairs."""

    if len(labels_a) != len(labels_b):
        raise ValueError("kappa requires one pair of labels per item")
    n = len(labels_a)
    if n == 0:
        return None
    observed = sum(left == right for left, right in zip(labels_a, labels_b, strict=True)) / n
    expected = 0.0
    for label in LABELS:
        expected += (labels_a.count(label) / n) * (labels_b.count(label) / n)
    if expected == 1.0:
        return 1.0
    return (observed - expected) / (1.0 - expected)


def gwets_ac1(labels_a: list[str], labels_b: list[str]) -> float | None:
    """Gwet's AC1 for two raters and the four fixed labels.

    Chance agreement uses the average category proportion. The category count
    is 4 even when a label is unused, because the rubric allows four labels.
    """

    if len(labels_a) != len(labels_b):
        raise ValueError("AC1 requires one pair of labels per item")
    n = len(labels_a)
    if n == 0:
        return None
    observed = sum(left == right for left, right in zip(labels_a, labels_b, strict=True)) / n
    categories = len(LABELS)
    chance = 0.0
    for label in LABELS:
        proportion = (labels_a.count(label) + labels_b.count(label)) / (2 * n)
        chance += proportion * (1.0 - proportion)
    chance /= categories - 1
    if chance == 1.0:
        return 1.0
    return (observed - chance) / (1.0 - chance)


def mcnemar_cells(
    positive_a: list[bool],
    positive_b: list[bool],
    counted: list[bool],
) -> tuple[int, int]:
    """Discordant false-acceptance cells: only A, then only B.

    Items that are not counted are ignored. The pair of counts is descriptive.
    It is not a claim that one judge is better.
    """

    only_a = 0
    only_b = 0
    for left, right, include in zip(positive_a, positive_b, counted, strict=True):
        if not include:
            continue
        if left and not right:
            only_a += 1
        elif right and not left:
            only_b += 1
    return only_a, only_b
