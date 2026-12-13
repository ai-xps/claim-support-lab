"""Predict, then score.

Evaluators receive items only. Reference labels are loaded after predictions
are built. A run without a freeze file is a pipeline check. A freeze mismatch
stops the run. Nothing here authorises clinical use.
"""

from __future__ import annotations

import hashlib
import json
import os
from datetime import UTC, datetime
from pathlib import Path

from llmeval.annotation import adjudication_is_complete
from llmeval.evaluators.coverage import (
    LEXICAL,
    TRIGRAM,
    judge_lexical,
    judge_trigram,
    lexical_score,
    trigram_score,
)
from llmeval.evaluators.exact import JUDGE_NAME, judge_exact
from llmeval.evaluators.llm_judge import PROMPT_VERSION, endpoint_configured
from llmeval.io import load_adjudicated, load_author_drafts, load_items
from llmeval.metrics.calibration import brier_score, selective_coverage, selective_risk
from llmeval.metrics.classification import balanced_accuracy, class_scores, confusion, macro_f1
from llmeval.metrics.stats import false_acceptance, mcnemar_cells, wilson_interval
from llmeval.provenance import file_sha256, repo_root, verify_sources
from llmeval.report import INCONCLUSIVE, render_report
from llmeval.schemas import LABELS, AuthorDraft, JudgeOutput

ALLOWED = {
    JUDGE_NAME: ["supported", "contradicted", "insufficient_evidence"],
    LEXICAL: ["supported", "insufficient_evidence"],
    TRIGRAM: ["supported", "insufficient_evidence"],
    "llm": list(LABELS),
}


def _thresholds(dev_items, drafts: dict, score_fn) -> float:
    best_threshold = 0.90
    best_count: int | None = None
    for step in range(20, 91, 5):
        threshold = step / 100
        positive = []
        supported = []
        counted = []
        for item in dev_items:
            draft = drafts.get(item.item_id)
            if draft is None or draft.ambiguous or draft.not_assessable:
                continue
            positive.append(score_fn(item.claim, item.passage_quote) >= threshold)
            supported.append(draft.label == "supported")
            counted.append(True)
        outcome = false_acceptance(positive, supported, counted)
        count = 10**9 if outcome is None else outcome[0]
        tied = count == best_count and threshold > best_threshold
        if best_count is None or count < best_count or tied:
            best_count = count
            best_threshold = threshold
    return best_threshold


def _reference(root: Path, item_ids: list[str]) -> tuple[str, dict[str, dict]]:
    adjudicated_path = root / "annotation" / "adjudicated.jsonl"
    if adjudicated_path.exists():
        rows = load_adjudicated(adjudicated_path)
        if not adjudication_is_complete(rows):
            raise SystemExit(
                "Adjudicated file has unfinished disagreements. A person must set the "
                "label and a reason, or move the file aside to run the pipeline check."
            )
        table = {row.item_id: row.model_dump() for row in rows}
        missing = [item_id for item_id in item_ids if item_id not in table]
        if missing:
            raise SystemExit(f"Adjudicated file is missing items: {missing[:5]}")
        return "adjudicated", table
    drafts = load_author_drafts(root / "datasets" / "v1" / "author_draft.jsonl")
    return "author_draft", {item_id: drafts[item_id].model_dump() for item_id in item_ids}


def _prediction_blob(outputs: list[JudgeOutput]) -> str:
    rows = [
        output.model_dump(exclude_none=True)
        for output in sorted(outputs, key=lambda row: (row.item_id, row.judge))
    ]
    return json.dumps(rows, ensure_ascii=False, sort_keys=True)


def _heldout_mask(items, split_documents: set[str]) -> list[bool]:
    return [item.document_id in split_documents for item in items]


