from agents.compliance import check_brief
from agents.core.brief import digest, validate_brief

from helpers import TempStudio, example_brief


class BriefTests(TempStudio):
    def test_shipped_config_is_safe(self):
        self.assertFalse(self.cfg["publishing_enabled"])
        self.assertEqual(len(self.cfg["channels"]), 10)
        self.assertTrue(all(not c["enabled"] for c in self.cfg["channels"]))

    def test_examples_pass_compliance(self):
        for name in ("original_story.json", "marathi_sense_launch.json"):
            self.assertEqual(check_brief(example_brief(name), self.cfg), [], name)

    def test_structure(self):
        validate_brief(self.brief, self.cfg)
        for mutate in (
            lambda b: b.update(channel="nope"),
            lambda b: b.update(language="hi"),
            lambda b: b.update(title="x" * 101),
            lambda b: b.update(scenes=[]),
            lambda b: b["scenes"][0].update(seconds=2),
            lambda b: b.update(sources=["http://insecure.example"]),
            lambda b: b.update(assets=[{"path": "a.png", "license": "found_online"}]),
        ):
            brief = example_brief()
            mutate(brief)
            with self.assertRaises(ValueError):
                validate_brief(brief, self.cfg)

    def test_digest_is_stable(self):
        self.assertEqual(digest(self.brief), digest(example_brief()))


class ComplianceTests(TempStudio):
    def assertBlocked(self, brief, fragment):
        problems = check_brief(brief, self.cfg)
        self.assertTrue(any(fragment in p for p in problems), problems)

    def test_rights_gate(self):
        self.brief["rights_confirmed"] = False
        self.assertBlocked(self.brief, "rights_confirmed")

    def test_audience_must_be_explicit(self):
        self.brief["made_for_kids"] = None
        self.assertBlocked(self.brief, "made_for_kids")

    def test_synthetic_disclosure(self):
        self.brief["synthetic_media_reviewed"] = False
        self.assertBlocked(self.brief, "synthetic_media_reviewed")

    def test_factual_requires_cited_sources(self):
        self.brief["kind"] = "factual"
        self.assertBlocked(self.brief, "sources")
        self.brief["sources"] = ["https://example.org/fact"]
        self.assertBlocked(self.brief, "cite every source")
        self.brief["description"] += " https://example.org/fact"
        self.assertEqual(check_brief(self.brief, self.cfg), [])

    def test_copyright_evasion_blocked(self):
        self.brief["description"] = "Mirror to avoid Content ID bypass"
        self.assertBlocked(self.brief, "blocked phrase")

    def test_licensed_asset_needs_proof(self):
        art = self.tmp / "art.png"
        art.write_bytes(b"png")
        self.brief["assets"] = [{"path": str(art), "license": "licensed"}]
        self.assertBlocked(self.brief, "proof")
        self.brief["assets"][0]["proof"] = "https://example.org/invoice"
        self.assertEqual(check_brief(self.brief, self.cfg), [])
        self.brief["assets"] = [{"path": str(self.tmp / "missing.png"), "license": "original"}]
        self.assertBlocked(self.brief, "not found")
