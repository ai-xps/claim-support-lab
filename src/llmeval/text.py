"""Token and sentence helpers for the offline judges.

Normalisation is fixed so the same claim and passage always produce the same
tokens. Evaluators built on these helpers must not read labels.
"""

from __future__ import annotations

import re

STOPWORDS = frozenset(
    {
        "a",
        "an",
        "the",
        "of",
        "for",
        "and",
        "or",
        "to",
        "in",
        "on",
        "at",
        "by",
        "with",
        "from",
        "as",
        "is",
        "are",
        "was",
        "be",
        "this",
        "that",
        "it",
        "its",
    }
)

QUALIFIERS = frozenset(
    {
        "no",
        "not",
        "without",
        "severe",
        "mild",
        "left",
        "right",
        "second",
        "seconds",
        "minute",
        "minutes",
        "least",
        "ten",
        "twenty",
        "once",
    }
)

NEGATIONS = frozenset({"no", "not", "without"})

# Punctuation becomes a space. Digits stay inside tokens so "20" is one token.
_PUNCT = re.compile(r"[^a-z0-9\s]+")
_SPACE = re.compile(r"\s+")


def normalize(text: str) -> str:
    """Lowercase text, turn punctuation into spaces, and collapse whitespace."""

    lowered = text.lower().replace("-", " ")
    cleaned = _PUNCT.sub(" ", lowered)
    return _SPACE.sub(" ", cleaned).strip()


def tokenize(text: str) -> list[str]:
    """Return normalised tokens, including stopwords and qualifiers."""

    normalised = normalize(text)
    if not normalised:
        return []
    return normalised.split(" ")


def is_qualifier(token: str) -> bool:
    """A qualifier is a digit token or a word in the closed qualifier list."""

    return token.isdigit() or token in QUALIFIERS


def content_tokens(tokens: list[str]) -> list[str]:
    """Content tokens are every token that is not a stopword, including qualifiers."""

    return [token for token in tokens if token not in STOPWORDS]


def locally_negated(tokens: list[str]) -> set[str]:
    """Content tokens with no, not, or without among the three tokens before them.

    The window uses raw tokens, so stopwords between a negation and a content
    word still count. "when not in use" negates "use", not "cupboard".
    """

    negated: set[str] = set()
    for index, token in enumerate(tokens):
        if token in STOPWORDS:
            continue
        window = tokens[max(0, index - 3) : index]
        if any(word in NEGATIONS for word in window):
            negated.add(token)
    return negated


def sentences(text: str) -> list[str]:
    """Split on period, question mark, and exclamation mark. Keep original text."""

    parts: list[str] = []
    buffer: list[str] = []
    for character in text:
        buffer.append(character)
        if character in ".?!":
            sentence = "".join(buffer).strip()
            if sentence:
                parts.append(sentence)
            buffer = []
    tail = "".join(buffer).strip()
    if tail:
        parts.append(tail)
    return parts


def claim_coverage(claim: str, sentence: str) -> float:
    """Fraction of the claim's content tokens that appear in the sentence.

    The denominator is the claim. A longer sentence does not lower the score.
    This is not classification recall and not selective coverage.
    """

    claim_content = content_tokens(tokenize(claim))
    if not claim_content:
        return 0.0
    sentence_set = set(content_tokens(tokenize(sentence)))
    found = sum(1 for token in claim_content if token in sentence_set)
    return found / len(claim_content)


def best_sentence(claim: str, passage: str) -> tuple[str, float]:
    """Return the sentence with the highest claim coverage. Ties keep the earlier one."""

    parts = sentences(passage)
    if not parts:
        return "", 0.0
    scored = [
        (claim_coverage(claim, sentence), index, sentence) for index, sentence in enumerate(parts)
    ]
    scored.sort(key=lambda row: (-row[0], row[1]))
    coverage, _index, sentence = scored[0]
    return sentence, coverage


def trigrams(text: str) -> list[str]:
    """Overlapping three-character slices, including spaces. No padding."""

    normalised = normalize(text)
    if len(normalised) < 3:
        return []
    return [normalised[index : index + 3] for index in range(len(normalised) - 2)]


def trigram_coverage(claim: str, sentence: str) -> float:
    """Fraction of the claim's character trigrams that occur in the sentence."""

    claim_grams = trigrams(claim)
    if not claim_grams:
        return 0.0
    sentence_grams = set(trigrams(sentence))
    found = sum(1 for gram in claim_grams if gram in sentence_grams)
    return found / len(claim_grams)
