"""Pattern tables for Arabic (MSA and Egyptian) and rough English.

Everything here is data. If a phrase is not recognised, add it to a list; no
other file has to change.
"""

from __future__ import annotations

import re

_BOUND_LEFT = r"(?<![\w\u0600-\u06FF])"
_BOUND_RIGHT = r"(?![\w\u0600-\u06FF])"


def w(pattern: str):
    """Compile a phrase pattern so it can only match whole words."""
    return re.compile(_BOUND_LEFT + "(?:" + pattern + ")" + _BOUND_RIGHT, re.IGNORECASE)


def contains_word(text: str, phrase: str) -> bool:
    return bool(w(re.escape(phrase)).search(text or ""))

# ---------------------------------------------------------------- pleasantries

GREETINGS = (
    "بص", "اسمع", "شوف", "خلي بالك", "يا معلم", "يا باشا", "يا فندم", "يا صاحبي",
    "يا أستاذ", "يا استاذ", "السلام عليكم", "ازيك", "إزيك", "اهلا", "أهلا", "هاي",
    "hi", "hey", "hello", "yo", "good morning", "good evening",
)

POLITE = (
    "لو سمحت", "من فضلك", "لو تكرمت", "إذا سمحت", "اذا سمحت", "ياريت", "يا ريت",
    "please", "pls", "kindly", "if you could", "if possible", "would you mind",
    "i was wondering if you could", "i was wondering if", "i was wondering whether",
    "i was wondering", "i wonder if", "if you don't mind", "maybe you could",
    "do you think you could", "i'd appreciate it if",
)

THANKS = (
    "شكرا", "شكرًا", "شكرا ليك", "شكرا لك", "متشكر", "متشكر جدا", "تسلم", "جزاك الله خيرا", "جزاك الله خير",
    "يعطيك العافية", "thanks", "thanks so much", "thanks a lot", "thank you", "thank you so much",
    "thank you very much", "thx", "cheers", "appreciate it",
)

# Vague modifiers that add nothing to an instruction.
WEAK = (
    "صغير", "صغيرة", "بسيط", "بسيطة", "كبير", "كبيرة", "شوية",
    "حاجة", "حاجات", "أي حاجة", "اي حاجة", "معين", "معينة",
    "small", "little", "simple", "quick", "nice", "good", "big", "certain",
)

# Pure noise. Removed wherever they stand on their own.
FILLER = (
    "يعني", "كده", "بقى", "طب", "خلاص", "امم", "أمم", "اه", "أه", "اساسا",
    "أساسا", "في الحقيقة", "بصراحة", "عبارة عن", "دي", "دا", "ده", "دول", "هذا", "هذه",
    "فيه", "وبعدين", "بعدين", "وكمان", "كمان", "برضو", "برضه", "دلوقتي", "دلوقت", "now", "at the moment", "أنا عندي", "انا عندي", "انا عامل", "وانا", "وأنا", "أنا", "انا", "كدا", "زي ما قلت", "زي ما قلتلك",
    "basically", "actually", "literally", "honestly", "just", "very", "really",
    "then", "also", "and then", "as well", "like", "maybe", "perhaps",
    "pretty much", "a bit", "quite", "kind of", "sort of",
    "you know", "i mean", "kind of", "sort of", "anyway", "anyways",
)

# Wish markers. These are rewritten into the task, not deleted.
WISH = (
    "أنا عايز", "انا عايز", "أنا عاوز", "انا عاوز", "عايزك", "عاوزك", "عايز",
    "عاوز", "عايزه", "عاوزة", "عايزين", "أنا محتاج", "انا محتاج", "محتاجك", "محتاج", "أريد", "اريد",
    "أحتاج", "احتاج", "ممكن تعمل", "ممكن تعملي",
    "i want you to", "i need you to", "i'd like you to", "i would like you to",
    "i want", "i need", "help me", "can you", "could you", "would you",
)

# ---------------------------------------------------------------- constraints

