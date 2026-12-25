# Claim-support evaluation lab


Portfolio context: see the [AI-XPS Portfolio Capability Map](https://github.com/ai-xps/ai-engineering-bridge/blob/main/PORTFOLIO_CAPABILITY_MAP.md) for this repository's role, related engineering capabilities, reviewer evidence and current claim boundaries.

This lab asks one question: **does the cited passage support the claim?**

A claim is one sentence. A passage is the quoted text offered as the reason. A judge, human or automated, assigns one label from a fixed set. The lab measures whether the automated label matches an independent human label.

The passages are fictional Northmere teaching documents from the [Healthcare Intelligence Platform](https://github.com/ai-xps/healthcare-intel-platform). They are not patient records. A result here is not a clinical validation and not permission to automate a care decision.

The current report is a **pipeline check**. Human review has not been collected. Author-draft labels let the code run. They are not agreement with a person.

**Reviewing this project?** Start with the [10-minute portfolio review](docs/PORTFOLIO_REVIEW.md).

## Read this first

1. [SAFETY.md](SAFETY.md) — what this repository must not be used for.
2. [docs/GLOSSARY.md](docs/GLOSSARY.md) — each term and statistic, with a worked count.
3. [docs/LINKS.md](docs/LINKS.md) — what the neighbouring repositories do.
4. [annotation/RUBRIC-0.1.0.md](annotation/RUBRIC-0.1.0.md) — how to label, with one filled example per label.
5. [docs/PROTOCOL.md](docs/PROTOCOL.md) — rules fixed before any score.
6. [docs/DATA_CARD.md](docs/DATA_CARD.md) — where the 48 items came from.
7. [docs/TAXONOMY.md](docs/TAXONOMY.md) — named ways a judge can be wrong.
8. [docs/WALKTHROUGH.md](docs/WALKTHROUGH.md) — one item followed through every file.
9. [docs/benchmarks/claim_support.md](docs/benchmarks/claim_support.md) — the generated report.

## Commands

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest -q
llmeval run
```

| Command | What it does |
| --- | --- |
| `llmeval run` | Checks the pinned source files, runs the exact, lexical, and trigram judges, and rewrites the report. Without `datasets/v1/FREEZE.json` the run is marked `pipeline`. |
| `llmeval worksheet --reviewer <pseudonym>` | Writes a blank sheet. It has no other reviewer's label and no model output. |
| `llmeval adjudicate --a <file> --b <file>` | Compares two reviewer files. It does not choose a label. Disagreements stay blank. |
| `llmeval freeze` | Records hashes of the items, the split, the author drafts, and rubric 0.1.0. This is not a measured-round freeze. |

The language-model judge is skipped unless `LLMEVAL_JUDGE_URL` is set and `LLMEVAL_JUDGE_ENABLE=1`. Tests use a stub and do not call a network.

## What a first run does not claim

- It does not claim that a human agreed with a judge.
- It does not call the author drafts a gold standard.
- It does not say a judge is calibrated.
- It does not authorise unattended automation.

Two people must label the items independently, and a person must complete every disagreement, before agreement or a locked recommendation can be reported.

## Layout

- `datasets/v1/items.jsonl` — 48 unlabelled items. Judges may read only these fields.
- `datasets/v1/construction.jsonl` — why each item was written. Judges cannot open this file.
- `datasets/v1/author_draft.jsonl` — pipeline labels. `origin` is `author_draft`.
- `src/llmeval/evaluators/` — exact, lexical, trigram, and the optional language-model judge.
- `src/llmeval/metrics/` — agreement, classification, Wilson intervals, Brier score.

## Licence

MIT. The Northmere passages are CC0-1.0 fictional teaching text. See the data card.
