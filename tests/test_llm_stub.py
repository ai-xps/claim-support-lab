"""The language-model judge is stubbed. A bad span is not a usable output."""

import pytest
from pydantic import ValidationError

from llmeval.evaluators.llm_judge import (
    ORDER_SWAP_VERSION,
    PARAPHRASE_VERSION,
    PROMPT_VERSION,
    StubJudge,
    render_prompt,
)
from llmeval.schemas import JudgeOutput, span_is_in_passage


def test_prompt_variants_keep_the_label_names() -> None:
    claim = "Rub all surfaces for at least ten seconds."
    passage = "Rub all surfaces for at least twenty seconds."
    for version in (PROMPT_VERSION, PARAPHRASE_VERSION, ORDER_SWAP_VERSION):
        text = render_prompt(claim, passage, version=version)
        for label in ("supported", "partially_supported", "contradicted", "insufficient_evidence"):
            assert label in text
    swapped = render_prompt(claim, passage, version=ORDER_SWAP_VERSION)
    assert swapped.index("Claim:") < swapped.index("Passage:")


def test_stub_can_abstain() -> None:
    prepared = JudgeOutput(
        item_id="hh-04",
        judge="llm",
        label="partially_supported",
        evidence_span="",
        evidence_found=False,
        rationale="The number in the claim is not the number in the passage.",
        abstained=True,
    )
    output = StubJudge(prepared).judge("hh-04", "claim", "passage")
    assert output.abstained is True
    assert output.probabilities is None


def test_probabilities_must_sum_to_one() -> None:
    with pytest.raises(ValidationError):
        JudgeOutput(
            item_id="hh-04",
            judge="llm",
            label="supported",
            evidence_span="twenty",
            evidence_found=True,
            rationale="bad vector",
            probabilities={
                "supported": 0.9,
                "partially_supported": 0.9,
                "contradicted": 0.0,
                "insufficient_evidence": 0.0,
            },
        )


def test_span_must_be_in_the_passage() -> None:
    output = JudgeOutput(
        item_id="hh-04",
        judge="llm",
        label="supported",
        evidence_span="this span was not in the passage",
        evidence_found=True,
        rationale="The span check should fail.",
    )
    assert span_is_in_passage(output, "at least twenty seconds") is False
