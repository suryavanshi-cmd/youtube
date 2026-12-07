"""Scheduler agent: reserves publishing slots under the daily caps.

Caps: a global limit per IST day (config `daily_limit`) and a per channel+platform
limit (`channels[].daily_limit`). Reservations are atomic and idempotent per job.
"""
from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

from ..core.base import Agent, AgentResult, Context, GateError
from ..core.config import channel_by_id


def reserve_slots(store, cfg: dict, job: dict, day: str, platforms: list[str] | None = None) -> int:
    """Reserve one slot per platform; returns how many new slots were taken."""
    channel = channel_by_id(cfg, job["channel"])
    platforms = platforms or channel["platforms"]
    if set(platforms) - set(channel["platforms"]):
        raise GateError(f"{channel['id']} is not configured for {sorted(set(platforms) - set(channel['platforms']))}")
    ids = [f"{job['id']}:{p}" for p in platforms]
    conn = store.connect()
    try:
        conn.execute("BEGIN IMMEDIATE")
        missing = [(p, i) for p, i in zip(platforms, ids) if not conn.execute("SELECT 1 FROM slots WHERE id=?", (i,)).fetchone()]
        used = conn.execute("SELECT count(*) FROM slots WHERE day=?", (day,)).fetchone()[0]
        if used + len(missing) > cfg["daily_limit"]:
            raise GateError(f"Daily cap of {cfg['daily_limit']} publications reached for {day}")
        for platform, slot_id in missing:
            n = conn.execute("SELECT count(*) FROM slots WHERE day=? AND channel=? AND platform=?", (day, channel["id"], platform)).fetchone()[0]
            if n >= channel["daily_limit"]:
                raise GateError(f"{channel['id']} already has {n} {platform} slot(s) on {day}")
            conn.execute("INSERT INTO slots VALUES (?,?,?,?,?)", (slot_id, job["id"], channel["id"], platform, day))
        conn.commit()
        return len(missing)
    except BaseException:
        conn.rollback()
        raise
    finally:
        conn.close()


class SchedulerAgent(Agent):
    name = "scheduler"
    requires = "approved"
    produces = "scheduled"

    def run(self, job: dict, ctx: Context) -> AgentResult:
        day = ctx.options.get("day") or datetime.now(ZoneInfo(ctx.cfg["timezone"])).date().isoformat()
        platforms = ctx.options.get("platforms")
        taken = reserve_slots(ctx.store, ctx.cfg, job, day, platforms)
        chosen = platforms or channel_by_id(ctx.cfg, job["channel"])["platforms"]
        return AgentResult(True, {"schedule": {"day": day, "platforms": chosen}}, [f"{taken} slot(s) reserved for {day}"])
