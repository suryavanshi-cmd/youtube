"""Command line for the content studio agents: `python -m agents --help`."""
from __future__ import annotations

import argparse
import json
import sqlite3
import subprocess
import sys
from pathlib import Path

from .core.base import GateError, NeedsHuman
from .core.config import load_config


def _print(obj) -> None:
    print(json.dumps(obj, ensure_ascii=False, indent=2, default=str))


def _job_view(job: dict) -> dict:
    art = job["artifacts"]
    return {"id": job["id"][:12], "channel": job["channel"], "title": job["title"], "state": job["state"],
            "video": art.get("video"), "stills": art.get("stills"), "published": art.get("published"), "error": job.get("error")}


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="python -m agents", description="Content studio agents. Nothing publishes unless enabled and approved.")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status", help="config and pipeline overview")

    s = sub.add_parser("research", help="research agent: ideas for a channel")
    s.add_argument("--channel", required=True)
    s.add_argument("--provider", default="manual", choices=["manual", "ollama"])
    s.add_argument("--answer", type=Path, help="JSON answer to a manual prompt")
    s.add_argument("--count", type=int, default=5)

    s = sub.add_parser("write", help="scriptwriter agent: idea -> draft brief")
    s.add_argument("--ideas", type=Path, required=True)
    s.add_argument("--index", type=int, default=0)
    s.add_argument("--provider", default="manual", choices=["manual", "ollama"])
    s.add_argument("--answer", type=Path)

    s = sub.add_parser("validate", help="compliance agent: check a brief without creating a job")
    s.add_argument("--brief", type=Path, required=True)

    s = sub.add_parser("run", help="orchestrator: compliance -> narrator -> renderer -> qc")
    g = s.add_mutually_exclusive_group(required=True)
    g.add_argument("--brief", type=Path)
    g.add_argument("--job")
    s.add_argument("--tts", default="none", choices=["none", "say", "espeak-ng", "files"])
    s.add_argument("--voice")
    s.add_argument("--font")

    s = sub.add_parser("qc", help="qc agent on any MP4 file")
    s.add_argument("--file", type=Path, required=True)
    s.add_argument("--voiced", action="store_true")

    s = sub.add_parser("jobs", help="list jobs or show one job's history")
    s.add_argument("--state")
    s.add_argument("--job")

    s = sub.add_parser("review", help="reviewer agent: record a human decision")
    s.add_argument("--job", required=True)
    d = s.add_mutually_exclusive_group(required=True)
    d.add_argument("--approve", action="store_true")
    d.add_argument("--reject", action="store_true")
    s.add_argument("--by", required=True)
    s.add_argument("--note", default="")

    s = sub.add_parser("schedule", help="scheduler agent: reserve slots under daily caps")
    s.add_argument("--job", required=True)
    s.add_argument("--day")
    s.add_argument("--platform", action="append", dest="platforms")

    s = sub.add_parser("publish", help="publisher agent: official API upload")
    s.add_argument("--job", required=True)
    s.add_argument("--privacy", default="private", choices=["private", "unlisted", "public"])
    s.add_argument("--publish-at")
    s.add_argument("--approve-publish", action="store_true")
    s.add_argument("--dry-run", action="store_true")

    s = sub.add_parser("analytics", help="analytics agent")
    a = s.add_subparsers(dest="action", required=True)
    i = a.add_parser("import")
    i.add_argument("--channel", required=True)
    i.add_argument("--csv", type=Path, required=True)
    i.add_argument("--day")
    r = a.add_parser("report")
    r.add_argument("--channel")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    cfg = load_config()

    if args.cmd == "status":
        from . import PIPELINE
        _print({"pipeline": PIPELINE, "publishing_enabled": cfg["publishing_enabled"], "daily_limit": cfg["daily_limit"],
                "timezone": cfg["timezone"], "channels": {c["id"]: ("enabled" if c["enabled"] else "disabled") for c in cfg["channels"]}})
        return 0
    if args.cmd == "research":
        from .research import ResearchAgent
        _print(ResearchAgent().run_for_channel(cfg, args.channel, args.provider, args.answer, args.count).data)
        return 0
    if args.cmd == "write":
        from .scriptwriter import ScriptwriterAgent
        res = ScriptwriterAgent().run_for_idea(cfg, args.ideas, args.index, args.provider, args.answer)
        _print(res.data)
        print("\n".join(res.notes))
        return 0
    if args.cmd == "validate":
        from .compliance import check_brief
        problems = check_brief(json.loads(args.brief.read_text(encoding="utf-8")), cfg)
        if problems:
            raise GateError("; ".join(problems))
        print("Brief passes the compliance gate. Facts and licences still need a human check.")
        return 0
    if args.cmd == "qc":
        from .qc import inspect_video
        checks, stills = inspect_video(args.file, voiced=args.voiced, stills_dir=args.file.with_suffix("").with_name(args.file.stem + "_stills"))
        _print({"checks": checks, "stills": stills})
        return 0 if all(c["ok"] for c in checks) else 1
    if args.cmd == "analytics":
        from .analytics import AnalyticsAgent, import_csv
        from .core.state import Store
        store = Store()
        if args.action == "import":
            print(f"Imported {import_csv(store, args.csv, args.channel, args.day)} rows")
        else:
            _print(AnalyticsAgent().report(store, args.channel).data)
        return 0

    from .orchestrator import Orchestrator
    options = {k: v for k, v in vars(args).items() if k in {"tts", "voice", "font", "day", "platforms", "privacy", "publish_at", "approve_publish", "dry_run"} and v is not None}
    orch = Orchestrator(cfg, options=options)
    if args.cmd == "run":
        job = orch.run(args.brief) if args.brief else orch.produce(args.job)
        _print(_job_view(job))
        if job["state"] == "qc_passed":
            print(f"\nReady for review. Watch {job['artifacts']['video']} and check the stills, then:\n"
                  f"  python -m agents review --job {job['id'][:12]} --approve --by <your name>")
    elif args.cmd == "jobs":
        if args.job:
            job = orch.store.get(args.job)
            _print({**_job_view(job), "events": orch.store.events(job["id"])})
        else:
            _print([_job_view(j) for j in orch.store.list(args.state)])
    elif args.cmd == "review":
        from .reviewer import ReviewerAgent
        _print(_job_view(ReviewerAgent().decide(orch.store.get(args.job), orch.ctx, args.approve, args.by, args.note)))
    elif args.cmd == "schedule":
        _print(_job_view(orch.schedule(args.job)))
    elif args.cmd == "publish":
        result = orch.publish(args.job)
        _print(result.get("dry_run") or _job_view(result))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except NeedsHuman as exc:
        print(str(exc))
        sys.exit(2)
    except (GateError, ValueError, OSError, KeyError, sqlite3.Error, subprocess.CalledProcessError) as exc:
        detail = getattr(exc, "stderr", None)
        print(f"Stopped: {exc}" + (f"\n{detail}" if detail else ""), file=sys.stderr)
        sys.exit(1)
