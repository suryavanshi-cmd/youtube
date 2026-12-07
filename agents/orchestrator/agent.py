"""Orchestrator: moves jobs through the agents in order and records every step.

It is resumable: run it again on the same job and it continues from the job's
current state. It always stops at the human review gate.
"""
from __future__ import annotations

from pathlib import Path

from ..compliance import ComplianceAgent
from ..core.base import AgentResult, Context, GateError
from ..core.brief import digest, read_brief
from ..core.config import WORK_DIR, load_config
from ..core.state import Store
from ..narrator import NarratorAgent
from ..publisher import PublisherAgent
from ..qc import QCAgent
from ..renderer import RendererAgent
from ..scheduler import SchedulerAgent

PRODUCTION = [ComplianceAgent(), NarratorAgent(), RendererAgent(), QCAgent()]
RETRYABLE = {"blocked_compliance", "qc_failed", "rejected"}


class Orchestrator:
    def __init__(self, cfg: dict | None = None, store: Store | None = None, workdir: Path = WORK_DIR, options: dict | None = None):
        self.cfg = cfg or load_config()
        self.store = store or Store()
        self.ctx = Context(self.cfg, self.store, Path(workdir), options or {})

    def submit(self, brief_path: Path) -> tuple[dict, bool]:
        brief = read_brief(brief_path, self.cfg)
        return self.store.create_job(digest(brief), brief)

    def step(self, agent, job: dict) -> dict:
        try:
            result: AgentResult = agent.run(job, self.ctx)
        except GateError as exc:
            if agent.fails_to:
                self.store.transition(job["id"], agent.fails_to, agent.name, error=str(exc))
            raise
        return self.store.transition(job["id"], agent.produces, agent.name, "; ".join(result.notes), result.data)

    def produce(self, job_id: str) -> dict:
        """Run compliance → narrator → renderer → QC from wherever the job is."""
        job = self.store.get(job_id)
        if job["state"] in RETRYABLE:
            job = self.store.transition(job["id"], "brief_ready", "orchestrator", f"retry after {job['state']}")
        for agent in PRODUCTION:
            if job["state"] == agent.requires:
                job = self.step(agent, job)
        return job

    def run(self, brief_path: Path) -> dict:
        job, _ = self.submit(brief_path)
        return self.produce(job["id"])

    def schedule(self, job_id: str) -> dict:
        job = self.store.get(job_id)
        if job["state"] == "scheduled":
            return job
        if job["state"] != "approved":
            raise GateError(f"Only approved jobs can be scheduled (job is {job['state']})")
        return self.step(SchedulerAgent(), job)

    def publish(self, job_id: str) -> dict:
        job = self.store.get(job_id)
        if job["state"] == "publish_failed":
            job = self.store.transition(job["id"], "scheduled", "orchestrator", "retry publish")
        if job["state"] != "scheduled":
            raise GateError(f"Only scheduled jobs can be published (job is {job['state']})")
        agent = PublisherAgent()
        if self.ctx.options.get("dry_run"):
            return {**job, "dry_run": agent.run(job, self.ctx).data}
        try:
            return self.step(agent, job)
        except GateError:
            raise
        except Exception as exc:  # network/API errors: record and stop, never loop
            self.store.transition(job["id"], "publish_failed", agent.name, error=f"{type(exc).__name__}: {exc}")
            raise
