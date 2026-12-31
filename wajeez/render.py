"""Render an Analysis as one compact prompt.

Three shapes:
  mixed  English scaffold around the user's own words (the default)
  ar     Arabic scaffold, for a fully Arabic prompt
  en     English scaffold, with the content exactly as the user wrote it

The renderer measures itself: it drops sections until the prompt is at least
``min_gain`` smaller than the source. A prompt is never padded to look thorough.
"""

from __future__ import annotations

from . import patterns, text as textutil
from .tokens import estimate_tokens

__all__ = ["render", "render_adaptive", "example_worth_it", "FORMAT_LABELS", "LABELS", "LEVELS", "SHAPES"]

FORMAT_LABELS = {
    "ar": {
        "json": "JSON", "markdown": "Markdown", "yaml": "YAML", "csv": "CSV",
        "table": "جدول", "bullets": "نقاط", "steps": "خطوات", "list": "قائمة",
        "email": "إيميل", "slides": "سلايدات", "pdf": "PDF", "code_only": "كود فقط",
        "report": "تقرير", "summary": "ملخص",
    },
    "en": {
        "json": "JSON", "markdown": "Markdown", "yaml": "YAML", "csv": "CSV",
        "table": "table", "bullets": "bullets", "steps": "steps", "list": "list",
        "email": "email", "slides": "slides", "pdf": "PDF", "code_only": "code only",
        "report": "report", "summary": "summary",
    },
}

LABELS = {
    "ar": {
        "role": "الدور", "task": "المهمة", "constraints": "القيود",
        "output": "المخرجات", "success": "النجاح", "example": "مثال",
    },
    "en": {
        "role": "Role", "task": "Task", "constraints": "Constraints",
        "output": "Output", "success": "Success", "example": "Example",
    },
}

LEVELS = ("full", "lean", "minimal")
SHAPES = ("mixed", "ar", "en")


def _avoid(phrase: str, arabic_labels: bool) -> str:
    """Prefix a prohibition in the language of the phrase itself."""
    if arabic_labels or textutil.detect_language(phrase) == "ar":
        return "بدون " + phrase
    return "avoid " + phrase


def _labels(shape: str) -> dict:
    return LABELS["ar"] if shape == "ar" else LABELS["en"]


def role_for(analysis, shape: str) -> str:
    entry = patterns.ROLE.get(getattr(analysis, "task_type", "other"))
    if not entry:
        return ""
    return entry["ar" if shape == "ar" else "en"]


def render(analysis, shape: str = "mixed", level: str = "full", example: str = "") -> str:
    """Render at one shape and one level. Sections with nothing to say are omitted."""
    shape = shape if shape in SHAPES else "mixed"
    labels = _labels(shape)
    arabic_labels = shape == "ar"
    sep = "؛ " if arabic_labels else "; "
    joiner = "، " if arabic_labels else ", "
    lines = []

    role = role_for(analysis, shape)
    if role and level in ("full", "lean"):
        prefix = "\u0623\u0646\u062a " if arabic_labels else "You are "
        lines.append(f"{labels['role']}: {prefix}{role}.")

    task = (analysis.task or "").strip().rstrip(".")
    if task:
        lines.append(f"{labels['task']}: {task}.")

    items = list(analysis.constraints)
    if analysis.prohibitions:
        items += [_avoid(phrase, arabic_labels) for phrase in analysis.prohibitions]
    if items and level != "minimal":
        lines.append(f"{labels['constraints']}: {sep.join(items)}.")

    if analysis.output_format and level == "full":
        names = [FORMAT_LABELS["ar" if arabic_labels else "en"].get(item, item) for item in analysis.output_format]
        lines.append(f"{labels['output']}: {joiner.join(names)}.")

    if analysis.success and level == "full":
        criteria = [item.rstrip(".") for item in analysis.success]
        lines.append(f"{labels['success']}: {sep.join(criteria)}.")

    if example:
        lines.append(f"{labels['example']}: {example}")
    return "\n".join(lines).strip()


def render_adaptive(analysis, source_tokens: int, shape: str = "mixed",
                    example: str = "", min_gain: float = 0.05) -> tuple:
    """Return (prompt, level): the richest structure that still saves real tokens.

    A section is only added when the prompt still comes in at least ``min_gain``
    smaller than the source. Relabelling a request and calling it a saving is
    the failure this guards against, so the floor is a twentieth, not a rounding
    error.
    """
    floor = source_tokens * (1.0 - min_gain)
    for level in LEVELS:
        candidate = render(analysis, shape=shape, level=level, example=example)
        if estimate_tokens(candidate) <= floor:
            return candidate, level
    return render(analysis, shape=shape, level="minimal"), "minimal (the request was already tight)"


def example_worth_it(example: str, replaced: str, source_tokens: int, prompt_tokens: int) -> tuple:
    """An example is kept only when it costs less than the guidance it replaces
    and the prompt still ends up smaller than the source."""
    if not example.strip():
        return False, "no example"
    example_tokens = estimate_tokens(example)
    replaced_tokens = estimate_tokens(replaced)
    if example_tokens >= replaced_tokens:
        return False, f"example costs {example_tokens} tokens, the guidance it replaces costs {replaced_tokens}"
    if prompt_tokens + example_tokens >= source_tokens:
        return False, f"example would push the prompt to {prompt_tokens + example_tokens} tokens, at or above the source"
    return True, f"example adds {example_tokens} tokens and replaces {replaced_tokens}"
