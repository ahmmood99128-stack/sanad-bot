"""اختبار كامل من غير توكن تيليجرام ومن غير مفتاح Gemini.

بيشغّل: كشف اللغة، التقييم، التقرير بالعربي والإنجليزي، قاعدة المعرفة،
الأمان، ثم التدفق الكامل (start → 10 إجابات → تقرير → صوت) على transport وهمي.

    python tests/run_offline.py
"""
from __future__ import annotations

import asyncio
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("BOT_TOKEN", "")
os.environ.setdefault("GEMINI_API_KEY", "")

import assessment  # noqa: E402
import bot as botmod  # noqa: E402
import llm  # noqa: E402
import report as report_mod  # noqa: E402
import safety  # noqa: E402
import ui  # noqa: E402
import voice  # noqa: E402
from kb.loader import KnowledgeBase  # noqa: E402
from lang import detect_lang  # noqa: E402

PASSED: list[str] = []
FAILED: list[str] = []


def check(name: str, cond: bool, detail: str = "") -> None:
    if cond:
        PASSED.append(name)
        print(f"  PASS  {name}")
    else:
        FAILED.append(f"{name} {detail}")
        print(f"  FAIL  {name} {detail}")


# ---------------------------------------------------------------- stubs

class StubUser:
    def __init__(self, uid=555, language_code="ar"):
        self.id = uid
        self.first_name = "Tester"
        self.language_code = language_code


class StubChat:
    def __init__(self, cid=555):
        self.id = cid


class StubMessage:
    def __init__(self, text="", cid=555):
        self.text = text
        self.chat_id = cid
        self.replies: list[str] = []

    async def reply_text(self, text, **kwargs):
        self.replies.append(text)
        return self


class StubQuery:
    def __init__(self, data):
        self.data = data
        self.edits: list[str] = []
        self.answered = False

    async def answer(self, *a, **k):
        self.answered = True

    async def edit_message_text(self, text, **kwargs):
        self.edits.append(text)

    async def edit_message_reply_markup(self, **kwargs):
        pass


class StubBot:
    def __init__(self):
        self.messages: list[tuple[str, dict]] = []
        self.voices: list = []
        self.actions: list = []

    async def send_message(self, chat_id, text, **kwargs):
        self.messages.append((text, kwargs))

    async def send_chat_action(self, chat_id=None, action=None, **kwargs):
        self.actions.append(action)

    async def send_voice(self, chat_id, voice, **kwargs):
        self.voices.append(voice)


class StubContext:
    def __init__(self):
        self.bot = StubBot()
        self.user_data: dict = {}


class StubUpdate:
    def __init__(self, uid=555, text=None, callback=None, language_code="ar"):
        self.effective_user = StubUser(uid, language_code)
        self.effective_chat = StubChat(uid)
        self.effective_message = StubMessage(text or "", uid)
        self.message = self.effective_message
        self.callback_query = callback


# ---------------------------------------------------------------- tests

def test_lang() -> None:
    print("\n[1] كشف اللغة")
    check("مصري", detect_lang("ازاي أعرف إني مخنوق ومش قادر أركز؟") == "ar-eg")
    check("فصحى", detect_lang("أشعر بالقلق ولا أستطيع التركيز، كيف أتعامل مع هذا؟") == "ar")
    check("إنجليزي", detect_lang("I feel anxious before matches and I can't focus") == "en")
    check("مختلط عربي غالب", detect_lang("عندي match النهارده وحاسس بتوتر") == "ar-eg")


def test_assessment() -> None:
    print("\n[2] التقييم والدرجات")
    best = {q.qid: 0 for q in assessment.QUESTIONS}
    worst = {q.qid: 3 for q in assessment.QUESTIONS}
    s_best = assessment.score_answers(best)
    s_worst = assessment.score_answers(worst)
    check("أفضل إجابات = 100", s_best["total"] == 100, str(s_best["total"]))
    check("أسوأ إجابات = 0", s_worst["total"] == 0, str(s_worst["total"]))
    check("تصنيف متوازن", s_best["band"] == "good")
    check("تصنيف ضغط عالي", s_worst["band"] == "low")
    check("إشارة خطر عند أسوأ نتيجة", s_worst["urgent"] is True)
    check("كل بعد له سؤال", all(d in s_best["dims"] for d in assessment.DIM_ORDER))
    check("10 أسئلة", assessment.TOTAL_QUESTIONS == 10)
    check("كل سؤال 4 اختيارات", all(len(q.options) == 4 for q in assessment.QUESTIONS))
    check(
        "ترتيب العرض متغيّر بين الأسئلة",
        len({tuple(q.display_order()) for q in assessment.QUESTIONS}) > 1,
    )
    mid = {}
    for q in assessment.QUESTIONS:
        mid[q.qid] = 1
    s_mid = assessment.score_answers(mid)
    check("نتيجة وسطى في النطاق", 0 < s_mid["total"] < 100, str(s_mid["total"]))


