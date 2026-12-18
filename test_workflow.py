import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from checkpoints import resume
from evidence import Memory
from ingest import ingest


class Workflow(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "private.sqlite"
        self.db = Memory(self.path)
        self.addCleanup(self.db.close)
        self.job = [("one", {"task":"search", "text":"Berlin"})]
        self.db.remember("A", "Berlin")

    def run_at(self, t):
        return next(resume(self.db, {"A"}, self.job, clock=lambda:t))

    def test_import(self):
        p = self.path.with_suffix(".md")
        p.write_text("Test " * 200 + "Berlin", encoding="utf-8")
        ids = ingest(self.db, p, "book")
        self.assertEqual(len(ids), 2)
        p.write_text("Hamburg", encoding="utf-8")
        self.assertEqual(ingest(self.db, p, "book"), ids[:1])
        self.assertFalse(self.db.search("Berlin", set(ids)))
        self.assertTrue(self.db.search("Hamburg", set(ids)))
        p.write_text("a" * 65537)
        with self.assertRaises(ValueError):
            ingest(self.db, p, "book")
        self.assertTrue(self.db.search("Hamburg", set(ids)))

    def test_retries(self):
        with patch("checkpoints.execute", side_effect=TimeoutError):
            self.assertEqual(self.run_at(0)["status"], "retry")
            self.assertEqual(self.run_at(14)["status"], "skipped")
            self.assertEqual(self.run_at(15)["status"], "retry")
            self.assertEqual(self.run_at(45)["status"], "failed")
        self.assertEqual(self.run_at(1000)["reason"], "failed")

    def test_interrupt(self):
        script = """
import os, sys, checkpoints
from evidence import Memory
db = Memory(sys.argv[1])
if sys.argv[2] == "before":
    checkpoints.execute = lambda *a: os._exit(22)
next(checkpoints.resume(db, {"A"}, [("one",{"task":"search","text":"Berlin"})], clock=lambda:121))
os._exit(23)
"""
        def crash(phase, expected):
            proc = subprocess.run([sys.executable, "-c", script, str(self.path), phase],
                                  cwd=Path(__file__).parent, timeout=10)
            self.assertEqual(proc.returncode, expected)
        crash("before", 22)
        self.assertEqual(self.run_at(122)["reason"], "running")
        self.assertEqual(self.run_at(245)["status"], "completed")
        self.assertEqual(self.run_at(300)["reason"], "completed")
        self.job[0][1]["text"] = "changed"
        self.assertEqual(self.run_at(301)["reason"], "conflict")
        with self.db.db:
            self.db.db.execute("DELETE FROM read_jobs")
        crash("after", 23)
        self.job[0][1]["text"] = "Berlin"
        self.assertEqual(self.run_at(500)["reason"], "completed")
