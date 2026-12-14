import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from factory import cloud_scheduler as cs


class CloudSchedulerTests(unittest.TestCase):
    def test_pick_next_skips_completed_and_disabled(self):
        schedule = {
            "queue": [
                {"id": "vid-1", "brief": "explainers/zero-to-ai", "enabled": True},
                {"id": "vid-2", "brief": "explainers/zero-to-ai", "enabled": False},
                {"id": "vid-3", "brief": "explainers/zero-to-ai", "enabled": True},
            ]
        }
        ledger = {"entries": [{"id": "vid-1", "status": "uploaded_private"}]}
        nxt = cs.pick_next_item(schedule, ledger)
        self.assertIsNotNone(nxt)
        self.assertEqual(nxt["id"], "vid-3")

    def test_build_private_upload_args_enforces_private_only(self):
        with tempfile.TemporaryDirectory() as td:
            meta = Path(td) / "demo.json"
            meta.write_text(json.dumps({
                "file": "videos/demo.mp4",
                "title": "Demo Marathi Title",
                "description": "Demo desc",
                "tags": ["मराठी", "AI"],
                "category": "27",
                "made_for_kids": False,
                "channel": "marathi_sense",
            }), encoding="utf-8")
            args = cs.build_private_upload_args(meta)
            self.assertIn("--privacy", args)
            self.assertEqual(args[args.index("--privacy") + 1], "private")
            self.assertIn("--not-made-for-kids", args)
            self.assertNotIn("--approve-publish", args)
            self.assertNotIn("--publish-at", args)
            self.assertNotIn("public", args)
            self.assertNotIn("unlisted", args)

            # Secondary channel adds --channel flag
            args_ch = cs.build_private_upload_args(meta, channel="fakt_60_seconds")
            self.assertIn("--channel", args_ch)
            self.assertEqual(args_ch[args_ch.index("--channel") + 1], "fakt_60_seconds")

    def test_run_item_full_mocked_r2_and_youtube_private_draft(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            bid = "demo-cloud"
            (root / "explainers" / bid).mkdir(parents=True)
            (root / "explainers" / bid / "brief.json").write_text("{}", encoding="utf-8")
            (root / "build" / bid / "qa").mkdir(parents=True)
            (root / "build" / bid / "qa" / "report.json").write_text(
                json.dumps({"ok": True, "seconds": 62.5, "lufs": -14.1}), encoding="utf-8"
            )
            (root / "build" / bid / "qa" / "contact.jpg").write_bytes(b"jpg")
            (root / "videos").mkdir(parents=True)
            (root / "videos" / f"{bid}.mp4").write_bytes(b"mp4data")
            (root / "videos" / f"{bid}.jpg").write_bytes(b"jpg")
            (root / "videos" / f"{bid}.json").write_text(json.dumps({
                "file": f"videos/{bid}.mp4",
                "title": "Cloud Demo",
                "description": "Desc",
                "tags": ["AI"],
                "category": "27",
                "made_for_kids": False,
                "channel": "marathi_sense",
            }), encoding="utf-8")
            ledger_path = root / "factory" / "published_ledger.json"

            calls = []
            def _fake_run(cmd, *, env=None):
                calls.append(cmd)
                res = mock.MagicMock()
                if any("upload.py" in str(c) for c in cmd):
                    res.stdout = "Upload accepted: https://www.youtube.com/watch?v=AbCdEf12345\nVisibility: private\n"
                else:
                    res.stdout = "OK\n"
                return res

            r2_uploads = []
            def _fake_r2(path, key=None, **kw):
                r2_uploads.append((Path(path).name, key, kw.get("dry_run")))
                return {"url": f"https://r2.example.com/{key}"}

            sched = {"default_voice_provider": "google", "default_voice": "mr-IN-Chirp3-HD-Charon", "queue": []}
            ledger = {"entries": []}
            item = {"id": bid, "brief": f"explainers/{bid}", "channel": "marathi_sense"}

            with mock.patch.object(cs, "ROOT", root), \
                 mock.patch.object(cs, "_run_cmd", side_effect=_fake_run), \
                 mock.patch.object(cs.storage, "r2_ready", return_value=(True, [])), \
                 mock.patch.object(cs.storage, "upload_to_r2", side_effect=_fake_r2), \
                 mock.patch.dict(os.environ, {"YOUTUBE_TOKEN_JSON": "{}"}, clear=False):
                entry = cs.run_item(item, schedule=sched, ledger=ledger, ledger_path=ledger_path)

            self.assertEqual(entry["status"], "uploaded_private")
            self.assertEqual(entry["youtube_id"], "AbCdEf12345")
            self.assertEqual(entry["studio_url"], "https://studio.youtube.com/video/AbCdEf12345/edit")
            self.assertIn(f"/{bid}.mp4", entry["r2_url"])
            self.assertEqual(len(r2_uploads), 3)
            self.assertTrue(ledger_path.is_file())
            saved = json.loads(ledger_path.read_text(encoding="utf-8"))
            self.assertEqual(len(saved["entries"]), 1)

    def test_youtube_daily_cap_defers_upload_to_r2(self):
        from datetime import datetime, timezone
        now = datetime(2026, 12, 14, 12, 0, tzinfo=timezone.utc)
        recent = [{"id": f"v{i}", "youtube_id": f"y{i}", "built_at": "2026-12-14T0%d:00:00Z" % i} for i in range(6)]
        old = [{"id": "old", "youtube_id": "yo", "built_at": "2026-12-12T00:00:00Z"},
               {"id": "r2only", "youtube_id": "", "built_at": "2026-12-14T11:00:00Z"}]
        self.assertEqual(cs.youtube_uploads_last_24h({"entries": recent + old}, now=now), 6)
        self.assertTrue(cs.youtube_cap_reached({}, {"entries": recent}, now=now))
        self.assertFalse(cs.youtube_cap_reached({}, {"entries": recent[:5]}, now=now))
        self.assertFalse(cs.youtube_cap_reached({"youtube_daily_cap": 7}, {"entries": recent}, now=now))

    def test_schedule_and_workflow_files_valid(self):
        sched = cs.load_schedule()
        self.assertEqual(sched["runs_per_day"], 1)
        self.assertEqual(sched["youtube_daily_cap"], 6)
        self.assertEqual(sched["cadence"]["longform_per_week"], 1)
        self.assertTrue(3 <= sched["cadence"]["shorts_per_week"] <= 5)
        self.assertGreaterEqual(len(sched["queue"]), 1)
        for item in sched["queue"]:
            self.assertTrue((cs.ROOT / item["brief"] / "brief.json").is_file(), item)

        wf = (cs.ROOT / ".github" / "workflows" / "daily-factory.yml").read_text(encoding="utf-8")
        self.assertNotIn("- cron:", wf)  # manual only: the Mac launchd runner builds daily (ADR 0009)
        self.assertIn("workflow_dispatch", wf)
        self.assertIn("factory.cloud_scheduler", wf)
        self.assertNotIn("--approve-publish", wf)
        self.assertNotIn("--privacy public", wf)

    def test_weekly_cadence_slots(self):
        from datetime import datetime, timezone
        sched = {"cadence": {"longform_per_week": 1, "longform_days": ["sat"], "shorts_per_week": 2,
                             "shorts_days": ["mon", "tue", "thu"]},
                 "queue": [{"id": "s1", "format": "shorts"}, {"id": "l1", "format": "longform"}, {"id": "s2", "format": "shorts"}]}
        mon = datetime(2026, 12, 14, 4, 0, tzinfo=timezone.utc)   # Monday 09:30 IST
        wed = datetime(2026, 12, 16, 4, 0, tzinfo=timezone.utc)
        sat = datetime(2026, 12, 19, 4, 0, tzinfo=timezone.utc)
        empty = {"entries": []}
        self.assertEqual(cs.cadence_slot(sched, empty, mon), "shorts")
        self.assertIsNone(cs.cadence_slot(sched, empty, wed))       # rest day
        self.assertEqual(cs.cadence_slot(sched, empty, sat), "longform")
        self.assertEqual(cs.pick_next_item(sched, empty, fmt="longform")["id"], "l1")
        self.assertEqual(cs.pick_next_item(sched, empty, fmt="shorts")["id"], "s1")
        two = {"entries": [{"id": "s1", "format": "shorts", "status": "uploaded_private", "built_at": "2026-12-14T03:40:00Z"},
                           {"id": "s2", "format": "shorts", "status": "uploaded_private", "built_at": "2026-12-15T03:40:00Z"}]}
        thu = datetime(2026, 12, 17, 4, 0, tzinfo=timezone.utc)
        self.assertIsNone(cs.cadence_slot(sched, two, thu))          # weekly Shorts quota met
        next_mon = datetime(2026, 12, 21, 4, 0, tzinfo=timezone.utc)
        self.assertEqual(cs.cadence_slot(sched, two, next_mon), "shorts")  # new week
        self.assertEqual(cs.cadence_slot({}, empty, wed), "any")
        tue_again = datetime(2026, 12, 15, 10, 0, tzinfo=timezone.utc)
        self.assertIsNone(cs.cadence_slot(sched, {"entries": two["entries"][:1] + [
            {"id": "x", "format": "shorts", "status": "uploaded_private", "built_at": "2026-12-15T03:40:00Z"}]}, tue_again))    # no cadence block: old behaviour

    def test_r2_account_id_normalization(self):
        from explainer import storage
        self.assertEqual(
            storage._normalize_account_id("https://0123456789abcdef0123456789abcdef.r2.cloudflarestorage.com/"),
            "0123456789abcdef0123456789abcdef",
        )


if __name__ == "__main__":
    unittest.main()
