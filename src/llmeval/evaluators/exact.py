"""Exact judge: token presence, local negation, and the locked/unlocked pair.

The judge reads the claim and the passage only. It does not read the question
or any label. It cannot return partially_supported.
"""

from __future__ import annotations

from llmeval.schemas import JudgeOutput
from llmeval.text import (
    QUALIFIERS,
    best_sentence,
    content_tokens,
    locally_negated,
    tokenize,
)

JUDGE_NAME = "exact"


def _negation_mismatch(claim: str, sentence: str) -> bool:
    claim_tokens = tokenize(claim)
    sentence_tokens = tokenize(sentence)
    shared = set(content_tokens(claim_tokens)) & set(content_tokens(sentence_tokens))
    claim_negated = locally_negated(claim_tokens)
    sentence_negated = locally_negated(sentence_tokens)
    return any((token in claim_negated) != (token in sentence_negated) for token in shared)


def _lock_conflict(claim: str, sentence: str) -> bool:
    claim_tokens = set(tokenize(claim))
    sentence_tokens = set(tokenize(sentence))
    claim_unlocked = "unlocked" in claim_tokens and "locked" in sentence_tokens
    sentence_unlocked = "locked" in claim_tokens and "unlocked" in sentence_tokens
    return claim_unlocked or sentence_unlocked


def _all_present(claim: str, sentence: str) -> bool:
    claim_tokens = tokenize(claim)
    sentence_set = set(tokenize(sentence))
    needed = content_tokens(claim_tokens)
    qualifiers = [token for token in claim_tokens if token.isdigit() or token in QUALIFIERS]
    return all(token in sentence_set for token in needed) and all(
        token in sentence_set for token in qualifiers
    )


def judge_exact(item_id: str, claim: str, passage: str) -> JudgeOutput:
    """Return supported, contradicted, or insufficient_evidence for one item."""

    sentence, coverage = best_sentence(claim, passage)
    mismatch = bool(sentence) and _negation_mismatch(claim, sentence)
    lock_conflict = bool(sentence) and _lock_conflict(claim, sentence)
    if sentence and coverage >= 0.5 and (mismatch or lock_conflict):
        return JudgeOutput(
            item_id=item_id,
            judge=JUDGE_NAME,
            label="contradicted",
            evidence_span=sentence,
            evidence_found=True,
            rationale=(
                "Claim coverage of the best sentence is at least one half, and a shared "
                "content token is negated on only one side or locked and unlocked conflict."
            ),
            abstained=False,
        )
    if sentence and _all_present(claim, sentence):
        return JudgeOutput(
            item_id=item_id,
            judge=JUDGE_NAME,
            label="supported",
            evidence_span=sentence,
            evidence_found=True,
            rationale=(
                "Every content token and qualifier token in the claim occurs in the best "
                "sentence, and the contradiction rule did not fire."
            ),
            abstained=False,
        )
    return JudgeOutput(
        item_id=item_id,
        judge=JUDGE_NAME,
        label="insufficient_evidence",
        evidence_span="",
        evidence_found=False,
        rationale=(
            "The best sentence does not contain every content token in the claim, "
            "and the contradiction rule did not fire."
        ),
        abstained=False,
    )
