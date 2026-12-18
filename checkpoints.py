"""Checkpoints for finite batches of read-only work owned by a trusted client."""
import hashlib
import json
import re
import sqlite3
import time
from core import execute


def resume(memory, allowed, jobs, index=None, *, clock=time.time):
    """Supply stable IDs in one client DB. Never store request text or excerpts."""
    db = memory.db
    with db:
        db.execute("""CREATE TABLE IF NOT EXISTS read_jobs (
            id TEXT PRIMARY KEY, digest TEXT NOT NULL, state TEXT NOT NULL,
            attempts INTEGER NOT NULL, retry_after INTEGER NOT NULL)""")
    for job_id, request in jobs:
        if not isinstance(job_id, str) or not re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", job_id):
            yield {"status": "blocked", "reason": "invalid_id"}
            continue
        data = json.dumps([request, sorted(allowed)], sort_keys=True, ensure_ascii=True)
        digest = hashlib.sha256(data.encode()).hexdigest()
        now = int(clock())
        with db:
            row = db.execute("""INSERT INTO read_jobs VALUES(?,?,'running',1,?)
                ON CONFLICT(id) DO UPDATE SET state='running', attempts=attempts+1,
                    retry_after=excluded.retry_after
                WHERE digest=excluded.digest AND state IN ('running','retry')
                  AND retry_after<=? AND attempts<3 RETURNING attempts""",
                             (job_id, digest, now+120, now)).fetchone()
        if not row:
            saved, state, tries, retry_after = db.execute(
                "SELECT digest,state,attempts,retry_after FROM read_jobs WHERE id=?", (job_id,)
            ).fetchone()
            if digest != saved:
                state = "conflict"
            elif state == "running" and tries >= 3 and now >= retry_after:
                state = "failed"
            yield {"id": job_id, "status": "skipped", "reason": state}
            continue
        attempt, = row
        try:
            result = execute(memory, allowed, request, index)
        except (OSError, sqlite3.OperationalError, TimeoutError):
            result = {"status": "retry" if attempt < 3 else "failed"}
        with db:
            saved = db.execute("""UPDATE read_jobs SET state=?, retry_after=?
                WHERE id=? AND attempts=? AND state='running'""",
                (result["status"], int(clock()) + 15 * 2**(attempt-1), job_id, attempt))
        if saved.rowcount:
            yield {"id": job_id, **result}
        else:
            yield {"id": job_id, "status": "skipped", "reason": "lease_lost"}