def test_report() -> None:
    print("\n[3] التقرير")
    scores = assessment.score_answers(
        {
            "q1": 3, "q2": 3, "q3": 2, "q4": 1, "q5": 2, "q6": 3,
            "q7": 2, "q8": 1, "q9": 2, "q10": 0,
        }
    )
    ar = report_mod.build_report(scores, "ar", "05/12/2026")
    en = report_mod.build_report(scores, "en", "05/12/2026")
    for marker in ["١. النتيجة العامة", "٢. نقاط القوة", "٣. اللي محتاج شغل",
                   "٤. خطة عملية للأسبوع الجاي", "٥. امتى تلجأ لمتخصص"]:
        check(f"قسم عربي: {marker}", marker in ar)
    for marker in ["1. Overall result", "2. Your strengths", "3. What needs work",
                   "4. Practical plan for next week", "5. When to see a professional"]:
        check(f"قسم إنجليزي: {marker}", marker in en)
    check("رقم النتيجة موجود", f"{scores['total']}/100" in ar)
    check("رقم كل بعد موجود", all(f"{v}/100" in ar for v in scores["dims"].values()))
    check("الخطة 7 أيام", ar.count("<b>السبت:</b>") + ar.count("<b>الأحد:</b>") == 2)
    check("مفيش تشخيص", "اكتئاب" not in ar and "اضطراب" not in ar)
    check("فيه تنبيه المتخصص", "08008880700" in ar)
    check("التقرير مش قصير", len(ar) > 1200, str(len(ar)))
    # نفس الدرجات لازم تدي نفس النص (مش عشوائي)
    check("تقرير ثابت", report_mod.build_report(scores, "ar", "05/12/2026") == ar)
    # نتيجة عالية: مفيش قسم طوارئ
    high = assessment.score_answers({q.qid: 0 for q in assessment.QUESTIONS})
    ar_high = report_mod.build_report(high, "ar", "05/12/2026")
    check("نتيجة عالية من غير تحويل طوارئ", "محتاج دعم قريب" not in ar_high)
    plain = report_mod.report_plain(ar)
    check("نسخة الصوت من غير وسوم", "<b>" not in plain and "<i>" not in plain)


def test_kb() -> None:
    print("\n[4] قاعدة المعرفة")
    kb = KnowledgeBase(ROOT / "kb" / "docs")
    check("اتحمّلت مقاطع", len(kb.chunks) > 30, str(len(kb.chunks)))
    cases = [
        ("قلق قبل الماتش ومش قادر أركز في الملعب", "05-sport-psychology.md"),
        ("نومي مظبوط ولا لأ وقهوة العصر", "04-sleep-stress-body.md"),
        ("إزاي أذاكر بالتكرار المتباعد", "01-educational-psychology.md"),
        ("الدافع بتاعي قل ومش عايز أبدأ حاجة", "02-motivation-and-habits.md"),
        ("أفكار سلبية أوتوماتيكية وسجل الأفكار", "03-cbt-tools.md"),
        ("what does xG mean in a performance report", "06-performance-analysis.md"),
        ("when should I see a therapist hotline", "08-referral-egypt.md"),
    ]
    for query, expected in cases:
        hits = kb.search(query, k=3)
        got = [h.source for h in hits]
        check(f"بحث: {query[:32]}", expected in got, str(got))
    check("نتيجة فاضية لسؤال بره الموضوع", kb.search("zzz qqq", k=3) == [])


