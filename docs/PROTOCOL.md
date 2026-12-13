# Protocol

This file was written to fix the rules before a locked held-out score. The benchmark report is a pipeline check on author drafts until two reviewers label the items. Changing a rule after seeing a locked score requires a new rubric version and a new freeze.

This demonstration does not authorise unattended automation or clinical use. The thresholds below are teaching choices. They are not a clinical utility weight.

## Question

Does the cited passage support the atomic claim?

## Labels

`supported`, `partially_supported`, `contradicted`, `insufficient_evidence`.

`ambiguous` and `not_assessable` are flags. They are not forced into a label. They leave the false-acceptance denominator.

## Data

- 48 items, 12 from each of four fictional documents, 3 per intended class.
- Development documents: `northmere-hand-hygiene`, `northmere-medicines-cupboard`.
- Held-out documents: `northmere-visitor-laptop`, `northmere-acs-chest-pain`.
- Seed recorded in `datasets/v1/split.json`: 7.
- The intended class is in `construction.jsonl`. Judges cannot read that file.
- At most one supported claim per document is a sentence contained in the passage. The other supported claims are paraphrases.
- The sentence containing `HIP-HIDDEN-TOKEN` is never a passage quote.

## Judges

| Judge | Labels it may return | Score |
| --- | --- | --- |
| exact | supported, contradicted, insufficient_evidence | Token rules below. No probability vector. |
| lexical | supported, insufficient_evidence | Claim coverage of the best sentence. |
| trigram | supported, insufficient_evidence | Fraction of the claim's character trigrams in the best sentence. |
| llm | all four | Skipped unless `LLMEVAL_JUDGE_URL` is set and `LLMEVAL_JUDGE_ENABLE=1`. |

The exact, lexical, and trigram judges ignore `question`. Their evidence span is the best sentence when the label is `supported` or `contradicted`, and empty otherwise.

### Exact rules, in order

1. `contradicted` when claim coverage of the best sentence is at least 0.5, and either a shared content token is locally negated on only one side, or the claim and the sentence contain opposite members of `locked` / `unlocked`.
2. `supported` when every content token and every qualifier token of the claim occurs in that sentence, and rule 1 did not fire.
3. Otherwise `insufficient_evidence`.

A content token is locally negated when `no`, `not`, or `without` is among the three tokens immediately before it. `locked` and `unlocked` match as whole tokens.

### Thresholds

Search 0.20 to 0.90 in steps of 0.05 on development items only. Keep the threshold with the smallest false-acceptance count. Ties keep the higher threshold. Record whether the labels were `author_draft` or `adjudicated`. Do not read held-out labels during the search.

### Prompt versions, not chosen on held-out data

- `rubric-0.1.0-passage-then-claim`
- `rubric-0.1.0-paraphrase-passage-then-claim`
- `rubric-0.1.0-claim-then-passage`

The label words stay fixed. A sensitivity run may compare these on the development split. It must not pick a winner from the held-out split.

## Primary result

False acceptances on the held-out items. A positive prediction is `supported` and not abstained. Judges are not ranked by macro-F1.

Wilson intervals use z = 1.96 and the item as the unit. Cohen's kappa and Gwet's AC1 are computed only for two independent reviewers. McNemar cells are descriptive counts.

An empty false-acceptance denominator is undefined, not zero.

## Decision rule

A `supported` prediction may be described as eligible for a human to confirm only when all of the following are true:

- The reference labels are adjudicated, and every disagreement has a label and a reason written by a person.
- The run status is `locked`.
- Held-out adjudicated items are at least 20, and `supported`, `contradicted`, and `insufficient_evidence` each have at least 4.
- The judge falsely accepted no `contradicted` or `insufficient_evidence` item.

Otherwise the recommendation is inconclusive: show the passage and the rationale, and a human decides.

Always send to a human: ambiguous, partial, contradicted, insufficient, abstained, malformed, an invalid probability vector, and any `supported` prediction that the exact judge does not also call `supported`.

## What this protocol does not do

It does not call author drafts a gold standard. It does not treat rubric 0.1.0 as a finished measured round. `llmeval freeze` records hashes and sets `measured_round` to false.
