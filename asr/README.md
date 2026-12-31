# Two speech models on one free Studio

Sirocco-ASR-v1 is the primary, Jais-ASR the fallback. This folder holds the
routing and the numbers behind it. Nothing here runs yet: the router is written
and tested against fakes, and the live server still answers with Sirocco alone.

## Can both models be resident at once?

No, not in their published 16-bit weights. The free CPU Studio has about 15 GB
usable, and the two models alone come to 15.7 GB before Python, torch, the audio
buffers or the page server.

| what | weights on disk | resident RAM | fits beside Sirocco? |
| --- | --- | --- | --- |
| Sirocco-ASR-v1, 2.1B, bf16 | 4.3 GB | ~4.3 GB + activations | this is the baseline |
| Jais-ASR, 6B, bf16 | 11.44 GB | ~12.4 GB peak | no: 4.3 + 12.4 = 16.7 GB |
| Jais-ASR 8-bit GGUF (Q8_0) | 6.71 GB | ~7.55 GiB peak | yes, but only ~2 GB of headroom |
| Jais-ASR 4-bit Medium GGUF (Q4_K_M) | 3.71 GB | ~5.03 GiB peak | yes, ~4.5 GB of headroom |
| Python + torch + the server | — | ~1.0 GB | always there |

What the live box holds right now: Sirocco 4.3 GB, torch and the server about
1 GB, so roughly 5.5 GB of 15 is in use and about 9.5 GB is free. Jais in bf16
does not go in that hole. Jais in 4-bit does, with room to spare.

The 4-bit cost in accuracy is small: 22.99% WER against 22.85% for the bf16
weights on the six-set Arabic average, which is 0.14 of a point. The 8-bit
weights match bf16 almost exactly (22.83%) if the extra memory is ever there.

## Why not load one at a time

Swapping models per request would mean re-reading 4.3 GB or 11.4 GB from disk on
every fallback, which is 20 to 90 seconds of waiting on this box. That is worse
than the answer being slightly wrong, so the fallback has to be resident.

## How Jais runs on a CPU box

The published route is the IFM fork of llama.cpp with their patch, built for CPU:

```bash
git clone -b model/K2Horizon https://github.com/MBZUAI-IFM/llama.cpp.git
cd llama.cpp && git checkout 35999d101cf2233fc54f09c3c8d599da7303ce02
hf download IFM/Jais-ASR-GGUF llama.cpp-jais-asr.patch --local-dir .
git apply llama.cpp-jais-asr.patch
cmake -B build && cmake --build build -j          # no GPU flag: CPU build
hf download IFM/Jais-ASR-GGUF Jais-ASR-Q4_K_M.gguf mmproj-Jais-ASR-Q6_K.gguf --local-dir .
./build/bin/llama-server -m Jais-ASR-Q4_K_M.gguf --mmproj mmproj-Jais-ASR-Q6_K.gguf --port 8080
```

Disk: 3.71 GB of weights plus about 1 GB of build. The compile is the slow part,
ten to fifteen minutes on four cores, once.

## Wiring it into the live server

The server keeps its Sirocco pipeline exactly as it is and gains one call:

```python
from router import transcribe
from backends import SiroccoBackend, JaisBackend

sirocco = SiroccoBackend()            # already loaded today
jais = JaisBackend("http://127.0.0.1:8080")

decision = transcribe(clip_path, sirocco, jais)
return decision.as_dict()
```

The response carries `model`, `text`, `confidence`, `why`, `tried`, `fallback`
and `seconds`, so the page can print which model answered and the sentence that
explains it without guessing. `mode` can be `auto` (default), `compare` (run
both and keep the better one), or a forced `sirocco` / `jais`.

The floor is 0.80. Below it the fallback runs. A confident Sirocco answer never
wakes Jais, which matters because Jais on this CPU is the slow one: expect 15 to
30 seconds for a fifteen-second clip, against about 10 for Sirocco.

## Tests

`python3 -m unittest test_router` in this folder. Twelve cases, no model files
needed: confident primary, weak primary with a better fallback, weak primary
with a worse fallback, fallback with no confidence on either side, either model
missing, a refusal, both missing, compare mode, forced modes, and the JSON shape.
