"""Command line for the claim-support lab.

`run` checks the source pin, scores the offline judges, and rewrites the report.
A run without a freeze file is a pipeline check. It does not collect human labels.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from llmeval.annotation import adjudicate, write_worksheet
from llmeval.provenance import repo_root
from llmeval.run import run, write_freeze


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="llmeval",
        description=(
            "Compare offline judges on fictional claim-passage items. "
            "The report says when human review has not been collected. "
            "This is not a clinical validation."
        ),
    )
    sub = parser.add_subparsers(dest="command", required=True)

    run_parser = sub.add_parser(
        "run",
        help="Score the offline judges and rewrite the report.",
        description=(
            "Check the pinned Northmere sources, run the exact, lexical, and trigram "
            "judges, then write docs/benchmarks/claim_support.md. Without FREEZE.json "
            "the run is marked pipeline and cannot state a locked result."
        ),
    )
    run_parser.set_defaults(func=_run)

    worksheet = sub.add_parser(
        "worksheet",
        help="Write a blank sheet for one reviewer.",
        description=(
            "Write a worksheet that shows the question, the claim, and the passage. "
            "It does not include another reviewer's label or any model output."
        ),
    )
    worksheet.add_argument("--reviewer", required=True, help="Pseudonym stored on each row.")
    worksheet.add_argument(
        "--out",
        type=Path,
        default=None,
        help="Destination JSONL. Default: annotation/reviewers/<pseudonym>.jsonl",
    )
    worksheet.set_defaults(func=_worksheet)

    adjudicate_parser = sub.add_parser(
        "adjudicate",
        help="Compare two reviewer files without choosing a label.",
        description=(
            "Keep both original files. Where the labels agree, copy the label. "
            "Where they differ, leave the resolved label empty for a person to complete."
        ),
    )
    adjudicate_parser.add_argument("--a", required=True, type=Path)
    adjudicate_parser.add_argument("--b", required=True, type=Path)
    adjudicate_parser.add_argument(
        "--out",
        type=Path,
        default=None,
        help="Default: annotation/adjudicated.jsonl",
    )
    adjudicate_parser.set_defaults(func=_adjudicate)

    freeze_parser = sub.add_parser(
        "freeze",
        help="Record dataset and rubric hashes.",
        description=(
            "Write datasets/v1/FREEZE.json. Rubric 0.1.0 is the calibration rubric. "
            "The file does not mark a measured round, and it does not turn author "
            "drafts into human review."
        ),
    )
    freeze_parser.set_defaults(func=_freeze)
    args = parser.parse_args(argv)
    args.func(args)


def _run(_args: argparse.Namespace) -> None:
    result = run(repo_root())
    print(
        f"status={result['status']} reference={result['reference_origin']} "
        f"prediction_hash={result['prediction_hash']}"
    )


def _worksheet(args: argparse.Namespace) -> None:
    root = repo_root()
    destination = args.out or (root / "annotation" / "reviewers" / f"{args.reviewer}.jsonl")
    write_worksheet(root / "datasets" / "v1" / "items.jsonl", args.reviewer, destination)
    print(destination)


def _adjudicate(args: argparse.Namespace) -> None:
    destination = args.out or (repo_root() / "annotation" / "adjudicated.jsonl")
    rows = adjudicate(args.a, args.b, destination)
    open_rows = sum(1 for row in rows if not row.agreed)
    print(f"wrote {destination} disagreements={open_rows}")


def _freeze(_args: argparse.Namespace) -> None:
    path = write_freeze(repo_root())
    print(path)


if __name__ == "__main__":
    main()
