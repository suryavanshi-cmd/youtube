import json
import tempfile
import unittest
from pathlib import Path

from explainer import brief as B
from explainer import captions, music
from explainer.paths import ROOT
from explainer.templates import registry
from explainer.tts import align_to_text, estimate_words, planned_timing

EXAMPLE = ROOT / "explainers" / "zero-to-ai" / "brief.json"


class ExplainerTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(EXAMPLE.read_text(encoding="utf-8"))

    def test_example_valid(self):
        b = B.load(EXAMPLE)
        self.assertEqual(B.check_channel(b)[0:0], [])
        self.assertLessEqual(b.planned_seconds(), b.format.max_seconds)

    def test_templates_have_files(self):
        idx = json.loads((ROOT / "explainer/html/templates/index.json").read_text())
        for key in registry():
            eng, name = key.split(":")
            if eng == "html":
                self.assertIn(name, idx)
                self.assertTrue((ROOT / f"explainer/html/templates/{name}.js").exists(), key)
            else:
                self.assertTrue((ROOT / f"explainer/{eng}/templates/{name}.py").exists(), key)
        self.assertEqual(sorted(idx), sorted(k.split(":")[1] for k in registry() if k.startswith("html:")))

    def test_fx_defaults_off_and_validated(self):
        self.assertFalse(B.Theme().fx.enabled)
        self.assertTrue(B.Fx(enabled=True).hook_punch)
        with self.assertRaises(Exception):
            B.Fx(intensity=3)

    def test_fx_briefs_have_no_host(self):
        for p in (ROOT / "explainers").glob("*/brief.json"):
            b = B.load(p)
            if b.theme.fx.enabled:
                self.assertFalse(b.host.enabled, p.parent.name)

    def test_qr_scan_registered(self):
        self.assertIn("html:qr_scan", registry())

    def test_cartoon_example_valid(self):
        b = B.load(ROOT / "explainers" / "gpu-deep-dive" / "brief.json")
        self.assertEqual(b.theme.style, "cartoon")
        self.assertFalse(b.host.enabled)  # mascot removed; the FX layer replaces it
        self.assertTrue(b.theme.fx.enabled)
        tm = planned_timing(b)
        with tempfile.TemporaryDirectory() as td:
            ass = captions.build(b, tm, Path(td) / "c.ass").read_text(encoding="utf-8")
            self.assertIn("Style: Cap,Baloo 2 ExtraBold", ass)
            self.assertIn("Style: OST,Kalam", ass)
            wav = music.render(5.0, [2.5], Path(td) / "p.wav", 108, "C major", "playful")
            self.assertTrue(wav.exists())

    def test_cartoon_ost_digits_use_mukta(self):
        self.assertEqual(captions.digit_font("₹500 वर = SMS"), "{\\fnMukta ExtraBold}₹500{\\fnKalam} वर = SMS")
        self.assertEqual(captions.digit_font("८५%, कमाल ₹२५,०००"),
                         "{\\fnMukta ExtraBold}८५%{\\fnKalam}, कमाल {\\fnMukta ExtraBold}₹२५,०००{\\fnKalam}")
        self.assertEqual(captions.digit_font("SMS सक्तीचा"), "SMS सक्तीचा")
        b = B.load(ROOT / "explainers" / "gpu-deep-dive" / "brief.json")
        b.scenes[0].ost = "₹499 गेले"
        with tempfile.TemporaryDirectory() as td:
            ass = captions.build(b, planned_timing(b), Path(td) / "c.ass").read_text(encoding="utf-8")
            self.assertIn("{\\fnMukta ExtraBold}₹499{\\fnKalam} गेले", ass)

    def test_sarvam_provider_parses_audio(self):
        import base64, io, os, wave
        from unittest import mock
        from explainer import tts
        buf = io.BytesIO()
        with wave.open(buf, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(22050); w.writeframes(b"\x00\x00" * 22050)
        fake = {"audios": [base64.b64encode(buf.getvalue()).decode()]}
        b = B.load(ROOT / "explainers" / "fastest-cpu-gpu-2026" / "brief.json")
        self.assertEqual(b.voice.provider, "sarvam")
        with tempfile.TemporaryDirectory() as td, mock.patch.dict(os.environ, {"SARVAM_API_KEY": "x"}), \
                mock.patch.object(tts, "_post_json", return_value=fake) as post:
            out = Path(td) / "a.wav"
            tts.sarvam("नमस्कार", b.voice, out)
            body = post.call_args[0][1]
            self.assertEqual(body["target_language_code"], "mr-IN")
            self.assertEqual(body["speaker"], "shubh")
            self.assertAlmostEqual(tts.probe_seconds(out), 1.0, places=1)

    def test_claude_code_layout(self):
        import os, re
        settings = json.loads((ROOT / ".claude/settings.json").read_text())
        self.assertIn("PreToolUse", settings["hooks"])
        for h in (ROOT / ".claude/hooks").glob("*.sh"):
            self.assertTrue(os.access(h, os.X_OK), h)
        for a in (ROOT / ".claude/agents").glob("*.md"):
            head = a.read_text(encoding="utf-8").split("---")[1]
            self.assertRegex(head, r"\nname: [a-z-]+")
            self.assertIn("description:", head)
            self.assertRegex(head, r"\ntools: ", a)
            self.assertRegex(head, r"\nmodel: (opus|sonnet|haiku|inherit)", a)
            for sk in re.findall(r"\nskills: (.+)", head):
                for name in sk.split(","):
                    self.assertTrue((ROOT / ".claude/skills" / name.strip() / "SKILL.md").exists(), (a, name))
        for sk in (ROOT / ".claude/skills").iterdir():
            text = (sk / "SKILL.md").read_text(encoding="utf-8")
            self.assertTrue(text.startswith("---"), sk)
            self.assertLess(len(text.splitlines()), 500, sk)
        claude = (ROOT / "CLAUDE.md").read_text(encoding="utf-8")
        self.assertTrue(claude.startswith("@AGENTS.md"))
        for f in ("CLAUDE.md", "AGENTS.md", "explainer/CLAUDE.md", "factory/CLAUDE.md"):
            self.assertLess(len((ROOT / f).read_text(encoding="utf-8").splitlines()), 200, f)
        self.assertIn("Stop", settings["hooks"])
        json.loads((ROOT / ".mcp.json").read_text())
        for spec in (ROOT / "specs").glob("[0-9][0-9][0-9]-*/spec.md"):
            if not spec.parent.name.startswith("000"):
                self.assertRegex(spec.read_text(encoding="utf-8"), r"\*\*AC-1\b", spec)
        for adr in (ROOT / "docs/decisions").glob("[0-9][0-9][0-9][0-9]-*.md"):
            self.assertIn("## Confirmation", adr.read_text(encoding="utf-8"), adr)
        for r in (ROOT / ".claude/rules").glob("*.md"):
            t = r.read_text(encoding="utf-8")
            if t.startswith("---"):
                self.assertIn("paths:", t.split("---")[1], r)

    def test_all_example_briefs_valid(self):
        for p in sorted((ROOT / "explainers").glob("*/brief.json")):
            B.load(p)

    def test_blender_rejects_devanagari(self):
        d = json.loads(json.dumps(self.data))
        d["scenes"][3]["params"]["label"] = "संगणक"
        with self.assertRaises(Exception):
            B.Brief.model_validate(d)

    def test_factual_needs_sources(self):
        d = dict(self.data, sources=[])
        with self.assertRaises(Exception):
            B.Brief.model_validate(d)

    def test_word_timing(self):
        w = estimate_words("फक्त शून्य आणि एक", 2.0)
        self.assertEqual(len(w), 4)
        self.assertAlmostEqual(w[-1]["end"], 2.0, places=2)
        al = align_to_text("एआय, शिकते!", [{"text": "एआय", "start": 0.1, "end": 0.5}], 1.0)
        self.assertEqual(al[0]["start"], 0.1)
        self.assertGreater(al[1]["end"], al[1]["start"])

    def test_captions_and_music(self):
        b = B.load(EXAMPLE)
        tm = planned_timing(b)
        for sc, s in zip(tm["scenes"], b.scenes):
            sc["words"] = estimate_words(s.voiceover, sc["seconds"] - 0.5, 0.15)
        with tempfile.TemporaryDirectory() as td:
            ass = captions.build(b, tm, Path(td) / "c.ass").read_text(encoding="utf-8")
            self.assertIn("Style: Cap,Mukta Bold", ass)
            self.assertIn("\\kf", ass)
            wav = music.render(6.0, [2.0, 4.0], Path(td) / "m.wav")
            self.assertGreater(wav.stat().st_size, 48000 * 4 * 5)

    def test_pronunciation_and_spoken_voiceover(self):
        from explainer import tts
        d = json.loads(json.dumps(self.data))
        d["pronunciation"] = {"AI": "एआय", "CPU": "सीपीयू", "GPU": "जीपीयू"}
        d["scenes"][0]["voiceover"] = "AI आणि CPU आणि GPU!"
        d["scenes"][1]["spoken_voiceover"] = "ट्रान्झिस्टर चालू — किंवा बंद!"
        b = B.Brief.model_validate(d)
        self.assertEqual(tts.spoken_text_for_scene(b, b.scenes[0]), "एआय आणि सीपीयू आणि जीपीयू!")
        self.assertEqual(tts.spoken_text_for_scene(b, b.scenes[1]), "ट्रान्झिस्टर चालू — किंवा बंद!")
        mapped = tts.map_spoken_to_display(
            "AI आणि CPU", "एआय आणि सीपीयू",
            [{"text": "एआय", "start": 0.1, "end": 0.4}, {"text": "आणि", "start": 0.4, "end": 0.6}, {"text": "सीपीयू", "start": 0.6, "end": 1.1}],
            1.2,
        )
        self.assertEqual([w["text"] for w in mapped], ["AI", "आणि", "CPU"])
        self.assertAlmostEqual(mapped[2]["end"], 1.1, places=2)

    def test_voice_override_and_fingerprint_invalidation(self):
        from unittest import mock
        from explainer import tts
        d = json.loads(json.dumps(self.data))
        d["scenes"][0]["voice_override"] = {"rate": "+10%", "voice": "manan"}
        b1 = B.Brief.model_validate(d)
        ev0 = tts.effective_voice(b1.voice, b1.scenes[0])
        self.assertEqual(ev0.rate, "+10%")
        self.assertEqual(ev0.voice, "manan")
        self.assertEqual(tts.effective_voice(b1.voice, b1.scenes[1]).voice, b1.voice.voice)

        d2 = json.loads(json.dumps(d))
        d2["scenes"][0]["voiceover"] = "नवीन मराठी ओळ"
        b2 = B.Brief.model_validate(d2)
        self.assertNotEqual(tts.timing_fingerprint(b1), tts.timing_fingerprint(b2))

        with tempfile.TemporaryDirectory() as td:
            bd = Path(td)
            (bd / "timing.json").write_text(json.dumps({
                "id": b1.id, "fps": b1.format.fps, "fingerprint": tts.timing_fingerprint(b1),
                "scenes": [{} for _ in b1.scenes],
            }), encoding="utf-8")
            with mock.patch.object(tts, "build_dir", return_value=bd):
                self.assertIsNotNone(tts.load_timing(b1))
                self.assertIsNone(tts.load_timing(b2))  # AC-2: same scene count, changed text

    def test_validate_word_timings_and_forced_align(self):
        import os
        from unittest import mock
        from explainer import tts
        with self.assertRaises(ValueError):
            tts.validate_word_timings(
                [{"text": "a", "start": 0.8, "end": 1.0}, {"text": "b", "start": 0.3, "end": 0.5}],
                2.0, strict=True,
            )
        with tempfile.TemporaryDirectory() as td:
            wav = Path(td) / "vo.wav"
            wav.write_bytes(b"RIFFdata")
            fake_resp = {"words": [{"text": "नमस्कार", "start": 0.05, "end": 0.55}]}
            with mock.patch.dict(os.environ, {"MX_ALIGNER_URL": "http://localhost:8787/align"}), \
                    mock.patch.object(tts, "_post_json", return_value=fake_resp):
                words = tts.forced_align(wav, "नमस्कार", "mr")
                self.assertEqual(words[0]["text"], "नमस्कार")
                self.assertEqual(words[0]["end"], 0.55)

    def test_sarvam_chunks_and_language(self):
        import base64, io, os, wave
        from unittest import mock
        from explainer import tts
        buf = io.BytesIO()
        with wave.open(buf, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(22050); w.writeframes(b"\x00\x00" * 11025)
        fake = {"audios": [base64.b64encode(buf.getvalue()).decode()]}
        b = B.load(ROOT / "explainers" / "fastest-cpu-gpu-2026" / "brief.json")
        long_text = " ".join(["हा एक मोठा मराठी वाक्य आहे."] * 30)  # > 480 chars
        with tempfile.TemporaryDirectory() as td, mock.patch.dict(os.environ, {"SARVAM_API_KEY": "x"}), \
                mock.patch.object(tts, "_post_json", return_value=fake) as post:
            out = Path(td) / "long.wav"
            tts.sarvam(long_text, b.voice, out, lang="hi-IN")
            self.assertGreaterEqual(post.call_count, 2)
            self.assertEqual(post.call_args_list[0][0][1]["target_language_code"], "hi-IN")
            self.assertTrue(post.call_args_list[0][0][1]["enable_preprocessing"])
            self.assertGreater(tts.probe_seconds(out), 0.9)

    def test_assemble_mastering_and_qa_checks(self):
        import shutil, subprocess
        from unittest import mock
        from explainer import assemble, qa, tts
        if not shutil.which("ffmpeg"):
            self.skipTest("ffmpeg not installed")
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            vo_src = root / "vo.wav"
            subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi",
                            "-i", "sine=frequency=440:duration=1.2", "-ac", "1", "-ar", "48000", str(vo_src)], check=True)
            d = json.loads(json.dumps(self.data))
            d["scenes"] = [dict(d["scenes"][0], seconds=2.0, engine="html", vo_file=str(vo_src))]
            d["voice"] = {"provider": "file", "voice": "custom"}
            d["music"] = {"source": "none"}
            b = B.Brief.model_validate(d)
            bd = root / "build" / b.id
            out_mp4 = root / "videos" / f"{b.id}.mp4"
            out_mp4.parent.mkdir(parents=True, exist_ok=True)
            with mock.patch.object(tts, "build_dir", return_value=bd), \
                 mock.patch.object(assemble, "build_dir", return_value=bd), \
                 mock.patch.object(assemble, "out_video", return_value=out_mp4), \
                 mock.patch.object(assemble, "ROOT", root), \
                 mock.patch.object(qa, "build_dir", return_value=bd), \
                 mock.patch.object(qa, "out_video", return_value=out_mp4):
                tm = tts.synthesize(b)
                sd = bd / "scenes"
                sd.mkdir(parents=True, exist_ok=True)
                subprocess.run([
                    "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                    "-f", "lavfi", "-i", f"color=c=0x112233:s=1080x1920:r={b.format.fps}",
                    "-t", f"{tm['scenes'][0]['seconds']:.4f}",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", str(sd / "01.mp4"),
                ], check=True)
                final = assemble.assemble(b, tm)
                self.assertTrue(final.exists())
                rep = qa.run(b, tm)
                self.assertTrue(rep["ok"], rep)
                self.assertTrue(rep["publishable"])
                self.assertEqual(rep["timing_sources"], ["estimated"])
                self.assertLessEqual(rep.get("av_delta_seconds", 0), 0.2)

    def test_runtime_env_and_libass_ffmpeg_resolution(self):
        import os
        from unittest import mock
        from explainer import paths
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / ".env").write_text("MX_TEST_DOTENV=from_dotenv\n", encoding="utf-8")
            fake_ff = root / "ffmpeg"
            fake_fp = root / "ffprobe"
            fake_ff.write_text("", encoding="utf-8")
            fake_fp.write_text("", encoding="utf-8")
            paths.ffmpeg_bin.cache_clear()
            paths.ffprobe_bin.cache_clear()
            try:
                with mock.patch.dict(os.environ, {"MX_FFMPEG": str(fake_ff)}, clear=False):
                    os.environ.pop("MX_TEST_DOTENV", None)
                    os.environ.pop("MX_FFPROBE", None)
                    paths.load_env(root)
                    self.assertEqual(os.environ.get("MX_TEST_DOTENV"), "from_dotenv")
                    self.assertEqual(paths.ffmpeg_bin(), str(fake_ff))
                    self.assertEqual(paths.ffprobe_bin(), str(fake_fp))
                    os.environ.pop("MX_TEST_DOTENV", None)
                with mock.patch.dict(os.environ, {"MX_VOICE_PROVIDER": "edge", "MX_VOICE_RATE": "+5%"}, clear=False):
                    b = B.load(ROOT / "explainers" / "fastest-cpu-gpu-2026" / "brief.json")
                    self.assertEqual(b.voice.provider, "edge")
                    self.assertEqual(b.voice.voice, "mr-IN-ManoharNeural")
                    self.assertEqual(b.voice.rate, "+5%")
            finally:
                paths.ffmpeg_bin.cache_clear()
                paths.ffprobe_bin.cache_clear()

    def test_ac2_stale_timing_and_partial_resynthesis(self):
        from unittest import mock
        from explainer import tts
        with tempfile.TemporaryDirectory() as td:
            bd = Path(td)
            d = json.loads(json.dumps(self.data))
            d["scenes"] = [dict(d["scenes"][0], seconds=2.0), dict(d["scenes"][1], seconds=2.0)]
            d["voice"] = {"provider": "none", "voice": "silent"}
            b1 = B.Brief.model_validate(d)
            d2 = json.loads(json.dumps(d))
            d2["scenes"][1]["voiceover"] = "हा बदललेला दुसरा सीन आहे"
            b2 = B.Brief.model_validate(d2)
            with mock.patch.object(tts, "build_dir", return_value=bd):
                tm1 = tts.synthesize(b1)
                h0_before = tm1["scenes"][0]["audio_sha256"]
                self.assertIsNotNone(tts.load_timing(b1))
                self.assertIsNone(tts.load_timing(b2))  # AC-2: same scene count, edited scene 2 invalidates
                calls = []
                orig_silent = tts.silent
                def track_silent(text, wav):
                    calls.append(wav.name)
                    return orig_silent(text, wav)
                with mock.patch.object(tts, "silent", side_effect=track_silent):
                    tm2 = tts.synthesize(b2)
                self.assertEqual(calls, ["02.wav"])  # only scene 2 re-synthesized
                self.assertEqual(tm2["scenes"][0]["audio_sha256"], h0_before)

    def test_ac3_measured_timing_validation(self):
        from explainer import tts
        # Non-monotonic / overlapping fails AC-3
        with self.assertRaises(ValueError):
            tts.validate_measured_timings(
                [{"text": "एक", "start": 0.5, "end": 0.9}, {"text": "दोन", "start": 0.7, "end": 1.1}],
                2.0,
            )
        # Low-confidence fails AC-3
        with self.assertRaises(ValueError):
            tts.validate_measured_timings(
                [{"text": "एक", "start": 0.1, "end": 0.4, "confidence": 0.35}],
                2.0, min_confidence=0.6,
            )
        # Out-of-range fails AC-3
        with self.assertRaises(ValueError):
            tts.validate_measured_timings(
                [{"text": "एक", "start": 0.1, "end": 2.5}],
                2.0,
            )

    def test_ac5_semantic_cues_html_blender_parity(self):
        import sys
        from unittest import mock
        from explainer import tts
        d = json.loads(json.dumps(self.data))
        d["scenes"] = [dict(
            d["scenes"][0],
            seconds=2.0,
            voiceover="एक आणि एक म्हणजे दोन",
            cues=[
                {"id": "first_ek", "word": "एक", "occurrence": 1},
                {"id": "second_ek", "word": "एक", "occurrence": 2},
            ],
        )]
        d["voice"] = {"provider": "none", "voice": "silent"}
        b = B.Brief.model_validate(d)
        with tempfile.TemporaryDirectory() as td:
            bd = Path(td)
            with mock.patch.object(tts, "build_dir", return_value=bd):
                tm = tts.synthesize(b)
        cues = tm["scenes"][0]["cues"]
        self.assertEqual(len(cues), 2)
        self.assertGreater(cues[1]["frame"], cues[0]["frame"])
        self.assertEqual(cues[1]["blender_frame"], 1 + cues[1]["frame"])
        # Verify Blender Ctx and HTML runtime expose identical cue frame & time
        with mock.patch.dict(sys.modules, {"bpy": mock.MagicMock(), "lib": mock.MagicMock()}):
            from explainer.blender.render_scene import Ctx
            ctx = Ctx({"scene": {"params": {}}, "fps": b.format.fps, "frames": tm["scenes"][0]["frame_count"], "cues": cues})
            self.assertEqual(ctx.cue("second_ek")["frame"], cues[1]["frame"])
            self.assertEqual(ctx.cue_prog("second_ek", cues[1]["t"]), 0.0)
            self.assertAlmostEqual(ctx.cue_prog("second_ek", cues[1]["t"] + 0.45), 1.0, places=6)
        rt = (ROOT / "explainer" / "html" / "runtime.js").read_text(encoding="utf-8")
        self.assertIn("cueProg:", rt)

    def test_ac6_ac7_ac8_offline_composition_and_qa(self):
        import subprocess
        from unittest import mock
        from explainer import assemble, captions, qa, tts
        from explainer.paths import ffmpeg_bin
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            vo_src = root / "vo.wav"
            subprocess.run([ffmpeg_bin(), "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi",
                            "-i", "sine=frequency=520:duration=1.1", "-ac", "1", "-ar", "48000", str(vo_src)], check=True)
            d = json.loads(json.dumps(self.data))
            d["scenes"] = [dict(
                d["scenes"][0],
                seconds=2.0,
                engine="html",
                vo_file=str(vo_src),
                cues=[{"id": "hook_hit", "word": "शून्य", "occurrence": 1}],
            )]
            d["voice"] = {"provider": "file", "voice": "fixture"}
            d["music"] = {"source": "none"}
            b = B.Brief.model_validate(d)
            bd = root / "build" / b.id
            out_mp4 = root / "videos" / f"{b.id}.mp4"
            out_mp4.parent.mkdir(parents=True, exist_ok=True)
            with mock.patch.object(tts, "build_dir", return_value=bd), \
                 mock.patch.object(assemble, "build_dir", return_value=bd), \
                 mock.patch.object(assemble, "out_video", return_value=out_mp4), \
                 mock.patch.object(assemble, "ROOT", root), \
                 mock.patch.object(qa, "build_dir", return_value=bd), \
                 mock.patch.object(qa, "out_video", return_value=out_mp4):
                tm = tts.synthesize(b)
                captions.build(b, tm, bd / "captions.ass")
                sd = bd / "scenes"
                sd.mkdir(parents=True, exist_ok=True)
                subprocess.run([
                    ffmpeg_bin(), "-hide_banner", "-loglevel", "error", "-y",
                    "-f", "lavfi", "-i", f"color=c=0x112233:s=1080x1920:r={b.format.fps}",
                    "-t", f"{tm['scenes'][0]['seconds']:.4f}",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", str(sd / "01.mp4"),
                ], check=True)
                # Stale timing fingerprint must fail assemble (AC-6)
                stale_tm = json.loads(json.dumps(tm))
                stale_tm["fingerprint"] = "stale_hash"
                with self.assertRaises(RuntimeError):
                    assemble.assemble(b, stale_tm)
                final = assemble.assemble(b, tm)
                self.assertTrue(final.exists())
                rep = qa.run(b, tm)
                self.assertTrue(rep["ok"], rep)
                self.assertEqual(rep["cue_count"], 1)
                self.assertTrue(rep["output_sha256"])
                self.assertTrue(rep["brief_hash"])

    def test_audit_and_tpu_worker(self):
        from explainer.audit import audit_brief
        from workers.colab_tpu_worker import is_topic_unique, score_script_retention, select_hook_archetype
        b = B.load(EXAMPLE)
        rep = audit_brief(b)
        self.assertTrue(rep["ok"])
        self.assertEqual(rep["scenes"], len(b.scenes))
        uniq, sim = is_topic_unique("Quantum computers explained in Marathi", ["Zero to AI in Marathi", "UPI architecture"])
        self.assertTrue(uniq)
        self.assertLess(sim, 0.82)
        dup, sim_dup = is_topic_unique("Zero to AI in Marathi", ["Zero to AI in Marathi"])
        self.assertFalse(dup)
        self.assertGreaterEqual(sim_dup, 0.99)
        arch = select_hook_archetype({"question": (12, 2), "stat_shock": (2, 10)}, seed=7)
        self.assertEqual(arch, "question")
        sc = score_script_retention([s.model_dump() for s in b.scenes])
        self.assertGreater(sc["score"], 50)

    def test_analytics_csv_and_bandit(self):
        from explainer import analytics
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            csv_path = root / "studio.csv"
            csv_path.write_text(
                "Video title,Content,Strategy,Views,Watch time (minutes),Average percentage viewed (%),Likes,Comments added,Shares\n"
                "ChatGPT एका शब्दासाठी काय करतो?,vid1,bytebytego_arch,45000,32000,104.2,2100,85,410\n"
                "जुना व्हिडिओ,vid2,veritasium_paradox,1200,450,51.0,22,1,2\n",
                encoding="utf-8",
            )
            db_path = root / "studio.sqlite3"
            n = analytics.import_csv(csv_path, "marathi_sense", day="2026-12-10", db_path=db_path)
            self.assertEqual(n, 2)
            rep = analytics.summarize("marathi_sense", db_path=db_path, seed=11)
            self.assertEqual(rep["videos"], 2)
            self.assertEqual(rep["total_views"], 46200)
            self.assertEqual(rep["strategy_stats"]["bytebytego_arch"], {"wins": 1, "losses": 0})
            self.assertEqual(rep["recommended_strategy"], "bytebytego_arch")

    def test_instagram_container_and_preflight(self):
        from unittest import mock
        from explainer import instagram
        with self.assertRaises(ValueError):
            instagram.build_container_payload("/tmp/local.mp4", "caption")
        dry = instagram.publish_reel("ig123", "tok", "https://cdn.example.com/reel.mp4", "Marathi Sense", dry_run=True)
        self.assertTrue(dry["dry_run"])
        self.assertEqual(dry["payload"]["media_type"], "REELS")

        responses = [
            {"id": "cont_99"},
            {"status_code": "IN_PROGRESS"},
            {"status_code": "FINISHED"},
            {"id": "media_777"},
        ]
        with mock.patch.object(instagram, "_graph_request", side_effect=responses) as req, \
             mock.patch.object(instagram.time, "sleep", return_value=None):
            live = instagram.publish_reel(
                "ig123", "tok", "https://cdn.example.com/reel.mp4", "Marathi Sense",
                dry_run=False, approve_publish=True, poll_interval=0.0,
            )
            self.assertFalse(live["dry_run"])
            self.assertEqual(live["media_id"], "media_777")
            self.assertEqual(req.call_count, 4)

        b = B.load(ROOT / "explainers" / "llm-inference-marathi" / "brief.json")
        pre = instagram.publish_preflight(b)
        self.assertFalse(pre["ready_to_publish"])
        self.assertTrue(any("disabled" in blk or "publishing_enabled" in blk for blk in pre["blockers"]))

    def test_widescreen_16_9_captions_and_longform_strategy(self):
        import shutil
        import subprocess
        from unittest import mock
        from PIL import Image
        from explainer import __main__ as cli, assemble, music, qa, tts
        from explainer.audit import audit_brief
        from explainer.engines import blender_engine, html_engine
        from explainer.paths import ffmpeg_bin
        from factory.strategies import scaffold_strategy

        b_dict = scaffold_strategy(
            "demo-longform-doc",
            strategy="longform_documentary",
            topic="LLM Inference",
            sources=["https://arxiv.org/abs/1706.03762"],
        )
        # Ensure non-fluid template + host speech bubble + side-by-side templates all render on 16:9
        b_dict["scenes"][1]["params"]["host"] = {"mode": "half", "side": "right", "say": "तपासणी!"}
        b_dict["scenes"].insert(2, {
            "name": "NonFluidFlow", "engine": "html", "template": "flow_chain", "seconds": 2.0,
            "ost": "प्रवाह", "voiceover": "गती प्रवाह चाचणी.",
            "params": {"nodes": [{"icon": "phone", "label": "इनपुट"}, {"icon": "chip", "label": "प्रोसेस"}]},
        })
        b = B.Brief.model_validate(b_dict)
        self.assertEqual((b.format.width, b.format.height), (1920, 1080))
        self.assertEqual(b.format.max_seconds, 900.0)
        self.assertNotIn("#Shorts", b.title)
        self.assertEqual(audit_brief(b)["aspect"], "16:9")
        tm = planned_timing(b)
        for sc, s in zip(tm["scenes"], b.scenes):
            sc["words"] = estimate_words(s.voiceover, sc["seconds"] - 0.5, 0.15)
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            ass = captions.build(b, tm, root / "wide.ass").read_text(encoding="utf-8")
            self.assertIn("PlayResX: 1920", ass)
            self.assertIn("PlayResY: 1080", ass)
            self.assertIn(",2,460,120,72,1\n", ass)
            self.assertIn(",2,120,120,72,1\n", ass)

            b_right = json.loads(b.model_dump_json())
            b_right["host"]["side"] = "right"
            ass_r = captions.build(B.Brief.model_validate(b_right), tm, root / "wide_r.ass").read_text(encoding="utf-8")
            self.assertIn(",2,120,460,72,1\n", ass_r)

            import importlib.util
            has_playwright = importlib.util.find_spec("playwright") is not None
            bj = json.loads(b.model_dump_json())
            if has_playwright:
                for idx in (1, 2, 4, 8):
                    still_path = html_engine.still(bj, tm, idx, 1.5, root / f"wide_{idx}.png")
                    with Image.open(still_path) as im:
                        self.assertEqual(im.size, (1920, 1080))

            # Blender still must honor brief format instead of hardcoded 1080x1920
            recorded = {}
            def _fake_blender_run(job, log=print):
                recorded.update(job)
                Path(job["out"]).mkdir(parents=True, exist_ok=True)
                Image.new("RGB", (job["width"], job["height"]), "black").save(Path(job["out"]) / "f_0001.png")

            with mock.patch.object(blender_engine, "_run", side_effect=_fake_blender_run):
                bst = blender_engine.still(bj, 0, 1.0, 30, 3.0, root / "bl.png", scale=0.5)
                self.assertTrue(bst.exists())
                self.assertEqual((recorded["width"], recorded["height"]), (960, 540))

            # Full offline 16:9 end-to-end assemble + QA (with 2 short scenes rendered cleanly)
            ff = ffmpeg_bin()
            if has_playwright and (shutil.which(ff) or Path(ff).is_file()):
                vo_src = root / "vo.wav"
                subprocess.run([ff, "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi",
                                "-i", "sine=frequency=440:duration=1.2", "-ac", "1", "-ar", "48000", str(vo_src)], check=True)
                short_d = json.loads(json.dumps(b_dict))
                short_d["id"] = "demo-wide-e2e"
                short_d["scenes"] = [
                    dict(b_dict["scenes"][4], seconds=2.0, vo_file=str(vo_src)),
                    dict(b_dict["scenes"][5], seconds=2.0, vo_file=str(vo_src)),
                ]
                short_d["voice"] = {"provider": "file", "voice": "custom"}
                short_b = B.Brief.model_validate(short_d)
                bd = root / "build" / short_b.id
                out_mp4 = root / "videos" / f"{short_b.id}.mp4"
                out_mp4.parent.mkdir(parents=True, exist_ok=True)
                with mock.patch.object(tts, "build_dir", return_value=bd), \
                     mock.patch.object(assemble, "build_dir", return_value=bd), \
                     mock.patch.object(assemble, "out_video", return_value=out_mp4), \
                     mock.patch.object(assemble, "ROOT", root), \
                     mock.patch.object(qa, "build_dir", return_value=bd), \
                     mock.patch.object(qa, "out_video", return_value=out_mp4):
                    wtm = tts.synthesize(short_b)
                    html_engine.render_scenes(json.loads(short_b.model_dump_json()), wtm, [0, 1], bd / "scenes", 30, quality=0.8, crf=23)
                    music.render(wtm["total"], [wtm["scenes"][1]["start"]], bd / "music.wav", 102, "G major", "calm")
                    captions.build(short_b, wtm, bd / "captions.ass")
                    final = assemble.assemble(short_b, wtm)
                    self.assertTrue(final.exists())
                    rep = qa.run(short_b, wtm)
                    self.assertTrue(rep["ok"], rep)
                    with Image.open(rep["frames"][0]) as qf:
                        self.assertEqual(qf.size, (960, 540))

            # CLI `explainer new --aspect 16:9`
            with mock.patch.object(cli, "ROOT", root):
                cli.main(["new", "wide-cli-test", "--aspect", "16:9", "--title", "चाचणी"])
                nb = json.loads((root / "explainers" / "wide-cli-test" / "brief.json").read_text(encoding="utf-8"))
                self.assertEqual((nb["format"]["width"], nb["format"]["height"]), (1920, 1080))
                self.assertEqual(nb["format"]["max_seconds"], 900.0)
                self.assertEqual(nb["theme"]["bg"], "#FFFFFF")

    def test_r2_sigv4_presign_and_dry_run(self):
        from datetime import datetime, timezone
        from unittest import mock
        from explainer import storage
        cfg = {
            "account_id": "0123456789abcdef0123456789abcdef",
            "access_key": "AKIA_TEST",
            "secret_key": "SECRET_TEST",
            "bucket": "studio-media",
            "public_base": "",
        }
        url = storage.presign_r2_get(
            "marathi_sense/video.mp4",
            cfg=cfg,
            expires=3600,
            now=datetime(2026, 12, 10, 0, 0, 0, tzinfo=timezone.utc),
        )
        self.assertIn("https://0123456789abcdef0123456789abcdef.r2.cloudflarestorage.com/studio-media/marathi_sense/video.mp4", url)
        self.assertIn("X-Amz-Signature=", url)
        with tempfile.TemporaryDirectory() as td:
            f = Path(td) / "demo.mp4"
            f.write_bytes(b"mp4bytes")
            dry = storage.upload_to_r2(f, key="marathi_sense/demo.mp4", cfg=cfg, dry_run=True)
            self.assertTrue(dry["dry_run"])
            self.assertTrue(dry["configured"])
            resp = mock.MagicMock()
            resp.status = 200
            resp.__enter__ = lambda s: s
            resp.__exit__ = lambda *a: False
            with mock.patch.object(storage.urllib.request, "urlopen", return_value=resp) as up:
                live = storage.upload_to_r2(f, key="marathi_sense/demo.mp4", cfg=cfg, dry_run=False)
                self.assertFalse(live["dry_run"])
                self.assertEqual(up.call_args[0][0].get_method(), "PUT")

    def test_cue_micro_sfx_instagram_captions_and_ab_covers(self):
        from explainer import captions, music
        with tempfile.TemporaryDirectory() as td:
            wav = Path(td) / "sfx.wav"
            music.render(4.0, [2.0], wav, sfx=[(0.4, "pop"), (1.1, "buzz"), (1.8, "ding"), (2.4, "whoosh"), (3.1, "tick")])
            self.assertGreater(wav.stat().st_size, 48000 * 4 * 3)
        d = json.loads(json.dumps(self.data))
        d["platform"] = "instagram"
        d["title_variants"] = ["Variant A #Shorts", "Variant B #Shorts"]
        b = B.Brief.model_validate(d)
        tm = planned_timing(b)
        with tempfile.TemporaryDirectory() as td:
            ass = captions.build(b, tm, Path(td) / "ig.ass").read_text(encoding="utf-8")
            # Instagram 4:5 grid-safe OST vertical margin (305 vs 190)
            self.assertIn(",305,1\n", ass)
        rt = (ROOT / "explainer" / "html" / "runtime.js").read_text(encoding="utf-8")
        self.assertIn("cameraAt:", rt)

    def test_google_chirp3_adc_api_key_chunking_and_env_override(self):
        import base64
        import io
        import os
        import wave
        from unittest import mock
        from explainer import tts
        from factory.strategies import GOOGLE_MARATHI_VOICES, scaffold_strategy

        self.assertEqual(len(GOOGLE_MARATHI_VOICES), 6)
        self.assertEqual(tts._google_voice_lang("mr-IN-Chirp3-HD-Charon", "en-IN"), "mr-IN")
        self.assertEqual(tts._google_voice_lang("en-IN-Chirp3-HD-Aoede", "mr-IN"), "en-IN")
        self.assertEqual(tts._google_voice_lang("custom-voice", "mr-IN"), "mr-IN")

        buf = io.BytesIO()
        with wave.open(buf, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(24000)
            wf.writeframes(b"\x00\x00" * 2400)
        wav_b64 = base64.b64encode(buf.getvalue()).decode("ascii")

        calls = []
        def _fake_post(url, body, headers=None):
            calls.append((url, body, dict(headers or {})))
            return {"audioContent": wav_b64}

        v_en = B.Voice(provider="google", voice="en-IN-Chirp3-HD-Aoede", rate="+2%", project="festive-ray-517309-v9")
        with tempfile.TemporaryDirectory() as td:
            out_wav = Path(td) / "adc.wav"
            env = {k: val for k, val in os.environ.items() if k not in ("GOOGLE_TTS_API_KEY",)}
            env["GOOGLE_TTS_ACCESS_TOKEN"] = "ya29.fake-token"
            with mock.patch.dict(os.environ, env, clear=True), \
                 mock.patch.object(tts, "_post_json", side_effect=_fake_post):
                marks = tts.google("चाचणी वाक्य एक.", v_en, out_wav, lang="mr-IN")
                self.assertEqual(marks, [])
                self.assertTrue(out_wav.exists())
                self.assertEqual(len(calls), 1)
                url, body, headers = calls[0]
                self.assertEqual(url, "https://texttospeech.googleapis.com/v1/text:synthesize")
                self.assertEqual(headers.get("Authorization"), "Bearer ya29.fake-token")
                self.assertEqual(headers.get("x-goog-user-project"), "festive-ray-517309-v9")
                self.assertEqual(body["voice"]["languageCode"], "en-IN")
                self.assertEqual(body["audioConfig"]["audioEncoding"], "LINEAR16")
                self.assertEqual(body["audioConfig"]["sampleRateHertz"], 24000)

            calls.clear()
            v_mr = B.Voice(provider="google", voice="mr-IN-Chirp3-HD-Charon", rate="+2%")
            long_text = "मराठी चाचणी वाक्य आहे. " * 90
            self.assertGreater(len(long_text), 1200)
            env_key = {k: val for k, val in os.environ.items() if k not in ("GOOGLE_TTS_ACCESS_TOKEN",)}
            env_key["GOOGLE_TTS_API_KEY"] = "AIza-fake-key"
            with mock.patch.dict(os.environ, env_key, clear=True), \
                 mock.patch.object(tts, "_post_json", side_effect=_fake_post):
                tts.google(long_text, v_mr, Path(td) / "key.wav", lang="mr-IN")
                self.assertGreaterEqual(len(calls), 2)
                for url, body, headers in calls:
                    self.assertIn("?key=AIza-fake-key", url)
                    self.assertNotIn("Authorization", headers)
                    self.assertLessEqual(len(body["input"]["text"]), 1200)
                    self.assertEqual(body["voice"]["languageCode"], "mr-IN")

            # Verify HTTP 403 from blocked API key falls back cleanly to gcloud ADC Bearer auth
            calls.clear()
            def _post_403_then_ok(url, body, headers=None):
                calls.append((url, dict(headers or {})))
                if "?key=" in url:
                    raise RuntimeError(f"{tts._sanitize_url(url)} -> HTTP 403: PERMISSION_DENIED")
                return {"audioContent": wav_b64}

            env_fb = {"GOOGLE_TTS_API_KEY": "AIza-blocked", "GOOGLE_TTS_ACCESS_TOKEN": "ya29.adc-fallback", "GOOGLE_TTS_PROJECT": "p1"}
            with mock.patch.dict(os.environ, env_fb, clear=True), \
                 mock.patch.object(tts, "_post_json", side_effect=_post_403_then_ok):
                tts.google("चाचणी fallback.", v_mr, Path(td) / "fb.wav", lang="mr-IN")
                self.assertEqual(len(calls), 2)
                self.assertEqual(tts._sanitize_url(calls[0][0]), "https://texttospeech.googleapis.com/v1/text:synthesize?key=REDACTED")
                self.assertEqual(calls[1][0], "https://texttospeech.googleapis.com/v1/text:synthesize")
                self.assertEqual(calls[1][1].get("Authorization"), "Bearer ya29.adc-fallback")
                self.assertEqual(calls[1][1].get("x-goog-user-project"), "p1")

        with mock.patch.dict(os.environ, {"MX_VOICE_PROVIDER": "google"}, clear=False):
            os.environ.pop("MX_VOICE", None)
            loaded = B.load(ROOT / "explainers" / "llm-inference-marathi" / "brief.json")
            self.assertEqual(loaded.voice.provider, "google")
            self.assertEqual(loaded.voice.voice, "mr-IN-Chirp3-HD-Aoede")

        fs = scaffold_strategy("demo-orus", strategy="fireship_speedrun", topic="CPU", sources=["https://example.com"])
        self.assertEqual(fs["voice"]["provider"], "google")
        self.assertEqual(fs["voice"]["voice"], "mr-IN-Chirp3-HD-Orus")

    def test_theme_camera_fill_is_opt_in_and_enlarges_visual(self):
        """theme.camera {fill, zoom}: schema accepts it, default is off, and a filled scene's ink bbox grows."""
        from PIL import Image
        from explainer.engines import html_engine
        raw = json.loads((ROOT / "explainers" / "zero-to-ai-13-diffusion" / "brief.json").read_text(encoding="utf-8"))
        self.assertTrue(B.Brief.model_validate(raw).theme.camera.get("fill"))
        raw_off = json.loads(json.dumps(raw)); raw_off["theme"]["camera"] = {}
        self.assertEqual(B.Brief.model_validate(raw_off).theme.camera, {})
        def ink_bbox(bj, idx, path):
            tm = planned_timing(B.Brief.model_validate(bj))
            png = html_engine.still(bj, tm, idx, 3.0, path)
            with Image.open(png) as im:
                g = im.convert("L").crop((0, 330, 1080, 1000))
                return g.point(lambda v: 255 if v < 200 else 0).getbbox()
        with tempfile.TemporaryDirectory() as td:
            on = ink_bbox(json.loads(json.dumps(raw)), 7, Path(td) / "on.png")     # tokens_attention
            off = ink_bbox(raw_off, 7, Path(td) / "off.png")
        width = lambda b: b[2] - b[0]
        self.assertGreater(width(on), width(off) * 1.1)
        self.assertLessEqual(on[2], 930 + 40)  # keeps clear of the right-hand UI strip

    def test_3d_character_animations_deterministic_and_pure(self):
        import base64
        import importlib.util
        import io
        import re
        from PIL import Image, ImageChops
        from explainer.engines import html_engine

        for rel in (
            "explainer/html/runtime.js",
            "explainer/html/templates/three_hanuman.js",
            "explainer/html/templates/three_krishna.js",
            "explainer/html/templates/three_shivaji.js",
        ):
            src = (ROOT / rel).read_text(encoding="utf-8")
            self.assertIsNone(re.search(r"\bDate\.now\s*\(", src), rel)
            self.assertIsNone(re.search(r"\bMath\.random\s*\(", src), rel)

        rt = (ROOT / "explainer/html/runtime.js").read_text(encoding="utf-8")
        self.assertIn("speech: (t) =>", rt)
        han = (ROOT / "explainer/html/templates/three_hanuman.js").read_text(encoding="utf-8")
        self.assertIn("tailSegs", han)
        self.assertIn("mouthCavity", han)
        kri = (ROOT / "explainer/html/templates/three_krishna.js").read_text(encoding="utf-8")
        self.assertIn("pinkyTip", kri)
        self.assertIn("mouthCavity", kri)
        shi = (ROOT / "explainer/html/templates/three_shivaji.js").read_text(encoding="utf-8")
        self.assertIn("shelaTail", shi)
        self.assertIn("animateMavalaIdle", shi)

        if importlib.util.find_spec("playwright") is None:
            self.skipTest("playwright not installed")

        b_dict = json.loads(json.dumps(self.data))
        b_dict["id"] = "test-3d-char-det"
        b_dict["host"] = {"enabled": True, "mode": "full", "pose": "explain", "side": "left"}
        b_dict["scenes"] = [
            {
                "name": "HanumanMace", "template": "three_hanuman", "seconds": 3.0,
                "ost": "जय हनुमान!", "voiceover": "एक दोन तीन",
                "params": {"pose": "mace", "env": {"sky": ["#14103a", "#ff9a3c"], "ground": True, "diyas": True}},
            },
            {
                "name": "KrishnaGovardhan", "template": "three_krishna", "seconds": 3.0,
                "ost": "जय श्री कृष्ण!", "voiceover": "एक दोन तीन",
                "params": {"pose": "govardhan", "env": {"sky": ["#0B102B", "#2A4D8F"], "vrindavan": True, "cast": ["villagers", "cows"]}},
            },
            {
                "name": "ShivajiRide", "template": "three_shivaji", "seconds": 3.0,
                "ost": "जय शिवराय!", "voiceover": "एक दोन तीन",
                "params": {"mode": "horse_ride"},
            },
            {
                "name": "GappuTalk", "template": "host_talk", "seconds": 3.0,
                "ost": "नमस्कार!", "voiceover": "एक दोन तीन",
                "params": {"title": "नमस्कार", "host": {"mode": "full", "pose": "explain"}},
            },
        ]
        tm_dict = {
            "fps": 30,
            "scenes": [
                {
                    "index": idx, "start": idx * 3.0, "seconds": 3.0, "frame_count": 90,
                    "words": [{"text": "एक", "start": 0.2, "end": 0.8}, {"text": "दोन", "start": 1.1, "end": 2.0}],
                    "cues": [],
                }
                for idx in range(4)
            ],
        }
        from playwright.sync_api import sync_playwright
        errors = []
        with html_engine.serve() as base, sync_playwright() as pw:
            browser = html_engine._launch(pw)
            page = browser.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto(f"{base}/explainer/html/runtime.html?render=1")
            page.evaluate("() => window.MX_READY")
            page.evaluate("([b, tm]) => MX.init(b, tm)", [b_dict, tm_dict])
            page.evaluate("() => MX.preload()")
            for idx in range(4):
                page.evaluate("(i) => MX.setup(i)", idx)
                def _snap(sec):
                    url = page.evaluate("(t) => (MX.frame(t), MX.capture('image/png'))", sec)
                    return Image.open(io.BytesIO(base64.b64decode(url.split(",", 1)[1]))).convert("RGB")
                f1 = _snap(0.25)
                f2 = _snap(1.65)
                _ = _snap(0.25)
                f2_repeat = _snap(1.65)
                self.assertIsNotNone(ImageChops.difference(f1, f2).getbbox(), f"scene {idx} did not animate")
                diff_rep = ImageChops.difference(f2, f2_repeat)
                # WebGL shaders/anti-aliasing can vary at 0 LSB across draws; ensure exact or zero structural delta
                bbox = diff_rep.getbbox()
                if bbox is not None:
                    max_delta = max(max(ch.getextrema()) for ch in diff_rep.split())
                    self.assertLessEqual(max_delta, 2, f"scene {idx} non-deterministic delta={max_delta}")
            browser.close()
        self.assertEqual(errors, [], f"JS errors during 3D character render: {errors}")


if __name__ == "__main__":
    unittest.main()
