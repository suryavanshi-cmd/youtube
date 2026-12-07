import copy

from agents.core.base import GateError
from agents.core.brief import digest
from agents.scheduler import reserve_slots

from helpers import TempStudio


class StateTests(TempStudio):
    def test_same_brief_same_job(self):
        job, created = self.store.create_job(digest(self.brief), self.brief)
        again, created_again = self.store.create_job(digest(self.brief), self.brief)
        self.assertTrue(created)
        self.assertFalse(created_again)
        self.assertEqual(job["id"], again["id"])

    def test_illegal_transition_refused(self):
        job, _ = self.store.create_job(digest(self.brief), self.brief)
        with self.assertRaises(ValueError):
            self.store.transition(job["id"], "published", "test")
        job = self.store.transition(job["id"], "compliant", "test", artifacts={"a": 1})
        self.assertEqual(job["artifacts"], {"a": 1})
        self.assertEqual([e["to_state"] for e in self.store.events(job["id"])], ["brief_ready", "compliant"])

    def test_prefix_lookup(self):
        job, _ = self.store.create_job(digest(self.brief), self.brief)
        self.assertEqual(self.store.get(job["id"][:8])["id"], job["id"])


class SchedulerTests(TempStudio):
    def job(self, brief):
        return self.store.create_job(digest(brief), brief)[0]

    def test_idempotent_and_per_channel_limit(self):
        job = self.job(self.brief)
        self.assertEqual(reserve_slots(self.store, self.cfg, job, "2026-12-07"), 2)
        self.assertEqual(reserve_slots(self.store, self.cfg, job, "2026-12-07"), 0)
        other = copy.deepcopy(self.brief)
        other["title"] = "Another story"
        with self.assertRaises(GateError):
            reserve_slots(self.store, self.cfg, self.job(other), "2026-12-07")
        self.assertEqual(reserve_slots(self.store, self.cfg, self.job(other), "2026-12-08"), 2)

    def test_global_limit_is_atomic(self):
        job = self.job(self.brief)
        self.cfg["daily_limit"] = 1
        with self.assertRaises(GateError):
            reserve_slots(self.store, self.cfg, job, "2026-12-07")
        self.cfg["daily_limit"] = 5
        self.assertEqual(reserve_slots(self.store, self.cfg, job, "2026-12-07"), 2)

    def test_platform_subset(self):
        job = self.job(self.brief)
        self.assertEqual(reserve_slots(self.store, self.cfg, job, "2026-12-07", ["youtube"]), 1)
        with self.assertRaises(GateError):
            reserve_slots(self.store, self.cfg, job, "2026-12-07", ["tiktok"])
