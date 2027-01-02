import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from growth import seo  # noqa: E402

BRIEFS = {p.parent.name: json.loads(p.read_text(encoding="utf-8")) for p in sorted((ROOT / "explainers").glob("*/brief.json"))}


def _ts(line: str) -> int:
    parts = [int(x) for x in line.split()[0].split(":")]
    return sum(v * 60 ** i for i, v in enumerate(reversed(parts)))


class SeoTests(unittest.TestCase):
    def test_every_brief_meets_youtube_limits(self):
        for bid, b in BRIEFS.items():
            with self.subTest(bid):
                m = seo.metadata(b)
                self.assertLessEqual(len(m["title"]), 100)
                self.assertLessEqual(len(m["description"]), 5000)
                self.assertNotRegex(m["description"], "[<>]")
                self.assertLessEqual(sum(len(t) + (2 if " " in t else 0) + 1 for t in m["tags"]), 500)
                tags = m["description"].rstrip().splitlines()[-1].split()
                self.assertEqual(len(re.findall(r"(?<!\S)#[^\s#]+", m["description"])), len(tags))
                self.assertLessEqual(len(tags), seo.MAX_HASHTAGS)
                self.assertEqual(tags[:3], seo.LEAD_HASHTAGS)
                self.assertEqual(len(tags), len(set(t.lower() for t in tags)))
                self.assertIn(seo.AI_NOTE, m["description"])
                self.assertEqual((m["categoryId"], m["defaultAudioLanguage"]), ("27", "mr"))

    def test_shorts_end_with_shorts_hashtag(self):
        m = seo.metadata(BRIEFS["zero-to-ai-05-neural-networks"])
        self.assertTrue(m["description"].rstrip().endswith("#Shorts"))
        self.assertIn("📌 या व्हिडिओत:", m["description"])

    def test_long_form_chapters_follow_youtube_rules(self):
        m = seo.metadata(BRIEFS["zero-to-ai-l01-bits-binary"])
        self.assertNotIn("after render", m["description"])
        block = m["description"].split("⏱️ Chapters\n", 1)[1].split("\n\n", 1)[0].splitlines()
        self.assertGreaterEqual(len(block), 3)
        self.assertTrue(block[0].startswith("0:00 "))
        starts = [_ts(x) for x in block]
        self.assertTrue(all(b - a >= 10 for a, b in zip(starts, starts[1:])))

    def test_sources_are_listed(self):
        b = BRIEFS["zero-to-ai-05-neural-networks"]
        d = seo.description(b)
        for s in b["sources"]:
            self.assertIn(s, d)


class MatchTests(unittest.TestCase):
    def test_newest_upload_wins_and_unknown_is_skipped(self):
        try:
            sys.path.insert(0, str(ROOT / "tools"))
            import youtube_publish as yp
        except ImportError as e:  # google client libs not installed
            self.skipTest(str(e))
        title = BRIEFS["zero-to-ai-l01-bits-binary"]["title"]
        vids = [
            {"id": "old", "snippet": {"title": title, "publishedAt": "2026-12-14T00:00:00Z"}, "status": {"privacyStatus": "private"}},
            {"id": "new", "snippet": {"title": title, "publishedAt": "2026-12-15T00:00:00Z"}, "status": {"privacyStatus": "private"}},
            {"id": "x", "snippet": {"title": "something else", "publishedAt": "2026-12-15T00:00:00Z"}, "status": {"privacyStatus": "private"}},
        ]
        rows = {r["video_id"]: r for r in yp.match_briefs(vids, BRIEFS)}
        self.assertEqual(rows["new"]["action"], "publish")
        self.assertTrue(rows["old"]["action"].startswith("skip: duplicate"))
        self.assertTrue(rows["x"]["action"].startswith("skip: no matching brief"))


if __name__ == "__main__":
    unittest.main()
