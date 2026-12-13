# Data card

This file describes the 48 items. It is for a reader who needs provenance. The items are not a gold standard and not a sample of live errors.

## Motivation

Test whether an automated judge agrees with a human that a cited fictional passage supports a claim. The operational evaluation in the Healthcare Intelligence Platform asks a different question: did the service retrieve and abstain correctly?

## Composition

| | |
| --- | --- |
| Items | 48 |
| Documents | 4 fictional Northmere files, licence CC0-1.0 |
| Per document | 3 supported, 3 partially supported, 3 contradicted, 3 insufficient evidence |
| Development | `northmere-hand-hygiene`, `northmere-medicines-cupboard` (24 items) |
| Held-out | `northmere-visitor-laptop`, `northmere-acs-chest-pain` (24 items) |
| Seed | 7, recorded because the document assignment is fixed rather than drawn |

The class mix was written on purpose. It was not observed in production traffic.

## Collection

Passages are verbatim sentences from the sibling checkout `healthcare_intel_platform/data/synthetic/`. Hashes are in `datasets/source_pin.json`. Claims were written in `scripts/author_items.py`. One supported claim per document is a sentence contained in the passage. The others are paraphrases that keep the material qualifiers.

The visitor-laptop file contains one injection sentence (`HIP-HIDDEN-TOKEN`). No item quotes that sentence.

`left` and `right` appear in claims only as laterality, as in "left sided" chest pain. They are not used as the verb "left at a desk".

## Labels

`author_draft.jsonl` repeats the intended label so the pipeline can run. `origin` is `author_draft`. Construction notes, including the intended label, live in `construction.jsonl`. The item file the judges read has no label field.

Independent reviewer files are not in this repository yet. Adjudication does not choose a label.

## Uses

Feasibility checks of the exact, lexical, and trigram judges. Not training. Not clinical audit.

## Maintenance

A changed passage hash stops `llmeval run` until the pin is updated and the change is written down. A changed rubric is a new version.

## Limitations

- Designed prevalence. Accuracy would be the wrong headline.
- Two held-out documents. Item-level intervals ignore that clustering because a two-document bootstrap would not be stable.
- Author drafts can agree with the exact judge on items that were written to match its rules. That agreement is a pipeline check. It is not human validation.
