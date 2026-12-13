"""Lexical and trigram judges. Both scores are fractions of the claim, not of the sentence.

These judges return only supported or insufficient_evidence. They do not invent
a contradiction, they do not abstain, and they do not emit probabilities.
"""

from __future__ import annotations

from llmeval.schemas import JudgeOutput
from llmeval.text import best_sentence, claim_coverage, sentences, trigram_coverage

LEXICAL = "lexical"
TRIGRAM = "trigram"


def _best_trigram(claim: str, passage: str) -> tuple[str, float]:
    parts = sentences(passage)
    if not parts:
        return "", 0.0
    scored = [
        (trigram_coverage(claim, sentence), index, sentence) for index, sentence in enumerate(parts)
    ]
    scored.sort(key=lambda row: (-row[0], row[1]))
    coverage, _index, sentence = scored[0]
    return sentence, coverage


def _from_score(
    item_id: str,
    judge: str,
    sentence: str,
    score: float,
    threshold: float,
    score_name: str,
) -> JudgeOutput:
    if score >= threshold and sentence:
        return JudgeOutput(
            item_id=item_id,
            judge=judge,
            label="supported",
            evidence_span=sentence,
            evidence_found=True,
            rationale=(
                f"{score_name} of the best sentence is {score:.4f}, which meets the "
                f"development threshold {threshold:.2f}."
            ),
            abstained=False,
        )
    return JudgeOutput(
        item_id=item_id,
        judge=judge,
        label="insufficient_evidence",
        evidence_span="",
        evidence_found=False,
        rationale=(
            f"{score_name} of the best sentence is {score:.4f}, which is below the "
            f"development threshold {threshold:.2f}."
        ),
        abstained=False,
    )


def judge_lexical(item_id: str, claim: str, passage: str, threshold: float) -> JudgeOutput:
    """Supported when claim-token coverage of the best sentence meets the threshold."""

    sentence, score = best_sentence(claim, passage)
    if not content_ready(claim):
        score = 0.0
    return _from_score(item_id, LEXICAL, sentence, score, threshold, "Claim coverage")


def judge_trigram(item_id: str, claim: str, passage: str, threshold: float) -> JudgeOutput:
    """Supported when character-trigram coverage of the best sentence meets the threshold."""

    sentence, score = _best_trigram(claim, passage)
    return _from_score(item_id, TRIGRAM, sentence, score, threshold, "Trigram coverage")


def content_ready(claim: str) -> bool:
    return claim_coverage(claim, claim) > 0.0


def lexical_score(claim: str, passage: str) -> float:
    _sentence, score = best_sentence(claim, passage)
    if not content_ready(claim):
        return 0.0
    return score


def trigram_score(claim: str, passage: str) -> float:
    _sentence, score = _best_trigram(claim, passage)
    return score