def run(root: Path | None = None) -> dict:
    """Run offline judges and write the report. Returns the result dict."""

    root = root or repo_root()
    verify_sources(root)
    items = load_items(root / "datasets" / "v1" / "items.jsonl")
    split = json.loads((root / "datasets" / "v1" / "split.json").read_text(encoding="utf-8"))
    dev_docs = set(split["development_documents"])
    held_docs = set(split["heldout_documents"])
    if dev_docs & held_docs:
        raise SystemExit("Development and held-out documents overlap")
    dev_items = [item for item in items if item.document_id in dev_docs]
    held_items = [item for item in items if item.document_id in held_docs]
    origin, reference = _reference(root, [item.item_id for item in items])
    # Thresholds use development labels only. Held-out labels are not passed in.
    threshold_rows = {item.item_id: reference[item.item_id] for item in dev_items}
    threshold_drafts = {
        item_id: AuthorDraft.model_validate(
            {
                "item_id": item_id,
                "label": row["label"],
                "origin": "author_draft",
                "ambiguous": row.get("ambiguous", False),
                "not_assessable": row.get("not_assessable", False),
            }
        )
        for item_id, row in threshold_rows.items()
        if row.get("label")
    }
    lexical_threshold = _thresholds(dev_items, threshold_drafts, lexical_score)
    trigram_threshold = _thresholds(dev_items, threshold_drafts, trigram_score)
    outputs: list[JudgeOutput] = []
    for item in items:
        outputs.append(judge_exact(item.item_id, item.claim, item.passage_quote))
        outputs.append(
            judge_lexical(item.item_id, item.claim, item.passage_quote, lexical_threshold)
        )
        outputs.append(
            judge_trigram(item.item_id, item.claim, item.passage_quote, trigram_threshold)
        )
    llm_ran = False
    llm_skip = "LLMEVAL_JUDGE_URL is not set"
    if endpoint_configured():
        llm_skip = "LLMEVAL_JUDGE_URL is set, but LLMEVAL_JUDGE_ENABLE is not 1"
        if os.environ.get("LLMEVAL_JUDGE_ENABLE") == "1":
            from llmeval.evaluators.llm_judge import judge_live

            llm_ran = True
            llm_skip = ""
            for item in items:
                try:
                    outputs.append(judge_live(item.item_id, item.claim, item.passage_quote))
                except (ValueError, OSError, KeyError, json.JSONDecodeError) as exc:
                    outputs.append(
                        JudgeOutput(
                            item_id=item.item_id,
                            judge="llm",
                            label="insufficient_evidence",
                            evidence_span="",
                            evidence_found=False,
                            rationale=f"Malformed or failed model output: {exc}",
                            abstained=True,
                            error_tags=["malformed"],
                        )
                    )
    freeze_path = root / "datasets" / "v1" / "FREEZE.json"
    status = "pipeline"
    freeze_hash = "none"
    if freeze_path.exists():
        freeze = json.loads(freeze_path.read_text(encoding="utf-8"))
        current = _freeze_body(root, lexical_threshold, trigram_threshold)
        items_changed = freeze.get("items_hash") != current["items_hash"]
        rubric_changed = freeze.get("rubric_version") != current["rubric_version"]
        if items_changed or rubric_changed:
            raise SystemExit("Freeze mismatch. Replace datasets/v1/FREEZE.json before scoring.")
        status = "locked" if origin == "adjudicated" else "pipeline"
        freeze_hash = file_sha256(freeze_path)
    judges = _summarise(items, outputs, reference, held_docs)
    example = items[0]
    example_ref = reference[example.item_id]
    result = {
        "status": status,
        "reference_origin": origin,
        "threshold_label_origin": origin,
        "n_items": len(items),
        "n_reference": len(reference),
        "n_development": len(dev_items),
        "n_heldout": len(held_items),
        "lexical_threshold": lexical_threshold,
        "trigram_threshold": trigram_threshold,
        "llm_ran": llm_ran,
        "llm_skip_reason": llm_skip,
        "example": {
            "item_id": example.item_id,
            "document_id": example.document_id,
            "question": example.question,
            "claim": example.claim,
            "passage_quote": example.passage_quote,
            "reference_label": example_ref.get("label"),
        },
        "judges": judges,
        "mcnemar": _mcnemar(items, outputs, reference, held_docs),
        "human_agreement": (
            "Not measured. Cohen's kappa and Gwet's AC1 are computed only for two "
            "independent reviewer files. Author drafts are not a second reviewer."
        ),
        "calibration": (
            "Not assessed. The exact, lexical, and trigram judges omit probability vectors. "
            "A confident rationale is not a probability. The language-model judge did not "
            "return a valid vector on this run."
            if not llm_ran
            else _calibration_text(outputs, reference)
        ),
        "llm_error": (
            "The language-model judge did not run, so there is no measured error. "
            "The ten-seconds claim against the twenty-seconds sentence is an illustration, "
            "not a measured error: a missing number is partially supported under the rubric, "
            "and the exact judge returns insufficient_evidence because ten is absent."
        ),
        "recommendation": _recommendation(origin, status, judges),
        "limitations": [
            "- Thresholds are tuned on hand hygiene and the medicines cupboard.",
            "- Held-out documents are the visitor laptop policy and the chest-pain note.",
            "- Negative classes were authored. False acceptance is the headline.",
            "- Lexical and trigram judges cannot return contradicted.",
            "- A negation flip can be a false acceptance when the claim tokens are all present.",
            "- The exact judge cannot return partially_supported.",
            "- Wilson intervals use the item as the unit. They are not a clinical sample.",
            "- Two held-out documents are too few for a document-level bootstrap.",
            "- An author draft matching a model is not human validation.",
        ],
        "dataset_version": "v1",
        "freeze_hash": freeze_hash,
        "prediction_hash": hashlib.sha256(_prediction_blob(outputs).encode("utf-8")).hexdigest(),
        "prompt_version": PROMPT_VERSION,
    }
    prediction_path = root / "var" / "predictions.jsonl"
    prediction_path.parent.mkdir(parents=True, exist_ok=True)
    prediction_path.write_text(_prediction_blob(outputs) + "\n", encoding="utf-8")
    manifest = {
        "created_at": datetime.now(UTC).isoformat(),
        "status": status,
        "reference_origin": origin,
        "prediction_hash": result["prediction_hash"],
        "lexical_threshold": lexical_threshold,
        "trigram_threshold": trigram_threshold,
        "prompt_version": PROMPT_VERSION,
        "dataset_version": "v1",
    }
    manifest_path = root / "var" / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    report = render_report(result)
    report_path = root / "docs" / "benchmarks" / "claim_support.md"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(report, encoding="utf-8")
    return result


