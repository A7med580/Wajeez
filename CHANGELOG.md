# Changelog

## 0.1.0 — 2026-12-31

First release. Offline only: no model, no key, no network.

- `wajeez` compiles messy Arabic (Egyptian or MSA) or rough English into one prompt with a role, task, constraints, output format and success criteria.
- Deterministic compression: tashkeel, greetings, politeness, thanks, hedging, filler, repeated words and near-duplicate sentences. Deletes only, never invents.
- A shipped glossary of 298 Egyptian Arabic tech terms mapped to the English term, applied as a data-driven replacement pass that handles the definite article and plural endings. Additions are stored locally and merged over the shipped file.
- Three prompt shapes (mixed, Arabic, English) and three structure levels, chosen by measuring the result: if the structure costs more tokens than it removes, sections are dropped and the tool says so.
- Token counts before and after, with the method named and every estimate labelled approximate. `wajeez[exact]` adds `tiktoken`.
- A dated model routing table as editable data: coding, long document, quick chat, vision, Arabic-heavy, cheap bulk, each with a reason and alternates, plus a local override.
- A private, local-only tier: prompt library, trusted model table, glossary additions and run history in `~/.config/wajeez/`.
- Command line (`wajeez`) and an importable API (`compile_prompt`).
- 103 tests that pass with no keys and no network.
- A browser build of the same engine in `web/`, with a conformance test that compares its output with the Python engine case by case.
- A landing page and a mobile-first app: labelled prompt fields, token counts before and after, the recommended model with its reason, and a copy button.
- Installable as a web app: manifest, icons, standalone display, and a service worker that caches the shell so it opens with no network.
- IBM Plex Sans Arabic and IBM Plex Mono ship inside `web/fonts/`, so the page makes no outside requests.
