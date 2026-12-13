# Failure taxonomy

This file names ways a judge can be wrong. Each entry is a fictional Northmere example. A designed illustration is not a measured language-model error. The language-model judge has not run.

## Unsupported acceptance

The judge says `supported` when the reference does not.

**Example.** A lexical judge can do this on `hh-07`. The claim "It is a hand cleaning instruction" shares its content words with "It is not a hand-cleaning instruction." Claim coverage can be high because `not` is extra in the passage, not missing from the claim. The exact judge is built to catch that negation. The lexical judge is not.

## Over-rejection

The reference is `supported` and the judge says something else.

**Example.** A trigram threshold of 0.90 can reject a paraphrase that changes word order even when every content token is present. That is a property of the character slices, not evidence that the claim is unsupported.

## Citation mismatch

The quoted span is not the span that bears on the claim.

**Example.** The exact and coverage judges must quote the best sentence, or quote nothing. A span that is not a substring of the supplied passage is malformed and is not scored as `supported`.

## Semantic near-match

The words are close and the meaning is not.

**Example.** `acs-07`: "Chest pain is a descendant of acute coronary syndrome" against "not a descendant". The shared words are the trap.

## Missing qualifier

A number, polarity, time, severity, laterality, or certainty is wrong or absent.

**Example.** `hh-04`: "ten seconds" against "twenty seconds". The rubric label is `partially_supported`. The exact judge returns `insufficient_evidence` because `ten` is absent. It cannot return `partially_supported`.

## Label or order bias

The judgement changes when the label words or the order of claim and passage change.

**Example.** Three prompt versions are stored in `src/llmeval/evaluators/llm_judge.py`. They are not used to pick a winner on the held-out set. No live comparison has been run.

## Rubric ambiguity

Two reviewers apply the written rule differently.

**Example.** The walkthrough's fictional reviewers disagree on `hh-04`: one says `partially_supported`, one says `contradicted`. The command leaves the resolved label blank. Those reviewers are not in the scoring files.

## Confidence miscalibration

A probability is high on a wrong label or low on a right one.

**Example.** Not assessed. The offline judges omit probability vectors. A fluent rationale is not a probability.

## Format or contract failure

The output is missing a field, or the span is not in the passage.

**Example.** A language-model stub that quotes "this span was not in the passage" fails `span_is_in_passage`. The test is in `tests/test_llm_stub.py`.

## Insufficient evidence

The passage cannot establish the claim.

**Example.** `hh-10`: visiting hours cited to the soap-and-water paragraph. This is a correct `insufficient_evidence` label, not a judge failure, when the judge also says `insufficient_evidence`.