def _summarise(items, outputs, reference, held_docs: set[str]) -> dict:
    by_judge: dict[str, list[JudgeOutput]] = {}
    for output in outputs:
        by_judge.setdefault(output.judge, []).append(output)
    item_by_id = {item.item_id: item for item in items}
    summary = {}
    for judge, rows in by_judge.items():
        held = [row for row in rows if item_by_id[row.item_id].document_id in held_docs]
        positive = []
        supported = []
        counted = []
        predicted = []
        truth = []
        correct = []
        failures = 0
        for row in held:
            ref = reference[row.item_id]
            malformed = "malformed" in row.error_tags
            if malformed:
                failures += 1
            ambiguous = bool(ref.get("ambiguous") or ref.get("not_assessable"))
            include = not row.abstained and not malformed and not ambiguous and ref.get("label")
            positive.append(row.label == "supported" and not row.abstained and not malformed)
            supported.append(ref.get("label") == "supported")
            counted.append(bool(include))
            if include:
                predicted.append(row.label)
                truth.append(ref["label"])
                correct.append(row.label == ref["label"])
        fa = false_acceptance(positive, supported, counted)
        interval = None if fa is None else wilson_interval(fa[0], fa[1])
        scores = class_scores(predicted, truth) if predicted else class_scores([], [])
        summary[judge] = {
            "allowed_labels": ALLOWED[judge],
            "heldout_false_acceptance": fa,
            "heldout_false_acceptance_interval": interval,
            "confusion": confusion(predicted, truth) if predicted else confusion([], []),
            "scores": scores,
            "macro_f1": macro_f1(scores) if predicted else None,
            "balanced_accuracy": balanced_accuracy(scores) if predicted else None,
            "selective_coverage": selective_coverage(
                [row.abstained or "malformed" in row.error_tags for row in held]
            ),
            "selective_risk": selective_risk(correct, [False] * len(correct)) if correct else None,
            "format_failures": failures,
        }
    return summary


