"""Record contracts for items, annotations, and judge outputs.

An item has no label. A judge output is invalid when its evidence span is not
taken from the supplied passage. Probabilities are optional and are rejected
when they are not a complete distribution. This is not a FHIR Claim.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator

LABELS = (
    "supported",
    "partially_supported",
    "contradicted",
    "insufficient_evidence",
)
Label = Literal[
    "supported",
    "partially_supported",
    "contradicted",
    "insufficient_evidence",
]

ITEM_KEYS = frozenset(
    {
        "item_id",
        "question",
        "claim",
        "passage_quote",
        "document_id",
        "version",
        "corpus",
        "licence",
        "section",
        "source_path",
        "source_sha256",
    }
)

PROBABILITY_TOLERANCE = 0.001


class Item(BaseModel):
    """One unlabelled claim and the passage cited for it."""

    item_id: str
    question: str
    claim: str = Field(min_length=1)
    passage_quote: str = Field(min_length=1)
    document_id: str
    version: str
    corpus: str
    licence: str
    section: str
    source_path: str
    source_sha256: str


class AuthorDraft(BaseModel):
    """A pipeline label. origin is always author_draft. This is not human review."""

    item_id: str
    label: Label
    origin: Literal["author_draft"]
    ambiguous: bool = False
    not_assessable: bool = False


class ReviewerLabel(BaseModel):
    """One reviewer's own label. Other reviewers and model outputs are absent."""

    item_id: str
    reviewer_id: str
    label: Label | None = None
    rationale: str = ""
    evidence_span: str = ""
    ambiguous: bool = False
    not_assessable: bool = False


class AdjudicatedLabel(BaseModel):
    """Resolved label. Empty when reviewers disagreed and a person has not chosen.

    An agreed ambiguous item may keep label empty. A disagreement may not.
    """

    item_id: str
    label: Label | None = None
    reviewer_a: str
    reviewer_b: str
    label_a: Label | None = None
    label_b: Label | None = None
    agreed: bool
    ambiguous: bool = False
    not_assessable: bool = False
    reason: str = ""


class JudgeOutput(BaseModel):
    """One judge's decision for one item. Probabilities are omitted by offline judges."""

    item_id: str
    judge: str
    label: Label
    evidence_span: str = ""
    evidence_found: bool
    rationale: str = Field(min_length=1)
    abstained: bool = False
    error_tags: list[str] = Field(default_factory=list)
    probabilities: dict[str, float] | None = None

    @field_validator("probabilities")
    @classmethod
    def _probabilities(cls, value: dict[str, float] | None) -> dict[str, float] | None:
        if value is None:
            return None
        if set(value) != set(LABELS):
            raise ValueError("probabilities must name each of the four labels")
        numbers = list(value.values())
        if any(number != number or number < 0.0 or number > 1.0 for number in numbers):  # NaN
            raise ValueError("probabilities must be finite and between 0 and 1")
        total = sum(numbers)
        if abs(total - 1.0) > PROBABILITY_TOLERANCE:
            raise ValueError("probabilities must sum to 1 within 0.001")
        return value

    @model_validator(mode="after")
    def _span_flag(self) -> JudgeOutput:
        if self.evidence_found and not self.evidence_span:
            raise ValueError("evidence_found requires a span")
        if not self.evidence_found and self.evidence_span:
            raise ValueError("an empty evidence decision cannot carry a span")
        return self


def span_is_in_passage(output: JudgeOutput, passage: str) -> bool:
    """A found span must be a verbatim substring. An empty span must be empty."""

    if not output.evidence_found:
        return output.evidence_span == ""
    return output.evidence_span in passage
