"""Spec 007 — growth skills' helpers: pacing, funnel, repeats/separation, cadence, comments, share kit, click test.
Each test names the AC it proves."""
from __future__ import annotations

import inspect
import json
import tempfile
import unittest
from datetime import date
from pathlib import Path

from growth import cadence, comments, funnel, overlap, packaging, pacing, sharekit


def scene(vo, secs=5, ost="x", name="s", template="t"):
    return {"name": name, "template": template, "seconds": secs, "ost": ost, "voiceover": vo}


def brief(scenes, **kw):
    return {"id": kw.pop("id", "b"), "channel": kw.pop("channel", "marathi_sense"), "title": kw.pop("title", "T"),
            "description": kw.pop("description", ""), "tags": kw.pop("tags", []), "scenes": scenes, **kw}


class Pacing(unittest.TestCase):
    def test_ac1_hook_must_end_by_3s(self):
        slow = brief([scene("हा एक खूप खूप लांब पहिला वाक्य आहे ज्याला संपायला खूप वेळ लागतो, बराच वेळ. पुढे.")])
        fast = brief([scene("AI ला डोळे आहेत? बघूया.")])
        self.assertTrue(any("hook" in w for w in pacing.check(slow)["warn"]))
        self.assertLessEqual(pacing.check(fast)["hook_ends_at"], 3.0)
        self.assertFalse(any("hook" in w for w in pacing.check(fast)["warn"]))

    def test_ac1_scene1_needs_screen_text_ost_or_params(self):
        no_text = brief([{**scene("AI?"), "ost": ""}])
        param_text = brief([{**scene("AI?"), "ost": "", "params": {"lines": ["AI फक्त", "Chat?"]}}])
        self.assertTrue(any("on-screen" in w for w in pacing.check(no_text)["warn"]))
        self.assertFalse(any("on-screen" in w for w in pacing.check(param_text)["warn"]))

    def test_ac2_gap_over_40s_warns_and_questions_count_as_beats(self):
        long_flat = brief([scene("AI?"), scene("माहिती. " * 5, secs=60), scene("शेवट.")])
        r = pacing.check(long_flat)
        self.assertEqual(len(r["long_gaps"]), 1)
        self.assertGreater(r["long_gaps"][0]["gap"], 40)
        vo = "सुरुवात. " * 30 + "पण हे कसं? " + "उत्तर. " * 30
        with_q = brief([scene("AI?"), scene(vo, secs=60), scene("शेवट.")])
        self.assertEqual(pacing.check(with_q)["long_gaps"], [])
        self.assertEqual(pacing.check(with_q)["questions"], 1)

    def test_ac3_real_timing_used_when_scene_count_matches(self):
        b = brief([scene("AI ला डोळे आहेत? हो."), scene("पुढे.")])
        timing = {"scenes": [{"start": 0, "seconds": 5, "words": [{"end": 0.9}, {"end": 1.3}, {"end": 1.6},
                                                                  {"end": 4.2}, {"end": 4.5}]},
                             {"start": 5, "seconds": 5, "words": []}]}
        r = pacing.check(b, timing)
        self.assertEqual(r["source"], "timing")
        self.assertEqual(r["hook_ends_at"], 4.2)  # 4 words in sentence 1, 4th word ends at 4.2 s
        self.assertEqual(pacing.check(b, {"scenes": [timing["scenes"][0]]})["source"], "estimate")


class Repeats(unittest.TestCase):
    def setUp(self):
        vo = "हा एकच मोठा script आहे जो दोन्ही videos मध्ये जसाच्या तसा वापरला आहे. " * 4
        self.a = brief([scene(vo, template="x"), scene(vo, template="y")], id="a", title="LLM कसं चालतं")
        self.b = brief([scene(vo, template="x"), scene(vo, template="y")], id="b", title="LLM कसं चालतं")

    def test_ac4_same_channel_near_copy_blocks(self):
        rows = overlap.repeats([self.a, self.b])
        self.assertEqual(rows[0]["level"], "BLOCK")

    def test_ac5_declared_variant_is_not_flagged(self):
        b = {**self.b, "_variant_of": "a"}
        self.assertEqual(overlap.repeats([self.a, b])[0]["level"], "VARIANT")

    def test_ac4_other_channel_copy_warns_not_blocks(self):
        b = {**self.b, "channel": "fakt_60_seconds"}
        self.assertEqual(overlap.repeats([self.a, b])[0]["level"], "WARN")


CHANNELS = {"channels": [
    {"id": "marathi_sense", "lane": {"own": ["AI", "GPU", "agents"], "not": ["UPI", "fridge"]}},
    {"id": "fakt_60_seconds", "lane": {"own": ["UPI", "fridge"], "not": ["AI", "GPU", "agents"]}}]}