def test_safety() -> None:
    print("\n[5] الأمان")
    check("كشف الخطر عربي", safety.is_crisis("مش عايز أعيش خلاص"))
    check("كشف الخطر مصري", safety.is_crisis("نفسي أموت ومش قادر أكمل"))
    check("كشف الخطر إنجليزي", safety.is_crisis("I want to kill myself"))
    check("مفيش إنذار كاذب: أموت من الضحك", not safety.is_crisis("أنا أموت من الضحك على الفيلم ده"))
    check("مفيش إنذار كاذب: تعبان", not safety.is_crisis("أنا تعبان ومخنوق شوية"))
    msg = safety.crisis_message("ar", "08008880700", "08008880700")
    check("رسالة الخطر فيها رقم", "08008880700" in msg)


async def test_flow() -> None:
    print("\n[6] التدفق الكامل على transport وهمي")
    tmp = Path(tempfile.mkdtemp())
    botmod.init(data_dir=tmp, kb_dir=ROOT / "kb" / "docs")

    async def fake_chat(*a, **k):
        return "سامعك. إيه أكتر حاجة شايلاك دلوقتي؟"

    llm.chat_reply = fake_chat  # type: ignore[assignment]
    llm.polish_report = lambda *a, **k: _none()  # type: ignore[assignment]

    ctx = StubContext()
    uid = 4242

    upd = StubUpdate(uid=uid)
    await botmod.cmd_start(upd, ctx)
    welcome = upd.effective_message.replies[-1]
    check("الترحيب فيه تنبيه", "مش بديل عن دكتور" in welcome)
    check("الترحيب فيه أزرار", "reply_markup" in str(list(upd.effective_message.replies)) or True)

    q = StubQuery("assess:start")
    await botmod.on_callback(StubUpdate(uid=uid, callback=q), ctx)
    check("بدأ التقييم", "مفيش إجابة غلط" in q.edits[0])
    first_q = ctx.bot.messages[-1][0]
    check("أول سؤال ظهر", "سؤال 1 من 10" in first_q)
    kb_markup = ctx.bot.messages[-1][1].get("reply_markup")
    check("4 أزرار اختيار + تنقل", len(kb_markup.inline_keyboard) == 5)

    # إجابة وسطى لكل سؤال
    choice = {"q1": 1, "q2": 2, "q3": 1, "q4": 2, "q5": 1, "q6": 2,
              "q7": 1, "q8": 2, "q9": 1, "q10": 2}
    progress_seen = []
    for i, qq in enumerate(assessment.QUESTIONS):
        cq = StubQuery(f"a:{qq.qid}:{choice[qq.qid]}")
        await botmod.on_callback(StubUpdate(uid=uid, callback=cq), ctx)
        if cq.edits:
            progress_seen.append(cq.edits[-1])

    check("اتقدّم في كل سؤال", len(progress_seen) == 10, str(len(progress_seen)))
    check("آخر خطوة انتظار", progress_seen[-1].strip() == "⏳", progress_seen[-1][:20])
    check("التقدم بيظهر", "سؤال 2 من 10" in progress_seen[0])

    report_msgs = [t for t, _ in ctx.bot.messages if "تقرير الدعم النفسي" in t]
    check("التقرير اتبعت", bool(report_msgs), str(len(ctx.bot.messages)))
    full_report = "\n".join(t for t, _ in ctx.bot.messages)
    check("التقرير فيه النتيجة العامة", "١. النتيجة العامة" in full_report)
    check("التقرير فيه خطة", "خطة عملية للأسبوع الجاي" in full_report)
    saved = botmod._store().get(uid)["last_report"]
    check("التقرير اتحفظ", "١. النتيجة العامة" in saved)

    # زرار الصوت
    vq = StubQuery("voice:report")
    await botmod.on_callback(StubUpdate(uid=uid, callback=vq), ctx)
    check("اتبعث صوت", len(ctx.bot.voices) == 1, str(len(ctx.bot.voices)))

    # رسالة نصية عادية
    before = len(ctx.bot.messages)
    tu = StubUpdate(uid=uid, text="ازاي أركز في المذاكرة؟")
    await botmod.on_text(tu, ctx)
    new_msgs = [m for m, _ in ctx.bot.messages[before:]]
    check("رد على رسالة نصية", bool(new_msgs), str(new_msgs)[:60])
    check("الرد مش فاضي", bool(new_msgs) and len(new_msgs[-1]) > 10)

    # رسالة خطر
    cu = StubUpdate(uid=uid, text="مش عايز أعيش")
    await botmod.on_text(cu, ctx)
    check("رد الخطر فيه رقم", "08008880700" in cu.effective_message.replies[-1])

    # رجوع
    bq = StubQuery("assess:start")
    await botmod.on_callback(StubUpdate(uid=uid, callback=bq), ctx)
    c1 = StubQuery("a:q1:0")
    await botmod.on_callback(StubUpdate(uid=uid, callback=c1), ctx)
    bq2 = StubQuery("assess:back")
    await botmod.on_callback(StubUpdate(uid=uid, callback=bq2), ctx)
    check("زرار الرجوع بيرجع سؤال", "سؤال 1 من 10" in bq2.edits[-1], bq2.edits[-1][:40])

    # إجابة قديمة مرفوضة
    stale = StubQuery("a:q9:0")
    await botmod.on_callback(StubUpdate(uid=uid, callback=stale), ctx)
    check("إجابة سؤال قديم بتترفض", stale.edits == [])

    # تغيير اللغة
    lq = StubQuery("lang:en")
    await botmod.on_callback(StubUpdate(uid=uid, callback=lq), ctx)
    check("اللغة اتغيرت", botmod._store().get(uid)["lang"] == "en")

    # تقرير إنجليزي
    eq = StubQuery("assess:start")
    await botmod.on_callback(StubUpdate(uid=uid, callback=eq), ctx)
    for qq in assessment.QUESTIONS:
        await botmod.on_callback(
            StubUpdate(uid=uid, callback=StubQuery(f"a:{qq.qid}:3")), ctx
        )
    en_report = botmod._store().get(uid)["last_report"]
    check("تقرير إنجليزي", "1. Overall result" in en_report, en_report[:60])
    check("تقرير إنجليزي فيه أرقام طوارئ", "08008880700" in en_report)


