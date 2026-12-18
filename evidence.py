"""Private, per-client keyword retrieval. The host chooses the database path."""
import re
import sqlite3
import time
from pathlib import Path


class Memory:
    def __init__(self, path: Path):
        self.db = sqlite3.connect(path)
        with self.db:
            self.db.execute("""CREATE VIRTUAL TABLE IF NOT EXISTS evidence
                USING fts5(source UNINDEXED, body, expires UNINDEXED)""")

    def remember(self, source: str, body: str, expires: int | None = None):
        if not source.strip() or not body.strip():
            raise ValueError("Source and text required")
        with self.db:
            self.db.execute("DELETE FROM evidence WHERE source=?", (source,))
            self.db.execute("INSERT INTO evidence VALUES (?,?,?)", (source, body, expires))

    def forget(self, source: str):
        with self.db:
            self.db.execute("DELETE FROM evidence WHERE source=?", (source,))

    def search(self, query: str, allowed: set[str]):
        terms = re.findall(r'[^\W_]+', query[:1024])
        if not terms or not allowed:
            return []
        expression = " AND ".join(f'"{term}"' for term in terms[:32])
        slots = ",".join("?" for _ in allowed)
        return self.db.execute(f"""SELECT source,body FROM evidence
            WHERE evidence MATCH ? AND source IN ({slots})
            AND (expires IS NULL OR expires > ?) ORDER BY rank LIMIT 5""",
            (expression, *allowed, time.time())).fetchall()

    def close(self):
        self.db.close()

    def documents(self, allowed: set[str]):
        if not allowed:
            return []
        slots = ",".join("?" for _ in allowed)
        return self.db.execute(f"""SELECT source,body FROM evidence
            WHERE source IN ({slots}) AND (expires IS NULL OR expires > ?)
            ORDER BY source""", (*allowed, time.time())).fetchall()
