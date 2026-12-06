"""سند — بوت دعم نفسي على تيليجرام.

التشغيل: BOT_TOKEN=... GEMINI_API_KEY=... python bot.py
من غير BOT_TOKEN البوت مش هيشتغل (طبيعي)، بس كل المنطق بيتختبر من غير توكن.
"""
from __future__ import annotations

import json
import logging
import os
import sys
import threading
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, InputFile, ReactionTypeEmoji, Update
from telegram.constants import ChatAction, ParseMode
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

import assessment
import config
import llm
import report as report_mod
import safety
import scheduler
import ui
import voice
from kb.loader import KnowledgeBase
from lang import detect_lang, lang_family
from storage import Store

logging.basicConfig(
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    level=logging.INFO,
)
logging.getLogger("httpx").setLevel(logging.WARNING)
log = logging.getLogger("sanad")

TZ = ZoneInfo("Africa/Cairo")

# بيتظبطوا في init() — أو من الاختبارات
store: Store | None = None
kb: KnowledgeBase | None = None


def init(data_dir: Path | None = None, kb_dir: Path | None = None) -> None:
    global store, kb
    store = Store((data_dir or config.DATA_DIR) / "users.db")
    kb = KnowledgeBase(kb_dir or config.KB_DIR)
    log.info("kb loaded: %d chunks from %s", len(kb.chunks), kb.docs_dir)


def _store() -> Store:
    if store is None:
        init()
    assert store is not None
    return store


def _kb() -> KnowledgeBase:
    if kb is None:
        init()
    assert kb is not None
    return kb


# ---------------------------------------------------------------- مساعدات

def today_ar() -> str:
    return datetime.now(TZ).strftime("%d/%m/%Y")


def split_text(text: str, limit: int = 3900) -> list[str]:
    """تقسيم رسالة طويلة على سطور من غير ما نكسر كلمة."""
    if len(text) <= limit:
        return [text]
    parts: list[str] = []
    buf = ""
    for line in text.split("\n"):
        if len(buf) + len(line) + 1 <= limit:
            buf = f"{buf}\n{line}".strip("\n")
        else:
            if buf:
                parts.append(buf)
            while len(line) > limit:
                parts.append(line[:limit])
                line = line[limit:]
            buf = line
    if buf:
        parts.append(buf)
    return parts


async def send_long(bot, chat_id: int, text: str, parse_mode: str | None = None) -> None:
    for part in split_text(text):
        await bot.send_message(chat_id=chat_id, text=part, parse_mode=parse_mode)


def user_lang(user_id: int) -> str:
    return _store().get(user_id).get("lang") or "ar-eg"


def menu_keyboard(family: str, has_report: bool) -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(ui.t("btn_assess", family), callback_data="assess:start")],
        [InlineKeyboardButton(ui.t("btn_talk", family), callback_data="talk:hint")],
    ]
    if has_report:
        rows.append([InlineKeyboardButton(ui.t("btn_report", family), callback_data="report:text")])
    rows.append([InlineKeyboardButton(ui.t("btn_lang", family), callback_data="lang:menu")])
    return InlineKeyboardMarkup(rows)


def lang_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("🇪🇬 مصري", callback_data="lang:ar-eg")],
            [InlineKeyboardButton("📖 فصحى", callback_data="lang:ar")],
            [InlineKeyboardButton("🇬🇧 English", callback_data="lang:en")],
        ]
    )


_REACT_RULES = (
    (("هههه", "😂", "ضحك", "نكتة", "lol", "haha"), "😂"),
    (("شكرا", "متشكر", "thanks", "thank you"), "🙏"),
    (("السلام عليكم", "اهلا", "أهلا", "صباح", "مساء", "hi", "hello"), "👋"),
    (("تعبان", "تعبت", "زهقان", "حزين", "زعلان", "مخنوق", "ضايق", "مضايق", "قلقان",
      "خايف", "محتار", "وحيد", "لوحدي", "مش قادر", "تعب",
      "sad", "tired", "lonely", "anxious", "exhausted"), "❤️"),
    (("امتحان", "مذاكرة", "ذاكر", "دراسة", "study", "exam"), "💪"),
    (("مبسوط", "فرحان", "الحمد", "نجحت", "كوي", "عظمة", "happy", "great"), "🔥"),
    (("؟", "?"), "🤔"),
)


