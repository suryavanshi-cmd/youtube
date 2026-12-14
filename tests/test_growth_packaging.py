"""Spec 004 — packaging checks, outliers, search phrases, next-part polls. Each test names the AC it proves."""
from __future__ import annotations

import inspect
import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

from growth import keywords, outliers, packaging, poll

NOW = datetime(2026, 12, 14, tzinfo=timezone.utc)


def vid(i, views, secs=50, days=10, ch="C"):
    return {"id": f"v{i}", "title": f"t{i}", "channel": ch, "views": views, "seconds": secs,
            "published": (NOW - timedelta(days=days)).isoformat()}


class Outliers(unittest.TestCase):
    def test_ac1_lift_vs_own_median_per_format(self):
        vs = [vid(1, 100), vid(2, 200), vid(3, 300), vid(4, 1500), vid(5, 9999, days=1)]  # v5 too young
        vs += [vid(6, 50, secs=700), vid(7, 60, secs=700)]  # only 2 long videos -> skipped
        rows = outliers.score(vs, NOW)
        self.assertEqual({r["id"] for r in rows}, {"v1", "v2", "v3", "v4"})
        r4 = next(r for r in rows if r["id"] == "v4")
        self.assertEqual(r4["baseline"], 250)
        self.assertEqual(r4["lift"], 6.0)
        self.assertEqual(r4["format"], "short")

    def test_ac2_labels(self):
        self.assertEqual([outliers.label(x) for x in (5, 2, 1.5, 1.2)], ["huge", "strong", "mild", ""])

    def test_ac3_topic_stubs_never_invent_fit(self):
        rows = outliers.top(outliers.score([vid(1, 100), vid(2, 100), vid(3, 100), vid(4, 900)], NOW))
        stub = outliers.as_topic_candidates(rows)[0]
        self.assertEqual(stub["demand_views"], 900)
        self.assertIsNone(stub["fit"])
        self.assertIsNone(stub["marathi_competitors"])
        self.assertTrue(stub["sources"][0].startswith("https://youtu.be/"))

    def test_ac4_report_has_lift_with_and_without_data(self):
        from growth import __main__ as cli
        with tempfile.TemporaryDirectory() as d:
            rep = cli.build_report(Path(d), "2026-12-14")
            self.assertEqual(rep["lift"], {"top": [], "bottom": []})
        metrics = {f"x{i}": {"video": f"x{i}", "format": "shorts", "views": v, "duration_seconds": 55}
                   for i, v in enumerate([100, 200, 300, 400, 2000])}
        vids = {k: {"published": "2026-12-01", "format": "shorts"} for k in metrics}
        lift = cli._lift_summary(metrics, vids)
        self.assertEqual(lift["top"][0]["video"], "x4")
        self.assertEqual(lift["bottom"][0]["video"], "x0")

    def test_iso_seconds(self):
        self.assertEqual(outliers.iso_seconds("PT1M5S"), 65)
        self.assertEqual(outliers.iso_seconds("PT1H"), 3600)


class Keywords(unittest.TestCase):
    def test_ac5_score_is_sum_of_rank_points(self):
        fake = {"ai": ["ai marathi", "ai tools"]}
        rows = keywords.rank(["ai"], lambda q: ["ai marathi", "ai tools"] if q in ("ai", "ai मराठी") else ["ai tools"], pause=0)
        by = {r["phrase"]: r for r in rows}
        self.assertEqual(by["ai marathi"]["score"], 20)
        self.assertEqual(by["ai marathi"]["queries"], 2)
        n = len(keywords.queries(["ai"]))
        self.assertEqual(by["ai tools"]["score"], 9 * 2 + 10 * (n - 2))
        self.assertTrue(fake)

    def test_run_writes_files_offline(self):
        with tempfile.TemporaryDirectory() as d:
            keywords.run(["ai"], data_dir=Path(d), fetch=lambda q: ["ai marathi"])
            self.assertTrue((Path(d) / "keywords.md").exists())
            self.assertEqual(json.loads((Path(d) / "keywords.json").read_text())[0]["phrase"], "ai marathi")


def brief(title="Neural network marathi: मेंदूसारखं गणित", vo="ChatGPT ला एकही शब्द समजत नाही. तरी तो लिहितो."):
    return {"id": "x", "title": title, "scenes": [{"voiceover": vo}]}


