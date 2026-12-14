import copy
import json
import tempfile
import unittest
from pathlib import Path
from factory.__main__ import ROOT, load_config, validate_brief, queue_brief

class FactoryTests(unittest.TestCase):
    def setUp(self):
        self.cfg = load_config()
        self.brief = json.loads((ROOT/"factory/examples/original_story.json").read_text())

    def test_disabled(self):
        self.assertFalse(self.cfg["publishing_enabled"])
        self.assertEqual(len(self.cfg["channels"]), 11)
        self.assertTrue(all(not c["enabled"] for c in self.cfg["channels"]))

    def test_valid(self):
        validate_brief(self.brief, self.cfg)

    def test_factual_requires_sources(self):
        self.brief["kind"] = "factual"
        with self.assertRaises(ValueError):
            validate_brief(self.brief, self.cfg)

    def test_rights_gate(self):
        self.brief["rights_confirmed"] = False
        with self.assertRaises(ValueError):
            validate_brief(self.brief, self.cfg)

    def test_dedupe_and_per_channel_limit(self):
        with tempfile.TemporaryDirectory() as d:
            db = Path(d)/"queue.db"
            self.assertEqual(queue_brief(self.brief,self.cfg,"2026-12-07",db), 2)
            self.assertEqual(queue_brief(self.brief,self.cfg,"2026-12-07",db), 0)
            changed = copy.deepcopy(self.brief)
            changed["title"] = "Another story"
            with self.assertRaises(ValueError):
                queue_brief(changed,self.cfg,"2026-12-07",db)

    def test_global_limit_atomic(self):
        with tempfile.TemporaryDirectory() as d:
            db = Path(d)/"queue.db"
            self.cfg["daily_limit"] = 1
            with self.assertRaises(ValueError):
                queue_brief(self.brief,self.cfg,"2026-12-07",db)
            self.cfg["daily_limit"] = 5
            self.assertEqual(queue_brief(self.brief,self.cfg,"2026-12-07",db),2)

    def test_multi_strategy_generators_and_llm_topic(self):
        from explainer.audit import audit_brief
        from explainer.brief import Brief, check_templates
        from factory.strategies import STRATEGIES, scaffold_strategy
        from factory.topics.llm_inference import build_llm_inference_brief

        for name in STRATEGIES:
            b_dict = scaffold_strategy(
                f"demo-{name.replace('_', '-')}",
                strategy=name,
                topic="API Caching",
                sources=["https://developer.nvidia.com/blog/mastering-llm-techniques-inference-optimization/"],
            )
            b = Brief.model_validate(b_dict)
            check_templates(b)
            self.assertEqual(b.strategy, name)
            self.assertEqual(b.theme.style, "cartoon")
            self.assertEqual(b.theme.bg, "#FFFFFF")
            self.assertGreaterEqual(len(b.title_variants), 2)

            llm_dict = build_llm_inference_brief(f"llm-{name.replace('_', '-')}", strategy=name)
            llm_b = Brief.model_validate(llm_dict)
            check_templates(llm_b)
            self.assertEqual(llm_b.theme.style, "cartoon")
            self.assertEqual(llm_b.theme.bg, "#FFFFFF")
            rep = audit_brief(llm_b)
            self.assertEqual(rep["warnings"], [], rep)
            self.assertEqual(rep["errors"], [], rep)
            expected_aspect = "16:9" if name == "longform_documentary" else "9:16"
            self.assertEqual(rep["aspect"], expected_aspect)

        wide_llm = Brief.model_validate(build_llm_inference_brief("llm-wide-test", strategy="bytebytego_arch", aspect="16:9"))
        self.assertEqual((wide_llm.format.width, wide_llm.format.height), (1920, 1080))
        self.assertEqual(wide_llm.format.max_seconds, 900.0)
        self.assertNotIn("#Shorts", wide_llm.title)

    def test_transformer_vector_db_topic_wide_and_vertical(self):
        from explainer.audit import audit_brief
        from explainer.brief import Brief, check_templates
        from factory.topics.transformer_vector_db import build_transformer_brief

        for aspect, dims in (("16:9", (1920, 1080)), ("9:16", (1080, 1920))):
            b_dict = build_transformer_brief(aspect=aspect)
            b = Brief.model_validate(b_dict)
            check_templates(b)
            self.assertEqual((b.format.width, b.format.height), dims)
            self.assertEqual(b.voice.provider, "google")
            self.assertEqual(b.voice.voice, "mr-IN-Chirp3-HD-Charon")
            self.assertEqual(len(b.scenes), 16)
            rep = audit_brief(b)
            self.assertEqual(rep["errors"], [], rep)
            self.assertEqual(rep["warnings"], [], rep)

    def test_fakt_60_seconds_topic_generator(self):
        from explainer.audit import audit_brief
        from explainer.brief import Brief, check_channel, check_templates
        from factory.topics.fakt_60_seconds import build_fakt_60s_brief

        b_dict = build_fakt_60s_brief()
        b = Brief.model_validate(b_dict)
        check_templates(b)
        check_channel(b)
        self.assertEqual(b.channel, "fakt_60_seconds")
        self.assertEqual((b.format.width, b.format.height), (1080, 1920))
        self.assertEqual(b.format.max_seconds, 60.0)
        self.assertLessEqual(b.planned_seconds(), 60.0)
        self.assertEqual(b.voice.provider, "google")
        self.assertEqual(b.voice.voice, "mr-IN-Chirp3-HD-Charon")
        rep = audit_brief(b)
        self.assertEqual(rep["errors"], [], rep)
        self.assertEqual(rep["warnings"], [], rep)

    def test_new_portrait_cartoon_briefs_get_camera_wide_do_not(self):
        from explainer.brief import NEW_BRIEF_CAMERA
        from factory.strategies import STRATEGIES, make_brief
        strat = next(iter(STRATEGIES))
        kw = dict(strategy=strat, title="t", description="d", sources=["https://example.com"], scenes=[])
        tall = make_brief("cam-tall", **kw)
        self.assertEqual(tall["theme"].get("camera"), NEW_BRIEF_CAMERA)
        wide = make_brief("cam-wide", aspect="16:9", **kw)
        self.assertNotIn("camera", wide["theme"])

if __name__ == "__main__":
    unittest.main()
