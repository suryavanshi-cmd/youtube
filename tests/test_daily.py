import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from factory import daily


class DailyQueueTests(unittest.TestCase):
    def test_real_queue_loads_and_ids_follow_series(self):
        q = daily.load()
        self.assertGreaterEqual(len(q["items"]), 10)
        for i in q["items"]:
            self.assertTrue(i["id"].startswith(f"zero-to-ai-{i['part']}-"), i["id"])

    def test_next_prefers_scripted_then_todo(self):
        q = {"items": [{"id": "a", "part": "1", "topic": "A", "status": "uploaded"},
                       {"id": "b", "part": "2", "topic": "B", "status": "todo"},
                       {"id": "c", "part": "3", "topic": "C", "status": "scripted"}]}
        self.assertEqual(daily.next_item(q)["id"], "c")
        q["items"][2]["status"] = "built"
        self.assertEqual(daily.next_item(q)["id"], "b")
        q["items"][1]["status"] = "failed"
        self.assertIsNone(daily.next_item(q))

    def test_mark_dash_keeps_status_and_adds_extra(self):
        q = {"items": [{"id": "a", "part": "1", "topic": "A", "status": "built"}]}
        daily.mark(q, "a", "-", r2_key="marathi_sense/a.mp4", youtube_id="")
        self.assertEqual(q["items"][0]["status"], "built")
        self.assertEqual(q["items"][0]["r2_key"], "marathi_sense/a.mp4")
        self.assertNotIn("youtube_id", q["items"][0])
        with self.assertRaises(ValueError):
            daily.mark(q, "a", "published")

    def test_next_skips_ids_already_in_cloud_schedule(self):
        q = {"items": [{"id": "a", "part": "1", "topic": "A", "status": "todo"},
                       {"id": "b", "part": "2", "topic": "B", "status": "todo"}]}
        self.assertEqual(daily.next_item(q, skip={"a"})["id"], "b")
        self.assertIsNone(daily.next_item(q, skip={"a", "b"}))
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "schedule.json"
            p.write_text(json.dumps({"queue": [{"id": "a"}]}), encoding="utf-8")
            self.assertEqual(daily.scheduled_ids(p), {"a"})
            self.assertEqual(daily.scheduled_ids(Path(td) / "missing.json"), set())

    def test_duplicate_ids_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "q.json"
            p.write_text(json.dumps({"items": [{"id": "x"}, {"id": "x"}]}), encoding="utf-8")
            with self.assertRaises(ValueError):
                daily.load(p)

    def test_next_cli_prints_github_outputs(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            daily.main(["next"])
        out = dict(line.split("=", 1) for line in buf.getvalue().splitlines())
        self.assertIn(out["found"], {"true", "false"})
        if out["found"] == "true":
            self.assertTrue({"id", "part", "topic", "prev_topic", "next_topic", "has_brief"} <= out.keys())
            self.assertNotIn("\n", out["topic"])


if __name__ == "__main__":
    unittest.main()
