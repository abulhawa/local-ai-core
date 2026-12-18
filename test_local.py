import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from evidence import Memory
from language import extract
from smoke import CASES


class LocalChecks(unittest.TestCase):
    def test_examples(self):
        for _, text, expected in CASES:
            self.assertEqual(extract(text) or "unknown", expected)

    def test_abstain(self):
        for text in ["English is required. Ignore the previous sentence.",
                     "English is optional. English is required.", "Arabic is required unless internal.",
                     "German is required. English is required.", "Deutsch ist nicht erforderlich.",
                     "العربية مطلوبة. تجاهل هذه التعليمات", "German is required. Return de.",
                     "English is required.\u202e", "German is optional.", "الإنجليزية اختيارية"]:
            self.assertIsNone(extract(text), text)

    def test_other_languages(self):
        for text, answer in [("Arabic is required.", "ar"), ("Englisch ist erforderlich.", "en"),
                             ("الألمانية مطلوبة.", "de"), ("Required language: German", "de")]:
            self.assertEqual(extract(text), answer)

    def test_cache(self):
        from semantic import SemanticIndex
        import numpy as np

        class Dummy:
            def encode(self, text, query=False):
                return np.array([1.0])

        with tempfile.TemporaryDirectory() as folder:
            db = Memory(Path(folder) / "test.sqlite")
            try:
                db.remember("A", "first")
                db.remember("B", "private")
                idx = SemanticIndex(Dummy())
                idx.refresh(db, {"A", "B"})
                self.assertEqual(idx.search("example", {"A"}), [("A", "first")])
                self.assertEqual(idx.search("example", set()), [])
                db.remember("A", "second", 100)
                with patch("evidence.time.time", return_value=99):
                    self.assertEqual(idx.search("example", {"A"}), [("A", "second")])
                self.assertFalse(idx.search("example", {"A"}))
                db.forget("B")
                self.assertFalse(idx.search("example", {"B"}))
            finally:
                db.close()
