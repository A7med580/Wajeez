"""The pipeline: messy text in, one lean prompt out. No network, no key."""

from __future__ import annotations

from dataclasses import dataclass, field

from . import glossary, history, library, patterns, routing, text as textutil
from .analyze import Analysis, analyze
from .compress import compress
from .render import example_worth_it, render_adaptive, role_for
from .rewrite import RewriteRequest
from .tokens import TokenCount, count_tokens, estimate_tokens

__all__ = ["CompiledPrompt", "compile_prompt", "CompileError", "WHY_IT_MATTERS"]

WHY_IT_MATTERS = (
    "the bigger saving is the wrong answer and the retry that a vague prompt causes. "
    "that is not counted here, because it cannot be measured honestly; "
    "the prompt saving below is measured."
)

OFFLINE_NOTES = {
    "mixed": (
        "offline mode: your own words stay, the scaffold around them is English. Cleaning, "
        "structure, glossary and the token count are real; a full translation is not in v1."
    ),
    "ar": (
        "offline mode: everything stays in Arabic. Cleaning, structure and the token count are "
        "real; a full English translation is not in v1."
    ),
    "en": (
        "offline mode: your words stay exactly as written and only the scaffold is English. "
        "A full translation needs a model, and v1 ships none."
    ),
}

LANGUAGE_NAMES = {"ar": "Arabic", "en": "English", "mixed": "Arabic and English", "unknown": "the source language"}


class CompileError(RuntimeError):
    """The request could not be compiled. The message says what to do next."""


@dataclass
class CompiledPrompt:
    prompt: str
    source: str
    before: TokenCount
    after: TokenCount
    analysis: Analysis
    recommendation: routing.Recommendation
    shape: str = "mixed"
    level: str = "full"
    notes: list = field(default_factory=list)
    removed: dict = field(default_factory=dict)
    glossary_swaps: list = field(default_factory=list)

    @property
    def saved_tokens(self) -> int:
        return self.before.tokens - self.after.tokens

    @property
    def saved_percent(self) -> float:
        if self.before.tokens <= 0:
            return 0.0
        return round(self.saved_tokens * 100.0 / self.before.tokens, 1)

    def as_dict(self) -> dict:
        return {
            "prompt": self.prompt,
            "before": self.before.tokens,
            "after": self.after.tokens,
            "saved": self.saved_tokens,
            "saved_percent": self.saved_percent,
            "token_method": self.before.method,
            "approximate": self.before.approximate,
            "why_it_matters": WHY_IT_MATTERS,
            "shape": self.shape,
            "structure": self.level,
            "language": self.analysis.language,
            "dialect": self.analysis.dialect,
            "task_type": self.analysis.task_type,
            "recommended": self.recommendation.as_dict(),
            "removed": self.removed,
            "glossary_swaps": [{"from": a, "to": b} for a, b in self.glossary_swaps],
            "notes": self.notes,
        }


