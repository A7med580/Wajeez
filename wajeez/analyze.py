"""Turn compressed text into a structured analysis: task, constraints, format."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from . import patterns, text as textutil

__all__ = ["Analysis", "analyze"]

_NUMBER_WORDS = {"واحدة": "1", "واحد": "1", "one": "1", "two": "2", "three": "3", "four": "4", "five": "5"}

_OUTPUT_CUE = re.compile(
    r"(?:\u0627\u0637\u0644\u0639|\u0637\u0644\u0639\u0644\u064a|\u0637\u0644\u0651\u0639|\u0631\u062c\u0651\u0639|\u064a\u062f\u064a\u0646\u064a|\u0639\u0627\u064a\u0632|\u0639\u0627\u0648\u0632|\u0645\u062d\u062a\u0627\u062c|\u0627\u0639\u0645\u0644|\u0627\u0639\u0645\u0644\u064a|\u0627\u0643\u062a\u0628|\u0627\u0646\u062a\u062c|\u062d\u0627\u0628\u0628|\u0623\u0631\u064a\u062f|\u0627\u0631\u064a\u062f|\u064a\u0637\u0644\u0639\u0644\u064a|"
    r"generate|give me|produce|write|make|return|output|create)",
    re.IGNORECASE,
)

_CONDITIONAL = re.compile(
    r"(?<![\w\u0600-\u06FF])(?:\u0644\u0648|\u0625\u0630\u0627|\u0627\u0630\u0627|\u0625\u0646|\u0627\u0646|\u0644\u0645\u0627|\u0628\u062d\u064a\u062b|\u0641\u064a \u062d\u0627\u0644|if|when|unless|in case)"
    r"(?![\w\u0600-\u06FF])",
    re.IGNORECASE,
)

_RESIDUE = re.compile(r"(?<![\w\u0600-\u06FF])(?:بس|أوي|اوي|كده|كدا|يعني|خلاص|بصراحة|كفاية|عبارة عن)(?![\w\u0600-\u06FF])")
_REASON_CLAUSE = re.compile(r"^(?:عشان|لأن|لان|بسبب|because|so that)\s")
_CUT_CONNECTORS = (
    " عشان ", " لأن ", " لان ", " بسبب ", " because ", " so that ", " so ", " and ",
    " و ", " ولا ", " الكود ", " code ",
)


@dataclass
class Analysis:
    language: str = "unknown"
    dialect: str = "unknown"
    task_type: str = "other"
    task: str = ""
    constraints: list = field(default_factory=list)
    prohibitions: list = field(default_factory=list)
    output_format: list = field(default_factory=list)
    success: list = field(default_factory=list)
    entities: list = field(default_factory=list)
    lang_out: str = ""

    @property
    def is_arabic(self) -> bool:
        return self.language in ("ar", "mixed")


def _score_task_type(text: str) -> str:
    lowered = text.lower()
    best, best_score = "other", 0
    for task_type, keywords in patterns.TASK_KEYWORDS.items():
        score = sum(1 for word in keywords if word.lower() in lowered)
        if score > best_score:
            best, best_score = task_type, score
    return best


def _number(value: str) -> str:
    return _NUMBER_WORDS.get(value, value)


def _tidy(phrase: str) -> str:
    phrase = phrase.strip(" \u060C,;:.-!?\u061F")
    for connector in _CUT_CONNECTORS:
        if connector in phrase:
            phrase = phrase.split(connector)[0].strip()
    return _RESIDUE.sub("", phrase).strip(" \u060C,;:.-")


def _dedupe(items: list) -> list:
    out, seen = [], set()
    for item in items:
        key = item.strip()
        if key and key not in seen:
            seen.add(key)
            out.append(key)
    return out


def analyze(text: str, compressed_text: str = "") -> Analysis:
    source = compressed_text or text
    analysis = Analysis(
        language=textutil.detect_language(text),
        dialect=textutil.detect_dialect(text),
        task_type=_score_task_type(source),
    )
    ar = analysis.is_arabic
    constraints, prohibitions, formats, task_clauses = [], [], [], []

    for sentence in textutil.split_sentences(source):
        for clause in textutil.split_clauses(sentence):
            remainder = clause

            match = patterns.WORD_LIMIT.search(remainder)
            if match:
                constraints.append(f"حد أقصى {match.group(1)} كلمة" if ar else f"max {match.group(1)} words")
                remainder = remainder.replace(match.group(0), " ")

            match = patterns.PAGE_LIMIT.search(remainder) or patterns.PAGE_LIMIT_REV.search(remainder)
            if match:
                count = _number(match.group(1))
                constraints.append(f"{count} صفحة كحد أقصى" if ar else f"at most {count} page(s)")
                remainder = remainder.replace(match.group(0), " ")

            for marker in patterns.SHORT_MARKERS:
                if patterns.contains_word(remainder, marker):
                    constraints.append("مختصر" if ar else "short")
                    remainder = re.sub(re.escape(marker), " ", remainder, flags=re.IGNORECASE)
                    break
            for marker in patterns.LONG_MARKERS:
                if patterns.contains_word(remainder, marker):
                    constraints.append("مفصل" if ar else "detailed")
                    remainder = re.sub(re.escape(marker), " ", remainder, flags=re.IGNORECASE)
                    break

            for pattern, language in patterns.LANG_OUT:
                if pattern.search(remainder):
                    analysis.lang_out = language
                    if ar:
                        constraints.append("الإخراج بالعربية" if language == "ar" else "الإخراج بالإنجليزية")
                    else:
                        constraints.append("output in Arabic" if language == "ar" else "output in English")
                    remainder = pattern.sub(" ", remainder, count=1)

            for pattern, (_, label) in patterns.TONE:
                if pattern.search(remainder):
                    constraints.append(("النبرة: " + label) if ar else ("tone: " + label))
                    remainder = pattern.sub(" ", remainder, count=1)

            for pattern, (_, label) in patterns.AUDIENCE:
                if pattern.search(remainder):
                    constraints.append(("الجمهور: " + label) if ar else ("audience: " + label))
                    remainder = pattern.sub(" ", remainder, count=1)

            found_stack = [item for item in patterns.STACK if patterns.contains_word(remainder, item)]
            if found_stack:
                joined = "، ".join(found_stack) if ar else ", ".join(found_stack)
                constraints.append(("التقنيات: " + joined) if ar else ("stack: " + joined))

            # A format named inside a condition is a rule about the work, not
            # the deliverable: "if an email is wrong, tell me" is not an email
            # deliverable, while "give me a report" is one.
            marks = [item.start() for item in _CONDITIONAL.finditer(clause)]
            for pattern, label in patterns.FORMATS:
                match = pattern.search(clause)
                if not match:
                    continue
                if any(mark < match.start() for mark in marks):
                    continue
                formats.append(label)

            for _ in range(4):
                found_one = False
                for pattern in patterns.PROHIBITIONS:
                    match = pattern.search(remainder)
                    if not match:
                        continue
                    phrase = _tidy(match.group(1))
                    phrase = patterns.PROHIBITION_FIXES.get(phrase, phrase)
                    end = match.start(1) + len(match.group(1))
                    remainder = remainder[: match.start()] + " " + remainder[end:]
                    if phrase:
                        prohibitions.append(phrase)
                    found_one = True
                    break
                if not found_one:
                    break

            remainder = _RESIDUE.sub("", remainder)
            remainder = re.sub(r"\s{2,}", " ", remainder).strip(" \u060C,;:.-")
            if len(textutil.words(remainder)) >= 2 and not _REASON_CLAUSE.match(clause):
                task_clauses.append(remainder)

    if len(task_clauses) > 1 and ar:
        rest = [re.sub(r"^\u0648\s+", "", item).strip() for item in task_clauses[1:]]
        task = "\u060C \u0648".join([task_clauses[0]] + rest)
    else:
        task = ("\u060C " if ar else ", ").join(task_clauses)
    task = task.strip()
    task = re.sub(r"(?:\s+(?:و|and|ثم))+\s*$", "", task).strip(" \u060C,;:.-")
    # a verb after "و" starts a new clause; a comma keeps them from running together
    task = re.sub(r"\s+و(?=[يتن])", "\u060C و", task)
    task = re.sub(r"\u060C(?:\s*\u060C)+", "\u060C", task)
    task = re.sub(r"\s+([\u060C.])", r"\1", task)
    task = task.strip(" \u060C,;:.-")
    analysis.task = task or source.strip()
    constraints = _dedupe(constraints)
    if any(any(char.isdigit() for char in item) for item in constraints):
        constraints = [item for item in constraints if item not in ("مختصر", "short")]
    task_words = {word.lower() for word in textutil.words(task)}
    constraints = [
        item for item in constraints
        if not item.startswith(("التقنيات:", "stack:"))
        or not all(part.strip().lower() in task_words for part in item.split(":", 1)[1].replace("،", ",").split(","))
    ]
    analysis.constraints = constraints
    analysis.prohibitions = _dedupe(prohibitions)
    analysis.output_format = _dedupe(formats)

    for pattern in patterns.ENTITY_PATTERNS:
        for match in pattern.findall(text):
            if match not in analysis.entities:
                analysis.entities.append(match)

    success = [patterns.SUCCESS.get(analysis.task_type, patterns.SUCCESS["other"])["ar" if ar else "en"]]
    analysis.success = success
    return analysis
