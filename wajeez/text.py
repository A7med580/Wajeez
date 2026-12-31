"""Small text helpers: script and dialect detection, splitting, cleanup."""

from __future__ import annotations

import re

__all__ = [
    "detect_language",
    "detect_dialect",
    "split_sentences",
    "split_clauses",
    "normalize",
    "words",
    "strip_tashkeel",
]

_ARABIC_RANGES = "\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF"
_ARABIC_CHAR = re.compile("[" + _ARABIC_RANGES + "]")
_LATIN_CHAR = re.compile(r"[A-Za-z]")

# Tashkeel, Quranic marks and tatweel. Dropping them is safe for a prompt and
# saves real tokens, because every mark is its own byte sequence.
_TASHKEEL = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED\u0640]")

_SENTENCE_END = re.compile(r"(?<=[.!?\u061F\u3002])\s+|\n+|\s*[;\u061B]\s*")
_CLAUSE_SPLIT = re.compile(
    r"\s*[\u060C,]\s*"
    r"|\s+(?=(?:\u0648|\u0623\u0648|\u062B\u0645)\s)"
    r"|\s+(?=(?:\u0639\u0634\u0627\u0646|\u0644\u0623\u0646|\u0644\u0627\u0646|\u0628\u0633\u0628\u0628|because|so that)\s)"
)

EGYPTIAN_MARKERS = (
    "\u0639\u0627\u064A\u0632",      # عايز
    "\u0639\u0627\u0648\u0632",      # عاوز
    "\u0645\u0634",                  # مش
    "\u0627\u0632\u0627\u064A",      # ازاي
    "\u0644\u064A\u0647",            # ليه
    "\u0643\u062F\u0647",            # كده
    "\u0628\u0642\u0649",            # بقى
    "\u062F\u0644\u0648\u0642\u062A\u064A",  # دلوقتي
    "\u064A\u0627\u0631\u064A\u062A",        # ياريت
    "\u0628\u062A\u0627\u0639",      # بتاع
    "\u0639\u0634\u0627\u0646",      # عشان
    "\u0628\u0644\u0627\u0634",      # بلاش
    "\u0637\u0628",                  # طب
    "\u0628\u0635",                  # بص
    "\u062F\u0627",                  # دا
    "\u062F\u064A",                  # دي
    "\u0627\u0646\u062A\u0627",      # انتا
    "\u0627\u062D\u0646\u0627",      # احنا
    "\u062E\u0627\u0644\u0635",      # خالص
    "\u0645\u062D\u062A\u0627\u062C",# محتاج
    "\u0641\u064A\u0647",            # فيه
    "\u0645\u0641\u064A\u0634",      # مفيش
    "\u064A\u0639\u0646\u064A",      # يعني
    "\u0645\u0645\u0643\u0646",      # ممكن
)

MSA_MARKERS = (
    "\u064A\u062C\u0628",            # يجب
    "\u064A\u0646\u0628\u063A\u064A",# ينبغي
    "\u062D\u064A\u062B",            # حيث
    "\u0644\u0630\u0644\u0643",      # لذلك
    "\u0643\u0630\u0644\u0643",      # كذلك
    "\u0628\u0634\u0643\u0644",      # بشكل
    "\u064A\u0645\u0643\u0646",      # يمكن
    "\u0625\u0644\u0627",            # إلا
    "\u0641\u064A\u0645\u0627",      # فيما
    "\u0639\u0644\u0649 \u0633\u0628\u064A\u0644",  # على سبيل
)


def strip_tashkeel(text: str) -> str:
    return _TASHKEEL.sub("", text or "")


def detect_language(text: str) -> str:
    """Return ``ar``, ``en``, ``mixed`` or ``unknown``."""
    arabic = len(_ARABIC_CHAR.findall(text or ""))
    latin = len(_LATIN_CHAR.findall(text or ""))
    total = arabic + latin
    if total == 0:
        return "unknown"
    share = arabic / total
    if share >= 0.8:
        return "ar"
    if share <= 0.15:
        return "en"
    return "mixed"


def detect_dialect(text: str) -> str:
    """Return ``egyptian``, ``msa`` or ``unknown`` for Arabic text."""
    lowered = text or ""
    eg = sum(1 for marker in EGYPTIAN_MARKERS if marker in lowered)
    msa = sum(1 for marker in MSA_MARKERS if marker in lowered)
    if eg == 0 and msa == 0:
        return "unknown"
    if eg >= msa:
        return "egyptian"
    return "msa"


def split_sentences(text: str) -> list:
    """Split on sentence punctuation and newlines. Keeps the punctuation."""
    text = (text or "").strip()
    if not text:
        return []
    parts = [p.strip() for p in _SENTENCE_END.split(text)]
    return [p for p in parts if p]


def split_clauses(sentence: str) -> list:
    parts = [p.strip(" .") for p in _CLAUSE_SPLIT.split(sentence or "")]
    return [p for p in parts if p]


def normalize(text: str) -> str:
    """Whitespace, punctuation and tashkeel cleanup that never changes meaning."""
    text = strip_tashkeel(text or "")
    text = text.replace("\u00a0", " ").replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    text = re.sub(r"([\u061F!?.,:;])\1{1,}", r"\1", text)
    text = re.sub(r"\.{3,}", "\u2026", text)
    text = re.sub(r" +([\u060C\u061B.,!?\u061F:;)])", r"\1", text)
    text = re.sub(r"([(\[]) +", r"\1", text)
    return text.strip()


def words(text: str) -> list:
    return re.findall(r"[^\s]+", text or "")