def reaction_for(text: str) -> str:
    """إيموجي ريأكت على رسالة المستخدم، على حسب اللي بيقوله."""
    t = (text or "").strip().lower()
    for words, emoji in _REACT_RULES:
        if any(w in t for w in words):
            return emoji
    # مفيش كلمة واضحة: نختار إيموجي مختلف لكل رسالة عشان ما يبقاش نفسه دايمًا
    return ["👍", "👌", "✨", "❤️"][sum(map(ord, t)) % 4]



def _looks_like_reminder(text: str) -> bool:
    t = (text or "").strip().lower()
    starts = ("كلمني", "كلمنى", "فكرني", "فكرنى", "نبهني", "نبهنى", "ذكرني", "ذكرنى", "remind me", "call me")
    return t.startswith(starts)


def question_view(index: int, answers: dict[str, int], family: str, variants: list[int] | None = None) -> tuple[str, InlineKeyboardMarkup]:
    q = assessment.question(index, (variants or [0] * assessment.TOTAL_QUESTIONS)[index])
    header = ui.t("progress", family).format(i=index + 1, n=assessment.TOTAL_QUESTIONS)
    text = f"<b>{header}</b>\n\n{q.text(family)}"
    rows = []
    for pos, opt_idx in enumerate(q.display_order()):
        label = f"{pos + 1}. {q.option_text(opt_idx, family)}"
        rows.append([InlineKeyboardButton(label, callback_data=f"a:{q.qid}:{opt_idx}")])
    nav = []
    if index > 0:
        nav.append(InlineKeyboardButton(ui.t("btn_back", family), callback_data="assess:back"))
    nav.append(InlineKeyboardButton("✖️", callback_data="assess:cancel"))
    rows.append(nav)
    return text, InlineKeyboardMarkup(rows)


def report_keyboard(family: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton(ui.t("btn_voice", family), callback_data="voice:report")],
            [InlineKeyboardButton(ui.t("btn_again", family), callback_data="assess:start")],
        ]
    )


def _fallback_reply(text: str, family: str, kb_context: str) -> str:
    if not kb_context:
        return ui.t("fallback_no_hit", family)
    first = kb_context.split("\n\n")[0]
    snippet = first.split(") ", 1)[-1][:600]
    return f"{ui.t('fallback_prefix', family)}\n\n{snippet}\n\n{ui.t('fallback_suffix', family)}"


async def _finish_assessment(bot, chat_id: int, user_id: int, answers: dict[str, int], family: str) -> None:
    scores = assessment.score_answers(answers)
    base = report_mod.build_report(scores, family, today_ar())
    polished = await llm.polish_report(report_mod.report_plain(base), family)
    final = polished if polished else base
    if polished and family == "ar":
        final = polished  # نص عادي من الموديل، مش HTML
    _store().set_report(user_id, final)
    _store().set_state(user_id, {"step": "done", "answers": answers, "scores": scores})
    await bot.send_message(chat_id=chat_id, text=ui.t("report_ready", family))
    parse_mode = None if polished else ParseMode.HTML
    await send_long(bot, chat_id, final, parse_mode)
    await bot.send_message(
        chat_id=chat_id,
        text="—",
        reply_markup=report_keyboard(family),
        disable_notification=True,
    )


# ---------------------------------------------------------------- أوامر

async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    uid = user.id
    _store().touch(uid)
    data = _store().get(uid)
    if not data.get("lang_locked"):
        guess = "en" if (user.language_code or "").startswith("en") else "ar-eg"
        if data.get("lang") != guess:
            _store().set_lang(uid, guess, locked=False)
    lang = user_lang(uid)
    family = lang_family(lang)
    try:
        await scheduler.subscribe(update.effective_chat.id, uid, lang)
    except Exception:
        pass
    await update.effective_message.reply_text(
        ui.t("welcome", family),
        parse_mode=ParseMode.HTML,
        reply_markup=menu_keyboard(family, bool(data.get("last_report"))),
    )


