"""رسايل صوتية مجدولة.

المستخدم يقول «كلمني الساعة ٨» أو «فكرني بعد ساعة»، والبوت يبعتله فويس نوت
في الوقت ده. الحالة بتتحفظ في ملف محلي + نسخة على GitHub عشان ما تضيعش
لما البوت يعيد التشغيل.
"""
from __future__ import annotations

import asyncio
import base64
import json
import logging
import os
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

import httpx

import config

log = logging.getLogger(__name__)

try:
    from zoneinfo import ZoneInfo

    TZ = ZoneInfo("Africa/Cairo")
except Exception:  # pragma: no cover
    TZ = timezone(timedelta(hours=2))

STATE_PATH = "state/schedules.json"
_LOCAL = Path(config.DATA_DIR) / "schedules.json"
_ITEMS: list[dict] = []
_LOADED = False

_AR = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


def _gh() -> tuple[str, str]:
    return (os.getenv("GH_STATE_TOKEN") or "").strip(), (os.getenv("GH_REPO") or "").strip()


async def _gh_pull() -> list[dict]:
    tok, repo = _gh()
    if not (tok and repo):
        return []
    url = f"https://api.github.com/repos/{repo}/contents/{STATE_PATH}"
    try:
        async with httpx.AsyncClient(timeout=20) as c:
            r = await c.get(url, headers={"Authorization": f"token {tok}"})
            if r.status_code != 200:
                return []
            return json.loads(base64.b64decode(r.json()["content"]).decode())
    except Exception as exc:
        log.warning("schedule pull failed: %s", exc)
        return []


async def _gh_push(items: list[dict]) -> None:
    tok, repo = _gh()
    if not (tok and repo):
        return
    url = f"https://api.github.com/repos/{repo}/contents/{STATE_PATH}"
    body = base64.b64encode(json.dumps(items, ensure_ascii=False).encode()).decode()
    try:
        async with httpx.AsyncClient(timeout=20) as c:
            h = {"Authorization": f"token {tok}"}
            r = await c.get(url, headers=h)
            payload = {"message": "state: scheduled voice notes", "content": body, "branch": "main"}
            if r.status_code == 200:
                payload["sha"] = r.json()["sha"]
            await c.put(url, headers=h, json=payload)
    except Exception as exc:
        log.warning("schedule push failed: %s", exc)


async def load() -> None:
    global _ITEMS, _LOADED
    items: list[dict] = []
    if _LOCAL.exists():
        try:
            items = json.loads(_LOCAL.read_text(encoding="utf-8"))
        except Exception:
            items = []
    if not items:
        items = await _gh_pull()
    _ITEMS = items
    _LOADED = True


def items_for(user_id: int) -> list[dict]:
    return [i for i in _ITEMS if i.get("user") == user_id and not i.get("sent")]


async def add(chat_id: int, user_id: int, due: datetime, lang: str) -> dict:
    item = {
        "id": f"{user_id}-{int(due.timestamp())}",
        "chat": chat_id,
        "user": user_id,
        "due": due.timestamp(),
        "lang": lang,
        "sent": False,
    }
    _ITEMS.append(item)
    await _persist()
    return item


async def cancel(user_id: int) -> int:
    n = 0
    for item in _ITEMS:
        if item.get("user") == user_id and not item.get("sent"):
            item["sent"] = True
            item["cancelled"] = True
            n += 1
    if n:
        await _persist()
    return n


async def _persist() -> None:
    try:
        _LOCAL.parent.mkdir(parents=True, exist_ok=True)
        _LOCAL.write_text(json.dumps(_ITEMS, ensure_ascii=False, indent=1), encoding="utf-8")
    except Exception as exc:
        log.warning("schedule save failed: %s", exc)
    await _gh_push(_ITEMS)


# ------------------------------------------------------------------ تحليل الوقت
_PERIOD_NIGHT = ("بليل", "بالليل", "الليل", "مساء", "العصر", "بعد المغرب", "المغرب", "بعدين")
_PERIOD_DAY = ("الصبح", "صباح", "الفجر", "الضحى")

