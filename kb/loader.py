"""قاعدة المعرفة: تحميل ملفات /kb/docs وتقسيمها لمقاطع وبحث محلي (BM25 مبسّط).

مفيش أي API مطلوب للبحث، فالبوت بيشتغل حتى لو مفتاح Gemini مش موجود.
لو المستخدم ضاف PDF أو نص جديد في المجلد، بيتقرأ أول ما البوت يشتغل، أو بأمر /reload.
"""
from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

from lang import normalize_arabic

CHUNK_SIZE = 900
CHUNK_OVERLAP = 120

AR_STOPWORDS = {
    "من", "في", "علي", "على", "عن", "الي", "الى", "ان", "انا", "هو", "هي", "ده",
    "دي", "ما", "لا", "مع", "كل", "بس", "كان", "ايه", "اللي", "التي", "الذي",
    "او", "و", "ثم", "قد", "لقد", "هذا", "هذه", "ذلك", "تلك", "بين", "عند",
    "اذا", "لو", "حتي", "كما", "لكن", "ولا", "وهو", "وهي", "به", "له", "لها",
    "منه", "منها", "فيه", "فيها", "يكون", "تكون", "هما", "هم", "احنا", "انت",
}
EN_STOPWORDS = {
    "the", "a", "an", "and", "or", "of", "to", "in", "on", "for", "with", "is",
    "are", "was", "were", "be", "been", "it", "this", "that", "these", "those",
    "as", "at", "by", "from", "but", "not", "you", "your", "i", "my", "we",
    "they", "he", "she", "his", "her", "their", "what", "how", "when", "why",
}

TOKEN_RE = re.compile(r"[\w\u0600-\u06FF]+")


@dataclass
class Chunk:
    source: str
    title: str
    text: str
    tokens: Counter = field(default_factory=Counter)


def tokenize(text: str) -> list[str]:
    norm = normalize_arabic(text)
    raw = TOKEN_RE.findall(norm)
    out = []
    for t in raw:
        if len(t) < 2:
            continue
        if t in AR_STOPWORDS or t in EN_STOPWORDS:
            continue
        # قطع السوابق العربية الشائعة عشان "والتوتر" تلاقي "التوتر"
        for prefix in ("وال", "بال", "كال", "فال", "لل", "ال"):
            if t.startswith(prefix) and len(t) - len(prefix) >= 3:
                t = t[len(prefix):]
                break
        out.append(t)
    return out


def _split_sections(text: str) -> list[str]:
    parts = re.split(r"\n(?=##\s)", text)
    return [p.strip() for p in parts if p.strip()]


def _pack(paragraphs: list[str], size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    chunks: list[str] = []
    buf = ""
    for p in paragraphs:
        if len(buf) + len(p) + 1 <= size:
            buf = f"{buf}\n{p}".strip()
        else:
            if buf:
                chunks.append(buf)
            if len(p) <= size:
                buf = p
            else:
                # فقرة أطول من الحد: نقسمها بالجملة
                start = 0
                while start < len(p):
                    end = start + size
                    piece = p[start:end]
                    chunks.append(piece)
                    start = end - overlap
                buf = ""
    if buf:
        chunks.append(buf)
    return chunks


def load_docs(docs_dir: Path) -> list[Chunk]:
    chunks: list[Chunk] = []
    if not docs_dir.exists():
        return chunks
    for path in sorted(docs_dir.glob("*")):
        if path.suffix.lower() not in {".md", ".txt"}:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except Exception:
            continue
        title = path.stem
        for line in text.splitlines():
            if line.startswith("# "):
                title = line[2:].strip()
                break
        body = text
        for section in _split_sections(body):
            for piece in _pack([p.strip() for p in section.split("\n\n") if p.strip()]):
                if len(piece.strip()) < 60:
                    continue
                chunks.append(
                    Chunk(
                        source=path.name,
                        title=title,
                        text=piece.strip(),
                        tokens=Counter(tokenize(piece)),
                    )
                )
    return chunks


class KnowledgeBase:
    def __init__(self, docs_dir: Path):
        self.docs_dir = docs_dir
        self.chunks: list[Chunk] = []
        self.idf: dict[str, float] = {}
        self.avg_len = 1.0
        self.load()

    def load(self) -> int:
        self.chunks = load_docs(self.docs_dir)
        n = len(self.chunks)
        df: Counter = Counter()
        for c in self.chunks:
            df.update(set(c.tokens))
        self.idf = {t: math.log(1 + (n - d + 0.5) / (d + 0.5)) for t, d in df.items()}
        self.avg_len = (sum(sum(c.tokens.values()) for c in self.chunks) / n) if n else 1.0
        return n

    def search(self, query: str, k: int = 4, min_score: float = 0.6) -> list[Chunk]:
        q_tokens = tokenize(query)
        if not q_tokens or not self.chunks:
            return []
        k1, b = 1.5, 0.75
        scored: list[tuple[float, Chunk]] = []
        for c in self.chunks:
            length = sum(c.tokens.values()) or 1
            score = 0.0
            for t in q_tokens:
                tf = c.tokens.get(t, 0)
                if not tf:
                    continue
                idf = self.idf.get(t, 0.0)
                score += idf * (tf * (k1 + 1)) / (tf + k1 * (1 - b + b * length / self.avg_len))
            if score > 0:
                scored.append((score, c))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [c for s, c in scored[:k] if s >= min_score]

    def context_for(self, query: str, k: int = 4) -> str:
        """نص جاهز يتحط في البرومبت."""
        hits = self.search(query, k=k)
        if not hits:
            return ""
        parts = []
        for i, c in enumerate(hits, 1):
            parts.append(f"[{i}] ({c.source}) {c.text}")
        return "\n\n".join(parts)
