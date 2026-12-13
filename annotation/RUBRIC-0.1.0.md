# Rubric 0.1.0

This file is for a reviewer who is labelling claim-passage items. It is the calibration rubric. It is not yet the rubric of a measured round. A later change is a new version, not a silent edit.

The passages are fictional Northmere teaching text. Do not use them for patient care.

Read the claim and the passage. Do not look at another reviewer's label or at any model output. If the passage can be read two ways and does not settle the claim, mark `ambiguous` and leave the four-way label empty. If the passage text is missing or is not from the named document, mark `not_assessable`.

## Supported

**Example.** Claim: medicines for the fictional ward are kept in a locked cupboard when not in use. Passage: that sentence from `northmere-medicines-cupboard`. The span is the sentence. The qualifiers match.

**Shorter claim that stays supported.** Claim: medicines are kept in a locked cupboard. Passage: the same sentence, which also says "when not in use". The extra words do not make the shorter claim partial. The word `not` negates "use". It does not negate "cupboard".

**Rule.** The passage entails the claim, including every material qualifier the claim asserts. A shorter claim that is still entailed stays `supported`.

## Partially supported

**Example.** Claim: staff rub all surfaces for at least ten seconds. Passage: rub all surfaces for at least twenty seconds. The number is a material qualifier. The claim is not supported, and it is not a direct negation of the whole instruction.

**Rule.** The passage supports only part of the claim, or the claim asserts a number, time, severity, laterality, or certainty that the passage does not carry or carries differently, without flipping the claim into its opposite.

## Contradicted

**Example.** Claim: chest pain is a descendant of acute coronary syndrome. Passage: chest pain is a finding, not a descendant of acute coronary syndrome. The passage conflicts with the claim.

**Another example.** Claim: the cupboard is unlocked. Passage: medicines are kept in a locked cupboard. `unlocked` and `locked` conflict.

**Rule.** The passage asserts the opposite of the claim, including a negation that changes the claim's meaning.

## Insufficient evidence

**Example.** Claim: paediatric visiting hours start at ten. Passage: the soap-and-water paragraph in `northmere-hand-hygiene`. The passage does not address visiting hours.

**Rule.** The passage is off topic, too weak, or otherwise unable to establish the claim. Do not use this label for a claim the passage clearly contradicts. Use `contradicted` for that.

## Flags

**Ambiguous.** The claim has two readings and the passage does not choose one. Do not force a substantive label.

**Not assessable.** The quoted passage is empty or is not text from the named document version.

Record the label, a one-sentence rationale, and the exact span you used. If there is no span, say so. Do not guess a span that is not in the passage.