class Separation(unittest.TestCase):
    def test_ac6_off_lane_topic_warns(self):
        b = brief([scene("x")], id="upi", title="UPI २ सेकंदात कसं चालतं?")
        rows = overlap.separation([b], CHANNELS)
        self.assertEqual(rows[0]["issue"], "off-lane")
        self.assertEqual(rows[0]["terms"], ["UPI"])

    def test_ac7_shared_specific_term_across_channels_warns_generic_alone_does_not(self):
        ms = brief([scene("अ")], id="ms", title="AI agents काम कसं करतात")
        fk = brief([scene("ब")], id="fk", channel="fakt_60_seconds", title="AI agents ६० सेकंदात")
        only_ai = brief([scene("क")], id="fk2", channel="fakt_60_seconds", title="AI आणि फ्रिज")
        rows = overlap.separation([ms, fk], CHANNELS)
        self.assertTrue(any(r["issue"] == "same topic" and "agents" in r["terms"] for r in rows))
        rows2 = [r for r in overlap.separation([ms, only_ai], CHANNELS) if r["issue"] == "same topic"]
        self.assertEqual(rows2, [])

    def test_ac6_scope_limits_subjects(self):
        b = brief([scene("x")], id="upi", title="UPI")
        self.assertEqual(overlap.separation([b], CHANNELS, only={"other"}), [])


