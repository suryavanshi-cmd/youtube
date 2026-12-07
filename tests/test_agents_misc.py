import csv

from agents.analytics import import_csv, summarize
from agents.core.base import NeedsHuman
from agents.research import ResearchAgent
from agents.research.agent import validate_ideas
from agents.core.base import GateError

from helpers import TempStudio


class ResearchTests(TempStudio):
    def test_manual_provider_writes_prompt(self):
        from unittest import mock
        from agents.research import agent as research_agent
        with mock.patch.object(research_agent, "OUT_DIR", self.tmp / "ideas"), self.assertRaises(NeedsHuman) as ctx:
            ResearchAgent().run_for_channel(self.cfg, "marathi_sense")
        text = ctx.exception.path.read_text(encoding="utf-8")
        self.assertIn("Marathi Sense", text)
        self.assertIn("Maharashtra culture", text)

    def test_ideas_validation(self):
        good = {"ideas": [{"title": "t", "hook": "h", "angle": "a", "kind": "factual", "sources": ["https://x.org"]}]}
        self.assertEqual(len(validate_ideas(good)), 1)
        good["ideas"][0]["sources"] = []
        with self.assertRaises(GateError):
            validate_ideas(good)


class AnalyticsTests(TempStudio):
    def test_import_and_summary(self):
        path = self.tmp / "studio.csv"
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["Content", "Video title", "Views", "Watch time (hours)", "Average percentage viewed (%)", "Likes", "Shares"])
            w.writerow(["Total", "", "1,600", "10", "", "", ""])
            w.writerow(["vid1", "Fort facts", "1,000", "5", "72.5", "50", "10"])
            w.writerow(["vid2", "River story", "500", "3", "41", "5", "1"])
            w.writerow(["vid3", "Old map", "100", "2", "38", "1", "0"])
        self.assertEqual(import_csv(self.store, path, "marathi_sense", "2026-12-07"), 3)
        s = summarize(self.store, "marathi_sense")
        self.assertEqual(s["videos"], 3)
        self.assertEqual(s["total_views"], 1600)
        self.assertEqual(s["top_retention"][0]["title"], "Fort facts")
        self.assertTrue(s["suggestions"])
