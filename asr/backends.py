"""Two ways to reach a speech model. Nothing here imports a heavy library at
module load: the box is small and the router must still answer if one model is
missing."""

import json
import time
import urllib.request

from router import Result


class SiroccoBackend:
    """Sirocco-ASR-v1 through transformers, the way the live server already runs it."""

    def __init__(self, model_id="ai71/Sirocco-ASR-v1", dtype="float16"):
        self.model_id = model_id
        self.dtype = dtype
        self._pipe = None
        self._broken = None

    def available(self) -> bool:
        if self._broken:
            return False
        if self._pipe is not None:
            return True
        try:
            import torch
            from transformers import pipeline

            torch_dtype = getattr(torch, self.dtype)
            self._pipe = pipeline(
                "automatic-speech-recognition",
                model=self.model_id,
                torch_dtype=torch_dtype,
                device=-1,
            )
            return True
        except Exception as exc:  # noqa: BLE001 - report, do not crash the page
            self._broken = f"{type(exc).__name__}: {exc}"
            return False

    def why_unavailable(self):
        return self._broken

    def transcribe(self, clip_path) -> Result:
        started = time.time()
        try:
            out = self._pipe(clip_path, return_timestamps=False)
        except Exception as exc:  # noqa: BLE001
            return Result("sirocco", error=f"{type(exc).__name__}: {exc}", seconds=time.time() - started)
        text = (out.get("text") or "").strip()
        score = out.get("score")
        if score is None:
            score = out.get("confidence")
        return Result("sirocco", text=text, confidence=score, seconds=time.time() - started)


class JaisBackend:
    """Jais-ASR through llama-server, which speaks the OpenAI transcription shape.

    llama-server does not always return a confidence, so it stays None and the
    router falls back to "a clean answer beats a weak primary"."""

    def __init__(self, base_url="http://127.0.0.1:8080", language="EG", timeout=180):
        self.base_url = base_url.rstrip("/")
        self.language = language
        self.timeout = timeout
        self._checked = None

    def available(self) -> bool:
        if self._checked is not None:
            return self._checked
        try:
            with urllib.request.urlopen(f"{self.base_url}/health", timeout=3) as resp:
                self._checked = resp.status == 200
        except Exception:  # noqa: BLE001
            self._checked = False
        return self._checked

    def transcribe(self, clip_path) -> Result:
        started = time.time()
        try:
            body, content_type = _multipart(clip_path, {"language": self.language})
            req = urllib.request.Request(
                f"{self.base_url}/v1/audio/transcriptions",
                data=body,
                headers={"Content-Type": content_type},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
        except Exception as exc:  # noqa: BLE001
            return Result("jais", error=f"{type(exc).__name__}: {exc}", seconds=time.time() - started)
        text = (payload.get("text") or "").strip()
        refused = "[IFM-NoTranscript]" in text or bool(payload.get("refused"))
        if refused:
            text = ""
        return Result(
            "jais",
            text=text,
            confidence=_confidence(payload),
            seconds=time.time() - started,
            language=payload.get("language"),
            refused=refused,
        )


def _confidence(payload):
    for key in ("confidence", "score", "avg_logprob"):
        value = payload.get(key)
        if isinstance(value, (int, float)):
            return float(value)
    segments = payload.get("segments") or []
    scores = [s.get("avg_logprob") for s in segments if isinstance(s, dict) and s.get("avg_logprob") is not None]
    if scores:
        import math

        return math.exp(sum(scores) / len(scores))
    return None


def _multipart(clip_path, fields):
    import mimetypes
    import os
    import uuid

    boundary = uuid.uuid4().hex
    parts = []
    for name, value in fields.items():
        parts.append(
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"{name}\"\r\n\r\n{value}\r\n".encode()
        )
    name = os.path.basename(clip_path)
    ctype = mimetypes.guess_type(name)[0] or "application/octet-stream"
    with open(clip_path, "rb") as handle:
        data = handle.read()
    parts.append(
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{name}\"\r\n"
        f"Content-Type: {ctype}\r\n\r\n".encode()
        + data
        + b"\r\n"
    )
    parts.append(f"--{boundary}--\r\n".encode())
    return b"".join(parts), f"multipart/form-data; boundary={boundary}"
