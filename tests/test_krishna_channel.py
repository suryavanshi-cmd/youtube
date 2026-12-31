import json
import tempfile
import unittest
from pathlib import Path

from explainer import audit, brief, templates
from explainer.paths import ROOT
from factory.topics.krishna_stories import EPISODES, write_episode


class KrishnaChannelTests(unittest.TestCase):
    def test_three_krishna_template_registered_and_indexed(self):
        reg = templates.registry()
        self.assertIn("html:three_krishna", reg)
        idx = json.loads((ROOT / "explainer" / "html" / "templates" / "index.json").read_text(encoding="utf-8"))
        self.assertIn("three_krishna", idx)
        self.assertTrue((ROOT / "explainer" / "html" / "templates" / "three_krishna.js").is_file())

    def test_paired_krishna_channels_configured_disabled_by_default(self):
        cfg = json.loads((ROOT / "factory" / "channels.json").read_text(encoding="utf-8"))
        chans = {c["id"]: c for c in cfg["channels"]}
        self.assertIn("krishna_katha_hi", chans)
        self.assertIn("krishna_tales_en", chans)
        self.assertEqual(chans["krishna_katha_hi"]["language"], "hi")
        self.assertEqual(chans["krishna_tales_en"]["language"], "en")
        self.assertFalse(chans["krishna_katha_hi"]["enabled"])
        self.assertFalse(chans["krishna_tales_en"]["enabled"])

    def test_hindi_and_english_story_briefs_validate_and_audit_high(self):
        with tempfile.TemporaryDirectory() as td:
            out_root = Path(td)
            for ep in EPISODES:
                paths = write_episode(ep, langs=("hi", "en"), out_root=out_root)
                self.assertEqual(len(paths), 2)
                for p in paths:
                    b = brief.load(p)
                    brief.check_channel(b)
                    report = audit.audit_brief(b)
                    self.assertTrue(report["ok"], report)
                    self.assertGreaterEqual(report["retention_score"], 95, report)
                    self.assertGreaterEqual(report["cues"], 6, report)


if __name__ == "__main__":
    unittest.main()
