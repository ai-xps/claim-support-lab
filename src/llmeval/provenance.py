"""Pin the four Healthcare Intelligence Platform source files by SHA-256.

The lab reads those files from a sibling checkout. It does not import the
platform package. A hash mismatch stops the run.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


def repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_pin(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def verify_sources(root: Path | None = None) -> dict:
    """Check the sibling synthetic files against datasets/source_pin.json."""

    root = root or repo_root()
    pin = load_pin(root / "datasets" / "source_pin.json")
    sibling = root.parent / "healthcare_intel_platform" / "data" / "synthetic"
    problems: list[str] = []
    if not sibling.is_dir():
        problems.append(f"missing sibling documents at {sibling}")
    for name, expected in pin["files"].items():
        path = sibling / name
        if not path.is_file():
            problems.append(f"missing {name}")
            continue
        actual = file_sha256(path)
        if actual != expected:
            problems.append(f"hash mismatch for {name}")
    if problems:
        raise SystemExit("Source pin failed: " + "; ".join(problems))
    return pin
