"""Hand-checked counts. The 2/10 false-acceptance illustration is not a study result."""

from llmeval.metrics.calibration import brier_score
from llmeval.metrics.stats import cohens_kappa, false_acceptance, gwets_ac1, wilson_interval


def test_false_acceptance_illustration_is_two_of_ten() -> None:
    positive = [True, True] + [False] * 8
    supported = [False] * 10
    counted = [True] * 10
    assert false_acceptance(positive, supported, counted) == (2, 10)


def test_false_acceptance_empty_denominator_is_undefined() -> None:
    assert false_acceptance([True], [False], [False]) is None


def test_wilson_matches_known_two_of_ten() -> None:
    interval = wilson_interval(2, 10)
    assert interval is not None
    low, high = interval
    assert abs(low - 0.0567) < 0.001
    assert abs(high - 0.5098) < 0.001


def test_cohen_kappa_on_four_pairs() -> None:
    # Three agreements and one supported/contradicted disagreement.
    # p_o = 0.75, p_e = 0.4375, kappa = 0.75-0.4375 / 0.5625 = 5/9.
    left = ["supported", "supported", "supported", "insufficient_evidence"]
    right = ["supported", "supported", "contradicted", "insufficient_evidence"]
    kappa = cohens_kappa(left, right)
    assert kappa is not None
    assert abs(kappa - (0.3125 / 0.5625)) < 1e-9


def test_gwet_ac1_is_higher_than_kappa_on_the_same_pairs() -> None:
    left = ["supported", "supported", "supported", "insufficient_evidence"]
    right = ["supported", "supported", "contradicted", "insufficient_evidence"]
    ac1 = gwets_ac1(left, right)
    kappa = cohens_kappa(left, right)
    assert ac1 is not None and kappa is not None
    assert ac1 > kappa


def test_brier_of_a_one_hot_correct_vector_is_zero() -> None:
    vector = {
        "supported": 1.0,
        "partially_supported": 0.0,
        "contradicted": 0.0,
        "insufficient_evidence": 0.0,
    }
    assert brier_score([vector], ["supported"]) == 0.0
