"""Run the engine from Python. No key, no network, no configuration.

    python examples/quickstart.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from wajeez import compile_prompt  # noqa: E402

messy = (
    "بص يا معلم انا عندي مشروع صغير كده عبارة عن سكربت بايثون بيقرا شيت اكسيل "
    "فيه بيانات العملاء وانا عايزه ينضف البيانات دي يعني يشيل المسافات الزيادة "
    "ويرتب الارقام ويشيل التكرار وبعدين يطلعلي تقرير بسيط بالعربي بس مش عايزه يطول "
    "اوي يعني صفحة واحدة كفاية ولو سمحت متكتبش شرح زيادة انا عايز الكود بس وشكرا"
)

result = compile_prompt(messy, keep_history=False)

print(result.prompt)
print()
print(f"before {result.before.tokens} -> after {result.after.tokens} tokens ({result.saved_percent}%)")
print(f"recommended model: {result.recommendation.model} ({result.recommendation.provider})")
print(f"why: {result.recommendation.why}")
print()
print("glossary swaps:", ", ".join(f"{a} -> {b}" for a, b in result.glossary_swaps) or "none")
