"""A pipeline run is reproducible and does not claim human review."""

from pathlib import Path

import pytest

from llmeval.run import run

ROOT = Path(__file__).resolve().parents[1]
SIBLING = ROOT.parent / "healthcare_intel_platform" / "data" / "synthetic"


pytestmark = pytest.mark.skipif(
    not SIBLING.is_dir(),
    reason="Sibling Healthcare Intelligence Platform documents are not checked out",
)


def test_pipeline_run_is_stable() -> None:
    first = run(ROOT)
    second = run(ROOT)
    assert first["status"] == "pipeline"
    assert first["reference_origin"] == "author_draft"
    assert first["prediction_hash"] == second["prediction_hash"]
    report = (ROOT / "docs" / "benchmarks" / "claim_support.md").read_text(encoding="utf-8")
    assert report.startswith("# Claim support report")
    assert "Human review has not been collected." in report
    assert "Arithmetic illustration, not a study result." in report
    assert "2/10 = 0.20" in report
