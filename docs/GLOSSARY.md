# Glossary

This file defines the words and statistics used in the lab. It is for a reader who has the report open. It must not be quoted as a study result. Every worked count below is an arithmetic illustration.

## Item

**Definition.** One question, one claim, one passage quote, and the document id, version, section, licence, and source hash.

**What is counted.** One row of `datasets/v1/items.jsonl`. The row has no label.

**Illustration.** Item `hh-01` is the soap-and-water sentence about rubbing for at least twenty seconds, cited to `northmere-hand-hygiene`.

**What it does not prove.** An item is not a patient record and not a FHIR Claim.

## Label

**Definition.** One of `supported`, `partially_supported`, `contradicted`, `insufficient_evidence`.

**What is counted.** The decision that the passage does or does not establish the claim, including material qualifiers. A material qualifier is a number, a negation, a time, a severity, a laterality, or a certainty.

**Illustration.** "Rub for at least ten seconds" against a passage that says "twenty seconds" is `partially_supported`, because the number changed.

**What it does not prove.** A label written by the author of the item is not a human review.

## Ambiguous and not assessable

**Definition.** Flags. They are not forced into one of the four labels.

**What is counted.** They leave the false-acceptance denominator and are listed on their own.

**Illustration.** A claim that can be read two ways, with a passage that settles neither reading, is `ambiguous`. A missing passage is `not_assessable`.

**What it does not prove.** Flagging an item does not raise the accuracy of the remaining items. The count of flagged items stays in the report.

## Author draft

**Definition.** A label with `origin: author_draft`, stored in `datasets/v1/author_draft.jsonl`.

**What is counted.** Pipeline checks only.

**Illustration.** All 48 current rows are author drafts.

**What it does not prove.** Agreement between an author draft and a judge is not Cohen's kappa and not human validation.

## Abstain

**Definition.** `abstained: true` means the judge sends the item to a human and the prediction is not a positive `supported` decision.

**What is counted.** Selective coverage is the fraction of items with `abstained: false`.

**Illustration.** A judge that never abstains has selective coverage 1.0. That is 48/48 if it judges every item.

**What it does not prove.** `insufficient_evidence` is not abstention. That label means the passage cannot establish the claim. The judge still made a decision.

## Claim coverage

**Definition.** The fraction of the claim's content tokens that appear in the best sentence of the passage. A content token is any token that is not a stopword. Qualifiers are content tokens. The best sentence is the one with the highest coverage. Ties keep the earlier sentence.

**What is counted.** Numerator: claim content tokens found in that sentence. Denominator: all claim content tokens.

**Illustration.** Claim tokens `rub`, `surfaces`, `ten`, `seconds`. The sentence contains `rub`, `surfaces`, `seconds`. Coverage is 3/4 = 0.75.

**What it does not prove.** This is not classification recall, not F1, and not selective coverage. A long sentence does not lower the score, because the denominator is the claim.

## False acceptance

**Definition.** The judge predicts `supported` and does not abstain, and the reference label is not `supported`. Rate = those accepts divided by the non-supported items the judge was willing to judge.

**What is counted.** Ambiguous items, not-assessable items, abstentions, and malformed outputs are outside the denominator.

**Illustration.** 2 accepts out of 10 non-supported judged items. Rate = 2/10 = 0.20. This illustration is not the lab's measured rate.

**What it does not prove.** A rate of 0.20 is not a clinical error rate. If the denominator is 0, the rate is undefined. It is not reported as 0.

## Wilson interval

**Definition.** A two-sided 95% interval for a binomial proportion, with z = 1.96, using the item as the unit. The formula matches the platform's `wilson_interval` and is reimplemented here.

**What is counted.** Successes and n are the false-acceptance numerator and denominator.

**Illustration.** For 2 successes out of 10, the interval is about [0.0567, 0.5098].

**What it does not prove.** The interval does not account for items that share a document. Two held-out documents are too few for a document-level bootstrap to be reported as a confidence interval.

## Cohen's kappa

**Definition.** Unweighted Cohen's kappa for two reviewers on the four labels. Items either reviewer marked ambiguous or not assessable are excluded.

**What is counted.** Observed agreement minus chance agreement, divided by 1 minus chance agreement. Chance agreement multiplies each reviewer's proportion for the same label.

**Illustration.** Four pairs: agree, agree, supported versus contradicted, agree. Observed agreement is 3/4 = 0.75. Chance agreement is 0.4375. Kappa is (0.75 − 0.4375) / 0.5625 = 5/9.

**What it does not prove.** Kappa is printed only when two independent reviewer files exist. An author draft is not a reviewer. A single kappa is not proof that a judge is valid.

## Gwet's AC1

**Definition.** A chance-corrected agreement statistic for two raters. Chance uses the average proportion of each of the four labels, including labels that were not used.

**What is counted.** The same pairs as kappa, with a different chance term. The category count stays 4 because the rubric allows four labels.

**Illustration.** On the four pairs above, AC1 is higher than kappa because one label is common and kappa's chance term punishes that.

**What it does not prove.** AC1 does not turn a small or imbalanced sample into a validated judge.

## Precision, recall, and F1

**Definition.** For one label, precision is true positives divided by everything the judge assigned that label. Recall is true positives divided by everything the reference assigned that label. F1 is the harmonic mean of precision and recall. A 0/0 rate is undefined.

**What is counted.** Held-out items that were judged and have a substantive reference label.

**Illustration.** 6 true `supported` predictions and 0 false `supported` predictions. Precision is 6/6 = 1. Recall depends on how many reference items were `supported`.

**What it does not prove.** Macro-F1, the unweighted mean of the four F1 scores, is not the ranking metric. A judge that cannot emit `contradicted` has recall 0 on that label for a mechanical reason.

## Balanced accuracy

**Definition.** The mean of the per-label recalls for labels that appear in the reference.

**What is counted.** One recall per label that has at least one reference item.

**Illustration.** Recalls 1, 0, 1, and 1. The mean is 3/4 = 0.75.

**What it does not prove.** It does not weight the false acceptance of an unsupported claim more heavily than other mistakes. False acceptance is the primary result.

## McNemar cells

**Definition.** On the same held-out items, count where judge A false-accepts and judge B does not, and the reverse.

**What is counted.** Non-supported items that both judges were willing to judge.

**Illustration.** Only A on 2 items, only B on 1 item. The report prints 2 and 1.

**What it does not prove.** The pair of counts is not a claim that one judge is better.

## Brier score

**Definition.** The mean, over items, of the sum of squared differences between the four predicted probabilities and a one-hot reference label.

**What is counted.** Only items where the language-model judge returned a vector that is finite, inside 0 to 1, names all four labels, and sums to 1 within 0.001.

**Illustration.** A vector that puts 1 on the reference label and 0 on the others has Brier score 0.

**What it does not prove.** Offline judges omit probabilities. Writing 1 and 0 by rule would look like measured certainty. A low Brier score on a tiny sample is not a calibrated judge.

## Selective coverage and selective risk

**Definition.** Coverage is the fraction of items not abstained. Risk is the number of label mismatches among the items that were judged, divided by how many were judged.

**What is counted.** Malformed outputs are treated as not judged.

**Illustration.** No abstentions on 24 held-out items. Coverage is 24/24 = 1. Six mismatches. Risk is 6/24 = 0.25.

**What it does not prove.** Dropping hard items from the file and then reporting accuracy would hide them. Coverage and risk are both printed.
