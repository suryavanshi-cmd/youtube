"""specs/003-longform-lesson: long-form lesson rules and claim safety."""
import copy
import json
import unittest

from explainer import brief as B
from explainer.paths import ROOT

BASE = json.loads((ROOT / "explainers" / "llm-inference-wide" / "brief.json").read_text(encoding="utf-8"))


def pause(ans=1):
    return {"name": "Q", "template": "pause_question", "seconds": 10, "voiceover": "थांबा आणि विचार करा.",
            "params": {"question": "एका bit मध्ये किती values?", "options": ["1", "2", "10"], "answer": ans}}


def recap():
    return {"name": "R", "template": "recap_quiz", "seconds": 12, "voiceover": "चला उजळणी करूया.",
            "params": {"items": [{"q": "8 bits म्हणजे?", "a": "1 Byte"}]}}


def lesson_brief():
    d = copy.deepcopy(BASE)
    d["id"] = "test-lesson"
    d["strategy"] = "longform_lesson"
    d["lesson"] = {"misconception": "Computer ला मराठी अक्षरं थेट कळतात.", "key_terms": ["bit", "byte", "binary"],
                   "chapters": ["Bit", "Byte", "Text"], "next_episode": "Logic gates"}
    d["scenes"] = d["scenes"][:3] + [pause()] + d["scenes"][3:5] + [pause(0), recap()]
    return d


class LessonTests(unittest.TestCase):
    def test_valid_lesson(self):
        b = B.Brief.model_validate(lesson_brief())
        self.assertEqual(b.lesson.key_terms[0], "bit")

    def test_ac1_lesson_block_required(self):
        d = lesson_brief(); del d["lesson"]
        with self.assertRaisesRegex(Exception, "lesson block"):
            B.Brief.model_validate(d)

    def test_ac2_needs_two_pauses_and_recap(self):
        d = lesson_brief(); d["scenes"] = [s for s in d["scenes"] if s["name"] != "Q"] + [pause()]
        with self.assertRaisesRegex(Exception, "2 pause_question"):
            B.Brief.model_validate(d)
        d = lesson_brief(); d["scenes"] = [s for s in d["scenes"] if s["template"] != "recap_quiz"]
        with self.assertRaisesRegex(Exception, "recap_quiz"):
            B.Brief.model_validate(d)

    def test_ac3_landscape_only(self):
        d = lesson_brief(); d["format"] = {"width": 1080, "height": 1920, "fps": 30, "max_seconds": 900}
        with self.assertRaisesRegex(Exception, "landscape"):
            B.Brief.model_validate(d)

    def test_ac4_key_terms_and_chapters(self):
        d = lesson_brief(); d["lesson"]["key_terms"] = ["bit"]
        with self.assertRaisesRegex(Exception, "key_terms"):
            B.Brief.model_validate(d)
        d = lesson_brief(); d["lesson"]["chapters"] = ["one"]
        with self.assertRaisesRegex(Exception, "chapters"):
            B.Brief.model_validate(d)

    def test_ac5_unsafe_claims_rejected(self):
        for field, text in [("title", "हा video पाहा, IQ वाढेल"), ("description", "Brain power boost!"),
                            ("title", "100% marks guaranteed"), ("title", "हमखास यश"), ("title", "बुद्धी वाढवा")]:
            d = lesson_brief(); d[field] = text
            with self.assertRaisesRegex(Exception, "unsafe", msg=text):
                B.Brief.model_validate(d)
        d = lesson_brief(); d["scenes"][0]["voiceover"] = "हा trick तुमचा IQ वाढवेल."
        with self.assertRaisesRegex(Exception, "scene 1 voiceover"):
            B.Brief.model_validate(d)

    def test_ac5_safe_wording_allowed(self):
        d = lesson_brief(); d["title"] = "Computer ला 0 आणि 1 कसे कळतात? सोप्या मराठीत समजून घ्या"
        B.Brief.model_validate(d)

    def test_ac6_pause_answer_index(self):
        d = lesson_brief(); d["scenes"][3] = pause(ans=7)
        with self.assertRaisesRegex(Exception, "answer = index"):
            B.Brief.model_validate(d)

    def test_existing_briefs_still_valid(self):  # AC-7
        for p in sorted((ROOT / "explainers").glob("*/brief.json")):
            if p.parent.name.startswith("tmp-"):
                continue
            with self.subTest(brief=p.parent.name):
                B.load(p)


if __name__ == "__main__":
    unittest.main()
