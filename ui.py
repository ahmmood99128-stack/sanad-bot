"""كل النصوص اللي بتظهر للمستخدم في مكان واحد."""
from __future__ import annotations

STRINGS: dict[str, dict[str, str]] = {
    "welcome": {
        "ar": (
            "أهلاً 👋 أنا سند، بوت دعم نفسي.\n\n"
            "أقدر أسمعك وأرد عليك، وأقدر أعمل تقرير عن حالتك من 10 أسئلة قصيرة.\n"
            "بتكلم مصري وفصحى وإنجليزي، وبتكلم بصوت كمان.\n\n"
            "<i>أنا دعم نفسي، مش بديل عن دكتور أو أخصائي نفسي.</i>"
        ),
        "en": (
            "Hi 👋 I'm Sanad, a psychological support bot.\n\n"
            "I can listen and reply, and I can build a report about where you are from 10 short questions.\n"
            "I speak Egyptian Arabic, formal Arabic and English, and I can talk out loud too.\n\n"
            "<i>I'm a support bot, not a substitute for a doctor or therapist.</i>"
        ),
    },
    "btn_assess": {"ar": "📝 ابدأ التقييم", "en": "📝 Start assessment"},
    "btn_talk": {"ar": "💬 اتكلم معايا", "en": "💬 Talk to me"},
    "btn_lang": {"ar": "🌐 اللغة", "en": "🌐 Language"},
    "btn_report": {"ar": "📄 تقريري", "en": "📄 My report"},
    "btn_back": {"ar": "⬅️ رجوع", "en": "⬅️ Back"},
    "btn_voice": {"ar": "🎧 اسمع التقرير", "en": "🎧 Hear the report"},
    "btn_again": {"ar": "🔄 تقييم جديد", "en": "🔄 New assessment"},
    "assess_intro": {
        "ar": "هسألك 10 أسئلة، كل سؤال 4 اختيارات. جاوب باللي أقرب لك فعلًا، مش باللي المفروض. مفيش إجابة غلط.",
        "en": "Ten questions, four options each. Answer with what's actually true, not what should be. There are no wrong answers.",
    },
    "progress": {"ar": "سؤال {i} من {n}", "en": "Question {i} of {n}"},
    "talk_hint": {
        "ar": "اكتبلي اللي في بالك وأنا هسمعك. لو عايز تقرير منظم، اضغط «ابدأ التقييم».",
        "en": "Type what's on your mind and I'll listen. For a structured report, tap Start assessment.",
    },
    "lang_menu": {"ar": "اختار لغة الكلام:", "en": "Pick your language:"},
    "lang_set": {"ar": "تمام، هكلمك بالمصري.", "en": "Done, I'll talk to you in English."},
    "lang_set_fusha": {"ar": "تمام، هكلمك بالفصحى.", "en": "Done, I'll talk to you in English."},
    "report_ready": {"ar": "تقريرك جاهز 👇", "en": "Your report is ready 👇"},
    "voice_generating": {"ar": "بجهّز الصوت…", "en": "Preparing the audio…"},
    "voice_failed": {
        "ar": "مقدرتش أطلّع الصوت دلوقتي. التقرير النصي فوق، وجرّب زرار الصوت تاني بعد شوية.",
        "en": "I couldn't generate the audio right now. The text report is above, try the button again shortly.",
    },
    "voice_no_report": {
        "ar": "معنديش تقرير ليك لسه. اعمل التقييم الأول (10 أسئلة) وأنا أعملك تقرير وأقراه لك.",
        "en": "I don't have a report for you yet. Do the assessment first and I'll build one and read it out.",
    },
    "no_report": {
        "ar": "معنديش تقرير ليك لسه. اضغط «ابدأ التقييم».",
        "en": "No report yet. Tap Start assessment.",
    },
    "reset_done": {
        "ar": "مسحت التقييم والكلام القديم. نقدر نبدأ من جديد.",
        "en": "I cleared your assessment and history. We can start fresh.",
    },
    "cancelled": {"ar": "وقفنا التقييم. أي وقت تحب نكمل، اضغط «ابدأ التقييم».", "en": "Assessment stopped. Tap Start assessment whenever you want."},
    "help": {
        "ar": (
            "/start — البداية\n"
            "/report — تقريرك وتسمعه صوت\n"
            "/lang — تغيير اللغة\n"
            "/reset — مسح بياناتك والبداية من جديد\n\n"
            "أقدر أرد على رسايل صوتية كمان، مش نص بس."
        ),
        "en": (
            "/start — start\n"
            "/report — your report, plus audio\n"
            "/lang — change language\n"
            "/reset — clear your data and start over\n\n"
            "I can answer voice messages too, not just text."
        ),
    },
    "voice_need_key": {
        "ar": "مش قادر أسمع الرسايل الصوتية دلوقتي (إعداد الصوت مش مكتمل). اكتبلي اللي في بالك وأنا هرد.",
        "en": "I can't process voice messages right now. Type what's on your mind and I'll reply.",
    },
    "generic_error": {
        "ar": "حصلت مشكلة عندي. جرّب تاني بعد لحظة.",
        "en": "Something went wrong on my side. Try again in a moment.",
    },
    "fallback_prefix": {
        "ar": "أنا شغال دلوقتي بالوضع الأساسي (من غير موديل لغوي)، فهرد عليك من قاعدة المعرفة اللي عندي:",
        "en": "I'm running in basic mode right now (no language model), so here's what I have on this:",
    },
    "fallback_suffix": {
        "ar": "لو عايز رد أذكى على كلامك، لازم مفتاح Gemini يتحط في إعدادات البوت.",
        "en": "For a smarter reply, a Gemini key needs to be set in the bot's config.",
    },
    "fallback_no_hit": {
        "ar": "مفيش عندي مقطع مناسب لسؤالك ده في قاعدة المعرفة. جرّب تحكي أكتر عن اللي حاسس بيه.",
        "en": "I don't have a matching passage for that. Tell me a bit more about how you're feeling.",
    },
}


def t(key: str, family: str = "ar") -> str:
    entry = STRINGS.get(key, {})
    return entry.get(family) or entry.get("ar") or ""
