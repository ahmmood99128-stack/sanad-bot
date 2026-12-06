"""إعدادات البوت. كل حاجة بتتقرأ من متغيرات البيئة عشان النشر يبقى سهل."""
from __future__ import annotations

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = Path(os.getenv("DATA_DIR") or BASE_DIR / "data")
KB_DIR = Path(os.getenv("KB_DIR") or BASE_DIR / "kb" / "docs")

BOT_TOKEN = (os.getenv("BOT_TOKEN") or "").strip()
GEMINI_API_KEY = (os.getenv("GEMINI_API_KEY") or "").strip()
# الموديلات بتتقفل للمستخدمين الجدد مع الوقت، ففيه موديل احتياطي تلقائي
GEMINI_MODEL = (os.getenv("GEMINI_MODEL") or "gemini-3.5-flash-lite").strip()
GEMINI_FALLBACK_MODEL = (os.getenv("GEMINI_FALLBACK_MODEL") or "gemini-flash-lite-latest").strip()
GEMINI_BASE = (os.getenv("GEMINI_BASE") or "https://generativelanguage.googleapis.com/v1beta").rstrip("/")

# آخر كام رسالة بنبعتها للموديل عشان يفضل فاكر سياق الكلام
MAX_HISTORY_TURNS = 12
# عدد المقاطع اللي بنسحبها من قاعدة المعرفة لكل رد
KB_TOP_K = 4

VOICE_BY_LANG = {
    "ar-eg": "ar-EG-SalmaNeural",
    "ar": "ar-EG-SalmaNeural",  # الفصحى بتتقرا بالمصري برضه مفهومة وطبيعية
    "en": "en-US-AriaNeural",
}

# أرقام الدعم النفسي في مصر (متحققة من مصادر رسمية وقت البناء)
CRISIS_LINES_AR = (
    "08008880700 (الأمانة العامة للصحة النفسية وعلاج الإدمان، مجاني، 24 ساعة)\n"
    "0220816831 (نفس الجهة، خط أرضي)\n"
    "16328 (خط الصحة النفسية وعلاج الإدمان)\n"
    "ولو في خطر على حياتك دلوقتي: الإسعاف 123"
)
CRISIS_LINES_EN = (
    "08008880700 (Egypt General Secretariat of Mental Health, free, 24/7)\n"
    "0220816831 (same service, landline)\n"
    "16328 (mental health and addiction line)\n"
    "If your life is in immediate danger: ambulance 123"
)


def gemini_enabled() -> bool:
    return bool(GEMINI_API_KEY)


def token_present() -> bool:
    return bool(BOT_TOKEN)
