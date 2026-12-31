"""The one seam a model backend can be plugged into later.

v1 ships no backend and never touches the network. If a backend is added, it
implements this callable and is passed to ``compile_prompt(rewriter=...)``. The
engine, the renderer and the token counter do not change.
"""

from __future__ import annotations

from dataclasses import dataclass

__all__ = ["RewriteRequest", "Rewriter"]


@dataclass
class RewriteRequest:
    """Everything a rewriter needs, and nothing it has to go looking for."""

    source: str
    compressed: str
    language: str
    task_type: str
    output_language: str = "en"

    def instruction(self) -> str:
        """A ready-made instruction for a model that rewrites prompts."""
        target = "English" if self.output_language == "en" else "the language of the request"
        return (
            f"Turn this into one prompt in {target}. Keep every requirement, number and name. "
            f"Add nothing that was not asked for. Never pad. Reply with the prompt only.\n"
            f"Already stripped of filler:\n---\n{self.compressed}\n---\n"
            f"Original:\n---\n{self.source}\n---"
        )


# A rewriter is any callable that takes a RewriteRequest and returns the prompt.
Rewriter = object
