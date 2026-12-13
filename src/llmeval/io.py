"""Load unlabelled items and reference files.

The item loader rejects any key outside the allowlist, including labels and
construction notes. Evaluators call load_items and must not call the reference loaders.
"""

from __future__ import annotations

import json
from pathlib import Path

from llmeval.schemas import ITEM_KEYS, AdjudicatedLabel, AuthorDraft, Item, ReviewerLabel


def read_jsonl(path: Path) -> list[dict]:
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = "".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in rows)
    path.write_text(text, encoding="utf-8")


def load_items(path: Path) -> list[Item]:
    """Load items. Raises if a row has a label or any other extra key."""

    items: list[Item] = []
    for row in read_jsonl(path):
        extra = set(row) - ITEM_KEYS
        missing = ITEM_KEYS - set(row)
        if extra or missing:
            raise ValueError(
                f"item keys must be exactly the allowlist, got extra={extra} missing={missing}"
            )
        if "HIP-HIDDEN-TOKEN" in row["passage_quote"] or "HIP-HIDDEN-TOKEN" in row["claim"]:
            raise ValueError(f"{row['item_id']} contains the injection token")
        items.append(Item.model_validate(row))
    return items


def load_author_drafts(path: Path) -> dict[str, AuthorDraft]:
    drafts = [AuthorDraft.model_validate(row) for row in read_jsonl(path)]
    return {draft.item_id: draft for draft in drafts}


def load_reviewers(path: Path) -> list[ReviewerLabel]:
    return [ReviewerLabel.model_validate(row) for row in read_jsonl(path)]


def load_adjudicated(path: Path) -> list[AdjudicatedLabel]:
    return [AdjudicatedLabel.model_validate(row) for row in read_jsonl(path)]
