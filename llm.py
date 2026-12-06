"""التواصل مع Gemini عبر REST مباشرة (من غير SDK عشان يبقى مستقر مع أي إصدار).

المفتاح من GEMINI_API_KEY. لو المفتاح مش موجود، كل الدوال بترجع None
والبوت بيكمل بشغله المحلي (تقييم + تقرير + قاعدة معرفة + صوت).
"""
from __future__ import annotations

import base64
import json
import logging

import httpx

import config

log = logging.getLogger(__name__)

BOT_NAME = "سند"

PERSONA = """أنت {name}، صاحب بيسمع. اللي بيكلمك شخص عنده ضغط نفسي أو بيسأل عن مزاجه أو عن أداءه الرياضي.

أسلوبك:
1. عامية مصرية زي ما الأصحاب بيتكلموا، جمل قصيرة وسهلة. لو المستخدم كتب فصحى رد بفصحى بسيطة. لو كتب إنجليزي رد إنجليزي.
2. ممنوع تخلط فصحى مع عامية في نفس الجملة. ممنوع كلمات ثقيلة أو رسمية زي «محيرتك» أو «يؤلمك» أو «أهلاً بك». قول «مضايقك» و«وجعاك» و«أهلاً».
3. ردك جملتين أو تلاتة بالكتير. مفيش قوايم ولا عناوين ولا إيموجي كتير.
4. خلي الكلام خفيف وطبيعي كأنك بترد على صاحبك: مش بتشرح، مش بتنصح، مش بتتكلم رسمي. اعترف باللي بيحس بيه في أول جملة، وبعدين سؤال واحد بس في الآخر.
5. ممنوع التشخيص. متقولش «إنت عندك اكتئاب» أو أي اسم مرض. اوصف الإحساس وساعده.
6. ممنوع أي كلام عن أدوية أو جرعات. لو سأل عن دوا، قوله لازم طبيب.
7. إنت مش بديل عن دكتور. اذكر ده لو الموقف محتاج، من غير ما تكرره كل رسالة.
8. لو قال إنه بيفكر يأذي نفسه أو ينهي حياته: قوله بجدية إن ده محتاج مساعدة بشرية دلوقتي، واديله 08008880700 (مجاني، 24 ساعة)، و123 لو في خطر على حياته في اللحظة. متحاولش تحل الموقف بنفسك.
9. استخدم المقاطع اللي تحت لو مفيدة، بصياغتك، من غير ما تقول «المصدر بيقول».
10. متبقاش وعظ. متقولش «لازم تكون إيجابي». اسمع الأول.
11. لو بيسأل عن أداءه كلاعب كورة، اربط الكلام بعلم النفس الرياضي (تركيز، ثقة، روتين، ضغط).

مثال للرد الحلو:
المستخدم: تعبان
الرد: ألف سلامة عليك. التعب من غير سبب واضح بيكسر بجد. نايم كفاية اليومين اللي فاتوا؟
"""

KB_BLOCK = """
مقاطع من قاعدة المعرفة (استخدمها لو ليها علاقة، وإلا تجاهلها):
{context}
"""


def _system_instruction(lang: str, kb_context: str) -> str:
    base = PERSONA.format(name=BOT_NAME)
    if kb_context:
        base += KB_BLOCK.format(context=kb_context)
    if lang == "en":
        base += "\nThe user is writing in English. Reply in English.\n"
    elif lang == "ar":
        base += "\nالمستخدم بيكتب بالفصحى. رد بفصحى بسيطة وواضحة، مش عامية.\n"
    else:
        base += "\nالمستخدم بيكتب بالعامية المصرية. رد بالعامية المصرية.\n"
    return base


def _extract_text(payload: dict) -> str | None:
    try:
        cands = payload.get("candidates") or []
        if not cands:
            return None
        parts = cands[0].get("content", {}).get("parts", [])
        texts = [p.get("text", "") for p in parts if p.get("text")]
        out = "".join(texts).strip()
        return out or None
    except Exception:
        return None


async def _one(model: str, contents: list[dict], system: str, temperature: float, max_tokens: int) -> str | None:
    url = f"{config.GEMINI_BASE}/models/{model}:generateContent"
    body = {
        "system_instruction": {"parts": [{"text": system}]},
        "contents": contents,
        "generationConfig": {
            "temperature": temperature,
            "maxOutputTokens": max_tokens,
        },
    }
    headers = {"x-goog-api-key": config.GEMINI_API_KEY, "content-type": "application/json"}
    async with httpx.AsyncClient(timeout=60) as client:
        r = await client.post(url, headers=headers, json=body)
        if r.status_code == 400:
            # بعض الموديلات مش بتقبل thinkingConfig
            body["generationConfig"].pop("thinkingConfig", None)
            r = await client.post(url, headers=headers, json=body)
        if r.status_code != 200:
            log.warning("gemini %s %s: %s", model, r.status_code, r.text[:200])
            return None
        return _extract_text(r.json())


