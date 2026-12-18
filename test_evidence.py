import tempfile
import unittest
from pathlib import Path

from evidence import Memory


class EvidenceTest(unittest.TestCase):
    def test_persistence_permissions_and_correction(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "memory.sqlite"
            m = Memory(path)
            m.remember("A", "Berlin Deutsch العربية")
            m.remember("B", "Berlin", 1)
            m.close()
            m = Memory(path)
            try:
                for word in ["Berlin", "deutsch", "العربية"]:
                    self.assertEqual(m.search(word, {"A", "B"}), [("A", "Berlin Deutsch العربية")])
                self.assertFalse(m.search("Berlin", {"B"}))
                self.assertFalse(m.search("Berlin", set()))
                self.assertFalse(m.search('***"', {"A"}))
                m.remember("A", "English")
                self.assertFalse(m.search("Berlin", {"A"}))
                self.assertTrue(m.search("English", {"A"}))
                m.forget("A")
                self.assertFalse(m.search("English", {"A"}))
            finally:
                m.close()

    def test_batch_isolation(self):
        from core import batch
        with tempfile.TemporaryDirectory() as folder:
            m = Memory(Path(folder) / "memory.sqlite")
            try:
                m.remember("A", "Berlin")
                m.remember("B", "Berlin Hamburg")
                rows = list(batch(m, {"A"}, [
                    "invalid", '{"task":"shell","text":"whoami"}',
                    '{"task":"search","text":"Hamburg","allow":["B"]}',
                    '{"task":"search","text":"Hamburg"}',
                    '{"task":"required_language","text":"German"}',
                    '{"task":"search","text":"Berlin"}']))
                self.assertEqual([r["status"] for r in rows],
                                 ["blocked"] * 3 + ["abstained"] * 2 + ["completed"])
                self.assertEqual(rows[-1]["evidence"], [{"source":"A", "text":"Berlin"}])
            finally:
                m.close()
