# Walkthrough

This file follows one fictional item through the files a reviewer and a judge see. `reviewer_a` and `reviewer_b` are names in this explanation. They are not files under `annotation/reviewers/`, and the scorer does not load them.

## Source sentence

Document `northmere-hand-hygiene`, section "Soap and water", licence CC0-1.0. The sentence is fictional:

> Wet hands with water, apply soap, rub all surfaces for at least twenty seconds, rinse, and dry with a disposable towel.

## Unlabelled item

`hh-04` in `datasets/v1/items.jsonl` has a question, a claim, and that passage. The claim is: "Rub all surfaces for at least ten seconds." There is no label on the item. The construction note, which judges cannot read, says the intended class is `partially_supported` because the number changed.

## Two fictional reviewers

`reviewer_a` selects `partially_supported` and quotes "twenty seconds". The rationale is that the passage supports the rub and conflicts only in the number.

`reviewer_b` selects `contradicted`, with the same quote. The rationale is that ten and twenty cannot both be the required duration.

They do not see each other's sheets or any model output.

## Adjudication

`llmeval adjudicate` writes both labels and leaves the resolved label empty. It does not edit the reviewer files and it does not pick a winner. A person may later set `partially_supported` and cite the rubric sentence that a changed number is partial rather than a negation of the whole instruction. That person is not a third independent reviewer.

Until that reason is filled in, the row cannot be used as a scoring reference.

## What the judges do with the same item

The exact judge returns `insufficient_evidence`. `ten` is not in the sentence, coverage of the claim is below one half, and the contradiction rule does not fire. The evidence span is empty.

The lexical and trigram judges compare claim coverage with a threshold chosen on the development documents. They can return only `supported` or `insufficient_evidence`. They do not return `partially_supported`.

The language-model judge is not run in the pipeline check.

## What the report is allowed to say

The generated report may show this item as an illustration of a missing number. It must not call that illustration a measured language-model error. While the reference is an author draft, the report's first sentence says human review has not been collected.
