"""Tiny append-only SQLite event store for the Sunday orchestration PoC."""
import json
import sqlite3
from datetime import datetime
from hashlib import sha256


class EventStore:
    def __init__(self, path):
        self.path = str(path)
        with sqlite3.connect(self.path) as db:
            db.execute("CREATE TABLE IF NOT EXISTS events (seq INTEGER PRIMARY KEY AUTOINCREMENT, event_id TEXT NOT NULL UNIQUE, kind TEXT NOT NULL, body TEXT NOT NULL, timestamp TEXT NOT NULL)")
            db.execute("CREATE TRIGGER IF NOT EXISTS events_no_update BEFORE UPDATE ON events BEGIN SELECT RAISE(ABORT, 'append-only'); END")
            db.execute("CREATE TRIGGER IF NOT EXISTS events_no_delete BEFORE DELETE ON events BEGIN SELECT RAISE(ABORT, 'append-only'); END")

    def append(self, kind, body, timestamp, event_id=None):
        event_id = event_id or sha256(json.dumps({"kind": kind, "body": body, "timestamp": timestamp}, sort_keys=True).encode()).hexdigest()
        with sqlite3.connect(self.path) as db:
            previous = db.execute("SELECT timestamp FROM events ORDER BY seq DESC LIMIT 1").fetchone()
            if previous and datetime.fromisoformat(timestamp) < datetime.fromisoformat(previous[0]):
                raise ValueError("event timestamp is out of order")
            try:
                db.execute("INSERT INTO events(event_id, kind, body, timestamp) VALUES (?, ?, ?, ?)", (event_id, kind, json.dumps(body, sort_keys=True), timestamp))
            except sqlite3.IntegrityError as error:
                raise ValueError("replayed event") from error

    def read(self):
        with sqlite3.connect(self.path) as db:
            return [{"kind": k, "body": json.loads(b), "timestamp": t} for k, b, t in db.execute("SELECT kind, body, timestamp FROM events ORDER BY seq")]
