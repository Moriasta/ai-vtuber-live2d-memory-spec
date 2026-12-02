import json
import math
import sqlite3
import threading
import time
from functools import wraps
from pathlib import Path

PENDING_TTL_DAYS = 14
DUP_SIM = 0.85
NEGATIONS = ("不", "沒", "別", "非", "無", "不再", "已經不", "not ", "no ", "never ", "don't ", "doesn't ")
CONSOLIDATE_EVERY = 86400
PROMOTE_SIM = 0.6
MAX_INJECT = 8

DEFAULT_STATE = {
    "affection": 50,
    "mood": "neutral",
    "current_expression": "neutral",
    "last_seen": None,
    "relationship_stage": "stranger",
}


def bigrams(text):
    t = "".join(text.lower().split())
    return {t[i:i + 2] for i in range(len(t) - 1)} or ({t} if t else set())


def sim(a, b):
    x, y = bigrams(a), bigrams(b)
    if not x or not y:
        return 0.0
    return len(x & y) / len(x | y)


def overlap(a, b):
    x, y = bigrams(a), bigrams(b)
    if not x or not y:
        return 0.0
    return len(x & y) / min(len(x), len(y))


def days_since(ts):
    return max(0.0, (time.time() - ts) / 86400)


def locked(fn):
    @wraps(fn)
    def wrap(self, *a, **kw):
        with self.lock:
            return fn(self, *a, **kw)
    return wrap