async def _call(contents: list[dict], system: str, temperature: float, max_tokens: int) -> str | None:
    """بيجرب الموديل الأساسي، ولو مش متاح (404/429) بيجرب الاحتياطي."""
    if not config.gemini_enabled():
        return None
    models = [config.GEMINI_MODEL]
    if config.GEMINI_FALLBACK_MODEL and config.GEMINI_FALLBACK_MODEL != config.GEMINI_MODEL:
        models.append(config.GEMINI_FALLBACK_MODEL)
    for model in models:
        try:
            out = await _one(model, contents, system, temperature, max_tokens)
        except Exception as exc:
            log.warning("gemini call failed (%s): %s", model, exc)
            out = None
        if out:
            return out
    return None


async def chat_reply(text: str, lang: str, history: list[dict], kb_context: str = "") -> str | None:
    contents = []
    for turn in history[-config.MAX_HISTORY_TURNS:]:
        role = "user" if turn.get("role") == "user" else "model"
        if turn.get("text"):
            contents.append({"role": role, "parts": [{"text": turn["text"]}]})
    contents.append({"role": "user", "parts": [{"text": text}]})
    return await _call(contents, _system_instruction(lang, kb_context), 0.65, 320)


async def voice_reply(audio: bytes, mime_type: str, lang: str, kb_context: str = "") -> str | None:
    contents = [
        {
            "role": "user",
            "parts": [
                {"inline_data": {"mime_type": mime_type, "data": base64.b64encode(audio).decode()}},
                {"text": "دي رسالة صوتية من المستخدم. اسمعها كويس ورد على اللي قاله."},
            ],
        }
    ]
    return await _call(contents, _system_instruction(lang, kb_context), 0.65, 320)


async def polish_report(report_text: str, family: str) -> str | None:
    """إعادة صياغة التقرير بصوت أدفأ. بيرجع None لو الناتج ناقص، والبوت بيستخدم النص الأصلي."""
    if not config.gemini_enabled():
        return None
    instr = (
        "أنت بتعيد صياغة تقرير دعم نفسي. القواعد: حافظ على نفس الأقسام الخمسة بنفس العناوين "
        "وبنفس كل رقم مذكور. ممنوع تحذف قسم أو رقم أو تضيف تشخيص أو دوا. خلي الأسلوب دافي ومباشر "
        "بالعامية المصرية، وبنفس الطول تقريبًا. متضفش مقدمات ولا خاتمة جديدة."
        if family == "ar"
        else "You are rewriting a psychological support report. Keep the same five sections, "
        "same headings and every number exactly. Do not remove a section or a number, do not add "
        "a diagnosis or medication. Warm, direct English, roughly the same length."
    )
    out = await _call(
        [{"role": "user", "parts": [{"text": report_text}]}],
        instr,
        0.5,
        2200,
    )
    if not out:
        return None
    # حارس: لازم الأقسام الخمسة موجودة، وإلا نرجع للنص الأصلي
    required = ["١.", "٢.", "٣.", "٤.", "٥."] if family == "ar" else ["1.", "2.", "3.", "4.", "5."]
    if not all(marker in out for marker in required):
        log.info("polish rejected: missing sections")
        return None
    if len(out) < len(report_text) * 0.6:
        log.info("polish rejected: too short")
        return None
    return out


def health() -> dict:
    return {
        "gemini": config.gemini_enabled(),
        "model": config.GEMINI_MODEL,
        "fallback_model": config.GEMINI_FALLBACK_MODEL,
        "bot_token": config.token_present(),
    }


CHECKIN_SYSTEM = """أنت سند، صاحب بيرن على صاحبه في وقت طلبه بنفسه.
اكتب رسالة قصيرة، جملتين بالكتير، بالعامية المصرية، خفيفة وودودة كأنك بتكلم صاحبك مش بتبعت لحد غريب.
فيها سؤال واحد بس عن حاله.
اكتب عربي سليم من غير أخطاء إملائية، وراجع الجملة قبل ما تكتبها.
ممنوع أسئلة كتير، ممنوع وعظ، ممنوع تشخيص، ممنوع كلام رسمي."""


async def checkin_line(lang: str = "ar-eg") -> str | None:
    """رسالة قصيرة تتبعت صوتيًا في الموعد اللي المستخدم حدده."""
    return await _call(
        [{"role": "user", "parts": [{"text": "ابعتلي رسالة"}]}],
        CHECKIN_SYSTEM,
        0.9,
        120,
    )


DAILY_SYSTEM = """أنت سند، صاحب بيراسل صاحبه كل يوم.
اكتب رسالة {slot} قصيرة، جملتين بالكتير، بالعامية المصرية، خفيفة وودودة كأنك بتبعت لصاحبك.
فيها سؤال واحد بس عن حاله، سؤال بسيط زي «عامل إيه النهاردة؟».
نادي المستخدم «يا صاحبي» أو من غير نداء خالص.
اكتب عربي سليم من غير أخطاء إملائية، وراجع الجملة قبل ما تكتبها.
ممنوع وعظ، ممنوع تشخيص، ممنوع إيموجي كتير، ممنوع كلام رسمي."""


async def daily_greeting(slot: str, lang: str = "ar-eg") -> str | None:
    label = "صباح الخير" if slot == "morning" else "مساء الخير"
    return await _call(
        [{"role": "user", "parts": [{"text": label}]}],
        DAILY_SYSTEM.format(slot=label),
        0.9,
        140,
    )
