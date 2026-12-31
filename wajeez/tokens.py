"""Offline token counting.

The default counter is a script-aware estimate. It needs no network, no key and
no model file, and every count it returns is labelled approximate. If the
optional ``tiktoken`` package is installed, :func:`count_tokens` can use a real
BPE tokenizer instead and says which one it used.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass

__all__ = ["TokenCount", "count_tokens", "estimate_tokens", "CHARS_PER_TOKEN"]

# Average characters per token, by script. Arabic packs less meaning per
# character into a BPE vocabulary than English does, so it costs more tokens
# for the same sentence.
CHARS_PER_TOKEN = {"latin": 4.0, "arabic": 2.0, "digit": 3.0}

_PUNCT_COST = 0.5

_ARABIC_RANGES = "\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF"

_CHUNK = re.compile(
    r"[A-Za-z]+(?:['\u2019][A-Za-z]+)*"
    r"|\d+(?:[.,]\d+)*"
    r"|[" + _ARABIC_RANGES + r"]+"
    r"|\S"
)
_ARABIC_CHAR = re.compile("[" + _ARABIC_RANGES + "]")
_LATIN_CHAR = re.compile(r"[A-Za-z]")
_DIGIT = re.compile(r"\d")

HEURISTIC_METHOD = "approx: script-aware estimate, no tokenizer"
EXACT_METHOD = "tiktoken o200k_base (exact for OpenAI models, approximate elsewhere)"


@dataclass(frozen=True)
class TokenCount:
    """A token count together with how it was produced."""

    tokens: int
    method: str = HEURISTIC_METHOD
    approximate: bool = True

    def __str__(self) -> str:
        return f"{self.tokens} tokens ({self.method})"

    def __int__(self) -> int:
        return self.tokens


def estimate_tokens(text: str) -> int:
    """Estimate tokens with a script-aware heuristic. Deterministic and offline."""
    if not text:
        return 0
    total = 0.0
    for match in _CHUNK.finditer(text):
        chunk = match.group()
        if _ARABIC_CHAR.search(chunk):
            total += max(1.0, math.ceil(len(chunk) / CHARS_PER_TOKEN["arabic"]))
        elif _LATIN_CHAR.search(chunk):
            total += max(1.0, math.ceil(len(chunk) / CHARS_PER_TOKEN["latin"]))
        elif _DIGIT.search(chunk):
            total += max(1.0, math.ceil(len(chunk) / CHARS_PER_TOKEN["digit"]))
        else:
            total += _PUNCT_COST
    return int(math.ceil(total))


def _tiktoken_counter():
    try:  # pragma: no cover - depends on an optional install
        import tiktoken
    except Exception:
        return None
    try:  # pragma: no cover
        return tiktoken.get_encoding("o200k_base")
    except Exception:
        return None


def count_tokens(text: str, exact: bool = False) -> TokenCount:
    """Count tokens.

    With ``exact=True`` a real tokenizer is used when one is installed. When it
    is not, the estimate is returned and the method string says so, so a caller
    never mistakes an estimate for a real count.
    """
    if exact:
        encoding = _tiktoken_counter()
        if encoding is not None:  # pragma: no cover - optional install
            return TokenCount(len(encoding.encode(text or "")), EXACT_METHOD, approximate=False)
        return TokenCount(
            estimate_tokens(text),
            HEURISTIC_METHOD + " (tiktoken not installed)",
            approximate=True,
        )
    return TokenCount(estimate_tokens(text), HEURISTIC_METHOD, approximate=True)


def savings(before: int, after: int) -> int:
    return before - after


def percent_saved(before: int, after: int) -> float:
    if before <= 0:
        return 0.0
    return round((before - after) * 100.0 / before, 1)
