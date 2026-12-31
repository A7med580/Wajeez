"""Pick a speech model for one clip, run it, and record why.

Sirocco-ASR-v1 is the primary: it is the strongest on Egyptian Arabic and it is
already resident and fast on this box. Jais-ASR is the fallback: it keeps English
words in Latin script and handles code-switching, which is exactly the case
Sirocco turns into Arabic letters ("deadline" -> "الديدلين").

The router never blocks on a model that is not there. If Jais is missing, the
answer is Sirocco's, and the decision says so.
"""

from dataclasses import dataclass, field

FLOOR = 0.80  # below this, the primary answer is not trusted on its own


@dataclass
class Result:
    model: str
    text: str = ""
    confidence: float | None = None
    seconds: float = 0.0
    language: str | None = None
    refused: bool = False
    error: str | None = None


@dataclass
class Decision:
    model: str
    text: str
    confidence: float | None
    why: str
    tried: list = field(default_factory=list)
    fallback: bool = False
    seconds: float = 0.0
    language: str | None = None

    def as_dict(self) -> dict:
        return {
            "model": self.model,
            "text": self.text,
            "confidence": self.confidence,
            "why": self.why,
            "tried": self.tried,
            "fallback": self.fallback,
            "seconds": round(self.seconds, 2),
            "language": self.language,
        }


def _run(name, backend, clip, tried):
    if backend is None or not backend.available():
        tried.append({"model": name, "skipped": "not available"})
        return None
    result = backend.transcribe(clip)
    tried.append(
        {
            "model": name,
            "text": result.text,
            "confidence": result.confidence,
            "seconds": round(result.seconds, 2),
            "error": result.error,
        }
    )
    return result


def _usable(result) -> bool:
    return result is not None and not result.error and not result.refused and bool(result.text.strip())


def _beats(candidate, current) -> bool:
    """True when candidate is a better answer than current.

    Confidence decides when both sides have one. When the fallback has no
    confidence (llama-server does not always return one), a low-confidence
    primary loses to a clean fallback and a high-confidence one does not.
    """
    if candidate.confidence is not None and current.confidence is not None:
        return candidate.confidence > current.confidence + 0.02
    if current.confidence is not None and current.confidence < FLOOR:
        return True
    return False


def transcribe(clip, sirocco, jais, floor: float = FLOOR, mode: str = "auto") -> Decision:
    """mode: auto (primary, fall back when weak), compare (run both), sirocco, jais."""
    tried = []

    if mode == "jais":
        only = _run("jais", jais, clip, tried)
        if _usable(only):
            return Decision("jais", only.text, only.confidence, "forced: jais was asked for by name",
                            tried, False, only.seconds, only.language)
        return Decision("jais", "", None, "forced: jais was asked for and did not answer", tried, False, 0.0)

    primary = _run("sirocco", sirocco, clip, tried)
    if mode == "sirocco":
        if _usable(primary):
            return Decision("sirocco", primary.text, primary.confidence, "forced: sirocco was asked for by name",
                            tried, False, primary.seconds, primary.language)
        return Decision("sirocco", "", None, "forced: sirocco was asked for and did not answer", tried, False, 0.0)

    if mode == "compare":
        other = _run("jais", jais, clip, tried)
        if _usable(primary) and _usable(other):
            if _beats(other, primary):
                return Decision("jais", other.text, other.confidence,
                                f"compare: jais {_pct(other.confidence)} beat sirocco {_pct(primary.confidence)}",
                                tried, False, primary.seconds + other.seconds, other.language)
            return Decision("sirocco", primary.text, primary.confidence,
                            f"compare: sirocco {_pct(primary.confidence)} held against jais {_pct(other.confidence)}",
                            tried, False, primary.seconds + other.seconds, primary.language)
        if _usable(primary):
            return Decision("sirocco", primary.text, primary.confidence, "compare: only sirocco answered",
                            tried, False, primary.seconds, primary.language)
        if _usable(other):
            return Decision("jais", other.text, other.confidence, "compare: only jais answered",
                            tried, False, other.seconds, other.language)
        return Decision("sirocco", "", None, "compare: neither model produced text", tried, False, 0.0)

    # auto
    if not _usable(primary):
        other = _run("jais", jais, clip, tried)
        if _usable(other):
            return Decision("jais", other.text, other.confidence,
                            "sirocco gave no usable text, so jais answered",
                            tried, True, other.seconds, other.language)
        return Decision("sirocco", "", None, "neither model produced text", tried, False, 0.0)

    if primary.confidence is None or primary.confidence >= floor:
        why = (
            f"sirocco, no confidence reported, used as primary"
            if primary.confidence is None
            else f"sirocco at {_pct(primary.confidence)}, at or above the {_pct(floor)} floor"
        )
        return Decision("sirocco", primary.text, primary.confidence, why, tried, False,
                        primary.seconds, primary.language)

    other = _run("jais", jais, clip, tried)
    if _usable(other) and _beats(other, primary):
        return Decision("jais", other.text, other.confidence,
                        f"sirocco at {_pct(primary.confidence)} was under the {_pct(floor)} floor, "
                        f"jais at {_pct(other.confidence)} answered instead",
                        tried, True, primary.seconds + other.seconds, other.language)
    if _usable(other):
        return Decision("sirocco", primary.text, primary.confidence,
                        f"sirocco at {_pct(primary.confidence)} was under the floor but jais "
                        f"({_pct(other.confidence)}) did not beat it",
                        tried, True, primary.seconds + other.seconds, primary.language)
    return Decision("sirocco", primary.text, primary.confidence,
                    f"sirocco at {_pct(primary.confidence)} was under the floor and jais was not available",
                    tried, True, primary.seconds, primary.language)


def _pct(value) -> str:
    return "n/a" if value is None else f"{value * 100:.1f}%"
