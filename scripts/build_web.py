"""Generate the browser data file and the conformance fixtures.

The Python package is the single source of truth: the web engine reads the same
patterns, glossary and model table, generated from here. Run after changing any
of them:

    python scripts/build_web.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from wajeez import glossary, patterns, routing  # noqa: E402
from wajeez.text import EGYPTIAN_MARKERS, MSA_MARKERS  # noqa: E402
from wajeez.core import compile_prompt  # noqa: E402
from wajeez.render import FORMAT_LABELS, LABELS  # noqa: E402

WEB = ROOT / "web"
FIXTURES = ROOT / "tests" / "fixtures"


def _regexes(items):
    return [[pattern.pattern, value] for pattern, value in items]


def payload() -> dict:
    return {
        "lists": {
            "greetings": list(patterns.GREETINGS),
            "polite": list(patterns.POLITE),
            "thanks": list(patterns.THANKS),
            "filler": list(patterns.FILLER),
            "wish": list(patterns.WISH),
            "weak": list(patterns.WEAK),
            "short": list(patterns.SHORT_MARKERS),
            "long": list(patterns.LONG_MARKERS),
            "stack": list(patterns.STACK),
            "egyptian": list(EGYPTIAN_MARKERS),
            "msa": list(MSA_MARKERS),
        },
        "regex": {
            "wordLimit": patterns.WORD_LIMIT.pattern,
            "pageLimit": patterns.PAGE_LIMIT.pattern,
            "pageLimitRev": patterns.PAGE_LIMIT_REV.pattern,
            "prohibitions": [pattern.pattern for pattern in patterns.PROHIBITIONS],
            "entities": [pattern.pattern for pattern in patterns.ENTITY_PATTERNS],
            "langOut": _regexes(patterns.LANG_OUT),
            "tone": _regexes(patterns.TONE),
            "audience": _regexes(patterns.AUDIENCE),
            "formats": _regexes(patterns.FORMATS),
        },
        "prohibitionFixes": dict(patterns.PROHIBITION_FIXES),
        "taskKeywords": {key: list(value) for key, value in patterns.TASK_KEYWORDS.items()},
        "role": patterns.ROLE,
        "success": patterns.SUCCESS,
        "formatLabels": FORMAT_LABELS,
        "labels": LABELS,
        "glossary": glossary.terms(),
        "models": routing.load_table(with_local=False),
    }


CASES = [
    ("ar_excel", "بص يا معلم انا عندي مشروع صغير كده عبارة عن سكربت بايثون بيقرا شيت اكسيل فيه بيانات العملاء وانا عايزه ينضف البيانات دي يعني يشيل المسافات الزيادة ويرتب الارقام ويشيل التكرار وبعدين يطلعلي تقرير بسيط بالعربي بس مش عايزه يطول اوي يعني صفحة واحدة كفاية وكمان لو فيه ايميل غلط يقولي عليه وبلاش تستخدم مكتبات كتير عشان مش عايز اعقد الدنيا ولو سمحت متكتبش شرح زيادة انا عايز الكود بس وشكرا", "mixed"),
    ("ar_post", "بص يا احمد انا دلوقتي عايزك تساعدني في حاجة، انا عايز اعمل بوست على لينكد ان عن المكتبة اللي انا عملتها، المكتبة دي مكتبة بايثون انا اللي عملتها بنفسي يعني، وعايز البوست يبقى بالانجليزي، ويكون قصير يعني مش طويل اوي، يعني حوالي 150 كلمة كده، ومش عايزه يبقى فيه مبالغة ولا كلام كبير، عايزه يتكلم عن ان المكتبة دي بتسهل شغل الناس، والكلام يبقى بسيط ومفهوم، وميكونش فيه اخطاء انجليزي، ولو سمحت اكتبه بشكل احترافي شيك كده ينفع انشره على طول، وشكرا ليك يا صاحبي", "mixed"),
    ("ar_glossary", "اعمل ديبلويمنت للايجينتس على السيرفر وغير الفيرجن في الباكدج", "mixed"),
    ("ar_shape", "اكتب لي رسالة قصيرة للعميل بالعربي عن الفاتورة", "ar"),
    ("en_messy", "hey so basically i was wondering if you could maybe help me write a python script that reads an excel file with customer data and cleans it up, like remove extra spaces, fix the numbers, remove duplicates, and then also give me a short report about it in english, one page max, and please don't use too many libraries, and honestly just give me the code, thanks so much", "mixed"),
    ("en_short", "write a python script that cleans an excel sheet", "mixed"),
    ("ar_short", "اكتب سكربت بايثون", "mixed"),
    ("ar_json", "حلل البيانات دي ورجع النتيجة json في جدول", "mixed"),
    ("ar_prohibition", "بلاش تستخدم مكتبات كتير ولو سمحت متكتبش شرح زيادة", "mixed"),
    ("en_vision", "look at this screenshot of my dashboard and tell me what is wrong with the layout", "mixed"),
    ("ar_longdoc", "لخص المستند الطويل ده في صفحتين", "mixed"),
    ("ar_plan", "اعمل خطة لمشروع لمدة شهر", "mixed"),
]


def fixtures() -> dict:
    out = {}
    for name, text, shape in CASES:
        result = compile_prompt(text, shape=shape, keep_history=False)
        out[name] = {
            "input": text,
            "shape": shape,
            "prompt": result.prompt,
            "before": result.before.tokens,
            "after": result.after.tokens,
            "level": result.level,
            "taskType": result.analysis.task_type,
            "language": result.analysis.language,
            "dialect": result.analysis.dialect,
            "category": result.recommendation.category,
            "model": result.recommendation.model,
            "glossary": [[a, b] for a, b in result.glossary_swaps],
        }
    return out


def main() -> int:
    data = payload()
    WEB.mkdir(parents=True, exist_ok=True)
    body = json.dumps(data, ensure_ascii=False, indent=1)
    (WEB / "data.js").write_text(
        "// Generated by scripts/build_web.py from the Python package. Do not edit by hand.\n"
        "export const DATA = " + body + ";\n",
        encoding="utf-8",
    )
    FIXTURES.mkdir(parents=True, exist_ok=True)
    (FIXTURES / "conformance.json").write_text(
        json.dumps(fixtures(), ensure_ascii=False, indent=1), encoding="utf-8"
    )
    print(f"wrote web/data.js ({len(body)} bytes) and tests/fixtures/conformance.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
