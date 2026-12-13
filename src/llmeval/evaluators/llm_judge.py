"""Language-model judge. Live calls run only when an endpoint is configured.

Tests use a stub. A missing endpoint is a skip, not a score. Offline judges
must not import this module in order to read labels; this module also reads
no labels.
"""

from __future__ import annotations

import json
import os
from urllib.request import Request, urlopen

from llmeval.schemas import JudgeOutput, span_is_in_passage

PROMPT_VERSION = "rubric-0.1.0-passage-then-claim"
PARAPHRASE_VERSION = "rubric-0.1.0-paraphrase-passage-then-claim"
ORDER_SWAP_VERSION = "rubric-0.1.0-claim-then-passage"

# Written before any held-out score. Not chosen by looking at held-out labels.
INSTRUCTION = (
    "You are judging one fictional teaching claim. Decide whether the cited passage "
    "supports the claim. Use only these labels: supported, partially_supported, "
    "contradicted, insufficient_evidence. Quote a verbatim span from the passage, or "
    "set evidence_found to false. Set abstained to true when you will not decide. "
    "Return JSON with label, evidence_span, evidence_found, rationale, abstained, "
    "and optional probabilities for the four labels."
)
PARAPHRASE = (
    "Judge this fictional teaching item. Does the cited passage entail the claim, "
    "including its material qualifiers? Labels are only supported, partially_supported, "
    "contradicted, or insufficient_evidence. Copy a span from the passage if one supports "
    "or conflicts, otherwise set evidence_found false. Abstain if you will not decide. "
    "Return JSON with label, evidence_span, evidence_found, rationale, abstained, "
    "and optional probabilities for the four labels."
)


def render_prompt(claim: str, passage: str, *, version: str = PROMPT_VERSION) -> str:
    """Build one prompt. The rubric words stay fixed. Order and wording are the sensitivity axes."""

    if version == ORDER_SWAP_VERSION:
        body = f"Claim:\n{claim}\n\nPassage:\n{passage}"
        instruction = INSTRUCTION
    elif version == PARAPHRASE_VERSION:
        body = f"Passage:\n{passage}\n\nClaim:\n{claim}"
        instruction = PARAPHRASE
    else:
        body = f"Passage:\n{passage}\n\nClaim:\n{claim}"
        instruction = INSTRUCTION
    return instruction + "\n\n" + body


def endpoint_configured() -> bool:
    return bool(os.environ.get("LLMEVAL_JUDGE_URL", "").strip())


class StubJudge:
    """Test double. Returns a prepared output and does not open a network connection."""

    def __init__(self, output: JudgeOutput) -> None:
        self.output = output

    def judge(self, item_id: str, claim: str, passage: str) -> JudgeOutput:
        del claim, passage
        return self.output.model_copy(update={"item_id": item_id})


def judge_live(item_id: str, claim: str, passage: str) -> JudgeOutput:
    """Call an OpenAI-compatible endpoint. The caller must have checked that a URL is set."""

    url = os.environ["LLMEVAL_JUDGE_URL"].rstrip("/") + "/chat/completions"
    model = os.environ.get("LLMEVAL_JUDGE_MODEL", "unspecified")
    payload = {
        "model": model,
        "temperature": 0,
        "messages": [
            {"role": "user", "content": render_prompt(claim, passage)},
        ],
    }
    request = Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    token = os.environ.get("LLMEVAL_JUDGE_TOKEN", "")
    if token:
        request.add_header("Authorization", f"Bearer {token}")
    with urlopen(request, timeout=60) as response:  # noqa: S310 — URL is the operator's endpoint
        body = json.loads(response.read().decode("utf-8"))
    content = body["choices"][0]["message"]["content"]
    parsed = json.loads(content)
    output = JudgeOutput.model_validate({"item_id": item_id, "judge": "llm", **parsed})
    if not span_is_in_passage(output, passage):
        raise ValueError("model span is not a substring of the supplied passage")
    return output
