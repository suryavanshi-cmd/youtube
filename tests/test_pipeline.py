"""End-to-end: brief -> QC -> review -> schedule -> publish gates. Needs ffmpeg."""
import copy
import subprocess
import unittest
from pathlib import Path
from unittest import mock

from agents.core.base import GateError
from agents.orchestrator import Orchestrator
from agents.publisher import agent as publisher_agent
from agents.qc import inspect_video
from agents.reviewer import ReviewerAgent

from helpers import HAS_FFMPEG, TempStudio


@unittest.skipUnless(HAS_FFMPEG, "ffmpeg not installed")
class PipelineTests(TempStudio):
    def orch(self, **options):
        return Orchestrator(self.cfg, self.store, self.tmp / "jobs", options)

    def test_silent_render_passes_qc_and_stops_for_review(self):
        job = self.orch().run(self.write_brief())
        self.assertEqual(job["state"], "qc_passed")
        self.assertEqual(len(job["artifacts"]["stills"]), 3)
        self.assertTrue(all(c["ok"] for c in job["artifacts"]["qc"]))
        # running again resumes, never re-renders or duplicates
        self.assertEqual(self.orch().run(self.write_brief())["id"], job["id"])

    def test_voiced_render_is_loudness_normalised(self):
        brief = copy.deepcopy(self.brief)
        for i, scene in enumerate(brief["scenes"]):
            wav = self.tmp / f"voice{i}.wav"
            subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", "sine=frequency=440:duration=2",
                            "-af", "volume=-30dB", str(wav)], check=True)
            scene["audio"] = str(wav)
        job = self.orch(tts="files").run(self.write_brief(brief))
        self.assertEqual(job["state"], "qc_passed", job.get("error"))
        names = {c["name"]: c for c in job["artifacts"]["qc"]}
        self.assertTrue(names["loudness_-14_LUFS"]["ok"], names["loudness_-14_LUFS"])
        self.assertTrue(names["true_peak_-1_dBTP"]["ok"], names["true_peak_-1_dBTP"])

    def test_compliance_failure_blocks_job(self):
        brief = copy.deepcopy(self.brief)
        brief["rights_confirmed"] = False
        with self.assertRaises(GateError):
            self.orch().run(self.write_brief(brief))
        self.assertEqual(self.store.list()[0]["state"], "blocked_compliance")

    def test_qc_rejects_wrong_shape(self):
        bad = self.tmp / "landscape.mp4"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", "color=c=black:s=1920x1080:r=25:d=4",
                        "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", "4", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", str(bad)], check=True)
        checks, stills = inspect_video(bad, stills_dir=self.tmp / "stills")
        failed = {c["name"] for c in checks if not c["ok"]}
        self.assertTrue({"resolution_1080x1920", "frame_rate", "audio_stream", "faststart", "no_black_frames", "preview_stills_not_blank"} <= failed, failed)

    def test_publish_gates(self):
        orch = self.orch()
        job = orch.run(self.write_brief())
        with self.assertRaises(GateError):
            orch.schedule(job["id"])  # not approved yet
        with self.assertRaises(GateError):
            ReviewerAgent().decide(job, orch.ctx, approve=False, by="Tester")  # reject needs a reason
        ReviewerAgent().decide(job, orch.ctx, approve=True, by="Tester")
        orch.ctx.options["platforms"] = ["youtube"]
        job = orch.schedule(job["id"])
        self.assertEqual(job["state"], "scheduled")
        with self.assertRaisesRegex(GateError, "disabled in config"):
            orch.publish(job["id"])
        self.cfg["publishing_enabled"] = True
        with self.assertRaisesRegex(GateError, "Channel .* is disabled"):
            orch.publish(job["id"])
        next(c for c in self.cfg["channels"] if c["id"] == job["channel"])["enabled"] = True
        with self.assertRaisesRegex(ValueError, "approve-publish"):
            orch.ctx.options.update(privacy="public")
            orch.publish(job["id"])
        orch.ctx.options.update(privacy="private")
        with mock.patch.object(publisher_agent.youtube, "get_credentials", return_value=object()), \
             mock.patch.object(publisher_agent.youtube, "upload_video", return_value="abc123") as up:
            job = orch.publish(job["id"])
            self.assertEqual(job["state"], "published")
            self.assertEqual(job["artifacts"]["published"], {"youtube": "abc123"})
            self.assertEqual(up.call_args.args[5]["privacyStatus"], "private")
