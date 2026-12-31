"""wajeez: messy Arabic or rough English in, one lean prompt out.

Works fully offline: no key, no account, no network. The only model-shaped part
is the recommendation table, which is data you can edit.
"""

from __future__ import annotations

from .core import CompileError, CompiledPrompt, compile_prompt
from .routing import Recommendation, recommend

__version__ = "0.1.0"

__all__ = [
    "__version__",
    "compile_prompt",
    "CompiledPrompt",
    "CompileError",
    "recommend",
    "Recommendation",
]
