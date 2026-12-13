# Safety

This file says what the lab is, who it is for, and what it must not be used to claim.

The lab compares judges on fictional Northmere sentences. It is for people learning how to test an automated evaluator against human review.

It must not be used to claim any of the following:

- The labels are a gold standard.
- A judge is calibrated.
- The result is a clinical validation or a safety case.
- An automated `supported` label may replace a human decision about care.

No patient data, employer documents, or credentials belong in this repository. The sentence that contains `HIP-HIDDEN-TOKEN` in the visitor-laptop policy is not used as a passage. That sentence belongs to the platform's injection check.

A support judgement is not a FHIR Claim, not an Observation, and not a DocumentReference. Document id, version, and licence are stored so a reader can find the fictional source. They do not make the record a clinical resource.