class Memory:
    def __init__(self, path="data"):
        self.dir = Path(path)
        self.dir.mkdir(exist_ok=True)
        self.db = sqlite3.connect(self.dir / "memory.db", check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.lock = threading.RLock()
        self.state_file = self.dir / "core_state.json"
        self._init()

    def _init(self):
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY, session TEXT, role TEXT, content TEXT, ts REAL);
        CREATE TABLE IF NOT EXISTS memories (
            id INTEGER PRIMARY KEY, content TEXT, entity TEXT, source TEXT,
            status TEXT, confidence REAL, importance REAL, hits INTEGER DEFAULT 0,
            created_at REAL, last_used REAL, valid_to REAL, superseded_by INTEGER);
        CREATE TABLE IF NOT EXISTS conflicts (
            id INTEGER PRIMARY KEY, a INTEGER, b INTEGER, status TEXT DEFAULT 'open', ts REAL);
        CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT);
        CREATE TABLE IF NOT EXISTS summaries (
            id INTEGER PRIMARY KEY, session TEXT, content TEXT, state TEXT, ts REAL);
        """)
        self.db.commit()

    @locked
    def log(self, session, role, content):
        self.db.execute("INSERT INTO messages (session, role, content, ts) VALUES (?,?,?,?)",
                        (session, role, content, time.time()))
        self.db.commit()

    @locked
    def session_messages(self, session):
        rows = self.db.execute("SELECT role, content FROM messages WHERE session=? ORDER BY id", (session,))
        return [dict(r) for r in rows]

    @locked
    def state(self):
        if self.state_file.exists():
            return {**DEFAULT_STATE, **json.loads(self.state_file.read_text(encoding="utf-8"))}
        return dict(DEFAULT_STATE)

    @locked
    def save_state(self, st):
        self.state_file.write_text(json.dumps(st, ensure_ascii=False, indent=2), encoding="utf-8")

    @locked
    def last_summary(self):
        r = self.db.execute("SELECT content FROM summaries ORDER BY id DESC LIMIT 1").fetchone()
        return r["content"] if r else ""

    @locked
    def add_summary(self, session, content, st):
        self.db.execute("INSERT INTO summaries (session, content, state, ts) VALUES (?,?,?,?)",
                        (session, content, json.dumps(st, ensure_ascii=False), time.time()))
        self.db.commit()

    @locked
    def active(self, status="fact"):
        rows = self.db.execute(
            "SELECT * FROM memories WHERE status=? AND valid_to IS NULL", (status,))
        return [dict(r) for r in rows]

    @locked
    def retrieve(self, query, k=MAX_INJECT):
        facts = self.active()
        if not facts:
            return []
        hit_entities = {f["entity"] for f in facts if f["entity"] and f["entity"] in query}
        pool = [f for f in facts if f["entity"] in hit_entities] if hit_entities else facts
        scored = []
        for f in pool:
            kw = sim(query, f["content"])
            rec = math.exp(-days_since(f["last_used"]) / 30)
            score = 0.5 * kw + 0.3 * rec + 0.2 * f["importance"]
            if hit_entities:
                score += 0.2
            scored.append((score, kw, f))
        scored.sort(key=lambda x: x[0], reverse=True)
        top = [f for s, kw, f in scored[:k] if kw > 0.05 or hit_entities]
        now = time.time()
        for f in top:
            self.db.execute("UPDATE memories SET hits=hits+1, last_used=? WHERE id=?", (now, f["id"]))
        self.db.commit()
        return top

    @locked
    def related(self, text, entity=None, limit=5):
        facts = self.active()
        ranked = sorted(facts, key=lambda f: sim(text, f["content"]) + (0.3 if entity and f["entity"] == entity else 0), reverse=True)
        return ranked[:limit]

    @locked
    def write_fact(self, content, entity, importance, explicit=False, supersedes=None):
        now = time.time()
        if supersedes:
            self.db.execute("UPDATE memories SET valid_to=? WHERE id=? AND valid_to IS NULL", (now, supersedes))

        for f in self.active():
            if sim(content, f["content"]) > 0.8:
                return "noop"

        if explicit or supersedes:
            new_id = self._insert(content, entity, "fact", 0.9, importance, now)
            if supersedes:
                self.db.execute("UPDATE memories SET superseded_by=? WHERE id=?", (new_id, supersedes))
            self.db.commit()
            return "promoted"

        for p in self.active("pending"):
            if (p["entity"] == entity or not entity) and overlap(content, p["content"]) >= PROMOTE_SIM:
                self.db.execute(
                    "UPDATE memories SET status='fact', confidence=0.8, content=?, last_used=?, importance=MAX(importance, ?) WHERE id=?",
                    (content, now, importance, p["id"]))
                self.db.commit()
                return "promoted"

        self._insert(content, entity, "pending", 0.5, importance, now)
        self.db.commit()
        return "pending"

    def _insert(self, content, entity, status, conf, imp, now):
        cur = self.db.execute(
            "INSERT INTO memories (content, entity, source, status, confidence, importance, created_at, last_used) "
            "VALUES (?,?,?,?,?,?,?,?)",
            (content, entity, "user_said", status, conf, imp, now, now))
        return cur.lastrowid

    @locked
    def expire_pending(self):
        cutoff = time.time() - PENDING_TTL_DAYS * 86400
        self.db.execute("UPDATE memories SET status='expired' WHERE status='pending' AND created_at<?", (cutoff,))
        self.db.commit()

    @locked
    def dump(self, status):
        if status == "history":
            rows = self.db.execute("SELECT * FROM memories WHERE valid_to IS NOT NULL ORDER BY id")
        else:
            rows = self.db.execute("SELECT * FROM memories WHERE status=? AND valid_to IS NULL ORDER BY id", (status,))
        return [dict(r) for r in rows]

    @locked
    def due_for_consolidation(self):
        r = self.db.execute("SELECT value FROM meta WHERE key='last_consolidated'").fetchone()
        return not r or time.time() - float(r["value"]) > CONSOLIDATE_EVERY

    @locked
    def consolidate(self):
        facts = self.active()
        groups = {}
        for f in facts:
            groups.setdefault(f["entity"] or "", []).append(f)
        merged, flagged = 0, 0
        now = time.time()
        known = {(r["a"], r["b"]) for r in self.db.execute("SELECT a, b FROM conflicts")}
        retired = set()
        for items in groups.values():
            items.sort(key=lambda f: f["created_at"])
            for i, old in enumerate(items):
                for new in items[i + 1:]:
                    if old["id"] in retired or new["id"] in retired:
                        continue
                    ov = overlap(old["content"], new["content"])
                    neg_diff = has_negation(old["content"]) != has_negation(new["content"])
                    if ov >= DUP_SIM and not neg_diff:
                        self.db.execute(
                            "UPDATE memories SET valid_to=?, superseded_by=? WHERE id=?", (now, new["id"], old["id"]))
                        self.db.execute(
                            "UPDATE memories SET importance=MAX(importance, ?) WHERE id=?", (old["importance"], new["id"]))
                        retired.add(old["id"])
                        merged += 1
                    elif ov >= 0.4 and neg_diff and (old["id"], new["id"]) not in known:
                        self.db.execute("INSERT INTO conflicts (a, b, ts) VALUES (?,?,?)", (old["id"], new["id"], now))
                        flagged += 1
        self.db.execute("INSERT OR REPLACE INTO meta (key, value) VALUES ('last_consolidated', ?)", (str(now),))
        self.db.commit()
        return merged, flagged

    @locked
    def open_conflicts(self):
        rows = self.db.execute("""
            SELECT c.id, a.id AS a_id, a.content AS a_text, b.id AS b_id, b.content AS b_text
            FROM conflicts c JOIN memories a ON a.id=c.a JOIN memories b ON b.id=c.b
            WHERE c.status='open' AND a.valid_to IS NULL AND b.valid_to IS NULL ORDER BY c.id""")
        return [dict(r) for r in rows]

    @locked
    def resolve(self, cid, keep):
        c = self.db.execute("SELECT * FROM conflicts WHERE id=? AND status='open'", (cid,)).fetchone()
        if not c or keep not in (c["a"], c["b"], 0):
            return False
        now = time.time()
        if keep:
            drop = c["b"] if keep == c["a"] else c["a"]
            self.db.execute("UPDATE memories SET valid_to=?, superseded_by=? WHERE id=?", (now, keep, drop))
        self.db.execute("UPDATE conflicts SET status=? WHERE id=?", ("resolved" if keep else "both_kept", cid))
        self.db.commit()
        return True


def has_negation(text):
    t = text.lower()
    return any(n in t for n in NEGATIONS)
