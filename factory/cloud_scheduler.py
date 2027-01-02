"""Video factory scheduler: pick next brief -> validate -> build -> QA -> R2 -> policy gate -> YouTube upload.

Runs once a day (Mac launchd); `cadence` in schedule.json decides whether today builds a Short, the weekly
long-form lesson, or nothing (ADR 0009: 1 lesson + 3-5 Shorts a week, chosen by Gaurav 2026-12-14).
`channel_cadence.<channel>` gives a channel its own weekly cadence; then each queue channel gets at most one build
a day under its own rules (Fakt 60 Seconds: 2 Shorts a week, Gaurav 2026-12-15). Designed to run unattended in GitHub Actions (ubuntu-latest) or via a
Cloudflare Worker Cron triggering GitHub `workflow_dispatch`.

Safety invariants:
- NEVER passes `--privacy public` or `--privacy unlisted`: a video is never public at upload time.
- With `publish.mode: "scheduled_public"` (ADR 0013, Gaurav 2026-12-14) a video that passed QA and the growth policy
  gate is uploaded private with `--publish-at` (first 18:00 IST >= 24 h later), so the owner can cancel in Studio.
  Gate BLOCK, a silent build or any other mode -> plain private draft.
- Aborts before R2/YouTube upload if `validate` or `qa` fails.
- Deduplicates via `factory/published_ledger.json` so the same brief ID is never built/uploaded twice.

Usage:
  python -m factory.cloud_scheduler status
  python -m factory.cloud_scheduler next
  python -m factory.cloud_scheduler run [--id <id>] [--dry-run] [--skip-youtube] [--skip-r2]
  python -m factory.cloud_scheduler add <brief_id> [--brief explainers/<id>] [--channel marathi_sense]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from explainer import storage
from explainer.paths import ROOT

from . import tokens

SCHEDULE_PATH = ROOT / "factory" / "schedule.json"
LEDGER_PATH = ROOT / "factory" / "published_ledger.json"

# YouTube Data API: 10,000 units/day per project, videos.insert costs 1,600 -> at most 6 uploads a day.
DEFAULT_YOUTUBE_DAILY_CAP = 6

# Ledger statuses that mean "this video was built" (dedupe, cadence, one build a day).
BUILT_STATUSES = ("uploaded_private", "scheduled_public", "archived_r2", "completed")

YT_WATCH_RE = re.compile(r"https://www\.youtube\.com/watch\?v=([A-Za-z0-9_-]{6,})")


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load_schedule(path: Path = SCHEDULE_PATH) -> dict[str, Any]:
    if not path.exists():
        return {"timezone": "Asia/Kolkata", "runs_per_day": 2, "default_voice_provider": "google",
                "default_voice": "mr-IN-Chirp3-HD-Charon", "queue": []}
    return json.loads(path.read_text(encoding="utf-8"))


def save_schedule(data: dict[str, Any], path: Path = SCHEDULE_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def load_ledger(path: Path = LEDGER_PATH) -> dict[str, Any]:
    if not path.exists():
        return {"entries": []}
    return json.loads(path.read_text(encoding="utf-8"))


def save_ledger(data: dict[str, Any], path: Path = LEDGER_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def completed_ids(ledger: dict[str, Any]) -> set[str]:
    return {
        str(e["id"])
        for e in ledger.get("entries", [])
        if e.get("status") in BUILT_STATUSES
    }


def youtube_uploads_last_24h(ledger: dict[str, Any], *, now: datetime | None = None) -> int:
    """Uploads recorded in the ledger in the last 24 hours (rolling window; quota resets daily)."""
    now = now or datetime.now(timezone.utc)
    since = now - timedelta(hours=24)
    n = 0
    for e in ledger.get("entries", []):
        if not e.get("youtube_id"):
            continue
        try:
            t = datetime.strptime(str(e.get("built_at", "")), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        except ValueError:
            continue
        if t >= since:
            n += 1
    return n


def youtube_cap_reached(schedule: dict[str, Any], ledger: dict[str, Any], *, now: datetime | None = None) -> bool:
    cap = int(schedule.get("youtube_daily_cap", DEFAULT_YOUTUBE_DAILY_CAP))
    return youtube_uploads_last_24h(ledger, now=now) >= cap


IST = timezone(timedelta(hours=5, minutes=30))
DAYS = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")


def item_format(item: dict[str, Any]) -> str:
    """'longform' for a landscape brief or one allowed past 3 minutes, else 'shorts'."""
    if item.get("format") in ("shorts", "longform"):
        return item["format"]
    p = ROOT / (item.get("brief") or f"explainers/{item.get('id')}") / "brief.json"
    try:
        f = json.loads(p.read_text(encoding="utf-8")).get("format", {})
    except (OSError, ValueError):
        return "shorts"
    wide = int(f.get("width", 1080)) > int(f.get("height", 1920))
    return "longform" if wide or float(f.get("max_seconds", 0) or 0) > 180 else "shorts"


def entry_channel(entry: dict[str, Any]) -> str:
    """Channel of a queue item or ledger entry; entries from before multi-channel runs were all Marathi Sense."""
    return str(entry.get("channel") or "marathi_sense")


def channel_cadence(schedule: dict[str, Any], channel: str | None) -> dict[str, Any] | None:
    """The weekly cadence for one channel: `channel_cadence.<channel>`, else the global `cadence` block."""
    per = schedule.get("channel_cadence") or {}
    if channel and channel in per:
        return per[channel]
    return schedule.get("cadence")


def queue_channels(schedule: dict[str, Any]) -> list[str]:
    """Channels that have enabled items in the queue, in first-appearance order."""
    seen: list[str] = []
    for item in schedule.get("queue", []):
        ch = entry_channel(item)
        if item.get("enabled", True) is not False and ch not in seen:
            seen.append(ch)
    return seen


def cadence_slot(
    schedule: dict[str, Any], ledger: dict[str, Any], now: datetime | None = None, *, channel: str | None = None
) -> str | None:
    """Which format today's run may build under the weekly cadence, or None (rest day / quota met).

    With `channel`, that channel's cadence (`channel_cadence`, falling back to `cadence`) is applied to that
    channel's ledger entries only: one build per channel per day. Without it, the global cadence counts every entry.
    No cadence at all means the old behaviour: any format, every run."""
    cad = channel_cadence(schedule, channel)
    if not cad:
        return "any"
    now = (now or datetime.now(timezone.utc)).astimezone(IST)
    day = DAYS[now.weekday()]
    week_start = (now - timedelta(days=now.weekday())).replace(hour=0, minute=0, second=0, microsecond=0)
    built = {"shorts": 0, "longform": 0}
    today = now.date()
    for e in ledger.get("entries", []):
        if channel and entry_channel(e) != channel:
            continue
        try:
            at = datetime.fromisoformat(str(e.get("built_at", "")).replace("Z", "+00:00")).astimezone(IST)
        except ValueError:
            continue
        if at.date() == today and e.get("status") in BUILT_STATUSES:
            return None  # one build per day, even if a second trigger (e.g. the Cloudflare worker) fires
        if at >= week_start and e.get("status") in BUILT_STATUSES:
            built[item_format({"id": e.get("id"), "brief": e.get("brief"), "format": e.get("format")})] += 1
    if day in cad.get("longform_days", []) and built["longform"] < int(cad.get("longform_per_week", 1)):
        return "longform"
    if day in cad.get("shorts_days", []) and built["shorts"] < int(cad.get("shorts_per_week", 4)):
        return "shorts"
    return None


def todays_slots(
    schedule: dict[str, Any], ledger: dict[str, Any], now: datetime | None = None
) -> list[tuple[str | None, str]]:
    """(channel, format) pairs to build today. Without `channel_cadence`: the single global slot (channel None).
    With it: one slot per queue channel whose own cadence allows a build today."""
    if not schedule.get("channel_cadence"):
        slot = cadence_slot(schedule, ledger, now)
        return [(None, slot)] if slot else []
    out: list[tuple[str | None, str]] = []
    for ch in queue_channels(schedule):
        slot = cadence_slot(schedule, ledger, now, channel=ch)
        if slot:
            out.append((ch, slot))
    return out


def pick_next_item(
    schedule: dict[str, Any],
    ledger: dict[str, Any],
    *,
    explicit_id: str | None = None,
    fmt: str = "any",
    channel: str | None = None,
) -> dict[str, Any] | None:
    """Select the next enabled, uncompleted item from schedule.json (or explicit_id), of format `fmt` unless 'any',
    and of `channel` when given."""
    queue = schedule.get("queue", [])
    if explicit_id:
        for item in queue:
            if item.get("id") == explicit_id:
                return item
        # Allow running an ad-hoc existing brief by ID even if not listed in schedule.json
        brief_path = ROOT / "explainers" / explicit_id / "brief.json"
        if brief_path.is_file():
            return {"id": explicit_id, "brief": f"explainers/{explicit_id}", "enabled": True}
        raise ValueError(f"Requested id '{explicit_id}' not found in schedule.json or explainers/")

    done = completed_ids(ledger)
    for item in queue:
        if item.get("enabled", True) is False:
            continue
        if channel and entry_channel(item) != channel:
            continue
        if item.get("id") not in done and (fmt == "any" or item_format(item) == fmt):
            return item
    return None


def _run_cmd(cmd: list[str], *, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    print("$", " ".join(cmd), flush=True)
    res = subprocess.run(cmd, cwd=str(ROOT), env=env, text=True, capture_output=True)
    if res.stdout:
        print(res.stdout, end="", flush=True)
    if res.stderr:
        print(res.stderr, end="", file=sys.stderr, flush=True)
    if res.returncode != 0:
        raise RuntimeError(f"Command failed (exit {res.returncode}): {' '.join(cmd)}")
    return res


def publish_time(schedule: dict[str, Any], now: datetime | None = None) -> datetime:
    """First `publish.time_ist` (default 18:00 IST) at least `cancel_window_hours` (default 24) after now (UTC)."""
    pub = schedule.get("publish") or {}
    hh, mm = (int(x) for x in str(pub.get("time_ist", "18:00")).split(":"))
    earliest = (now or datetime.now(timezone.utc)).astimezone(IST) + timedelta(hours=float(pub.get("cancel_window_hours", 24)))
    t = earliest.replace(hour=hh, minute=mm, second=0, microsecond=0)
    if t < earliest:
        t += timedelta(days=1)
    return t.astimezone(timezone.utc)


def publish_plan(schedule: dict[str, Any], gate: dict[str, Any] | None, voice_provider: str,
                 now: datetime | None = None) -> dict[str, Any]:
    """Decide private vs scheduled public (spec 006). Returns {"mode", "publish_at", "reason"}."""
    mode = (schedule.get("publish") or {}).get("mode", "private")
    if mode != "scheduled_public":
        return {"mode": "private", "publish_at": None, "reason": f"publish.mode is {mode!r}"}
    if (voice_provider or "").lower() == "none":
        return {"mode": "private", "publish_at": None, "reason": "silent build (voice provider none) is a preview only"}
    if not gate or gate.get("status") not in ("PASS", "WARN"):
        why = "; ".join((gate or {}).get("block", [])) or "policy gate did not run"
        return {"mode": "private", "publish_at": None, "reason": f"policy gate {(gate or {}).get('status', 'missing')}: {why}"}
    at = publish_time(schedule, now)
    return {"mode": "scheduled_public", "publish_at": at.strftime("%Y-%m-%dT%H:%M:%SZ"), "reason": f"gate {gate['status']}"}


def run_policy_gate(brief_dir: Path, ledger: dict[str, Any], now: datetime | None = None) -> dict[str, Any]:
    """growth policy gate for one brief folder; any crash counts as BLOCK (fail closed)."""
    now = now or datetime.now(timezone.utc)
    recent = 0
    for e in ledger.get("entries", []):
        try:
            t = datetime.strptime(str(e.get("publish_at") or ""), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        except ValueError:
            continue
        if abs((t - now).total_seconds()) < 86400:
            recent += 1
    try:
        from growth.policy import gate_brief_dir
        return gate_brief_dir(brief_dir, root=ROOT, public_last_24h=recent).to_dict()
    except Exception as exc:  # noqa: BLE001
        return {"status": "BLOCK", "block": [f"gate error: {str(exc)[:200]}"], "warn": [], "pass": []}


def build_upload_args(meta_path: Path, *, channel: str | None = None, publish_at: str | None = None) -> list[str]:
    """upload.py args from videos/<id>.json: private, or private + publishAt (scheduled public) when publish_at is set."""
    args = build_private_upload_args(meta_path, channel=channel)
    if publish_at:
        args += ["--publish-at", publish_at, "--approve-publish", "--synthetic-media"]
    return args


def build_private_upload_args(meta_path: Path, *, channel: str | None = None) -> list[str]:
    """Construct strict PRIVATE-only upload.py CLI args from videos/<id>.json."""
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    video_file = str(meta["file"])
    title = str(meta["title"])[:100]
    description = str(meta.get("description", ""))
    category = str(meta.get("category", "27"))
    tags = [str(t) for t in meta.get("tags", []) if str(t).strip()]
    made_for_kids = bool(meta.get("made_for_kids", False))
    ch = channel or meta.get("channel")

    args = [
        sys.executable,
        str(ROOT / "upload.py"),
        "--file", video_file,
        "--title", title,
        "--description", description,
        "--category", category,
        "--privacy", "private",
        "--made-for-kids" if made_for_kids else "--not-made-for-kids",
    ]
    if ch and ch != "marathi_sense":
        args += ["--channel", str(ch)]
    if tags:
        args += ["--tags", *tags]
    return args


def _append_step_summary(markdown: str) -> None:
    summary_path = os.environ.get("GITHUB_STEP_SUMMARY", "").strip()
    if not summary_path:
        return
    with open(summary_path, "a", encoding="utf-8") as fh:
        fh.write(markdown + "\n")


def run_item(
    item: dict[str, Any],
    *,
    schedule: dict[str, Any],
    ledger: dict[str, Any],
    ledger_path: Path = LEDGER_PATH,
    dry_run: bool = False,
    skip_r2: bool = False,
    skip_youtube: bool = False,
    voice_provider_override: str | None = None,
    voice_override: str | None = None,
    private_only: bool = False,
) -> dict[str, Any]:
    """Execute full cloud pipeline for one scheduled item and record to ledger."""
    bid = str(item["id"])
    brief_dir = Path(item.get("brief") or f"explainers/{bid}")
    if not brief_dir.is_absolute():
        brief_dir = ROOT / brief_dir

    env = dict(os.environ)
    v_prov = voice_provider_override or item.get("voice_provider") or schedule.get("default_voice_provider")
    if voice_provider_override and not voice_override:
        # Provider was overridden without an explicit voice: clear MX_VOICE so explainer.brief
        # picks a provider-compatible default (e.g. mr-IN-ManoharNeural for edge) instead of
        # forwarding schedule.default_voice (e.g. mr-IN-Chirp3-HD-Charon) to an incompatible TTS.
        v_name = None
        env.pop("MX_VOICE", None)
    else:
        v_name = voice_override or item.get("voice") or schedule.get("default_voice")
    if v_prov:
        env["MX_VOICE_PROVIDER"] = str(v_prov)
    if v_name:
        env["MX_VOICE"] = str(v_name)

    # 1. Optional code generator step (reproduces/creates brief.json cleanly in cloud)
    gen = item.get("generator")
    if gen:
        mod = str(gen["module"])
        g_args = [str(a) for a in gen.get("args", [])]
        if dry_run:
            print(f"[dry-run] would run generator: {sys.executable} -m {mod} {' '.join(g_args)}")
        else:
            _run_cmd([sys.executable, "-m", mod, *g_args], env=env)

    if not (brief_dir / "brief.json").is_file():
        raise FileNotFoundError(f"Brief not found: {brief_dir / 'brief.json'}")

    # 2. Validate + Audit (always runs, even in dry-run)
    _run_cmd([sys.executable, "-m", "explainer", "validate", str(brief_dir)], env=env)
    _run_cmd([sys.executable, "-m", "explainer", "audit", str(brief_dir)], env=env)

    entry: dict[str, Any] = {
        "id": bid,
        "channel": item.get("channel") or "marathi_sense",
        "brief": str(brief_dir.relative_to(ROOT)),
        "voice_provider": env.get("MX_VOICE_PROVIDER", ""),
        "voice": env.get("MX_VOICE", ""),
        "built_at": _utc_now(),
        "run_url": (
            f"{os.environ['GITHUB_SERVER_URL']}/{os.environ['GITHUB_REPOSITORY']}/actions/runs/{os.environ['GITHUB_RUN_ID']}"
            if os.environ.get("GITHUB_RUN_ID") and os.environ.get("GITHUB_REPOSITORY")
            else ""
        ),
        "r2_url": "",
        "r2_cover_url": "",
        "youtube_id": "",
        "youtube_url": "",
        "studio_url": "",
        "status": "dry_run" if dry_run else "built",
    }

    if dry_run:
        print(f"[dry-run] validated & audited '{bid}'; skipping build/R2/YouTube/ledger write.")
        return entry

    # 3. Full build (TTS + Playwright render + music + captions + ffmpeg assemble + QA)
    _run_cmd([sys.executable, "-m", "explainer", "build", str(brief_dir)], env=env)

    # 4. Enforce QA gate before any cloud upload
    qa_report_path = ROOT / "build" / bid / "qa" / "report.json"
    if not qa_report_path.is_file():
        raise RuntimeError(f"QA report missing after build: {qa_report_path}")
    qa_report = json.loads(qa_report_path.read_text(encoding="utf-8"))
    if not qa_report.get("ok"):
        raise RuntimeError(f"QA failed for '{bid}': {qa_report.get('errors')}")

    mp4_path = ROOT / "videos" / f"{bid}.mp4"
    meta_path = ROOT / "videos" / f"{bid}.json"
    cover_path = ROOT / "videos" / f"{bid}.jpg"
    contact_path = ROOT / "build" / bid / "qa" / "contact.jpg"

    # 5. Archive to Cloudflare R2 (non-blocking warning on transient TLS/network error so YouTube draft still runs)
    r2_ok, r2_missing = storage.r2_ready()
    if not skip_r2 and r2_ok:
        day_prefix = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        try:
            mp4_key = f"{entry['channel']}/{day_prefix}/{bid}.mp4"
            mp4_res = storage.upload_to_r2(mp4_path, key=mp4_key, dry_run=False)
            entry["r2_url"] = mp4_res["url"]
            entry["r2_key"] = mp4_key  # factory.post reads the video back from here
            if cover_path.is_file():
                cov_res = storage.upload_to_r2(cover_path, key=f"{entry['channel']}/{day_prefix}/{bid}.jpg", dry_run=False)
                entry["r2_cover_url"] = cov_res["url"]
            if contact_path.is_file():
                storage.upload_to_r2(contact_path, key=f"{entry['channel']}/{day_prefix}/{bid}_contact.jpg", dry_run=False)
            entry["status"] = "archived_r2"
        except Exception as exc:  # noqa: BLE001
            print(f"[r2] warning: archive failed ({exc}); continuing to YouTube private draft upload.", file=sys.stderr, flush=True)
            entry["r2_error"] = str(exc)[:300]
    elif not skip_r2:
        print(f"[r2] skipped (missing env: {', '.join(r2_missing)})", flush=True)

    # 6. Upload to YouTube: scheduled public if the policy gate passes (spec 006), else a PRIVATE draft
    yt_channel = entry["channel"]
    channel_cfg = {"id": yt_channel, "secret_prefix": yt_channel.upper()}  # upload.py uses the same rule
    yt_env_key = tokens.youtube_secret(channel_cfg)
    has_yt_token = bool(tokens.youtube_token_raw(channel_cfg, ROOT))
    if not skip_youtube and has_yt_token and youtube_cap_reached(schedule, ledger):
        cap = int(schedule.get("youtube_daily_cap", DEFAULT_YOUTUBE_DAILY_CAP))
        print(f"[youtube] skipped: {cap} uploads in the last 24 h (API quota); the MP4 is in R2 and the run artifact.", flush=True)
        entry["youtube_deferred"] = True
    elif not skip_youtube and has_yt_token:
        gate = run_policy_gate(brief_dir, ledger)
        if private_only:
            plan = {"mode": "private", "publish_at": None, "reason": "private_only override"}
        else:
            plan = publish_plan(schedule, gate, env.get("MX_VOICE_PROVIDER", ""))
        entry["gate"] = gate.get("status")
        if gate.get("block"):
            entry["gate_block"] = gate["block"][:5]
        print(f"[publish] {plan['mode']} ({plan['reason']})", flush=True)
        up_args = build_upload_args(meta_path, channel=yt_channel, publish_at=plan["publish_at"])
        up_res = _run_cmd(up_args, env=env)
        m = YT_WATCH_RE.search(up_res.stdout or "")
        if m:
            yt_id = m.group(1)
            entry["youtube_id"] = yt_id
            entry["youtube_url"] = f"https://www.youtube.com/watch?v={yt_id}"
            entry["studio_url"] = f"https://studio.youtube.com/video/{yt_id}/edit"
        if plan["publish_at"]:
            entry["status"] = "scheduled_public"
            entry["publish_at"] = plan["publish_at"]
        else:
            entry["status"] = "uploaded_private"
    elif not skip_youtube:
        print(f"[youtube] skipped ({yt_env_key} not set)", flush=True)

    # 7. Persist ledger entry & write GitHub Actions Job Summary
    ledger.setdefault("entries", []).append(entry)
    save_ledger(ledger, ledger_path)

    _append_step_summary(
        "\n".join([
            f"### Cloud Video Factory — `{bid}`",
            f"- **Status:** `{entry['status']}`",
            f"- **Channel:** `{entry['channel']}` · **Voice:** `{entry['voice_provider']}:{entry['voice']}`",
            f"- **Duration / Loudness:** `{qa_report.get('seconds')}s` · `{qa_report.get('lufs')} LUFS`",
            f"- **YouTube Studio:** {entry['studio_url'] or 'not uploaded'}"
            + (f" (public at {entry['publish_at']} UTC; cancel in Studio before then)" if entry.get("publish_at") else " (private draft)"),
            f"- **Cloudflare R2 MP4:** {entry['r2_url'] or 'not configured'}",
        ])
    )
    return entry


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(prog="python -m factory.cloud_scheduler")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("status")

    nx = sub.add_parser("next")
    nx.add_argument("--id", default=None)
    nx.add_argument("--github-output", action="store_true", help="print found=true|false and id= for $GITHUB_OUTPUT")

    rn = sub.add_parser("run")
    rn.add_argument("--id", default=None, help="Run a specific brief ID instead of next queued item")
    rn.add_argument("--dry-run", action="store_true", help="Validate & audit only; no build/upload/ledger write")
    rn.add_argument("--skip-r2", action="store_true")
    rn.add_argument("--skip-youtube", action="store_true")
    rn.add_argument("--voice-provider", default=None, choices=["google", "sarvam", "edge", "none"])
    rn.add_argument("--voice", default=None)
    rn.add_argument("--private-only", action="store_true", help="Upload as private draft only (override publish.mode)")

    ad = sub.add_parser("add")
    ad.add_argument("id")
    ad.add_argument("--brief", default=None)
    ad.add_argument("--channel", default="marathi_sense")
    ad.add_argument("--voice-provider", default=None)
    ad.add_argument("--voice", default=None)

    a = p.parse_args(argv)
    sched = load_schedule()
    ledger = load_ledger()

    if a.cmd == "status":
        done = completed_ids(ledger)
        pending = [i["id"] for i in sched.get("queue", []) if i.get("enabled", True) and i["id"] not in done]
        print(json.dumps({
            "runs_per_day": sched.get("runs_per_day", 2),
            "cadence": sched.get("cadence"),
            "today_slot": cadence_slot(sched, ledger),
            "today_builds": [{"channel": ch or "any", "format": f} for ch, f in todays_slots(sched, ledger)],
            "timezone": sched.get("timezone", "Asia/Kolkata"),
            "completed_count": len(done),
            "pending_count": len(pending),
            "next_id": pending[0] if pending else None,
            "youtube_uploads_24h": youtube_uploads_last_24h(ledger),
            "youtube_daily_cap": sched.get("youtube_daily_cap", DEFAULT_YOUTUBE_DAILY_CAP),
            "pending": pending,
        }, ensure_ascii=False, indent=2))
        return

    if a.cmd == "next":
        item = pick_next_item(sched, ledger, explicit_id=a.id)
        if a.github_output:
            print(f"found={'true' if item else 'false'}")
            print(f"id={item['id'] if item else ''}")
        else:
            print(json.dumps(item, ensure_ascii=False, indent=2))
        return

    if a.cmd == "add":
        q = sched.setdefault("queue", [])
        if any(i.get("id") == a.id for i in q):
            raise SystemExit(f"'{a.id}' already exists in {SCHEDULE_PATH.relative_to(ROOT)}")
        rec: dict[str, Any] = {
            "id": a.id,
            "brief": a.brief or f"explainers/{a.id}",
            "channel": a.channel,
            "enabled": True,
        }
        if a.voice_provider:
            rec["voice_provider"] = a.voice_provider
        if a.voice:
            rec["voice"] = a.voice
        q.append(rec)
        save_schedule(sched)
        print(f"added '{a.id}' to {SCHEDULE_PATH.relative_to(ROOT)}")
        return

    if a.id:
        plan = [(None, "any")]
    else:
        plan = todays_slots(sched, ledger)
        if not plan:
            print("Weekly cadence: no build today (rest day or this week's quota is met).")
            _append_step_summary("### Cloud Video Factory\n- Rest day under the weekly cadence (ADR 0009).")
            return
    for channel, slot in plan:
        item = pick_next_item(sched, ledger, explicit_id=a.id, fmt=slot, channel=channel)
        if item is None:
            who = f" for {channel}" if channel else ""
            print(f"No pending {slot if slot != 'any' else ''} items{who} in factory/schedule.json; nothing to build.")
            _append_step_summary(f"### Cloud Video Factory\n- Queue empty{who} — add new briefs to `factory/schedule.json`.")
            continue
        res = run_item(
            item,
            schedule=sched,
            ledger=ledger,
            dry_run=a.dry_run,
            skip_r2=a.skip_r2,
            skip_youtube=a.skip_youtube,
            voice_provider_override=a.voice_provider,
            voice_override=a.voice,
            private_only=a.private_only,
        )
        print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