WORD_LIMIT = re.compile(
    r"(\d{1,6})\s*(?:كلمة|كلمات|كلمه|words?|tokens?|توكن|توكينز)"
)
PAGE_LIMIT = re.compile(
    r"(\d{1,3}|واحدة|واحد|one|two|three|four|five)\s*(?:صفحة|صفحات|page|pages)"
)
PAGE_LIMIT_REV = re.compile(
    r"(?:صفحة|صفحات|pages?)\s*(\d{1,3}|واحدة|واحد|one|two|three|four|five)"
)
SHORT_MARKERS = (
    "قصير", "قصيرة", "مختصر", "مختصرة", "باختصار", "مش طويل", "ميطولش",
    "مش عايزه يطول", "مش عايز يطول", "مش يطول", "ميطولش", "ما يطولش", "مش طويل", "مش طويلة", "بلا رغي", "short", "brief", "concise",
    "keep it short", "not too long", "tldr",
)
LONG_MARKERS = ("مفصل", "بالتفصيل", "شرح كامل", "detailed", "in depth", "in-depth")

LANG_OUT = (
    (w(r"بالعربي|بالعربية|باللغة العربية|عربي|in arabic|arabic"), "ar"),
    (w(r"بالانجليزي|بالانجليزية|باللغة الإنجليزية|in english|english"), "en"),
)

TONE = (
    (w(r"رسمي|بشكل رسمي|formal|professional tone"), ("ar", "رسمي")),
    (w(r"ودي|ودود|بسيط وودود|casual|friendly tone"), ("ar", "ودي")),
    (w(r"تقني|technical"), ("ar", "تقني")),
)

AUDIENCE = (
    (w(r"للمبتدئين|للمبتدئ|for beginners|beginner"), ("ar", "للمبتدئين")),
    (w(r"للعملاء|for customers|for clients"), ("ar", "للعملاء")),
    (w(r"لطفل|لأطفال|for kids|for children"), ("ar", "للأطفال")),
)

FORMATS = (
    (w(r"json"), "json"),
    (w(r"markdown"), "markdown"),
    (w(r"yaml|yml"), "yaml"),
    (w(r"csv"), "csv"),
    (w(r"جدول|table"), "table"),
    (w(r"نقاط|bullet|bullets|bulleted"), "bullets"),
    (w(r"خطوات|steps|step by step"), "steps"),
    (w(r"قائمة|list"), "list"),
    (w(r"ايميل|إيميل|email|e-mail"), "email"),
    (w(r"سلايد|سلايدات|عرض تقديمي|slides|deck"), "slides"),
    (w(r"pdf"), "pdf"),
    (w(r"(?:ال)?كود بس|الكود فقط|code only|only code"), "code_only"),
    (w(r"تقرير|report"), "report"),
    (w(r"ملخص|summary"), "summary"),
)

STACK = (
    "python", "بايثون", "fastapi", "django", "flask", "react", "next.js", "node",
    "javascript", "typescript", "sql", "postgres", "supabase", "excel", "اكسل",
    "إكسل", "اكسيل", "إكسيل", "شيت", "google sheets", "telegram", "تليجرام", "whatsapp", "واتساب",
    "docker", "linux", "bash", "api", "openai", "gemini", "claude", "ollama",
)

# ---------------------------------------------------------------- prohibitions

# Common Egyptian verb phrases, turned into the thing to avoid.
PROHIBITION_FIXES = {
    "use too many libraries": "extra libraries",
    "too many libraries": "extra libraries",
    "want it complicated": "unnecessary complexity",
    "overcomplicate it": "unnecessary complexity",
    "اعقد الدنيا": "تعقيد",
    "أعقد الدنيا": "تعقيد",
    "يبقى مبالغة": "مبالغة",
    "مبالغة ولا كلام كبير": "مبالغة",
    "تستخدم مكتبات كتير": "مكتبات كتير",
}

STOP = r"(?=\s+(?:و|أو|ولو|عشان|لأن|لان|بسبب|and|because|so that)\s|\s+مت[\w\u0600-\u06FF]+ش(?=\s)|[.؛!?؟]|$)"

PROHIBITIONS = (
    re.compile(r"بلاش\s+(?:تستخدم|تعمل|تحط|تكتب|تضيف|تشرح|تحكي|تقول)\s+(.+?)" + STOP),
    re.compile(r"(?:^|\s)مت[\w\u0600-\u06FF]+ش\s+(.+?)" + STOP),
    re.compile(r"مش عايز[\w\u0600-\u06FF]*\s+(?:إنك\s+|انك\s+)?(.+?)" + STOP),
    re.compile(r"من غير\s+(.+?)" + STOP),
    re.compile(r"بدون\s+(.+?)" + STOP),
    re.compile(r"\b(?:don't|do not|dont|never|avoid|no)\s+(.+?)" + STOP, re.IGNORECASE),
    re.compile(r"\bwithout\s+(.+?)" + STOP, re.IGNORECASE),
)

