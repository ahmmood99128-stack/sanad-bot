"""الصوت: edge-tts بيطلع mp3، وffmpeg بيحوّله ogg/opus عشان يتبعت voice note حقيقي.

مفيش أي مفتاح مطلوب للصوت. لو ffmpeg مش موجود، البيرجع mp3 وبيتبعت كـ audio عادي.
"""
from __future__ import annotations

import asyncio
import logging
import re
import shutil
import tempfile
import uuid
from pathlib import Path

import edge_tts

import config

log = logging.getLogger(__name__)

EMOJI_RE = re.compile(
    "[\U0001F000-\U0001FAFF\U00002600-\U000027BF\U0001F1E6-\U0001F1FF\u2b50\u2705\u274c\ufe0f]"
)
TAG_RE = re.compile(r"</?[a-zA-Z][^>]*>")

MAX_TTS_CHARS = 4000


def clean_for_speech(text: str) -> str:
    out = TAG_RE.sub("", text)
    out = EMOJI_RE.sub("", out)
    out = out.replace("•", ". ").replace("*", "").replace("#", "")
    out = out.replace("—", ", ").replace("–", ", ")
    out = re.sub(r"[ \t]+", " ", out)
    out = re.sub(r"\n{2,}", "\n", out)
    return out.strip()[:MAX_TTS_CHARS]


def _chunks(text: str, size: int = 700) -> list[str]:
    sentences = re.split(r"(?<=[.!?؟\n])\s+", text)
    chunks: list[str] = []
    buf = ""
    for s in sentences:
        if not s.strip():
            continue
        if len(buf) + len(s) + 1 <= size:
            buf = f"{buf} {s}".strip()
        else:
            if buf:
                chunks.append(buf)
            buf = s if len(s) <= size else s[:size]
    if buf:
        chunks.append(buf)
    return chunks or [text[:size]]


def voice_for(lang: str) -> str:
    return config.VOICE_BY_LANG.get(lang, config.VOICE_BY_LANG["ar-eg"])


async def _synth(text: str, voice: str, out: Path) -> None:
    communicate = edge_tts.Communicate(text, voice, rate="+0%")
    await communicate.save(str(out))


async def _to_ogg(mp3_files: list[Path], out: Path) -> bool:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        return False
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as f:
        for p in mp3_files:
            f.write(f"file '{p.as_posix()}'\n")
        list_path = Path(f.name)
    cmd = [
        ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
        "-f", "concat", "-safe", "0", "-i", str(list_path),
        "-c:a", "libopus", "-b:a", "48k", "-ar", "48000", "-ac", "1",
        str(out),
    ]
    proc = await _run(cmd)
    list_path.unlink(missing_ok=True)
    return proc == 0 and out.exists() and out.stat().st_size > 1000


async def _run(cmd: list[str]) -> int:
    proc = await asyncio.create_subprocess_exec(
        *cmd, stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.PIPE
    )
    _, err = await proc.communicate()
    if proc.returncode != 0:
        log.warning("ffmpeg failed: %s", (err or b"").decode()[:300])
    return proc.returncode


async def synthesize(text: str, lang: str = "ar-eg", out_dir: Path | None = None) -> Path:
    """بيرجع مسار ملف ogg (أو mp3 لو ffmpeg مش متاح). بيرمي استثناء لو التوليد فشل."""
    spoken = clean_for_speech(text)
    if not spoken:
        raise ValueError("empty text for tts")
    out_dir = out_dir or Path(tempfile.gettempdir()) / "psybot_voice"
    out_dir.mkdir(parents=True, exist_ok=True)
    voice = voice_for(lang)
    token = uuid.uuid4().hex[:8]

    parts = _chunks(spoken)
    mp3s: list[Path] = []
    for i, part in enumerate(parts):
        p = out_dir / f"{token}_{i}.mp3"
        await _synth(part, voice, p)
        if not p.exists() or p.stat().st_size < 500:
            raise RuntimeError("tts produced empty audio")
        mp3s.append(p)

    target = out_dir / f"{token}.ogg"
    ok = await _to_ogg(mp3s, target)
    if ok:
        for p in mp3s:
            p.unlink(missing_ok=True)
        return target

    # مفيش ffmpeg: بنرجّع أول mp3 وبننضف الباقي
    keep = mp3s[0]
    for p in mp3s[1:]:
        p.unlink(missing_ok=True)
    return keep
