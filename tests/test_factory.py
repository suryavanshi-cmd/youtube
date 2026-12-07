import copy
import json
import tempfile
import unittest
from pathlib import Path
from factory.__main__ import ROOT, load_config, validate_brief, queue_brief

class FactoryTests(unittest.TestCase):
    def setUp(self):
        self.cfg = load_config()
        self.brief = json.loads((ROOT/"factory/examples/original_story.json").read_text())

    def test_disabled(self):
        self.assertFalse(self.cfg["publishing_enabled"])
        self.assertEqual(len(self.cfg["channels"]), 10)
        self.assertTrue(all(not c["enabled"] for c in self.cfg["channels"]))

    def test_valid(self):
        validate_brief(self.brief, self.cfg)

    def test_factual_requires_sources(self):
        self.brief["kind"] = "factual"
        with self.assertRaises(ValueError):
            validate_brief(self.brief, self.cfg)

    def test_rights_gate(self):
        self.brief["rights_confirmed"] = False
        with self.assertRaises(ValueError):
            validate_brief(self.brief, self.cfg)

    def test_dedupe_and_per_channel_limit(self):
        with tempfile.TemporaryDirectory() as d:
            db = Path(d)/"queue.db"
            self.assertEqual(queue_brief(self.brief,self.cfg,"2026-12-07",db), 2)
            self.assertEqual(queue_brief(self.brief,self.cfg,"2026-12-07",db), 0)
            changed = copy.deepcopy(self.brief)
            changed["title"] = "Another story"
            with self.assertRaises(ValueError):
                queue_brief(changed,self.cfg,"2026-12-07",db)

    def test_global_limit_atomic(self):
        with tempfile.TemporaryDirectory() as d:
            db = Path(d)/"queue.db"
            self.cfg["daily_limit"] = 1
            with self.assertRaises(ValueError):
                queue_brief(self.brief,self.cfg,"2026-12-07",db)
            self.cfg["daily_limit"] = 5
            self.assertEqual(queue_brief(self.brief,self.cfg,"2026-12-07",db),2)

if __name__ == "__main__":
    unittest.main()
