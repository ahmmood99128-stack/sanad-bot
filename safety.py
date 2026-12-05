"""فحص الأمان: إشارات الخطر، والتنبيه إن البوت مش بديل عن متخصص."""
from __future__ import annotations

import re

from lang import normalize_arabic

# عبارات الخطر. بنستخدم عبارات مش كلمات مفردة عشان نتجنب الإنذارات الكاذبة
# (مثلاً "أموت من الضحك" مش خطر).
_CRISIS_PATTERNS_AR = [
    r"عايز(ة)?\s*(ا)?موت",
    r"نفسي\s*(ا)?موت",
    r"اتمني\s*(ا)?موت",
    r"مش\s*عايز(ة)?\s*اعيش",
    r"مش\s*عايز(ة)?\s*اكمل",
    r"ه(ا)?نهي\s*حياتي",
    r"ه(ا)?قتل\s*نفسي",
    r"اقتل\s*نفسي",
    r"(ا)?جرح\s*نفسي",
    r"ب(ا)?ذي\s*نفسي",
    r"افكر\s*في\s*(ال)?انتحار",
    r"(ال)?انتحار",
    r"مش\s*فيه\s*(اي)?\s*فايدة\s*من\s*حياتي",
    r"مفيش\s*فايدة\s*من\s*حياتي",
    r"مش\s*عايز\s*اتكلم\s*مع\s*حد",
]

_CRISIS_PATTERNS_EN = [
    r"suicid",
    r"kill\s+myself",
    r"end\s+my\s+life",
    r"want\s+to\s+die",
    r"don'?t\s+want\s+to\s+live",
    r"self[\s-]?harm",
    r"hurt\s+myself",
    r"cut\s+myself",
    r"better\s+off\s+dead",
    r"no\s+reason\s+to\s+live",
]

_AR_COMPILED = [re.compile(p) for p in _CRISIS_PATTERNS_AR]
_EN_COMPILED = [re.compile(p, re.IGNORECASE) for p in _CRISIS_PATTERNS_EN]


def is_crisis(text: str) -> bool:
    """بيرجع True لو النص فيه إشارة خطر مباشرة."""
    if not text:
        return False
    norm = normalize_arabic(text)
    for pat in _AR_COMPILED:
        if pat.search(norm):
            return True
    for pat in _EN_COMPILED:
        if pat.search(text):
            return True
    return False


DISCLAIMER_AR = "أنا دعم نفسي، مش بديل عن دكتور أو أخصائي نفسي."
DISCLAIMER_EN = "I'm a support bot, not a substitute for a doctor or therapist."


def crisis_message(lang_family: str, lines_ar: str, lines_en: str) -> str:
    if lang_family == "ar":
        return (
            "اللي كتبته مهم، وأنا مش هعديه كأنه كلام عادي.\n\n"
            "لو في أي فكرة إنك تأذي نفسك، كلم حد متخصص دلوقتي مش بكرة:\n"
            f"{lines_ar}\n\n"
            "ولو تقدر، خلي حد قريب منك معاك في المكان ده.\n\n"
            "أنا هنا أسمعك، بس محتاج حد بشري معاك في اللحظة دي."
        )
    return (
        "What you wrote matters, and I'm not going to treat it as small talk.\n\n"
        "If you're having thoughts of hurting yourself, call someone trained right now, not tomorrow:\n"
        f"{lines_en}\n\n"
        "If you can, have someone close to you stay with you.\n\n"
        "I'm here to listen, but you need a human with you in this moment."
    )