# ---------------------------------------------------------------- task types

TASK_KEYWORDS = {
    "coding": (
        "كود", "سكربت", "برمجة", "برنامج", "بايثون", "دالة", "خطأ", "باج", "ديباج",
        "python", "script", "code", "function", "bug", "debug", "api", "app",
        "تطبيق", "refactor", "test", "تست", "sql", "react", "fastapi",
    ),
    "writing": (
        "اكتب", "أكتب", "مقال", "بوست", "رسالة", "ايميل", "إيميل", "محتوى",
        "كابشن", "سكريبت فيديو", "write", "essay", "post", "email", "article",
        "caption", "copy", "draft", "newsletter",
    ),
    "analysis": (
        "حلل", "تحليل", "احصائيات", "إحصائيات", "بيانات", "analyze", "analyse",
        "analysis", "insight", "compare", "قارن", "مقارنة",
    ),
    "summarise": (
        "لخص", "ملخص", "خلاصة", "summarize", "summarise", "summary", "tldr",
    ),
    "translation": (
        "ترجم", "ترجمة", "translate", "translation",
    ),
    "research": (
        "ابحث", "بحث", "دور على", "مصادر", "research", "sources", "find out",
        "investigate", "استقصاء",
    ),
    "planning": (
        "خطة", "خطط", "جدول زمني", "plan", "roadmap", "schedule", "steps to",
        "استراتيجية", "strategy",
    ),
    "data": (
        "اكسل", "إكسل", "اكسيل", "إكسيل", "شيت", "csv", "تنضيف", "نضف", "تنظيف", "excel", "sheet",
        "dataset", "clean", "dedupe", "تكرار",
    ),
}

ROLE = {
    "coding": {"ar": "مهندس برمجيات أول", "en": "a senior software engineer"},
    "writing": {"ar": "محرر محتوى تقني", "en": "an experienced editor"},
    "analysis": {"ar": "محلل بيانات", "en": "a data analyst"},
    "summarise": {"ar": "محلل معلومات", "en": "a research analyst"},
    "translation": {"ar": "مترجم محترف", "en": "a professional translator"},
    "research": {"ar": "باحث", "en": "a careful researcher"},
    "planning": {"ar": "مدير مشاريع", "en": "a project planner"},
    "data": {"ar": "مهندس بيانات", "en": "a data engineer"},
}

SUCCESS = {
    "coding": {
        "ar": "الكود يعمل من غير أخطاء على مدخلات حقيقية.",
        "en": "The code runs without errors on real input.",
    },
    "writing": {
        "ar": "النص يغطي كل نقطة مطلوبة ويلتزم بالشكل والطول.",
        "en": "The text covers every requested point and matches the format and length.",
    },
    "analysis": {
        "ar": "كل رقم أو استنتاج في التحليل له مصدر من البيانات المعطاة.",
        "en": "Every number and conclusion traces back to the given data.",
    },
    "summarise": {
        "ar": "الملخص يحفظ كل قرار ورقم واسم مهم.",
        "en": "The summary keeps every decision, number and name that matters.",
    },
    "translation": {
        "ar": "المعنى محفوظ بالكامل بدون إضافة أو حذف.",
        "en": "The meaning is preserved with nothing added or dropped.",
    },
    "research": {
        "ar": "كل ادعاء مسنود بمصدر يمكن فتحه.",
        "en": "Every claim is backed by a source that can be opened.",
    },
    "planning": {
        "ar": "الخطة فيها ترتيب وأوقات ومسؤول لكل خطوة.",
        "en": "The plan has an order, timings and an owner for each step.",
    },
    "data": {
        "ar": "كل صف غير صالح يظهر في التقرير مع سبب استبعاده.",
        "en": "Every invalid row appears in the report with the reason it was rejected.",
    },
    "other": {
        "ar": "الإجابة تغطي كل بند مذكور أعلاه.",
        "en": "The answer covers every item listed above.",
    },
}

ENTITY_PATTERNS = (
    re.compile(r"https?://\S+"),
    re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"),
    re.compile(r"[\w-]+\.(?:py|csv|xlsx?|json|md|txt|pdf|js|ts|html)"),
)
