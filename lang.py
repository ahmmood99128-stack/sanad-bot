"""كشف اللغة: مصري / فصحى / إنجليزي، وتطبيع النص العربي للبحث في قاعدة المعرفة."""
from __future__ import annotations

import re

ARABIC_CHARS = re.compile(r"[\u0600-\u06FF]")
LATIN_CHARS = re.compile(r"[A-Za-z]")
TASHKEEL = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED]")

# كلمات بتفرق بين العامية المصرية والفصحى
EGYPTIAN_MARKERS = {
    "ايه", "ازاي", "عايز", "عاوز", "عايزة", "مش", "كده", "كدا", "بقى", "دلوقتي",
    "خالص", "حاجه", "حاجة", "فين", "ليه", "بتاع", "بتاعة", "عشان", "كمان", "ده",
    "دي", "دول", "احنا", "انت", "انا", "مفيش", "لسه", "برضه", "شويه", "شوية",
    "اوي", "قوي", "جامد", "مخنوق", "زهقان", "تعبان", "نفسي", "حاسس", "حاسة",
    "كتير", "ممكن", "ياريت", "طب", "خلاص", "ماشي", "تمام", "بجد", "خلي",
    "هقدر", "مش قادر", "مش قادرة", "بحس", "بقالي", "علشان", "بتعمل", "بتعملي",
    "هعمل", "هروح", "عندي", "معايا", "ليا", "دلوقت", "النهارده", "امبارح",
}

MSA_MARKERS = {
    "ليس", "ليست", "كيف", "ماذا", "لماذا", "اريد", "هذا", "هذه", "هؤلاء",
    "نحن", "سوف", "الذي", "التي", "هل", "نعم", "ايضا", "لكن", "حيث", "عندما",
    "بسبب", "اعتقد", "اشعر", "يمكنني", "استطيع", "بالتاكيد", "انني", "لدى",
    "اشعر بانني", "ارغب", "افضل", "ينبغي", "بشكل", "جدا", "ربما", "فيما",
}


def strip_tashkeel(text: str) -> str:
    return TASHKEEL.sub("", text)


def normalize_arabic(text: str) -> str:
    """تطبيع للحروف عشان البحث ما يفرقش بين أ/ا و ى/ي و ة/ه."""
    text = strip_tashkeel(text)
    text = re.sub("[إأآٱ]", "ا", text)
    text = text.replace("ى", "ي").replace("ئ", "ي").replace("ؤ", "و")
    text = text.replace("ة", "ه")
    text = re.sub(r"[^\w\s\u0600-\u06FF]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip().lower()


_NORMALIZED_EG = {normalize_arabic(w) for w in EGYPTIAN_MARKERS}
_NORMALIZED_MSA = {normalize_arabic(w) for w in MSA_MARKERS}


def detect_lang(text: str, default: str = "ar-eg") -> str:
    """يرجع ar-eg أو ar أو en."""
    if not text:
        return default
    arabic = len(ARABIC_CHARS.findall(text))
    latin = len(LATIN_CHARS.findall(text))
    if latin > arabic:
        return "en"
    if arabic == 0:
        return default

    words = set(normalize_arabic(text).split())
    eg_hits = len(words & _NORMALIZED_EG)
    msa_hits = len(words & _NORMALIZED_MSA)
    if eg_hits > msa_hits:
        return "ar-eg"
    if msa_hits > eg_hits:
        return "ar"
    return "ar-eg"


def lang_family(lang: str) -> str:
    """ar-eg و ar بيرجعوا ar، وأي حاجة تانية en."""
    return "ar" if (lang or "").startswith("ar") else "en"