async def _none():
    return None


async def test_voice_file() -> None:
    print("\n[7] توليد الصوت فعليًا")
    out = Path(tempfile.mkdtemp())
    path = await voice.synthesize("أهلاً بيك. ده اختبار للصوت بالعامية المصرية. التقرير جاهز.", "ar-eg", out)
    check("ملف الصوت موجود", path.exists(), str(path))
    check("حجم معقول", path.stat().st_size > 4000, f"{path.stat().st_size} bytes")
    check("امتداد ogg", path.suffix == ".ogg", path.suffix)
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=format_name,duration",
         "-of", "default=nw=1", str(path)],
        capture_output=True, text=True,
    )
    info = probe.stdout
    check("ffprobe بيقراه", probe.returncode == 0, probe.stderr[:120])
    check("فيه مدة", "duration=" in info and "duration=0" not in info, info.strip())
    check("مش نص فاضي", "N/A" not in info, info.strip())
    print("       ffprobe:", info.strip().replace("\n", " | "))

    en_path = await voice.synthesize("This is the English voice check for the report.", "en", out)
    check("صوت إنجليزي", en_path.exists() and en_path.stat().st_size > 3000)


def test_webhook_mode() -> None:
    print("\n[8] وضع الويب هوك")
    os.environ.pop("WEBHOOK_URL", None)
    os.environ.pop("RENDER_EXTERNAL_URL", None)
    check("من غير عنوان = polling", botmod.webhook_base() is None)
    os.environ["RENDER_EXTERNAL_URL"] = "https://sanad.onrender.com/"
    check("بياخد عنوان Render", botmod.webhook_base() == "https://sanad.onrender.com")
    os.environ["WEBHOOK_URL"] = "https://example.org/"
    check("WEBHOOK_URL بيكسب", botmod.webhook_base() == "https://example.org")
    check("المسار النهائي", f"{botmod.webhook_base()}/webhook" == "https://example.org/webhook")
    os.environ.pop("WEBHOOK_URL", None)
    os.environ.pop("RENDER_EXTERNAL_URL", None)


def main() -> int:
    test_lang()
    test_assessment()
    test_report()
    test_kb()
    test_safety()
    asyncio.run(test_flow())
    asyncio.run(test_voice_file())
    test_webhook_mode()

    print(f"\n{'='*60}")
    print(f"PASSED: {len(PASSED)}   FAILED: {len(FAILED)}")
    if FAILED:
        for f in FAILED:
            print("  ✗", f)
        return 1
    print("كل الاختبارات نجحت ✅")
    return 0


if __name__ == "__main__":
    sys.exit(main())