class Funnel(unittest.TestCase):
    def test_ac8_series_part_needs_next_tease_series_name_and_playlist(self):
        bad = brief([scene("AI?"), scene("संपलं.")], id="zero-to-ai-05-x", description="")
        r = funnel.check(bad)
        self.assertEqual(r["series"], "zero-to-ai")
        self.assertEqual(r["part"], 5)
        self.assertEqual(len(r["warn"]), 3)
        good = brief([scene("AI?"), scene("पुढच्या भागात GPU!")], id="zero-to-ai-05-x", description="शून्य ते AI")
        self.assertEqual(funnel.check(good, {"playlist": "शून्य ते AI — सगळे भाग"})["warn"], [])

    def test_ac9_standalone_short_must_point_to_full_lesson(self):
        s = brief([scene("AI?"), scene("बस.")], id="gpu-60s", format={"max_seconds": 65})
        self.assertEqual(len(funnel.check(s)["warn"]), 2)
        ok = funnel.check({**s, "description": "पूर्ण व्हिडिओ: {{LONG_URL}}"}, {"long_video": "gpu-deep-dive"})
        self.assertEqual(ok["warn"], [])
        series_short = brief([scene("AI?"), scene("पुढच्या भागात!")], id="zero-to-ai-07-x", description="शून्य ते AI #Shorts")
        self.assertEqual(funnel.check(series_short, {"playlist": "p"})["warn"], [])

    def test_ac10_map_finds_missing_parts(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            for n in (1, 2, 4):
                d = root / "explainers" / f"zero-to-ai-0{n}-x"
                d.mkdir(parents=True)
                (d / "brief.json").write_text(json.dumps(brief([scene("a")], id=d.name)), encoding="utf-8")
            self.assertEqual(funnel.map_all(root)["missing_parts"], {"zero-to-ai": [3]})


TARGET = {"longform": 1, "shorts": 2, "longform_days": ["sun"], "shorts_days": ["tue", "thu"]}


def vids(*rows):
    return {f"v{i}": {"video": f"v{i}", "channel": "marathi_sense", "format": f, "published": d}
            for i, (f, d) in enumerate(rows)}


class Cadence(unittest.TestCase):
    TODAY = date(2026, 12, 16)  # Wednesday; IST week starts Mon 2026-12-14

    def test_ac11_weeks_are_mon_to_sun_and_before_first_upload_is_not_missed(self):
        v = vids(("longform", "2026-12-13"), ("shorts", "2026-12-08"), ("shorts", "2026-12-10"),  # week of 12-07: hit
                 ("shorts", "2026-12-14"))
        w = cadence.weekly(v, "marathi_sense", TARGET, self.TODAY)
        last2 = w["weeks"][-2:]
        self.assertEqual((last2[0]["week"], last2[0]["hit"]), ("2026-12-07", True))
        self.assertEqual((last2[1]["shorts"], last2[1]["in_progress"]), (1, True))
        self.assertEqual(w["missed_weeks"], 0)

    def test_ac12_streak_counts_hit_weeks_and_ignores_unfinished_current_week(self):
        v = vids(("longform", "2026-11-29"), ("shorts", "2026-11-24"), ("shorts", "2026-11-26"),
                 ("longform", "2026-12-13"), ("shorts", "2026-12-08"), ("shorts", "2026-12-10"))
        w = cadence.weekly(v, "marathi_sense", TARGET, self.TODAY)
        self.assertEqual(w["streak_weeks"], 1)       # week of 11-30 missed in between
        self.assertEqual(w["missed_weeks"], 1)

    def test_ac13_due_slots_this_week(self):
        row = {"longform": 0, "shorts": 1}
        self.assertEqual(cadence.due_this_week(TARGET, row, self.TODAY), ["thu shorts", "sun longform"])


class Comments(unittest.TestCase):
    def test_ac14_triage_order_and_skips(self):
        cs = [{"id": "1", "text": "छान video!", "likes": 9},
              {"id": "2", "text": "GPU आणि CPU मध्ये फरक काय?", "likes": 1},
              {"id": "3", "text": "earn 5000 daily whatsapp +91999", "likes": 0},
              {"id": "4", "text": "हे कसं चालतं?", "likes": 3},
              {"id": "5", "text": "आभारी", "owner_replied": True},
              {"id": "6", "text": "mine", "author_channel_id": "ME"}]
        r = comments.triage(cs, owner_channel_id="ME")
        self.assertEqual([c["id"] for c in r["to_reply"]], ["4", "2", "1"])
        self.assertEqual({c["id"] for c in r["skipped"]}, {"3", "5", "6"})

    def test_ac16_marathi_questions_detected(self):
        for t in ("हे कसं होतं", "AI का चुकतो", "किती वेळ लागतो", "how does it work"):
            self.assertEqual(comments.kind(t), "question", t)

    def test_ac15_never_posts(self):
        src = inspect.getsource(comments) + inspect.getsource(sharekit)
        for call in (".insert(", ".update(", ".delete(", ".setModerationStatus(", ".markAsSpam("):
            self.assertNotIn(call, src)


class ShareKit(unittest.TestCase):
    B = brief([scene("कॅमेरा नाही, तरी AI फोटो कसा बनवतं?", ost="हुक"), scene("a", ost="५० कोटी+ चित्रं"),
               scene("b", ost="नॉइज ओळखा"), scene("पुढे", ost="शेवट")], title="AI फोटो कसा बनतो? #Shorts",
              tags=["AI", "Diffusion"])

    def test_ac17_messages_use_brief_text_and_url_placeholder(self):
        k = sharekit.kit(self.B)
        for m in (k["whatsapp"], k["instagram"], k["college_group"]):
            self.assertIn("AI फोटो कसा बनतो?", m)
            self.assertNotIn("#Shorts", m.split("\n")[0])
        self.assertIn("{{VIDEO_URL}}", k["whatsapp"])
        self.assertIn("• ५० कोटी+ चित्रं", k["whatsapp"])
        self.assertNotIn("शेवट", k["whatsapp"])  # outro headline is not a learning point
        self.assertIn("https://youtu.be/x", sharekit.kit(self.B, "https://youtu.be/x")["college_group"])

    def test_ac18_writes_share_md(self):
        with tempfile.TemporaryDirectory() as t:
            (Path(t) / "brief.json").write_text(json.dumps(self.B, ensure_ascii=False), encoding="utf-8")
            out = sharekit.write_dir(t)
            text = (Path(t) / "share.md").read_text(encoding="utf-8")
            self.assertTrue(out["file"].endswith("share.md"))
            self.assertIn("## WhatsApp groups", text)
            self.assertIn("Nothing here is posted automatically", text)


class ClickTest(unittest.TestCase):
    def row(self, title, **scores):
        base = {"clear": 2, "curious": 2, "honest": 2, "readable": 2, "for_them": 2}
        return {"title": title, "scores": {**base, **scores}}

    def test_ac19_would_click_scoring(self):
        ok = []
        self.assertEqual(packaging.click_warnings("T", [self.row("T")], ok), [])
        self.assertIn("would-click 10/10", ok)
        weak = packaging.click_warnings("T", [self.row("T", clear=0, curious=0, readable=1)], [])
        self.assertTrue(any("< 7" in w for w in weak))
        bait = packaging.click_warnings("T", [self.row("T", honest=0)], [])
        self.assertTrue(any("over-promises" in w for w in bait))
        other = packaging.click_warnings("T", [self.row("U")], [])
        self.assertTrue(any("not the best-scoring" in w for w in other))
        self.assertEqual(packaging.click_warnings("T", [], []), [])  # optional: spec 004 behaviour unchanged


SKILLS = ("hook-pacing", "series-funnel", "repeat-guard", "analytics-review", "comment-replies", "share-kit",
          "schedule-keeper", "title-thumbnail-review", "channel-separation")


class Skills(unittest.TestCase):
    def test_ac20_nine_growth_skills_with_matching_names(self):
        root = Path(__file__).resolve().parent.parent / ".claude" / "skills"
        for name in SKILLS:
            text = (root / name / "SKILL.md").read_text(encoding="utf-8")
            self.assertTrue(text.startswith("---\n"), name)
            head = text.split("---")[1]
            self.assertIn(f"name: {name}\n", head)
            self.assertIn("description: ", head)


if __name__ == "__main__":
    unittest.main()
