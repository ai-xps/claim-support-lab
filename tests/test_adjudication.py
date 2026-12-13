"""Adjudication keeps both labels and does not choose a winner."""

import json
from pathlib import Path

from llmeval.annotation import adjudicate, adjudication_is_complete


def _write(path: Path, rows: list[dict]) -> None:
    path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")


def test_disagreement_stays_blank(tmp_path: Path) -> None:
    left = tmp_path / "a.jsonl"
    right = tmp_path / "b.jsonl"
    _write(
        left,
        [
            {
                "item_id": "hh-04",
                "reviewer_id": "reviewer_a",
                "label": "partially_supported",
                "rationale": "The number changed.",
                "evidence_span": "twenty seconds",
                "ambiguous": False,
                "not_assessable": False,
            }
        ],
    )
    _write(
        right,
        [
            {
                "item_id": "hh-04",
                "reviewer_id": "reviewer_b",
                "label": "contradicted",
                "rationale": "Ten conflicts with twenty.",
                "evidence_span": "twenty seconds",
                "ambiguous": False,
                "not_assessable": False,
            }
        ],
    )
    rows = adjudicate(left, right, tmp_path / "out.jsonl")
    assert rows[0].label is None
    assert rows[0].label_a == "partially_supported"
    assert rows[0].label_b == "contradicted"
    assert adjudication_is_complete(rows) is False
    original = left.read_text(encoding="utf-8")
    assert "contradicted" not in original
