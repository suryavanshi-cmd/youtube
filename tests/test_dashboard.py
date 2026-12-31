import json
import os
import shutil
import subprocess
import tempfile
import time
import unittest
from pathlib import Path


class DashboardTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        os.environ["MX_ROOT"] = str(self.tmp)
        import importlib
        import dashboard.config as c
        importlib.reload(c)
        import dashboard.db as d
        if getattr(d, "_conn", None) is not None:
            d._conn.close()
            d._conn = None
        importlib.reload(d)
        import dashboard.costs, dashboard.library, dashboard.youtube, dashboard.worker, dashboard.server
        for m in (dashboard.costs, dashboard.library, dashboard.youtube, dashboard.worker, dashboard.server):
            importlib.reload(m)
        self.c, self.db, self.lib = c, d, dashboard.library
        (self.tmp / "videos").mkdir()
        (self.tmp / "factory").mkdir()
        (self.tmp / "factory" / "channels.json").write_text(json.dumps({"channels": [{"id": "marathi_sense", "name": "Marathi Sense"}]}))

    def tearDown(self):
        if hasattr(self, "db") and getattr(self.db, "_conn", None) is not None:
            self.db._conn.close()
            self.db._conn = None
        if hasattr(self, "tmp") and self.tmp.exists():
            shutil.rmtree(self.tmp, ignore_errors=True)

    def _video(self, vid, provider="google", text="नमस्कार मित्रांनो", audio=True):
        mp4 = self.tmp / "videos" / f"{vid}.mp4"
        args = ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "color=c=white:s=108x192:d=1"]
        if audio:
            args += ["-f", "lavfi", "-i", "sine=f=440:d=1", "-shortest"]
        subprocess.run(args + [str(mp4)], check=True)
        (self.tmp / "videos" / f"{vid}.json").write_text(json.dumps({"title": "शीर्षक", "channel": "marathi_sense", "seconds": 1.0, "tags": []}, ensure_ascii=False))
        vo = self.tmp / "build" / vid / "vo"
        vo.mkdir(parents=True)
        (vo / "01.wav").write_bytes(b"RIFF")
        entry = json.dumps([{"provider": provider, "voice": "mr-IN-Chirp3-HD-Charon"}, text], ensure_ascii=False)
        (vo / "cache.json").write_text(json.dumps({"0": entry}, ensure_ascii=False))
        old = time.time() - 60
        os.utime(mp4, (old, old))
        return mp4

    def test_folder_name_has_channel_and_ist_timestamp(self):
        name = self.lib.folder_name("zero-to-ai-01-bits", 1765371600.0)
        self.assertRegex(name, r"^\d{4}-\d{2}-\d{2}_\d{2}-\d{2}-\d{2}_IST__zero-to-ai-01-bits$")

    def test_ingest_copies_everything_and_counts_chars(self):
        self._video("v1")
        keys = self.lib.scan()
        self.assertEqual(len(keys), 1)
        self.assertTrue(keys[0].startswith("marathi_sense/"))
        row = self.db.q("SELECT * FROM videos")[0]
        folder = Path(row["folder"])
        for f in ("video.mp4", "metadata.json", "youtube.json", "audio/final_mix.m4a", "audio/voice/01.wav"):
            self.assertTrue((folder / f).exists(), f)
        self.assertEqual(row["tts_chars"], len("नमस्कार मित्रांनो"))
        self.assertEqual(row["status"], "local")
        self.assertEqual(self.lib.scan(), [])  # idempotent

    def test_silent_preview_never_queued(self):
        self._video("v2", provider="none")
        self.lib.scan()
        row = self.db.q("SELECT * FROM videos")[0]
        self.assertEqual(row["silent"], 1)
        self.assertEqual(row["status"], "skipped")

    def test_cost_free_tier(self):
        import dashboard.costs as costs
        self.assertAlmostEqual(costs.tts_cost_inr("google", 1_000_000), 30 * 90, places=2)
        self.assertAlmostEqual(costs.tts_cost_inr("sarvam", 10_000), 30, places=2)
        self._video("v3")
        self.lib.scan()
        m = costs.summary()["months"][0]
        self.assertEqual(m["total_inr"], 0.0)  # inside Google's 1M free chars

    def test_server_state_and_csrf(self):
        import threading
        import urllib.error
        import urllib.parse
        import urllib.request
        from http.server import ThreadingHTTPServer
        from dashboard import server
        self._video("v4")
        self.lib.scan()
        httpd = ThreadingHTTPServer(("127.0.0.1", 0), server.Handler)
        try:
            threading.Thread(target=httpd.serve_forever, daemon=True).start()
            base = f"http://127.0.0.1:{httpd.server_address[1]}"
            with urllib.request.urlopen(base + "/api/state") as resp:
                st = json.loads(resp.read())
            self.assertEqual(st["totals"]["generated"], 1)
            req = urllib.request.Request(base + "/api/scan", data=b"{}", method="POST")
            with self.assertRaises(urllib.error.HTTPError) as e:
                urllib.request.urlopen(req)
            self.assertEqual(e.exception.code, 403)
            e.exception.close()
            key = st["videos"][0]["key"]
            with self.assertRaises(urllib.error.HTTPError) as e2:
                urllib.request.urlopen(base + f"/media?key={urllib.parse.quote(key)}&f=../../../factory/channels.json")
            self.assertEqual(e2.exception.code, 404)
            e2.exception.close()
            with urllib.request.urlopen(base + f"/media?key={urllib.parse.quote(key)}&f=video.mp4") as resp2:
                self.assertEqual(resp2.status, 200)
                resp2.read()
        finally:
            httpd.shutdown()
            httpd.server_close()

    def test_per_channel_client_secrets_resolution(self):
        import dashboard.youtube as yt
        import upload
        # Falls back to default client_secrets.json when no per-channel file exists
        self.assertEqual(yt.client_secrets_path("fakt_60_seconds"), self.c.CLIENT_SECRETS)
        # Prefers secrets/youtube/<channel>_client_secrets.json when present
        self.c.SECRETS_DIR.mkdir(parents=True, exist_ok=True)
        per_ch = self.c.SECRETS_DIR / "fakt_60_seconds_client_secrets.json"
        per_ch.write_text("{}", encoding="utf-8")
        self.assertEqual(yt.client_secrets_path("fakt_60_seconds"), per_ch)
        self.assertEqual(yt.client_secrets_path("marathi_sense"), self.c.CLIENT_SECRETS)
        tok, sec = upload._paths_for_channel("fakt_60_seconds")
        self.assertEqual(tok.name, "fakt_60_seconds.json")
        self.assertTrue(sec.name in ("fakt_60_seconds_client_secrets.json", "client_secrets.json"))

    def test_tick_skips_duplicate_renders_and_pauses_on_quota(self):
        from unittest import mock
        import dashboard.worker as w
        import dashboard.youtube as yt
        w.STATE["quota_exhausted_day"] = None
        w.STATE["paused_today"] = {}
        # Two renders of same brief 'dup-topic', one distinct brief on marathi_sense, one on fakt_60_seconds
        for idx, (ch, folder, ts, bid) in enumerate([
            ("marathi_sense", "2026-12-27_09-00-00_IST__dup-topic", "2026-12-27T09:00:00+05:30", "dup-topic"),
            ("marathi_sense", "2026-12-27_10-00-00_IST__dup-topic", "2026-12-27T10:00:00+05:30", "dup-topic"),
            ("marathi_sense", "2026-12-27_10-05-00_IST__fresh-topic", "2026-12-27T10:05:00+05:30", "fresh-topic"),
            ("fakt_60_seconds", "2026-12-27_10-06-00_IST__fakt-topic", "2026-12-27T10:06:00+05:30", "fakt-topic"),
        ]):
            d = self.c.LIBRARY / ch / folder
            d.mkdir(parents=True)
            (d / "video.mp4").write_bytes(b"mp4")
            self.db.x(
                "INSERT INTO videos(key, brief_id, channel, folder, created_at, source_mtime, title, status, silent) VALUES (?,?,?,?,?,?,?,?,0)",
                (f"{ch}/{folder}", bid, ch, str(d), ts, 1000.0 + idx, bid, "local"),
            )
        uploaded_keys = []
        def fake_upload(v, meta):
            uploaded_keys.append(v["key"])
            if v["channel"] == "fakt_60_seconds":
                return "YTID_FAKT"
            if len(uploaded_keys) == 1:
                return "YTID_LATEST"
            raise RuntimeError("uploadLimitExceeded")

        with mock.patch.object(yt, "has_token", return_value=True), \
             mock.patch.object(yt, "upload_private", side_effect=fake_upload):
            w.tick(do_stats=False)

        # Older duplicate skipped, newer dup uploaded, fresh-topic restored to local on uploadLimitExceeded,
        # while separate channel fakt_60_seconds still succeeded!
        rows = {r["key"].split("/")[-1]: r["status"] for r in self.db.q("SELECT key, status FROM videos")}
        self.assertEqual(rows["2026-12-27_09-00-00_IST__dup-topic"], "skipped")
        self.assertEqual(rows["2026-12-27_10-00-00_IST__dup-topic"], "draft")
        self.assertEqual(rows["2026-12-27_10-05-00_IST__fresh-topic"], "local")
        self.assertEqual(rows["2026-12-27_10-06-00_IST__fakt-topic"], "draft")
        self.assertIn("marathi_sense", w.STATE.get("paused_today", {}))
        self.assertEqual(uploaded_keys, [
            "marathi_sense/2026-12-27_10-00-00_IST__dup-topic",
            "marathi_sense/2026-12-27_10-05-00_IST__fresh-topic",
            "fakt_60_seconds/2026-12-27_10-06-00_IST__fakt-topic",
        ])


if __name__ == "__main__":
    unittest.main()
