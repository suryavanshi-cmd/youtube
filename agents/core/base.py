"""Base class and result types shared by all agents."""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


class GateError(ValueError):
    """A safety or quality gate refused the job. The job must not move forward."""


class NeedsHuman(RuntimeError):
    """The agent prepared work that a person (or an LLM provider) must finish."""

    def __init__(self, message: str, path: Path | None = None):
        super().__init__(message)
        self.path = path


@dataclass
class AgentResult:
    ok: bool
    data: dict[str, Any] = field(default_factory=dict)
    notes: list[str] = field(default_factory=list)


@dataclass
class Context:
    """What every agent gets: loaded config, the state store and a work folder."""

    cfg: dict
    store: Any  # agents.core.state.Store
    workdir: Path
    options: dict = field(default_factory=dict)

    def job_dir(self, job_id: str) -> Path:
        path = self.workdir / job_id[:16]
        path.mkdir(parents=True, exist_ok=True)
        return path


class Agent:
    """One step of the pipeline.

    `requires` is the job state the agent accepts, `produces` the state it moves
    the job to on success, and `fails_to` the state on a gate failure.
    """

    name = "agent"
    requires: str | None = None
    produces: str | None = None
    fails_to: str | None = None

    def run(self, job: dict, ctx: Context) -> AgentResult:  # pragma: no cover - interface
        raise NotImplementedError