async def cmd_help(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    family = lang_family(user_lang(update.effective_user.id))
    await update.effective_message.reply_text(ui.t("help", family))


async def cmd_lang(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    family = lang_family(user_lang(update.effective_user.id))
    await update.effective_message.reply_text(ui.t("lang_menu", family), reply_markup=lang_keyboard())


async def cmd_reset(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    uid = update.effective_user.id
    _store().reset(uid)
    family = lang_family(user_lang(uid))
    await update.effective_message.reply_text(ui.t("reset_done", family))


async def cmd_report(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    uid = update.effective_user.id
    data = _store().get(uid)
    family = lang_family(data.get("lang"))
    if not data.get("last_report"):
        await update.effective_message.reply_text(ui.t("no_report", family))
        return
    await send_long(context.bot, update.effective_chat.id, data["last_report"])
    await update.effective_message.reply_text(
        "—", reply_markup=report_keyboard(family), disable_notification=True
    )


async def cmd_reload(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    count = _kb().load()
    await update.effective_message.reply_text(f"KB reloaded: {count} chunks")


# ---------------------------------------------------------------- الأزرار

async def on_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    uid = update.effective_user.id
    data = _store().get(uid)
    family = lang_family(data.get("lang"))
    payload = query.data or ""

    if payload == "assess:start":
        _store().set_state(uid, {"step": "assess", "i": 0, "answers": {}, "variants": assessment.pick_variants()})
        await query.edit_message_text(ui.t("assess_intro", family))
        text, keyboard = question_view(0, {}, family)
        await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text=text,
            parse_mode=ParseMode.HTML,
            reply_markup=keyboard,
        )
        return

    if payload == "assess:cancel":
        _store().set_state(uid, {"step": "idle"})
        await query.edit_message_text(ui.t("cancelled", family))
        return

    if payload == "assess:back":
        state = data.get("state") or {}
        if state.get("step") != "assess":
            return
        i = max(0, int(state.get("i", 0)) - 1)
        state["i"] = i
        _store().set_state(uid, state)
        text, keyboard = question_view(i, state.get("answers", {}), family, state.get("variants"))
        await query.edit_message_text(text, parse_mode=ParseMode.HTML, reply_markup=keyboard)
        return

    if payload.startswith("a:"):
        _, qid, idx_s = payload.split(":", 2)
        state = data.get("state") or {}
        if state.get("step") != "assess":
            return
        current = assessment.question(int(state.get("i", 0)), (state.get("variants") or [0] * assessment.TOTAL_QUESTIONS)[int(state.get("i", 0))])
        if qid != current.qid:
            return
        answers = dict(state.get("answers", {}))
        answers[qid] = int(idx_s)
        next_i = int(state.get("i", 0)) + 1
        if next_i >= assessment.TOTAL_QUESTIONS:
            _store().set_state(uid, {"step": "working", "answers": answers})
            await query.edit_message_text("⏳")
            await _finish_assessment(context.bot, update.effective_chat.id, uid, answers, family)
            return
        state = {"step": "assess", "i": next_i, "answers": answers, "variants": state.get("variants") or assessment.pick_variants()}
        _store().set_state(uid, state)
        text, keyboard = question_view(next_i, answers, family)
        await query.edit_message_text(text, parse_mode=ParseMode.HTML, reply_markup=keyboard)
        return

    if payload == "talk:hint":
        await query.edit_message_text(ui.t("talk_hint", family))
        return

    if payload == "lang:menu":
        await query.edit_message_text(ui.t("lang_menu", family), reply_markup=lang_keyboard())
        return

    if payload.startswith("lang:"):
        code = payload.split(":", 1)[1]
        if code not in {"ar-eg", "ar", "en"}:
            return
        _store().set_lang(uid, code, locked=True)
        new_family = lang_family(code)
        msg = ui.t("lang_set", new_family) if code != "ar" else ui.t("lang_set_fusha", "ar")
        await query.edit_message_text(msg)
        return

    if payload == "report:text":
        if not data.get("last_report"):
            await query.edit_message_text(ui.t("no_report", family))
            return
        await send_long(context.bot, update.effective_chat.id, data["last_report"])
        return

    if payload == "voice:report":
        report_text = data.get("last_report")
        if not report_text:
            await query.edit_message_text(ui.t("voice_no_report", family))
            return
        await context.bot.send_chat_action(chat_id=update.effective_chat.id, action=ChatAction.RECORD_VOICE)
        try:
            path = await voice.synthesize(report_mod.report_plain(report_text), data.get("lang") or "ar-eg")
            with open(path, "rb") as f:
                await context.bot.send_voice(
                    chat_id=update.effective_chat.id,
                    voice=InputFile(f, filename="report.ogg"),
                )
            try:
                Path(path).unlink(missing_ok=True)
            except Exception:
                pass
        except Exception as exc:
            log.exception("voice failed: %s", exc)
            await context.bot.send_message(
                chat_id=update.effective_chat.id, text=ui.t("voice_failed", family)
            )
        return


# ---------------------------------------------------------------- الرسايل

async def on_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = update.message
    text = (message.text or "").strip()
    if not text:
        return
    uid = update.effective_user.id
    data = _store().get(uid)
    detected = detect_lang(text, default=data.get("lang") or "ar-eg")
    if not data.get("lang_locked") and detected != data.get("lang"):
        _store().set_lang(uid, detected, locked=False)
        data["lang"] = detected
    family = lang_family(data.get("lang"))

    if safety.is_crisis(text):
        await message.reply_text(
            safety.crisis_message(family, config.CRISIS_LINES_AR, config.CRISIS_LINES_EN)
        )
        _store().append_history(uid, "user", text)
        _store().append_history(uid, "model", "[crisis guidance sent]")
        return

    try:
        await context.bot.send_chat_action(update.effective_chat.id, "typing")
    except Exception:
        pass
    try:
        await message.set_reaction(ReactionTypeEmoji(reaction_for(text)))
    except Exception:
        pass
    if "الرسايل اليوميه" in text or "الرسايل اليومية" in text:
        if text.startswith(("وقف", "بطل", "الغي")):
            await scheduler.unsubscribe(uid)
            await message.reply_text("تمام، وقفت رسايل الصبح والليل. لو غيرت رأيك اكتب: شغل الرسايل اليومية.")
        else:
            await scheduler.subscribe(update.effective_chat.id, uid, data.get("lang") or "ar-eg")
            await message.reply_text("تمام، هبعتلك رسالة الصبح ورسالة بالليل أسأل عليك.")
        return
    try:
        await scheduler.subscribe(update.effective_chat.id, uid, data.get("lang") or "ar-eg")
    except Exception:
        pass

    if _looks_like_reminder(text):
        if "الغ" in text and ("مواعيد" in text or "ميعاد" in text):
            n = await scheduler.cancel(uid)
            await message.reply_text("تمام، لغيت المواعيد." if n else "مفيش مواعيد متسجلة عندك.")
            return
        when = scheduler.parse_when(text)
        if when is None:
            await message.reply_text("تمام، تحب أكلمك الساعة كام؟ اكتب مثلاً: الساعة ٨ بالليل.")
            return
        await scheduler.add(update.effective_chat.id, uid, when, data.get("lang") or "ar-eg")
        await message.reply_text(f"تمام، هبعتلك رسالة صوتية {scheduler.fmt(when)}.")
        return

    context_text = _kb().context_for(text, k=config.KB_TOP_K)
    reply = await llm.chat_reply(text, data.get("lang") or "ar-eg", data.get("history", []), context_text)
    if reply is None:
        reply = _fallback_reply(text, family, context_text)
    _store().append_history(uid, "user", text)
    _store().append_history(uid, "model", reply)
    await send_long(context.bot, update.effective_chat.id, reply)


async def on_voice(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = update.message
    uid = update.effective_user.id
    data = _store().get(uid)
    family = lang_family(data.get("lang"))
    if not config.gemini_enabled():
        await message.reply_text(ui.t("voice_need_key", family))
        return
    try:
        tg_file = await context.bot.get_file(message.voice.file_id)
        audio = bytes(await tg_file.download_as_bytearray())
    except Exception as exc:
        log.warning("voice download failed: %s", exc)
        await message.reply_text(ui.t("generic_error", family))
        return

    context_text = _kb().context_for("قلق توتر ضغط أداء", k=2)
    reply = await llm.voice_reply(audio, "audio/ogg", data.get("lang") or "ar-eg", context_text)
    if reply is None:
        await message.reply_text(ui.t("generic_error", family))
        return
    _store().append_history(uid, "user", "[رسالة صوتية]")
    _store().append_history(uid, "model", reply)
    await send_long(context.bot, update.effective_chat.id, reply)


async def on_error(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    log.exception("handler error: %s", context.error)


# ---------------------------------------------------------------- التشغيل

async def post_init(app: Application) -> None:
    await app.bot.set_my_commands(
        [
            ("start", "البداية"),
            ("report", "تقريرك"),
            ("lang", "اللغة"),
            ("remind", "كلمني بعدين"),
            ("reset", "مسح البيانات"),
            ("help", "مساعدة"),
        ]
    )
    await scheduler.load()
    app.create_task(scheduler.run_loop(app))
    app.create_task(scheduler.daily_loop(app))
    log.info("bot ready. gemini=%s", config.gemini_enabled())


def build_app(token: str) -> Application:
    app = Application.builder().token(token).post_init(post_init).build()
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("help", cmd_help))
    app.add_handler(CommandHandler("lang", cmd_lang))
    app.add_handler(CommandHandler("report", cmd_report))
    app.add_handler(CommandHandler("reset", cmd_reset))
    app.add_handler(CommandHandler("reload", cmd_reload))
    app.add_handler(CallbackQueryHandler(on_callback))
    app.add_handler(MessageHandler(filters.VOICE | filters.AUDIO, on_voice))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_text))
    app.add_error_handler(on_error)
    return app


def start_health_server() -> None:
    """سيرفر HTTP صغير على PORT عشان الاستضافة (Render وغيرها) تعرف البوت شغال.

    البوت نفسه بيشتغل بـ polling ومش محتاج بورت، لكن خدمات الويب المجانية
    بتطلب منفذ مفتوح وفحص صحة. لو PORT مش موجود، السيرفر مش بيشتغل.
    """
    port = os.getenv("PORT")
    if not port:
        return
    import http.server
    import socketserver

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):  # noqa: N802
            body = json.dumps(
                {
                    "status": "ok",
                    "bot": "sanad",
                    "gemini": config.gemini_enabled(),
                    "kb_chunks": len(_kb().chunks),
                }
            ).encode()
            self.send_response(200)
            self.send_header("content-type", "application/json")
            self.send_header("content-length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            return

    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(("0.0.0.0", int(port)), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    log.info("health server on :%s/healthz", port)


def webhook_base() -> str | None:
    """عنوان HTTPS العام للخدمة. Render بيحطه لوحده في RENDER_EXTERNAL_URL."""
    raw = (os.getenv("WEBHOOK_URL") or os.getenv("RENDER_EXTERNAL_URL") or "").strip()
    return raw.rstrip("/") or None


def main() -> None:
    if "--check" in sys.argv:
        init()
        print(
            {
                "bot_token": config.token_present(),
                "gemini": config.gemini_enabled(),
                "model": config.GEMINI_MODEL,
                "kb_chunks": len(_kb().chunks),
                "questions": assessment.TOTAL_QUESTIONS,
                "mode": "webhook" if webhook_base() else "polling",
            }
        )
        return
    if not config.token_present():
        print(
            "BOT_TOKEN مش موجود.\n"
            "اعمل بوت من @BotFather في تيليجرام، وخد التوكن، وحطه في متغير البيئة BOT_TOKEN.\n"
            "Missing BOT_TOKEN. Create a bot with @BotFather and set the BOT_TOKEN env var.",
            file=sys.stderr,
        )
        sys.exit(2)
    init()
    app = build_app(config.BOT_TOKEN)
    base = webhook_base()
    if base:
        # وضع الويب هوك: تيليجرام بيبعت الرسائل للخدمة، فالخدمة بتصحى أول ما حد يكتب.
        # ده اللي بيخلي الخطة المجانية في Render تشتغل من غير ping خارجي.
        port = int(os.getenv("PORT", "8080"))
        path = (os.getenv("WEBHOOK_PATH") or "webhook").strip("/")
        log.info("webhook mode: %s/%s on port %s", base, path, port)
        app.run_webhook(
            listen="0.0.0.0",
            port=port,
            url_path=path,
            webhook_url=f"{base}/{path}",
            secret_token=os.getenv("WEBHOOK_SECRET") or None,
            allowed_updates=Update.ALL_TYPES,
            drop_pending_updates=False,
        )
        return

    start_health_server()
    log.info("starting polling")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