_HOUR_WORDS = {
    "واحدة": 1, "واحده": 1, "اتنين": 2, "ثلاثة": 3, "تلاتة": 3, "اربعة": 4, "أربعة": 4,
    "خمسة": 5, "ستة": 6, "سبعة": 7, "تمانية": 8, "تمانية": 8, "تسعة": 9, "عشرة": 10,
    "حداشر": 11, "اتناشر": 12, "اثناشر": 12,
}


def _hour_from(text: str) -> int | None:
    t = text.translate(_AR)
    m = re.search(r"(?:الساعة|ساعة)\s*(\d{1,2})", t)
    if not m:
        m = re.search(r"\b(\d{1,2})\b", t)
    if m:
        h = int(m.group(1))
        return h if 0 <= h <= 23 else None
    for word, h in _HOUR_WORDS.items():
        if word in t:
            return h
    return None


def parse_when(text: str, now: datetime | None = None) -> datetime | None:
    """بيرجع الوقت المطلوب، أو None لو مش واضح."""
    now = now or datetime.now(TZ)
    t = (text or "").translate(_AR)

    m = re.search(r"بعد\s*(\d+)\s*(دقيقة|دقايق|دقائق|دقيقه)", t)
    if m:
        return now + timedelta(minutes=int(m.group(1)))
    if re.search(r"بعد\s*ساعتين", t):
        return now + timedelta(hours=2)
    m = re.search(r"بعد\s*(\d+)\s*(ساعة|ساعات|ساعه)", t)
    if m:
        return now + timedelta(hours=int(m.group(1)))
    if re.search(r"بعد\s*ساعة", t):
        return now + timedelta(hours=1)

    hour = _hour_from(t)
    if hour is None or hour > 23:
        return None

    tomorrow = "بكرة" in t or "غدا" in t or "غدًا" in t
    night = any(w in t for w in _PERIOD_NIGHT)
    day = any(w in t for w in _PERIOD_DAY)

    if night and hour < 12:
        hour += 12
    elif day and hour == 12:
        hour = 0

    def at(day_date, hh: int) -> datetime:
        return datetime(day_date.year, day_date.month, day_date.day, hh % 24, 0, 0, tzinfo=TZ)

    base = now.date() + timedelta(days=1) if tomorrow else now.date()

    if tomorrow or night or day:
        cand = at(base, hour)
        if cand <= now:
            cand += timedelta(days=1)
        return cand

    # «الساعة 8» من غير صبح/بليل: أقرب وقت جاي، صبح ولا بالليل
    options = []
    for offset in (0, 1):
        d = base + timedelta(days=offset)
        for hh in (hour, hour + 12):
            if 0 <= hh < 24:
                c = at(d, hh)
                if c > now:
                    options.append(c)
    return min(options) if options else None


def fmt(dt: datetime) -> str:
    h = dt.hour
    if h < 12:
        period, h12 = "الصبح", (h or 12)
    elif h < 17:
        period, h12 = "بعد الظهر", (h - 12)
    else:
        period, h12 = "بالليل", (h - 12)
    day = "النهاردة" if dt.date() == datetime.now(TZ).date() else "بكرة"
    mins = f":{dt.minute:02d}" if dt.minute else ""
    return f"{day} الساعة {h12}{mins} {period}"


# ------------------------------------------------------------------ الإرسال
async def run_loop(app) -> None:
    """كل 30 ثانية يشوف فيه مواعيد مستحقة ويبعتها."""
    await asyncio.sleep(5)
    if not _LOADED:
        await load()
    import llm
    import voice

    while True:
        try:
            now_ts = datetime.now(TZ).timestamp()
            due = [i for i in _ITEMS if not i.get("sent") and i.get("due", 0) <= now_ts]
            for item in due:
                item["sent"] = True
                text = await llm.checkin_line(item.get("lang") or "ar-eg")
                if not text:
                    text = "أنا هنا. لو حابب تحكي، أنا سامعك."
                try:
                    path = await voice.synthesize(text, item.get("lang") or "ar-eg")
                    with open(path, "rb") as fh:
                        await app.bot.send_voice(chat_id=item["chat"], voice=fh, caption=text[:200])
                except Exception as exc:
                    log.warning("scheduled voice failed: %s", exc)
                    try:
                        await app.bot.send_message(chat_id=item["chat"], text=text)
                    except Exception:
                        pass
            if due:
                await _persist()
        except Exception as exc:
            log.warning("scheduler loop: %s", exc)
        await asyncio.sleep(30)
