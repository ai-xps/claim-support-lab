"""Blinded worksheets and adjudication.

Adjudication never chooses a label and never edits the reviewer files.
A disagreement stays blank until a person writes the resolved label and a reason.
"""

from __future__ import annotations

from pathlib import Path

from llmeval.io import load_items, load_reviewers, write_jsonl
from llmeval.schemas import AdjudicatedLabel, ReviewerLabel


def write_worksheet(items_path: Path, reviewer_id: str, destination: Path) -> None:
    """Write a blank sheet. It contains no other reviewer's labels and no model output."""

    rows = []
    for item in load_items(items_path):
        sheet = ReviewerLabel(item_id=item.item_id, reviewer_id=reviewer_id)
        row = sheet.model_dump()
        row["question"] = item.question
        row["claim"] = item.claim
        row["passage_quote"] = item.passage_quote
        row["document_id"] = item.document_id
        row["section"] = item.section
        rows.append(row)
    write_jsonl(destination, rows)


def adjudicate(path_a: Path, path_b: Path, destination: Path) -> list[AdjudicatedLabel]:
    """Compare two completed reviewer files. Disagreeing rows have an empty label."""

    left = load_reviewers(path_a)
    right = load_reviewers(path_b)
    if not left or not right:
        raise ValueError("adjudication requires two non-empty reviewer files")
    if {row.reviewer_id for row in left} != {left[0].reviewer_id}:
        raise ValueError("the first file mixes reviewer ids")
    if {row.reviewer_id for row in right} != {right[0].reviewer_id}:
        raise ValueError("the second file mixes reviewer ids")
    if left[0].reviewer_id == right[0].reviewer_id:
        raise ValueError("the two files must come from different reviewers")
    by_b = {row.item_id: row for row in right}
    if {row.item_id for row in left} != set(by_b):
        raise ValueError("reviewer files must label the same item ids")
    resolved: list[AdjudicatedLabel] = []
    for row in left:
        other = by_b[row.item_id]
        agreed = (
            row.label == other.label
            and row.ambiguous == other.ambiguous
            and row.not_assessable == other.not_assessable
        )
        if agreed:
            reason = "Reviewers agreed."
            if row.ambiguous:
                reason = "Reviewers agreed the item is ambiguous."
            elif row.not_assessable:
                reason = "Reviewers agreed the item is not assessable."
            record = AdjudicatedLabel(
                item_id=row.item_id,
                label=row.label,
                reviewer_a=row.reviewer_id,
                reviewer_b=other.reviewer_id,
                label_a=row.label,
                label_b=other.label,
                agreed=True,
                ambiguous=row.ambiguous,
                not_assessable=row.not_assessable,
                reason=reason,
            )
        else:
            record = AdjudicatedLabel(
                item_id=row.item_id,
                label=None,
                reviewer_a=row.reviewer_id,
                reviewer_b=other.reviewer_id,
                label_a=row.label,
                label_b=other.label,
                agreed=False,
                ambiguous=False,
                not_assessable=False,
                reason="",
            )
        resolved.append(record)
    write_jsonl(destination, [row.model_dump() for row in resolved])
    return resolved


def adjudication_is_complete(rows: list[AdjudicatedLabel]) -> bool:
    """A disagreement without a label and a reason is not a scoring reference."""

    for row in rows:
        if row.agreed:
            continue
        if row.label is None or not row.reason.strip():
            return False
    return True
