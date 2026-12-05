"""تخزين حالة كل مستخدم في SQLite. ملف واحد، مفيش خدمات خارجية."""
from __future__ import annotations

import json
import sqlite3
import threading
import time
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    user_id    INTEGER PRIMARY KEY,
    lang       TEXT    NOT NULL DEFAULT 'ar-eg',
    lang_locked INTEGER NOT NULL DEFAULT 0,
    state      TEXT    NOT NULL DEFAULT '{}',
    history    TEXT    NOT NULL DEFAULT '[]',
    last_report TEXT   NOT NULL DEFAULT '',
    updated_at REAL    NOT NULL DEFAULT 0
);
"""


class Store:
    def __init__(self, path: Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._conn = sqlite3.connect(self.path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        with self._lock:
            self._conn.executescript(SCHEMA)
            self._conn.commit()

    # ---------- قراءة ----------
    def get(self, user_id: int) -> dict:
        with self._lock:
            row = self._conn.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)).fetchone()
        if not row:
            return {
                "user_id": user_id,
                "lang": "ar-eg",
                "lang_locked": 0,
                "state": {},
                "history": [],
                "last_report": "",
            }
        return {
            "user_id": row["user_id"],
            "lang": row["lang"],
            "lang_locked": row["lang_locked"],
            "state": json.loads(row["state"] or "{}"),
            "history": json.loads(row["history"] or "[]"),
            "last_report": row["last_report"] or "",
        }

    # ---------- كتابة ----------
    def _upsert(self, user_id: int, **fields) -> None:
        self.get(user_id)  # يضمن وجود الصف
        cols = ", ".join(f"{k} = ?" for k in fields)
        values = list(fields.values()) + [time.time(), user_id]
        with self._lock:
            self._conn.execute(
                f"UPDATE users SET {cols}, updated_at = ? WHERE user_id = ?", values
            )
            self._conn.commit()

    def touch(self, user_id: int) -> None:
        with self._lock:
            self._conn.execute(
                "INSERT OR IGNORE INTO users (user_id, updated_at) VALUES (?, ?)",
                (user_id, time.time()),
            )
            self._conn.commit()

    def set_lang(self, user_id: int, lang: str, locked: bool = True) -> None:
        self.touch(user_id)
        self._upsert(user_id, lang=lang, lang_locked=1 if locked else 0)

    def set_state(self, user_id: int, state: dict) -> None:
        self.touch(user_id)
        self._upsert(user_id, state=json.dumps(state, ensure_ascii=False))

    def set_report(self, user_id: int, report: str) -> None:
        self.touch(user_id)
        self._upsert(user_id, last_report=report)

    def append_history(self, user_id: int, role: str, text: str, keep: int = 24) -> None:
        data = self.get(user_id)
        hist = data["history"]
        hist.append({"role": role, "text": text})
        hist = hist[-keep:]
        self._upsert(user_id, history=json.dumps(hist, ensure_ascii=False))

    def reset(self, user_id: int) -> None:
        self.touch(user_id)
        self._upsert(user_id, state="{}", history="[]", last_report="")

    def close(self) -> None:
        with self._lock:
            self._conn.close()
