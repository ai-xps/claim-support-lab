# 10-minute portfolio review

This lab asks whether a cited passage supports a claim. Current scores are a pipeline check against author-draft labels. They are not human agreement.

1. Read [SAFETY.md](../SAFETY.md) and [PROTOCOL.md](PROTOCOL.md).
2. Read [WALKTHROUGH.md](WALKTHROUGH.md) for one fictional item.
3. Run `pytest -q`, then `llmeval run`. The sibling HIP markdown hashes must match `datasets/source_pin.json`.
4. Open [benchmarks/claim_support.md](benchmarks/claim_support.md). Note `pipeline` status and that held-out lexical/trigram false acceptances are reported, not hidden.
5. Read [DATA_CARD.md](DATA_CARD.md). There is no `FREEZE.json` measured-round freeze yet.

## What a reviewer should not conclude

- That author drafts are a gold standard.
- That a language-model judge was scored. The LLM judge stays off unless explicitly enabled.
- That this lab replaces EvidenceOps evaluation or the agent reliability benchmark.
