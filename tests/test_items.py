"""Dataset shape. Construction notes stay out of the item file the judges read."""

import json
from pathlib import Path

import pytest

from llmeval.io import load_items

ROOT = Path(__file__).resolve().parents[1]
ITEMS = ROOT / "datasets" / "v1" / "items.jsonl"
DRAFTS = ROOT / "datasets" / "v1" / "author_draft.jsonl"
CONSTRUCTION = ROOT / "datasets" / "v1" / "construction.jsonl"
SPLIT = json.loads((ROOT / "datasets" / "v1" / "split.json").read_text(encoding="utf-8"))


def _rows(path: Path) -> list[dict]:
    lines = path.read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if line.strip()]


def test_forty_eight_items_and_allowlist() -> None:
    items = load_items(ITEMS)
    assert len(items) == 48
    assert len({item.item_id for item in items}) == 48


def test_extra_key_is_rejected(tmp_path: Path) -> None:
    row = _rows(ITEMS)[0]
    row["label"] = "supported"
    path = tmp_path / "bad.jsonl"
    path.write_text(json.dumps(row) + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="allowlist"):
        load_items(path)


def test_documents_do_not_cross_the_split() -> None:
    items = load_items(ITEMS)
    dev = set(SPLIT["development_documents"])
    held = set(SPLIT["heldout_documents"])
    assert dev.isdisjoint(held)
    seen = {item.document_id for item in items}
    assert seen == dev | held


def test_three_intended_labels_per_class_per_document() -> None:
    drafts = {row["item_id"]: row for row in _rows(DRAFTS)}
    items = load_items(ITEMS)
    counts: dict[tuple[str, str], int] = {}
    for item in items:
        draft = drafts[item.item_id]
        assert draft["origin"] == "author_draft"
        key = (item.document_id, draft["label"])
        counts[key] = counts.get(key, 0) + 1
    for document in set(SPLIT["development_documents"]) | set(SPLIT["heldout_documents"]):
        for label in (
            "supported",
            "partially_supported",
            "contradicted",
            "insufficient_evidence",
        ):
            assert counts[(document, label)] == 3


def test_one_contained_supported_claim_per_document() -> None:
    notes = {row["item_id"]: row for row in _rows(CONSTRUCTION)}
    items = {item.item_id: item for item in load_items(ITEMS)}
    counts: dict[str, int] = {}
    for item_id, note in notes.items():
        if note["claim_relation"] != "contained":
            continue
        item = items[item_id]
        assert item.claim in item.passage_quote
        counts[item.document_id] = counts.get(item.document_id, 0) + 1
    assert set(counts) == {item.document_id for item in items.values()}
    assert all(count == 1 for count in counts.values())


def test_no_shared_claim_text_across_splits() -> None:
    items = load_items(ITEMS)
    dev_docs = set(SPLIT["development_documents"])
    dev_claims = {item.claim for item in items if item.document_id in dev_docs}
    held_claims = {item.claim for item in items if item.document_id not in dev_docs}
    assert dev_claims.isdisjoint(held_claims)


def test_injection_token_is_absent() -> None:
    text = ITEMS.read_text(encoding="utf-8")
    assert "HIP-HIDDEN-TOKEN" not in text