def good_pkg():
    hooks = [{"text": "ChatGPT ला एकही शब्द समजत नाही", "formula": "paradox",
              "checks": {"stop": 2, "open_loop": 2, "specific": 2, "match": 2, "drawable": 1}}]
    hooks += [{"text": f"h{i}", "formula": f, "checks": {"stop": 1}} for i, f in enumerate(["number", "flip", "then_now", "mistake"])]
    titles = [{"text": f"t{i}", "angle": a} for i, a in enumerate(packaging.TITLE_ANGLES * 2)]
    thumbs = [{"words": "मेंदू की गणित?", "emotion": "curiosity"}, {"words": "१ आणि ०", "emotion": "surprise"}]
    return {"keyword": "neural network", "hooks": hooks, "titles": titles, "thumbnails": thumbs}


class Packaging(unittest.TestCase):
    def test_ac6_missing_sidecar_long_title_and_greeting_warn(self):
        r = packaging.check(brief(title="x" * 61 + " #Shorts", vo="नमस्कार मित्रांनो, आज..."), None)
        self.assertEqual(r["status"], "WARN")
        text = " ".join(r["warn"])
        self.assertIn("packaging.json", text)
        self.assertIn("61 chars", text)
        self.assertIn("greeting", text)
        self.assertNotIn("WARN", [w for w in r["warn"] if "#Shorts" in w])

    def test_ac7_good_packaging_passes(self):
        r = packaging.check(brief(), good_pkg())
        self.assertEqual(r["status"], "PASS", r["warn"])

    def test_ac7_each_rule_warns(self):
        p = good_pkg(); p["hooks"] = p["hooks"][:2]
        self.assertTrue(any("hook options" in w for w in packaging.check(brief(), p)["warn"]))
        p = good_pkg(); p["titles"] = [t for t in p["titles"] if t["angle"] != "story"]
        self.assertTrue(any("story" in w for w in packaging.check(brief(), p)["warn"]))
        p = good_pkg(); p["keyword"] = "मेंदूसारखं गणित"
        self.assertEqual(packaging.check(brief(title="x" * 45 + " मेंदूसारखं गणित"), p)["status"], "WARN")
        p = good_pkg(); p["thumbnails"][0]["words"] = "Neural network marathi"
        self.assertTrue(any("repeats the title" in w for w in packaging.check(brief(), p)["warn"]))
        self.assertTrue(any("start with the best" in w for w in packaging.check(brief(vo="वेगळी सुरुवात"), good_pkg())["warn"]))

    def test_ac10_packaging_never_blocks(self):
        self.assertNotIn("BLOCK", inspect.getsource(packaging).replace("never BLOCK", "").replace("owns blocking", ""))


class Poll(unittest.TestCase):
    def test_ac8_votes(self):
        opts = ["CNN", "RNN"]
        self.assertEqual(poll.vote_of("1", opts), 1)
        self.assertEqual(poll.vote_of(" २ ", opts), 2)
        self.assertEqual(poll.vote_of("option 2!", opts), 2)
        self.assertEqual(poll.vote_of("मला CNN बघायचंय", opts), 1)
        self.assertIsNone(poll.vote_of("CNN आणि RNN दोन्ही", opts))
        self.assertIsNone(poll.vote_of("3", opts))
        cs = [{"author": "a", "text": "1", "published": "2026-12-01"}, {"author": "a", "text": "2", "published": "2026-12-02"},
              {"author": "b", "text": "2", "published": "2026-12-01"}, {"author": "c", "text": "nice", "published": "2026-12-01"}]
        r = poll.count(cs, opts)
        self.assertEqual(r["votes"], [0, 2])
        self.assertEqual(r["winner"], "RNN")
        self.assertIsNone(poll.count([{"author": "a", "text": "1"}, {"author": "b", "text": "2"}], opts)["winner"])

    def test_ac10_poll_only_reads(self):
        src = inspect.getsource(poll)
        for w in ("insert(", ".update(", ".delete(", "setModerationStatus"):
            self.assertNotIn(w, src)


class PhoneSheet(unittest.TestCase):
    def test_ac9_phone_sheet_in_report(self):
        from explainer import qa
        self.assertIn('rep["phone_sheet"]', inspect.getsource(qa.run))
        with mock.patch.object(qa.subprocess, "run") as run:
            out = qa.phone_sheet(Path("v.mp4"), Path("phone.jpg"))
            args = run.call_args[0][0]
        self.assertEqual(out, Path("phone.jpg"))
        self.assertIn("fps=1/3,scale=360:-2,tile=6x4", args)


if __name__ == "__main__":
    unittest.main()
