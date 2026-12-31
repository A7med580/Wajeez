# wajeez

وجيز means brief. This is the tool I wanted every time I typed a paragraph of Egyptian Arabic into a model and got a generic answer back: it takes the way you actually write — Egyptian Arabic, MSA, or English you never cleaned up — and gives you back one prompt worth sending. The filler goes, the vague wish becomes a task with a role, constraints, an output format and success criteria, the Egyptian tech words become the English terms the industry actually uses, and you see the token count before and after next to the model worth using for that kind of work. It runs on your machine, offline, with no key, no account and nothing to configure.

## What is in it

| Module | What it does |
| --- | --- |
| `wajeez.compress` | Greetings, politeness, thanks, hedging, repeated words and near-duplicate sentences, removed and counted. It only deletes; it never invents |
| `wajeez.glossary` | 298 Egyptian Arabic tech terms mapped to the English term — `الديبلويمنت` to deployment, `الباكدج` to package — as an editable data file, with your own additions kept locally |
| `wajeez.analyze` | The task type, the role, the constraints (length, language, tone, audience, stack), the prohibitions, the output format, links and addresses |
| `wajeez.render` | The prompt itself, in three shapes and three levels, and it measures what it wrote: if the structure costs more than it saves it drops sections instead of padding |
| `wajeez.tokens` | A script-aware token estimate that works offline and labels every count approximate, or a real tokenizer if you install the extra |
| `wajeez.routing` | A dated model table with a reason for every pick, shipped as data you can edit, with a local override that wins |

Python 3.10 or newer. Standard library only. The `exact` extra adds `tiktoken` for real token counts.

## The browser version

`web/` is the product: one page that opens on a landing screen and hands straight over to the tool. Type or speak, get the prompt as labelled fields, the token count before and after, the model that fits with its reason, and a copy button. Dark, mobile first, Arabic default with an English switch, RTL handled.

It is an installable web app: a manifest, icons, standalone display, and a service worker that caches the shell, so after the first visit it opens with no network at all. No server, no key, no account, no cost.

Open `web/wajeez.html` (one self-contained file, no hosting needed), or serve the folder:

```bash
python -m http.server 8000 --directory web
```

`web/data.js` is generated from this package by `python scripts/build_web.py`, and `node web/test/conformance.mjs` fails if the two engines ever disagree.

## What it does with a real request

This is a voice note typed out, 174 tokens:

> بص يا معلم انا عندي مشروع صغير كده عبارة عن سكربت بايثون بيقرا شيت اكسيل فيه بيانات العملاء وانا عايزه ينضف البيانات دي يعني يشيل المسافات الزيادة ويرتب الارقام ويشيل التكرار وبعدين يطلعلي تقرير بسيط بالعربي بس مش عايزه يطول اوي يعني صفحة واحدة كفاية وكمان لو فيه ايميل غلط يقولي عليه وبلاش تستخدم مكتبات كتير عشان مش عايز اعقد الدنيا ولو سمحت متكتبش شرح زيادة انا عايز الكود بس وشكرا

```bash
wajeez "بص يا معلم انا عندي مشروع صغير كده عبارة عن سكربت بايثون ..."
```

That comes back as 149 tokens, 14.4% smaller, with the prompt below:

```
Role: a senior software engineer.
Task: مشروع script بايثون بيقرا sheet Excel بيانات العملاء ينضف البيانات يشيل المسافات الزيادة ويرتب الارقام ويشيل التكرار يطلعلي تقرير لو email غلط يقولي عليه.
Constraints: 1 صفحة كحد أقصى; الإخراج بالعربية; بدون مكتبات كتير; بدون شرح زيادة; بدون تعقيد.
Output: email, report.
Success: الكود يعمل من غير أخطاء على مدخلات حقيقية.
```

Five glossary swaps (`سكربت` to script, `شيت` to sheet, `اكسيل` to Excel, `ايميل` to email, `كود` to code), seventeen filler phrases removed, and the model it recommends for this one: GPT-6.3 Astra, because it is first on agentic coding, frontend and debugging in the December 2026 rankings.

The line that matters more than the count: the bigger saving is the wrong answer and the retry that a vague prompt causes. That is not counted, because it cannot be measured honestly, so the tool states it and shows the measured prompt saving next to it instead of inventing a number.

## From Python

```python
from wajeez import compile_prompt

result = compile_prompt("عايز اعمل ديبلويمنت للايجينتس على السيرفر وغير الفيرجن في الباكدج")

print(result.prompt)                 # Task: اعمل deployment agents على server وغير version في package.
print(result.before.tokens, result.after.tokens)
print(result.recommendation.model)   # Gemini 3.8 Flash, because the work itself is Arabic
```

`result` also carries `analysis` (task type, dialect, constraints, prohibitions, format), `glossary_swaps`, `notes`, and `saved_percent`.

## Shapes and levels

`--shape mixed` (the default) keeps your words and puts an English scaffold around them, because the scaffold is cheap and a model reads it cleanly. `--shape ar` gives an Arabic scaffold with no glossary swaps. `--shape en` is for requests you already wrote in English. None of them translate: with no model, the words stay as you wrote them, and the tool says so.

## The glossary is the part that is different

Every prompt helper can delete "please". None of them know that `الباكدج` means *package*, so the model guesses, asks a question, or answers the wrong thing.

```bash
wajeez glossary add "ديبلويمنت" "deployment"    # saved locally, survives upgrades
wajeez glossary                                 # list the 298 shipped terms
```

`wajeez/glossary.json` is plain data: `{"terms": {"عربي": "english"}}`. Your additions go to `~/.config/wajeez/glossary.json` and are merged over the shipped file.

## The model table

`wajeez/models.json` covers coding, long document, quick chat, vision, Arabic-heavy and cheap bulk work, with a pick, a reason, alternates, the date it was checked and the sources. Edit the file, or override one category in `~/.config/wajeez/models.json` without touching the package.

## Your own files

Nothing here ships with the package and nothing leaves the machine: your prompt library, your trusted model table, your glossary additions and a history of every run, all in `~/.config/wajeez/`. Point `WAJEEZ_HOME` somewhere else to keep a separate set.

## What it does not do

No translation, no audio, no network, no keys. The token count is an estimate unless you install `exact`. The compression is extractive, so on a long message that is dense with real requirements it saves only a few percent, and it says so rather than pretending. The glossary covers loanwords, not whole sentences.

## Tests

103 tests, no keys, no network, nothing to configure:

```bash
python -m unittest discover -s tests -t .
```

## Licence

MIT, Ahmed Mohamed Ahmed Ali.