def compile_prompt(text: str, *, shape: str = "mixed", task: str = "", exact_tokens: bool = False,
                   keep_history: bool = True, use: str = "", save_as: str = "",
                   example: str = "", long_document: bool = False, bulk: bool = False,
                   has_image: bool = False, use_glossary=None,
                   rewriter=None) -> CompiledPrompt:
    """Compile messy Arabic or rough English into one prompt.

    ``rewriter`` is the only seam for a future model backend: a callable that
    takes a :class:`~wajeez.rewrite.RewriteRequest` and returns a prompt.
    v1 ships none and never touches the network.
    """
    text = (text or "").strip()
    if not text:
        raise CompileError(
            "nothing to compile. Pass text, --file or --library. Example:\n"
            '  wajeez "make me a python script that cleans an excel sheet"'
        )
    if shape not in ("mixed", "ar", "en"):
        raise CompileError(f"unknown shape {shape!r}. Choose from: mixed, ar, en")

    notes = []
    before = count_tokens(text, exact=exact_tokens)
    cleaned = textutil.normalize(text)

    if use_glossary is None:
        use_glossary = shape != "ar"
    swaps = []
    if use_glossary:
        cleaned, swaps = glossary.apply(cleaned)
        if swaps:
            notes.append(f"{len(swaps)} glossary swap(s), no model involved")

    if use:
        try:
            entry = library.get(use)
        except KeyError as error:
            raise CompileError(str(error)) from error
        compressed = compress(cleaned)
        analysis = analyze(cleaned, compressed.text)
        prompt = f"{entry['prompt'].strip()}\n\n{analysis.task}".strip()
        after = count_tokens(prompt, exact=exact_tokens)
        notes.append(f"used your saved prompt {use!r} with the new request appended as context")
        result = CompiledPrompt(
            prompt=prompt, source=text, before=before, after=after, analysis=analysis,
            recommendation=routing.recommend(analysis.task_type, analysis.language, has_image, long_document, bulk, task),
            shape=shape, level="library", notes=notes,
            removed={"filler": compressed.removed_filler, "sentences": compressed.removed_sentences},
            glossary_swaps=swaps,
        )
        _finish(result, save_as, keep_history)
        return result

    compressed = compress(cleaned)
    analysis = analyze(cleaned, compressed.text)

    model_text = ""
    if rewriter is not None:
        request = RewriteRequest(
            source=text, compressed=compressed.text, language=analysis.language,
            task_type=analysis.task_type, output_language="en" if shape == "en" else "source",
        )
        model_text = (rewriter(request) or "").strip()
        if model_text:
            notes.append("a rewriter was plugged in and its version was compared with the offline one")

    deterministic, level = render_adaptive(analysis, before.tokens, shape=shape)
    prompt = deterministic
    if model_text and estimate_tokens(model_text) <= estimate_tokens(deterministic):
        prompt = model_text
        level = "rewritten"

    if example:
        ok, reason = example_worth_it(example, analysis.task, before.tokens, estimate_tokens(prompt))
        if ok:
            prompt = prompt.rstrip() + "\n" + example.strip()
            notes.append(f"example kept: {reason}")
        else:
            notes.append(f"example dropped: {reason}")

    after = count_tokens(prompt, exact=exact_tokens)

    notes.append(OFFLINE_NOTES.get(shape, OFFLINE_NOTES["mixed"]))
    if compressed.removed_total:
        notes.append(
            f"removed {compressed.removed_filler} filler phrases, "
            f"{compressed.removed_sentences} repeated sentences and "
            f"{compressed.collapsed_repeats} repeated words"
        )
    if after.tokens >= before.tokens:
        notes.append(
            "the request was already tight: the structure costs more than it removed. "
            "Nothing was padded to hide that."
        )
    if shape == "en" and analysis.language in ("ar", "mixed"):
        notes.append(
            "shape en keeps your Arabic words and only the scaffold is English. "
            "A full English translation needs a model, and v1 ships none."
        )

    result = CompiledPrompt(
        prompt=prompt, source=text, before=before, after=after, analysis=analysis,
        recommendation=routing.recommend(analysis.task_type, analysis.language, has_image, long_document, bulk, task),
        shape=shape, level=level, notes=notes,
        removed={
            "filler": compressed.removed_filler,
            "sentences": compressed.removed_sentences,
            "words": compressed.collapsed_repeats,
        },
        glossary_swaps=swaps,
    )
    _finish(result, save_as, keep_history)
    return result


def _finish(result: CompiledPrompt, save_as: str, keep_history: bool) -> None:
    if save_as:
        library.save(save_as, result.prompt, notes=result.analysis.task_type)
        result.notes.append(f"saved to your library as {save_as!r}")
    if keep_history:
        history.record({
            "before": result.before.tokens,
            "after": result.after.tokens,
            "saved_percent": result.saved_percent,
            "shape": result.shape,
            "structure": result.level,
            "language": result.analysis.language,
            "task_type": result.analysis.task_type,
            "category": result.recommendation.category,
            "model": result.recommendation.model,
            "prompt": result.prompt,
        })
