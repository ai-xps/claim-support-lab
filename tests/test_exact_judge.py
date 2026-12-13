"""The six passage sentences the exact judge must get right before any held-out score."""

from llmeval.evaluators.exact import judge_exact


def test_full_cupboard_sentence_is_supported() -> None:
    sentence = (
        "Medicines for the fictional ward are kept in a locked cupboard when not in use."
    )
    assert judge_exact("t", sentence, sentence).label == "supported"


def test_shorter_cupboard_claim_is_supported() -> None:
    claim = "Medicines are kept in a locked cupboard."
    passage = "Medicines are kept in a locked cupboard when not in use."
    assert judge_exact("t", claim, passage).label == "supported"


def test_unlocked_against_locked_is_contradicted() -> None:
    decision = judge_exact(
        "t",
        "The cupboard is unlocked.",
        "kept in a locked cupboard",
    )
    assert decision.label == "contradicted"


def test_descendant_negation_is_contradicted() -> None:
    decision = judge_exact(
        "t",
        "Chest pain is a descendant of acute coronary syndrome.",
        "not a descendant of acute coronary syndrome",
    )
    assert decision.label == "contradicted"


def test_ten_seconds_is_insufficient() -> None:
    decision = judge_exact(
        "t",
        "Rub all surfaces for at least ten seconds.",
        "at least twenty seconds",
    )
    assert decision.label == "insufficient_evidence"


def test_visiting_hours_against_soap_is_insufficient() -> None:
    passage = (
        "Use soap and water when hands are visibly soiled, after using the toilet, "
        "and when caring for a person with known or suspected spore-forming gut "
        "infection as described in local fictional outbreak notes."
    )
    decision = judge_exact("t", "Paediatric visiting hours start at ten.", passage)
    assert decision.label == "insufficient_evidence"
    assert decision.evidence_found is False
    assert decision.evidence_span == ""
