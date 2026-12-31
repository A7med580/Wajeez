"""Deterministic compression: filler, pleasantries and repetition.

This runs with no model at all. It only deletes or merges; it never invents.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from . import patterns, text as textutil

__all__ = ["Compressed", "compress", "strip_filler", "drop_repeated_sentences", "content_words"]


def _alt(items) -> str:
    return "|".join(re.escape(item) for item in sorted(items, key=len, reverse=True))


def _bounded(phrase_pattern: str) -> str:
    return (
        r"(?:^|(?<=[\s\u060C]))(?:\u0648\s*)?"
        + "(?:" + phrase_pattern + r")"
        + r"(?![\w\u0600-\u06FF])"
    )


_GREETING = re.compile(r"^(?:" + _alt(patterns.GREETINGS) + r")\s*[\u060C,:;\-\u2013]?\s*", re.IGNORECASE)
_TRAILING_VOCATIVE = re.compile(r"[\s\u060C,]+\u064A\u0627\s+[^\s\u060C.!?]+[\s\u060C.]*$")
_OPENER = re.compile(r"^(?:so|well|ok|okay|hmm|now|alright)\s*[,\s]\s*", re.IGNORECASE)
_VOCATIVE = re.compile(r"^\u064A\u0627\s+[\w\u0600-\u06FF]+\s*[\u060C,:;]?\s*")
_POLITE = re.compile(_bounded(_alt(patterns.POLITE)), re.IGNORECASE)
_THANKS = re.compile(r"[\s\u060C,]*" + _bounded(_alt(patterns.THANKS)) + r"\s*[.!?\u061F]?\s*$", re.IGNORECASE)
_FILLER = re.compile(_bounded(_alt(patterns.FILLER)), re.IGNORECASE)
_WISH = re.compile(r"(?<!\u0645\u0634 )" + _bounded(_alt(patterns.WISH)), re.IGNORECASE)
_WEAK = re.compile(_bounded(_alt(patterns.WEAK)) + r"(?:\s+\u0648(?=[\u0600-\u06FF]))?", re.IGNORECASE)

# A connector between two clauses carries no meaning, but deleting it glues
# the clauses together. A comma keeps the seam.
_CONNECTOR = re.compile(
    r"(?<=[\s\u060C])(?:\u064A\u0639\u0646\u064A|\u0648\u0628\u0639\u062F\u064A\u0646|\u0628\u0639\u062F\u064A\u0646|\u0648\u0643\u0645\u0627\u0646|\u0643\u0645\u0627\u0646|\u0628\u0639\u062F \u0643\u062F\u0647|\u0648\u0628\u0639\u062F \u0643\u062F\u0647|\u0628\u0639\u062F \u0630\u0644\u0643)\s+"
)

_TRAILING_NOISE = re.compile(r"(?:\s+(?:أوي|اوي|خالص|كفاية))+\s*$")
_TRAILING_CONJ = re.compile(r"(?:\s+(?:و|and|ثم))+\s*[.\u060C,]?\s*$")
_CONTENT = re.compile(r"[^\W\d_]{3,}")
_STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from", "your", "you", "are",
    "من", "على", "في", "عن", "إلى", "الى", "على", "هذا", "هذه", "التي", "الذي",
}


@dataclass
class Compressed:
    text: str
    sentences: list = field(default_factory=list)
    removed_filler: int = 0
    removed_sentences: int = 0
    collapsed_repeats: int = 0

    @property
    def removed_total(self) -> int:
        return self.removed_filler + self.removed_sentences + self.collapsed_repeats


def content_words(sentence: str) -> list:
    return [w for w in _CONTENT.findall(sentence or "") if w.lower() not in _STOPWORDS]


def strip_filler(text: str) -> tuple:
    """Drop filler. Connectors between clauses become a comma so the seam stays."""
    text = _CONNECTOR.sub("\u060C ", text or "")
    """Remove greetings, politeness, thanks, wishes and pure filler."""
    removed = 0
    out = []
    for sentence in textutil.split_sentences(text):
        original = sentence
        for _ in range(3):  # "بص يا معلم" is two greetings in a row
            sentence, n = _GREETING.subn("", sentence)
            sentence, m = _VOCATIVE.subn("", sentence)
            sentence, k = _OPENER.subn("", sentence)
            m += k
            if n + m == 0:
                break
        for _ in range(2):
            sentence = _TRAILING_VOCATIVE.sub("", sentence)
            # "أنا عايز" is a wish, and a wish is where one clause ends and the
            # next begins, so it leaves a comma rather than nothing.
            sentence, n = _WISH.subn("\u060C ", sentence)
            removed += n
            for pattern in (_POLITE, _THANKS, _WEAK, _FILLER):
                sentence, n = pattern.subn("", sentence)
                removed += n
            sentence = re.sub(r"\u060C(?:\s*\u060C)+", "\u060C", sentence)
        sentence = re.sub(r"\s{2,}", " ", sentence)
        sentence = sentence.strip(" \u060C,;:-\u2013.")
        sentence = _TRAILING_NOISE.sub("", sentence)
        sentence = _TRAILING_CONJ.sub("", sentence).strip(" \u060C,;:-\u2013.")
        if sentence != original and not sentence:
            removed += 1
        if sentence:
            out.append(sentence)
    return " ".join(out).strip(), removed


def collapse_repeats(text: str) -> tuple:
    """Collapse a word or short phrase repeated back to back."""
    count = 0
    for pattern in (
        re.compile(r"(?<![\w\u0600-\u06FF])(\S+(?:\s+\S+){0,2})\s+\1(?![\w\u0600-\u06FF])", re.IGNORECASE),
        re.compile(r"(?<![\w\u0600-\u06FF])(\w+)\s+\1(?![\w\u0600-\u06FF])", re.IGNORECASE),
    ):
        for _ in range(5):
            text, n = pattern.subn(r"\1", text)
            count += n
            if n == 0:
                break
    return text, count


def drop_repeated_sentences(sentences: list) -> tuple:
    """Drop a sentence that says almost the same thing as an earlier one."""
    kept = []
    kept_sets = []
    dropped = 0
    for sentence in sentences:
        words = {w.lower() for w in content_words(sentence)}
        if len(words) < 2:
            if not kept:
                kept.append(sentence)
            else:
                dropped += 1
            continue
        duplicate = False
        for existing in kept_sets:
            union = words | existing
            if union and len(words & existing) / len(union) >= 0.75:
                duplicate = True
                break
        if duplicate:
            dropped += 1
            continue
        kept.append(sentence)
        kept_sets.append(words)
    return kept, dropped


def compress(text: str) -> Compressed:
    cleaned = textutil.normalize(text)
    without_filler, filler_count = strip_filler(cleaned)
    without_repeats, repeat_count = collapse_repeats(without_filler)
    sentences = textutil.split_sentences(without_repeats)
    sentences, dropped = drop_repeated_sentences(sentences)
    final = " ".join(sentences).strip() or without_repeats.strip() or cleaned.strip()
    return Compressed(
        text=final,
        sentences=sentences,
        removed_filler=filler_count,
        removed_sentences=dropped,
        collapsed_repeats=repeat_count,
    )
