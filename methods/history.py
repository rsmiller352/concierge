"""Durable private conversations. A visitor secret is distinct from the owner lookup ID."""
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import sqlite3
import threading
import time

LIFETIME = 7 * 24 * 60 * 60
PAGE_SIZE = 30


def data_directory(profile):
    if not re.fullmatch(r"[a-zA-Z0-9_-]+", profile):
        raise ValueError("Use a simple name for the storage profile.")
    default = Path.home() / "Library" / "Application Support" / "Website Concierge"
    return Path(os.environ.get("CONCIERGE_DATA_DIR", default)).expanduser() / profile


def fingerprint(token):
    return hashlib.sha256(token.encode("ascii")).hexdigest()


class History:
    def __init__(self, folder, clock=time.time):
        self.clock = clock
        folder = Path(folder)
        folder.mkdir(parents=True, mode=0o700, exist_ok=True)
        self.path = folder / "history.sqlite3"
        self.path.touch(mode=0o600, exist_ok=True)
        # Serialize updates for the same chat without holding a database lock during inference.
        self._locks = [threading.RLock() for _ in range(128)]
        with self.db() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS chats (
                    id TEXT PRIMARY KEY,
                    return_hash TEXT NOT NULL UNIQUE,
                    created INTEGER NOT NULL,
                    expires INTEGER NOT NULL,
                    updated INTEGER NOT NULL,
                    entry TEXT NOT NULL,
                    title TEXT NOT NULL,
                    current_page TEXT NOT NULL,
                    greeting TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS events (
                    seq INTEGER PRIMARY KEY,
                    chat TEXT NOT NULL REFERENCES chats(id),
                    stamp INTEGER NOT NULL,
                    kind TEXT NOT NULL,
                    text TEXT NOT NULL,
                    extra TEXT NOT NULL,
                    submission TEXT,
                    UNIQUE(chat, submission)
                );
                CREATE INDEX IF NOT EXISTS thread_order ON events(chat, seq);
                CREATE INDEX IF NOT EXISTS recently_active ON chats(updated DESC);
            """)

    @contextmanager
    def db(self):
        db = sqlite3.connect(self.path, timeout=10)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        try:
            with db:
                yield db
        finally:
            db.close()

    def now(self):
        return int(self.clock())

    def lock(self, chat):
        return self._locks[hash(chat) % len(self._locks)]

    def start(self, entry, title, greeting):
        key = "C-" + secrets.token_hex(6).upper()
        token = secrets.token_urlsafe(32)
        now = self.now()
        with self.db() as db:
            db.execute("INSERT INTO chats VALUES (?,?,?,?,?,?,?,?,?)",
                       (key, fingerprint(token), now, now + LIFETIME, now, entry, title, entry, greeting))
        return token, self.lookup(key)

    def resolve(self, token):
        with self.db() as db:
            row = db.execute("SELECT id FROM chats WHERE return_hash=? AND expires>?",
                             (fingerprint(token), self.now())).fetchone()
        return self.lookup(row["id"]) if row else None

    def lookup(self, key):
        with self.db() as db:
            row = db.execute("""SELECT id,created,expires,updated,entry,title,current_page,greeting
                                FROM chats WHERE id=?""", (key,)).fetchone()
        return dict(row) if row else None

    def add(self, key, kind, text, extra=None, submission=None):
        """Store public turns and evidence. Never store the credentials in a URL field."""
        now = self.now()
        with self.db() as db:
            added = db.execute("""INSERT INTO events (chat,stamp,kind,text,extra,submission)
                                VALUES (?,?,?,?,?,?) ON CONFLICT(chat,submission) DO NOTHING""",
                               (key, now, kind, text, json.dumps(extra or {}, ensure_ascii=False), submission))
            if added.rowcount != 1:
                return False
            if kind == "page":
                db.execute("UPDATE chats SET current_page=?,updated=? WHERE id=?", (extra["path"], now, key))
            else:
                db.execute("UPDATE chats SET updated=? WHERE id=?", (now, key))
        return True

    def events(self, key):
        with self.db() as db:
            rows = db.execute("SELECT seq,stamp,kind,text,extra FROM events WHERE chat=? ORDER BY seq", (key,))
            return [{**dict(r), "extra": json.loads(r["extra"])} for r in rows]

    def find(self, query="", offset=0):
        """Private directory. Search by lookup ID, page title, entry path or conversation text."""
        sql = """SELECT c.id,c.title,c.entry,c.created,c.expires,c.updated,
                (SELECT count(*) FROM events e WHERE e.chat=c.id AND e.kind IN ('question','search')) AS messages,
                (SELECT e.text FROM events e WHERE e.chat=c.id AND e.kind IN ('question','search')
                 ORDER BY e.seq DESC LIMIT 1) AS latest
                FROM chats c WHERE ?='' OR instr(lower(c.id),lower(?)) OR instr(lower(c.title),lower(?))
                OR instr(lower(c.entry),lower(?)) OR EXISTS (
                    SELECT 1 FROM events e WHERE e.chat=c.id AND instr(lower(e.text),lower(?)))
                ORDER BY c.updated DESC,c.rowid DESC LIMIT ? OFFSET ?"""
        with self.db() as db:
            return [dict(r) for r in db.execute(sql, (query,)*5 + (PAGE_SIZE + 1, offset))]
