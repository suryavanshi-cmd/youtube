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

    # ---- spec 006: scheduled public publishing ----
    def test_publish_time_first_18_ist_after_24h(self):  # AC-2
        from datetime import datetime, timezone
        sched = {"publish": {"mode": "scheduled_public"}}
        # 09:00 IST Tue (03:30 UTC) -> earliest Wed 09:00 IST -> Wed 18:00 IST = 12:30 UTC
        t = cs.publish_time(sched, datetime(2026, 12, 15, 3, 30, tzinfo=timezone.utc))
        self.assertEqual(t, datetime(2026, 12, 16, 12, 30, tzinfo=timezone.utc))
        # 20:00 IST -> earliest next day 20:00 -> 18:00 the day after
        t = cs.publish_time(sched, datetime(2026, 12, 15, 14, 30, tzinfo=timezone.utc))
        self.assertEqual(t, datetime(2026, 12, 17, 12, 30, tzinfo=timezone.utc))
        t = cs.publish_time({"publish": {"time_ist": "07:15", "cancel_window_hours": 2}},
                            datetime(2026, 12, 15, 0, 0, tzinfo=timezone.utc))  # 05:30 IST +2h = 07:30 -> next 07:15
        self.assertEqual(t, datetime(2026, 12, 16, 1, 45, tzinfo=timezone.utc))

    def test_publish_plan_gate_mode_and_silent(self):  # AC-1, AC-3, AC-4
        from datetime import datetime, timezone
        now = datetime(2026, 12, 15, 3, 30, tzinfo=timezone.utc)
        on = {"publish": {"mode": "scheduled_public"}}
        for st in ("PASS", "WARN"):
            p = cs.publish_plan(on, {"status": st}, "google", now)
            self.assertEqual((p["mode"], p["publish_at"]), ("scheduled_public", "2026-12-16T12:30:00Z"))
        p = cs.publish_plan(on, {"status": "BLOCK", "block": ["too similar"]}, "google", now)
        self.assertEqual((p["mode"], p["publish_at"]), ("private", None))
        self.assertIn("too similar", p["reason"])
        self.assertEqual(cs.publish_plan(on, None, "google", now)["mode"], "private")
        self.assertEqual(cs.publish_plan(on, {"status": "PASS"}, "none", now)["mode"], "private")
        self.assertEqual(cs.publish_plan({}, {"status": "PASS"}, "google", now)["mode"], "private")
        self.assertEqual(cs.publish_plan({"publish": {"mode": "private"}}, {"status": "PASS"}, "google", now)["mode"], "private")

    def test_upload_args_scheduled_vs_private(self):  # AC-1, AC-5
        with tempfile.TemporaryDirectory() as td:
            meta = Path(td) / "v.json"
            meta.write_text(json.dumps({"file": "videos/v.mp4", "title": "T"}), encoding="utf-8")
            priv = cs.build_upload_args(meta)
            self.assertNotIn("--publish-at", priv)
            self.assertNotIn("--approve-publish", priv)
            sch = cs.build_upload_args(meta, publish_at="2026-12-16T12:30:00Z")
            self.assertEqual(sch[sch.index("--publish-at") + 1], "2026-12-16T12:30:00Z")
            self.assertIn("--approve-publish", sch)
            self.assertIn("--synthetic-media", sch)
            self.assertEqual(sch[sch.index("--privacy") + 1], "private")
            self.assertNotIn("public", [a for a in sch if a.startswith("--privacy")])

    def test_upload_py_synthetic_flag_and_approval(self):  # AC-5
        import argparse
        import upload
        from datetime import datetime, timedelta, timezone
        with tempfile.TemporaryDirectory() as td:
            f = Path(td) / "v.mp4"
            f.write_bytes(b"x")
            later = (datetime.now(timezone.utc) + timedelta(days=2)).strftime("%Y-%m-%dT%H:%M:%SZ")
            base = dict(file=str(f), title="T", description="", tags=[], category="27", privacy="private",
                        publish_at=later, made_for_kids=False, channel=None)
            with self.assertRaises(ValueError):
                upload.upload(argparse.Namespace(**base, approve_publish=False, synthetic_media=True))
            seen = {}
            def _auth(channel=None):
                yt = mock.MagicMock()
                def _insert(part, body, media_body):
                    seen.update(body["status"])
                    req = mock.MagicMock()
                    req.next_chunk.return_value = (None, {"id": "AbCdEf12345", "status": {"privacyStatus": "private"}})
                    return req
                yt.videos.return_value.insert.side_effect = _insert
                return yt
            with mock.patch.object(upload, "authenticate", side_effect=_auth), \
                 mock.patch.object(upload, "MediaFileUpload", return_value=None):
                upload.upload(argparse.Namespace(**base, approve_publish=True, synthetic_media=True))
            self.assertEqual(seen["privacyStatus"], "private")
            self.assertEqual(seen["publishAt"], later)
            self.assertTrue(seen["containsSyntheticMedia"])

    def test_scheduled_public_counts_as_built(self):  # AC-6
        from datetime import datetime, timezone
        ledger = {"entries": [{"id": "a", "status": "scheduled_public", "built_at": "2026-12-15T03:30:00Z"}]}
        self.assertIn("a", cs.completed_ids(ledger))
        sched = {"cadence": {"shorts_days": ["tue"], "shorts_per_week": 3, "longform_days": [], "longform_per_week": 1}}
        self.assertIsNone(cs.cadence_slot(sched, ledger, datetime(2026, 12, 15, 10, 0, tzinfo=timezone.utc)))

    def test_run_item_scheduled_public_when_gate_passes(self):  # AC-1, AC-3 end to end (mocked)
        for gate_status, want in (("PASS", "scheduled_public"), ("BLOCK", "uploaded_private")):
            with tempfile.TemporaryDirectory() as td:
                root = Path(td)
                bid = "demo-pub"
                (root / "explainers" / bid).mkdir(parents=True)
                (root / "explainers" / bid / "brief.json").write_text("{}", encoding="utf-8")
                (root / "build" / bid / "qa").mkdir(parents=True)
                (root / "build" / bid / "qa" / "report.json").write_text(json.dumps({"ok": True}), encoding="utf-8")
                (root / "videos").mkdir()
                (root / "videos" / f"{bid}.mp4").write_bytes(b"m")
                (root / "videos" / f"{bid}.json").write_text(json.dumps({"file": f"videos/{bid}.mp4", "title": "T"}), encoding="utf-8")
                calls = []
                def _fake_run(cmd, *, env=None):
                    calls.append(cmd)
                    res = mock.MagicMock()
                    res.stdout = "Upload accepted: https://www.youtube.com/watch?v=AbCdEf12345\n" if any("upload.py" in str(c) for c in cmd) else "OK\n"
                    return res
                sched = {"default_voice_provider": "google", "queue": [], "publish": {"mode": "scheduled_public"}}
                with mock.patch.object(cs, "ROOT", root), \
                     mock.patch.object(cs, "_run_cmd", side_effect=_fake_run), \
                     mock.patch.object(cs, "run_policy_gate", return_value={"status": gate_status, "block": ["x"] if gate_status == "BLOCK" else []}), \
                     mock.patch.object(cs.storage, "r2_ready", return_value=(False, ["R2"])), \
                     mock.patch.dict(os.environ, {"YOUTUBE_TOKEN_JSON": "{}"}, clear=False):
                    entry = cs.run_item({"id": bid, "brief": f"explainers/{bid}"}, schedule=sched, ledger={"entries": []},
                                        ledger_path=root / "ledger.json")
                up = next(c for c in calls if any("upload.py" in str(x) for x in c))
                self.assertEqual(entry["status"], want)
                self.assertEqual(entry["gate"], gate_status)
                self.assertEqual("--publish-at" in up, gate_status == "PASS")
                self.assertEqual("publish_at" in entry, gate_status == "PASS")

    def test_schedule_json_publish_mode(self):
        sched = cs.load_schedule()
        self.assertEqual(sched["publish"]["mode"], "scheduled_public")
        self.assertEqual(sched["publish"]["cancel_window_hours"], 24)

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

    def test_per_channel_cadence(self):
        """Fakt 60 Seconds gets its own 2-Shorts-a-week cadence; Marathi Sense keeps the global one."""
        from datetime import datetime, timezone
        sched = {
            "cadence": {"longform_per_week": 1, "longform_days": ["sun"], "shorts_per_week": 3,
                        "shorts_days": ["tue", "thu", "sat"]},
            "channel_cadence": {"fakt_60_seconds": {"longform_per_week": 0, "longform_days": [],
                                                    "shorts_per_week": 2, "shorts_days": ["mon", "fri"]}},
            "queue": [{"id": "f1", "channel": "fakt_60_seconds", "format": "shorts"},
                      {"id": "m1", "format": "shorts"},
                      {"id": "f2", "channel": "fakt_60_seconds", "format": "shorts"},
                      {"id": "off", "channel": "other", "format": "shorts", "enabled": False}],
        }
        empty = {"entries": []}
        mon = datetime(2026, 12, 14, 4, 0, tzinfo=timezone.utc)
        tue = datetime(2026, 12, 15, 4, 0, tzinfo=timezone.utc)
        wed = datetime(2026, 12, 16, 4, 0, tzinfo=timezone.utc)
        fri = datetime(2026, 12, 18, 4, 0, tzinfo=timezone.utc)
        self.assertEqual(cs.queue_channels(sched), ["fakt_60_seconds", "marathi_sense"])
        self.assertEqual(cs.todays_slots(sched, empty, mon), [("fakt_60_seconds", "shorts")])
        self.assertEqual(cs.todays_slots(sched, empty, tue), [("marathi_sense", "shorts")])
        self.assertEqual(cs.todays_slots(sched, empty, wed), [])
        # each channel picks only its own items
        self.assertEqual(cs.pick_next_item(sched, empty, fmt="shorts", channel="marathi_sense")["id"], "m1")
        self.assertEqual(cs.pick_next_item(sched, empty, fmt="shorts", channel="fakt_60_seconds")["id"], "f1")
        # a Marathi Sense build today does not use up Fakt's day or week, and old entries without channel are Marathi Sense
        ms_today = {"entries": [{"id": "m0", "format": "shorts", "status": "uploaded_private", "built_at": "2026-12-14T03:40:00Z"}]}
        self.assertEqual(cs.todays_slots(sched, ms_today, mon), [("fakt_60_seconds", "shorts")])
        self.assertIsNone(cs.cadence_slot(sched, ms_today, mon))  # global view (no channel) keeps one build a day
        # Fakt's weekly quota of 2 is met after Mon + an extra build -> nothing on Fri
        two = {"entries": [
            {"id": "f1", "channel": "fakt_60_seconds", "format": "shorts", "status": "scheduled_public", "built_at": "2026-12-14T03:40:00Z"},
            {"id": "f2", "channel": "fakt_60_seconds", "format": "shorts", "status": "uploaded_private", "built_at": "2026-12-16T03:40:00Z"}]}
        self.assertIsNone(cs.cadence_slot(sched, two, fri, channel="fakt_60_seconds"))
        self.assertEqual(cs.cadence_slot(sched, {"entries": two["entries"][:1]}, fri, channel="fakt_60_seconds"), "shorts")
        # no channel_cadence block: exactly the old single global slot
        old = {k: v for k, v in sched.items() if k != "channel_cadence"}
        self.assertEqual(cs.todays_slots(old, empty, tue), [(None, "shorts")])

    def test_schedule_json_fakt_cadence(self):
        sched = cs.load_schedule()
        fakt = sched["channel_cadence"]["fakt_60_seconds"]
        self.assertEqual(fakt["shorts_per_week"], 2)
        self.assertEqual(fakt["longform_per_week"], 0)
        # Fakt days never overlap the global (Marathi Sense) build days: the Mac builds at most one video a day
        glob = set(sched["cadence"]["shorts_days"]) | set(sched["cadence"]["longform_days"])
        self.assertFalse(glob & set(fakt["shorts_days"]))
        fakt_items = [i for i in sched["queue"] if i.get("channel") == "fakt_60_seconds" and i.get("enabled", True)]
        self.assertGreaterEqual(len(fakt_items), 6)
        for item in fakt_items:
            self.assertEqual(cs.item_format(item), "shorts", item)

    def test_r2_account_id_normalization(self):
        from explainer import storage
        self.assertEqual(
            storage._normalize_account_id("https://0123456789abcdef0123456789abcdef.r2.cloudflarestorage.com/"),
            "0123456789abcdef0123456789abcdef",
        )

    def test_voice_provider_override_clears_incompatible_default_voice_and_private_only(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            bid = "demo-edge"
            (root / "explainers" / bid).mkdir(parents=True)
            (root / "explainers" / bid / "brief.json").write_text("{}", encoding="utf-8")
            (root / "build" / bid / "qa").mkdir(parents=True)
            (root / "build" / bid / "qa" / "report.json").write_text(json.dumps({"ok": True}), encoding="utf-8")
            (root / "videos").mkdir()
            (root / "videos" / f"{bid}.mp4").write_bytes(b"m")
            (root / "videos" / f"{bid}.json").write_text(json.dumps({"file": f"videos/{bid}.mp4", "title": "T"}), encoding="utf-8")
            seen_envs = []
            calls = []
            def _fake_run(cmd, *, env=None):
                calls.append(cmd)
                seen_envs.append(dict(env or {}))
                res = mock.MagicMock()
                res.stdout = "Upload accepted: https://www.youtube.com/watch?v=AbCdEf12345\n" if any("upload.py" in str(c) for c in cmd) else "OK\n"
                return res
            sched = {
                "default_voice_provider": "google",
                "default_voice": "mr-IN-Chirp3-HD-Charon",
                "queue": [],
                "publish": {"mode": "scheduled_public"},
            }
            with mock.patch.object(cs, "ROOT", root), \
                 mock.patch.object(cs, "_run_cmd", side_effect=_fake_run), \
                 mock.patch.object(cs, "run_policy_gate", return_value={"status": "PASS", "block": []}), \
                 mock.patch.object(cs.storage, "r2_ready", return_value=(False, ["R2"])), \
                 mock.patch.dict(os.environ, {"YOUTUBE_TOKEN_JSON": "{}", "MX_VOICE": "mr-IN-Chirp3-HD-Charon"}, clear=False):
                entry = cs.run_item(
                    {"id": bid, "brief": f"explainers/{bid}"},
                    schedule=sched,
                    ledger={"entries": []},
                    ledger_path=root / "ledger.json",
                    voice_provider_override="edge",
                    private_only=True,
                )
            self.assertEqual(seen_envs[0].get("MX_VOICE_PROVIDER"), "edge")
            self.assertNotIn("MX_VOICE", seen_envs[0])
            up = next(c for c in calls if any("upload.py" in str(x) for x in c))
            self.assertNotIn("--publish-at", up)
            self.assertEqual(entry["status"], "uploaded_private")


if __name__ == "__main__":
    unittest.main()
