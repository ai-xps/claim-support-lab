# Links to neighbouring repositories

This file says what each neighbouring project computes. This lab does not import any of them.

| Project | What it computes | Relation to this lab |
| --- | --- | --- |
| [healthcare-intel-platform](https://github.com/ai-xps/healthcare-intel-platform) | Retrieval, abstention, citation presence, latency, and cost on fictional Northmere documents. | This lab reads four of those markdown files by SHA-256. It does not call `RagService` and it does not replace `src/hip/evaluate/runner.py`. |
| [clinical-term-kg](https://github.com/ai-xps/clinical-term-kg) | A synthetic acute-coronary-syndrome terminology graph. | Not a dependency. The chest-pain note in the platform is the passage source. The graph is not loaded. |
| [finetune-model-lab](https://github.com/ai-xps/finetune-model-lab) | When a small model should answer, abstain, or refuse. | A separate behaviour-training lab. This lab does not train a model. |
| [ai-engineering-bridge](https://github.com/ai-xps/ai-engineering-bridge) | A map of those repositories. | Operational evaluation is still listed there as not started. This lab is not that segment. |
| [ai-ds-learning](https://github.com/ai-xps/ai-ds-learning) | Notes on choosing thresholds on a development split and scoring a held-out split. | This lab uses that split discipline. It does not import the notes. |
| [predictivemodelling-mlops](https://github.com/ai-xps/predictivemodelling-mlops) | Deferred specification for one supervised model lifecycle. | This laboratory studies judge agreement. That specification studies model training and serving. Neither replaces operational evaluation of the platform service. No model is trained there. |

A local checkout is expected to place `healthcare_intel_platform` beside this directory. `llmeval run` stops if the four file hashes differ from `datasets/source_pin.json`.
