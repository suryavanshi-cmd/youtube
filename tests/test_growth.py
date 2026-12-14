"""Spec 003 — Growth & Profit Intelligence Engine. Each test names the AC it proves."""
from __future__ import annotations

import io
import json
import shutil
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from growth import economics, ledger, policy, review, topics


def brief(i="v1", vo="एआय म्हणजे काय? संगणक शिकतो कसा ते पाहू.", templates=("title", "flow", "compare"), **kw):
    b = {"id": i, "channel": "marathi_sense", "kind": "factual", "title": "AI कसा शिकतो?",
         "description": "स्रोत खाली. आवाज AI voice (Google TTS) ने तयार केला आहे.", "tags": ["AI"],
         "sources": ["https://example.org/a"], "rights_confirmed": True, "made_for_kids": False,
         "synthetic_media_reviewed": True, "music": {"source": "procedural"},
         "scenes": [{"name": f"s{n}", "template": t, "seconds": 5, "ost": "", "voiceover": f"{vo} भाग {n}"}
                    for n, t in enumerate(templates, 1)]}
    b.update(kw)
    return b


PASS_FC = "…\n**VERDICT: PASS**"


class Tmp(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        (self.d / "fixed_costs.json").write_text(json.dumps(
            {"items": [{"name": "sub", "inr_per_month": 100}], "premium_gen_ai_limit_inr_per_month": 500}))

    def tearDown(self):
        shutil.rmtree(self.d)


class EconomicsTests(Tmp):
    def test_ac1_pnl_sums_entries_and_allocates_fixed_costs(self):
        economics.register_video("a", "ch", format="shorts", published="2026-12-05", minutes=2, data_dir=self.d)
        economics.register_video("b", "ch", format="longform", published="2026-12-20", data_dir=self.d)
        ledger.add_cost("a", "ch", "tts", 6.123, provider="google", data_dir=self.d)
        ledger.add_cost("a", "ch", "llm", 20, provider="anthropic", data_dir=self.d)
        ledger.add_revenue("a", "ch", "shorts", 10, views=4000, data_dir=self.d)
        p = economics.video_pnl("a", data_dir=self.d)
        self.assertEqual(p["variable_cost_inr"], 26.12)
        self.assertEqual(p["fixed_cost_inr"], 50.0)  # Rs100 / 2 videos published in Dec
        self.assertEqual(p["cost_inr"], 76.12)
        self.assertEqual(p["revenue_inr"], 10.0)
        self.assertEqual(p["profit_inr"], -66.12)
        self.assertEqual(p["roi"], round(-66.123 / 76.123, 3))
        self.assertEqual(p["cost_per_finished_minute_inr"], 38.06)
        self.assertTrue(p["rpm_is_real"])
        self.assertEqual(p["rpm_inr"], 2.5)

    def test_ac1_invoice_overrides_estimate(self):
        ledger.add_cost("a", "ch", "tts", 6, provider="google", data_dir=self.d)
        ledger.add_cost("a", "ch", "tts", 0, provider="google", source="invoice", data_dir=self.d)
        self.assertEqual(economics.video_pnl("a", data_dir=self.d)["variable_cost_inr"], 0.0)

    def test_ac2_break_even_views(self):
        self.assertEqual(economics.break_even_views(76.12, 40), 1903)
        self.assertEqual(economics.break_even_views(100, 3), 33334)
        self.assertIsNone(economics.break_even_views(100, 0))
        self.assertIsNone(economics.break_even_views(100, None))
        p = economics.video_pnl("x", data_dir=self.d, rpm_override=0)
        self.assertIsNone(p["break_even_views"])
        self.assertIn("RPM", p["break_even_note"])

    def test_ac3_estimators_use_pricing(self):
        pr = ledger.pricing()
        self.assertEqual(ledger.estimate_tts_inr("google", 2200), 0.0)  # inside 1M free chars
        self.assertAlmostEqual(ledger.estimate_tts_inr("google", 2200, chars_already_this_month=1_000_000),
                               2200 * 30 * pr["usd_to_inr"] / 1e6, places=3)
        self.assertAlmostEqual(ledger.estimate_tts_inr("sarvam", 10_000), 30.0, places=3)
        self.assertAlmostEqual(ledger.estimate_claude_inr("claude-opus-5-5", 1_000_000, 100_000),
                               (4 + 2) * pr["usd_to_inr"], places=3)
        self.assertAlmostEqual(ledger.estimate_claude_inr("claude-opus-5-5", 1_000_000, 0, batch=True),
                               2 * pr["usd_to_inr"], places=3)
        e = ledger.add_cost("a", "ch", "tts", ledger.estimate_tts_inr("sarvam", 100), data_dir=self.d)
        self.assertEqual(e["source"], "estimate")

    def test_rollups_by_provider_and_format(self):
        economics.register_video("a", "ch", format="shorts", data_dir=self.d)
        ledger.add_cost("a", "ch", "tts", 5, provider="google", data_dir=self.d)
        ledger.add_cost("a", "ch", "render", 1, provider="mac", engine="blender", data_dir=self.d)
        prov = {r["provider"]: r["cost_inr"] for r in economics.rollup("provider", data_dir=self.d)}
        self.assertEqual(prov, {"google": 5.0, "mac": 1.0})
        self.assertEqual(economics.rollup("format", data_dir=self.d)[0]["format"], "shorts")

    def test_ypp_rule_switches_on_2027_02_01(self):
        before = economics.ypp_progress(1200, 4100, 0, "2027-01-31")
        after = economics.ypp_progress(1200, 4100, 0, "2027-02-01")
        self.assertTrue(before["eligible"])
        self.assertFalse(after["eligible"])
        self.assertEqual(after["watch_hours_needed"], 3900)


class PremiumTests(Tmp):
    def test_ac13_premium_limit_and_value(self):
        ok = ledger.check_premium(200, 400, month="2026-12", data_dir=self.d)
        self.assertTrue(ok["ok"])
        ledger.add_cost("a", "ch", "gen_ai", 450, at="2026-12-03T00:00:00+00:00", data_dir=self.d)
        no = ledger.check_premium(100, 1000, month="2026-12", data_dir=self.d)
        self.assertFalse(no["ok"])
        self.assertEqual(no["remaining_inr"], 50.0)
        self.assertIn("limit", no["reason"])
        self.assertFalse(ledger.check_premium(10, 5, month="2026-12", data_dir=self.d)["ok"])  # value-negative

    def test_ac13_default_limit_is_zero(self):
        (self.d / "fixed_costs.json").write_text(json.dumps({"items": []}))
        self.assertFalse(ledger.check_premium(1, 100, data_dir=self.d)["ok"])


class PolicyTests(unittest.TestCase):
    def g(self, b, **kw):
        kw.setdefault("factcheck_text", PASS_FC)
        kw.setdefault("synthetic_declared", True)
        return policy.gate(b, **kw)

    def test_clean_brief_passes(self):
        r = self.g(brief())
        self.assertEqual(r.status, "PASS", r.to_dict())

    def test_ac4_repetitive_brief_blocks(self):
        a = brief("a")
        twin = brief("b", vo="एआय म्हणजे काय? संगणक शिकतो कसा ते पाहू!")
        self.assertGreaterEqual(policy.similarity(a, twin), 0.8)
        r = self.g(twin, recent_briefs=[a])
        self.assertEqual(r.status, "BLOCK")
        self.assertTrue(any("repetitive" in x for x in r.blocks))
        other = brief("c", vo="क्यूआर कोड मध्ये काळे पांढरे चौकोन माहिती साठवतात", templates=("qr", "grid", "zoom"))
        self.assertLess(policy.similarity(a, other), 0.5)
        self.assertEqual(self.g(other, recent_briefs=[a]).status, "PASS")
        variant = self.g(twin, recent_briefs=[a], sidecar={"variant_of": "a"})
        self.assertEqual(variant.status, "WARN")

    def test_ac5_realistic_presenter_needs_disclosure(self):
        r = self.g(brief(), sidecar={"realistic_presenter": True, "lip_sync": True}, synthetic_declared=False)
        self.assertEqual(r.status, "BLOCK")
        self.assertTrue(any("containsSyntheticMedia" in x for x in r.blocks))
        ok = self.g(brief(), sidecar={"realistic_presenter": True, "contains_synthetic_media": True})
        self.assertEqual(ok.status, "PASS", ok.to_dict())

    def test_ac6_ai_presenter_on_sensitive_topic_blocks(self):
        b = brief(title="म्युच्युअल फंड मध्ये गुंतवणूक कशी करावी")
        r = self.g(b, sidecar={"realistic_presenter": True, "contains_synthetic_media": True})
        self.assertTrue(any("finance/health/legal" in x for x in r.blocks))
        self.assertEqual(self.g(b).status, "PASS")  # no AI persona -> allowed

    def test_ac7_copyright(self):
        self.assertEqual(self.g(brief(rights_confirmed=False)).status, "BLOCK")
        r = self.g(brief(music={"source": "file", "file": "x.mp3"}))
        self.assertTrue(any("music_licence" in x for x in r.blocks))
        self.assertEqual(self.g(brief(music={"source": "file"}), sidecar={"music_licence": "Pixabay licence #1"}).status, "PASS")
        r = self.g(brief(), sidecar={"third_party_assets": [{"what": "NASA photo", "licence": ""}]})
        self.assertEqual(r.status, "BLOCK")

    def test_ac8_ad_suitability(self):
        r = self.g(brief(title="AI मुळे युद्ध होईल?"))
        self.assertEqual(r.status, "WARN")
        self.assertTrue(any("युद्ध" in x for x in r.warns))
        self.assertEqual(self.g(brief(title="porn filter AI")).status, "BLOCK")
        self.assertEqual(self.g(brief(title="Software warranty")).status, "PASS")  # word boundaries

    def test_ac9_sources_and_factcheck(self):
        self.assertEqual(self.g(brief(sources=[])).status, "BLOCK")
        self.assertEqual(self.g(brief(sources=["http://x.org"])).status, "BLOCK")
        self.assertEqual(self.g(brief(), factcheck_text=None).status, "BLOCK")
        self.assertEqual(self.g(brief(), factcheck_text="**VERDICT: FAIL**").status, "BLOCK")
        self.assertEqual(self.g(brief(kind="fiction", sources=[]), factcheck_text=None).status, "PASS")

    def test_ac10_volume_warns(self):
        r = self.g(brief(), public_last_24h=2)
        self.assertEqual(r.status, "WARN")
        self.assertTrue(any("volume" in x for x in r.warns))

    def test_missing_ai_note_warns(self):
        r = self.g(brief(description="सोपी माहिती."))
        self.assertTrue(any("AI-voice note" in x for x in r.warns))

    def test_gate_brief_dir_reads_sidecar_and_factcheck(self):
        root = Path(tempfile.mkdtemp())
        try:
            d = root / "explainers" / "v1"
            d.mkdir(parents=True)
            (d / "brief.json").write_text(json.dumps(brief()), encoding="utf-8")
            self.assertEqual(policy.gate_brief_dir(d, root=root).status, "BLOCK")  # no factcheck
            (d / "factcheck.md").write_text(PASS_FC, encoding="utf-8")
            self.assertEqual(policy.gate_brief_dir(d, root=root).status, "PASS")
            (d / "publish.json").write_text(json.dumps({"lip_sync": True, "contains_synthetic_media": False}))
            self.assertEqual(policy.gate_brief_dir(d, root=root).status, "BLOCK")
            self.assertEqual(policy.gate_brief_dir(root / "nope", root=root).status, "BLOCK")
        finally:
            shutil.rmtree(root)


class ReviewTests(unittest.TestCase):
    def test_ac11_named_fixes(self):
        b = {"scenes": [{"name": "hook", "seconds": 30}, {"name": "intro", "seconds": 60}, {"name": "gpu", "seconds": 120}]}
        m = {"video": "v", "format": "longform", "views": 1000, "ctr_pct": 2.1, "avg_view_pct": 31, "duration_seconds": 600,
             "subs_gained": 1, "retention": [[0, 1.0], [0.05, 0.62], [0.1, 0.55], [0.2, 0.30], [0.5, 0.25], [1.0, 0.1]]}
        r = review.review(m, b)
        joined = " | ".join(r["fixes"])
        self.assertIn("thumbnail", joined)
        self.assertIn("Intro", joined)
        self.assertIn("scene 3 'gpu'", joined)  # biggest drop at 0.2 x 600 = 120 s -> scene 3
        self.assertIn("Conversion", joined)

    def test_ac11_shorts_and_small_samples(self):
        r = review.review({"format": "shorts", "views": 5000, "shorts_stayed_pct": 55, "avg_view_pct": 90, "subs_gained": 20})
        self.assertEqual(len(r["fixes"]), 1)
        self.assertIn("Hook", r["fixes"][0])
        self.assertIn("too few", review.review({"views": 12})["findings"][0])


class TopicTests(unittest.TestCase):
    def test_ac12_rank_by_expected_profit_with_inputs(self):
        c = [{"topic": "crowded", "format": "shorts", "demand_views": 100000, "marathi_competitors": 40, "fit": 0.6, "est_cost_inr": 5},
             {"topic": "gap", "format": "longform", "demand_views": 50000, "marathi_competitors": 0, "fit": 0.9,
              "evergreen": True, "est_cost_inr": 30},
             {"topic": "costly", "format": "longform", "demand_views": 50000, "marathi_competitors": 0, "fit": 0.9,
              "evergreen": True, "est_cost_inr": 3000}]
        r = topics.rank(c)
        self.assertEqual([x["topic"] for x in r], ["gap", "crowded", "costly"])
        profits = [x["exp_profit_inr"] for x in r]
        self.assertEqual(profits, sorted(profits, reverse=True))
        for x in r:
            self.assertIn("gap", x["inputs"])
            self.assertIn("rpm_inr", x["inputs"])


class CliTests(Tmp):
    def test_ac14_report_with_no_data(self):
        from growth import __main__ as cli
        with mock.patch.object(ledger, "DATA", self.d):
            buf = io.StringIO()
            with redirect_stdout(buf):
                self.assertEqual(cli.main(["report"]), 0)
        out = json.loads(buf.getvalue())
        self.assertEqual(out["videos"], 0)
        self.assertTrue(any("no analytics" in m for m in out["missing_data"]))

    def test_gate_cli_exit_code(self):
        from growth import __main__ as cli
        root = Path(tempfile.mkdtemp())
        try:
            d = root / "v1"
            d.mkdir()
            (d / "brief.json").write_text(json.dumps(brief(rights_confirmed=False)), encoding="utf-8")
            with redirect_stdout(io.StringIO()):
                self.assertEqual(cli.main(["gate", str(d)]), 2)
        finally:
            shutil.rmtree(root)


class DashboardGateTests(unittest.TestCase):
    def test_ac15_approve_refuses_on_block(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            import os
            with mock.patch.dict(os.environ, {"MX_LIBRARY": str(tmp / "lib")}):
                from dashboard import config, db, server
                db.conn(tmp / "lib" / "t.sqlite3")
                folder = tmp / "lib" / "marathi_sense" / "f"
                folder.mkdir(parents=True)
                (folder / "brief.json").write_text(json.dumps(brief(rights_confirmed=False)), encoding="utf-8")
                db.x("INSERT INTO videos (key, brief_id, channel, folder, created_at, source_mtime, youtube_id, status) "
                     "VALUES (?,?,?,?,?,?,?,?)", ("marathi_sense/f", "v1", "marathi_sense", str(folder), "2026-12-14", 0, "yt1", "draft"))
                with mock.patch.object(server.youtube, "set_visibility") as sv:
                    with self.assertRaises(RuntimeError) as cm:
                        server.approve("marathi_sense/f", "public", None)
                    sv.assert_not_called()
                self.assertIn("Policy gate BLOCK", str(cm.exception))
                (folder / "brief.json").write_text(json.dumps(brief()), encoding="utf-8")
                (folder / "factcheck.md").write_text(PASS_FC, encoding="utf-8")
                with mock.patch.object(server.youtube, "set_visibility", return_value={"privacyStatus": "public"}) as sv:
                    server.approve("marathi_sense/f", "public", None)
                    sv.assert_called_once()
        finally:
            from dashboard import db
            db._conn = None
            shutil.rmtree(tmp)


if __name__ == "__main__":
    unittest.main()