def _mcnemar(items, outputs, reference, held_docs: set[str]) -> dict:
    item_by_id = {item.item_id: item for item in items}
    by_judge: dict[str, dict[str, JudgeOutput]] = {}
    for output in outputs:
        if item_by_id[output.item_id].document_id not in held_docs:
            continue
        by_judge.setdefault(output.judge, {})[output.item_id] = output
    names = [name for name in (JUDGE_NAME, LEXICAL, TRIGRAM) if name in by_judge]
    pairs = {}
    held_ids = [item.item_id for item in items if item.document_id in held_docs]
    for index, left_name in enumerate(names):
        for right_name in names[index + 1 :]:
            positive_a = []
            positive_b = []
            counted = []
            for item_id in held_ids:
                left = by_judge[left_name][item_id]
                right = by_judge[right_name][item_id]
                ref = reference[item_id]
                include = (
                    not left.abstained
                    and not right.abstained
                    and ref.get("label")
                    and not ref.get("ambiguous")
                    and not ref.get("not_assessable")
                    and ref.get("label") != "supported"
                )
                positive_a.append(left.label == "supported")
                positive_b.append(right.label == "supported")
                counted.append(bool(include))
            pairs[f"{left_name} vs {right_name}"] = mcnemar_cells(positive_a, positive_b, counted)
    return pairs


def _calibration_text(outputs, reference) -> str:
    vectors = []
    labels = []
    for output in outputs:
        if output.judge != "llm" or output.probabilities is None:
            continue
        ref = reference[output.item_id]
        if not ref.get("label"):
            continue
        vectors.append(output.probabilities)
        labels.append(ref["label"])
    score = brier_score(vectors, labels)
    if score is None:
        return "Not assessed. No valid probability vector was returned."
    return (
        f"Multiclass Brier score on {len(vectors)} language-model outputs is {score:.4f}. "
        "This is not a claim that the judge is calibrated."
    )


def _recommendation(origin: str, status: str, judges: dict) -> str:
    if origin != "adjudicated" or status != "locked":
        return INCONCLUSIVE
    return _locked_recommendation(judges)


def _locked_recommendation(judges: dict) -> str:
    """Apply the pre-registered rule. Do not soften it after seeing the score."""

    unsafe = 0
    for stats in judges.values():
        table = stats["confusion"]
        unsafe += table["contradicted"]["supported"] + table["insufficient_evidence"]["supported"]
    if unsafe > 0:
        return (
            f"Held-out judges accepted {unsafe} contradicted or insufficient_evidence items "
            "as supported. Show the passage and the rationale, and a human decides. This "
            "demonstration does not authorise unattended automation or clinical use."
        )
    return (
        "No held-out contradicted or insufficient_evidence item was accepted as supported "
        "by the judges in this run. A supported prediction may be shown to a human to confirm. "
        "It is not an unattended decision. Ambiguous, partial, contradicted, insufficient, "
        "abstained, and malformed items still go to a human. This demonstration does not "
        "authorise unattended automation or clinical use."
    )


def _freeze_body(root: Path, lexical_threshold: float, trigram_threshold: float) -> dict:
    rubric = root / "annotation" / "RUBRIC-0.1.0.md"
    return {
        "rubric_version": "0.1.0",
        "measured_round": False,
        "items_hash": file_sha256(root / "datasets" / "v1" / "items.jsonl"),
        "split_hash": file_sha256(root / "datasets" / "v1" / "split.json"),
        "author_draft_hash": file_sha256(root / "datasets" / "v1" / "author_draft.jsonl"),
        "rubric_hash": file_sha256(rubric),
        "lexical_threshold": lexical_threshold,
        "trigram_threshold": trigram_threshold,
        "note": (
            "Rubric 0.1.0 is the calibration rubric. measured_round stays false until a person "
            "freezes a revised rubric after a pilot. This file does not make author drafts into "
            "human review."
        ),
    }


def write_freeze(root: Path | None = None) -> Path:
    """Record hashes. The calibration rubric is not a measured-round freeze."""

    root = root or repo_root()
    verify_sources(root)
    items = load_items(root / "datasets" / "v1" / "items.jsonl")
    split = json.loads((root / "datasets" / "v1" / "split.json").read_text(encoding="utf-8"))
    dev_items = [item for item in items if item.document_id in set(split["development_documents"])]
    drafts = load_author_drafts(root / "datasets" / "v1" / "author_draft.jsonl")
    body = _freeze_body(
        root,
        _thresholds(dev_items, drafts, lexical_score),
        _thresholds(dev_items, drafts, trigram_score),
    )
    path = root / "datasets" / "v1" / "FREEZE.json"
    path.write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8")
    return path
