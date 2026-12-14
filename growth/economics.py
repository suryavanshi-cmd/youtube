"""Unit economics: per-video P&L, break-even views, efficiency, and roll-ups by channel / engine / provider / month.

Videos are registered in growth/data/videos.jsonl (one line per video; later lines update earlier ones):
  {"video": id, "channel": ch, "format": "shorts"|"longform", "engine": "html"|"blender"|"mixed",
   "published": "YYYY-MM-DD" or "", "youtube_id": "", "minutes": 2.5}
Fixed monthly costs (growth/data/fixed_costs.json) are split evenly over videos published that month (AC-1).
"""
from __future__ import annotations

import json
import math
from collections import defaultdict
from pathlib import Path

from . import ledger


def videos(data_dir: Path | None = None) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for r in ledger._read("videos", data_dir):
        out.setdefault(r["video"], {}).update({k: v for k, v in r.items() if v not in (None, "")} | {"video": r["video"]})
    return out


def register_video(video: str, channel: str, *, format: str = "shorts", engine: str = "html", published: str = "",
                   youtube_id: str = "", minutes: float | None = None, data_dir: Path | None = None) -> dict:
    if format not in {"shorts", "longform"}:
        raise ValueError("format must be shorts | longform")
    return ledger._append("videos", {"video": video, "channel": channel, "format": format, "engine": engine,
                                     "published": published, "youtube_id": youtube_id, "minutes": minutes}, data_dir)


def break_even_views(cost_inr: float, rpm_inr: float | None) -> int | None:
    """AC-2: views needed so that revenue (RPM per 1,000 views) covers cost. None when RPM is 0/unknown."""
    if not rpm_inr or rpm_inr <= 0:
        return None
    return math.ceil(cost_inr / rpm_inr * 1000)


def _fixed_share(data_dir: Path | None) -> dict[str, float]:
    """INR of fixed cost allocated to each published video (even split within its publish month)."""
    fixed = sum(float(i.get("inr_per_month", 0) or 0) for i in ledger.fixed_costs(data_dir).get("items", []))
    by_month: dict[str, list[str]] = defaultdict(list)
    for v in videos(data_dir).values():
        if v.get("published"):
            by_month[v["published"][:7]].append(v["video"])
    share = {}
    for month, ids in by_month.items():
        for vid in ids:
            share[vid] = fixed / len(ids)
    return share


def video_pnl(video: str, data_dir: Path | None = None, rpm_override: float | None = None) -> dict:
    meta = videos(data_dir).get(video, {"video": video})
    cs = [c for c in ledger.costs(data_dir) if c["video"] == video]
    rs = [r for r in ledger.revenue(data_dir) if r["video"] == video]
    variable = sum(c["inr"] for c in cs)
    fixed = _fixed_share(data_dir).get(video, 0.0)
    cost = variable + fixed
    rev = sum(r["inr"] for r in rs)
    views = sum(r.get("views") or 0 for r in rs if r["stream"] in {"ads", "shorts"})
    real_rpm = (rev / views * 1000) if views and rev else None
    assumed = ledger.pricing()["rpm_inr_assumptions"].get(meta.get("format", "shorts"))
    rpm = rpm_override if rpm_override is not None else (real_rpm or assumed)
    by_cat: dict[str, float] = defaultdict(float)
    for c in cs:
        by_cat[c["category"]] += c["inr"]
    minutes = float(meta.get("minutes") or 0)
    profit = rev - cost
    bev = break_even_views(cost, rpm)
    return {
        "video": video, "channel": meta.get("channel", cs[0]["channel"] if cs else ""), "format": meta.get("format", "shorts"),
        "engine": meta.get("engine", ""), "published": meta.get("published", ""),
        "variable_cost_inr": round(variable, 2), "fixed_cost_inr": round(fixed, 2), "cost_inr": round(cost, 2),
        "revenue_inr": round(rev, 2), "profit_inr": round(profit, 2),
        "roi": round(profit / cost, 3) if cost else None,
        "views": views, "rpm_inr": round(rpm, 2) if rpm else None, "rpm_is_real": real_rpm is not None and rpm_override is None,
        "break_even_views": bev,
        "break_even_note": None if bev is not None else "RPM is 0 or unknown (channel not monetised yet).",
        "cost_per_finished_minute_inr": round(cost / minutes, 2) if minutes else None,
        "cost_per_1k_views_inr": round(cost / views * 1000, 2) if views else None,
        "cost_by_category": {k: round(v, 2) for k, v in sorted(by_cat.items())},
    }


def rollup(by: str, data_dir: Path | None = None) -> list[dict]:
    """Totals grouped by channel | engine | provider | category | month. Provider/category group cost lines only."""
    if by not in {"channel", "engine", "provider", "category", "month", "format"}:
        raise ValueError("by must be channel | engine | provider | category | month | format")
    acc: dict[str, dict] = defaultdict(lambda: {"cost_inr": 0.0, "revenue_inr": 0.0, "videos": set()})
    if by in {"provider", "category"}:
        for c in ledger.costs(data_dir):
            k = c.get(by) or "unknown"
            acc[k]["cost_inr"] += c["inr"]
            acc[k]["videos"].add(c["video"])
    else:
        ids = {c["video"] for c in ledger.costs(data_dir)} | {r["video"] for r in ledger.revenue(data_dir)} | set(videos(data_dir))
        for vid in ids:
            p = video_pnl(vid, data_dir)
            k = (p["published"][:7] or "unpublished") if by == "month" else (p.get(by) or "unknown")
            acc[k]["cost_inr"] += p["cost_inr"]
            acc[k]["revenue_inr"] += p["revenue_inr"]
            acc[k]["videos"].add(vid)
    out = []
    for k, v in sorted(acc.items()):
        n = len(v["videos"])
        profit = v["revenue_inr"] - v["cost_inr"]
        out.append({by: k, "videos": n, "cost_inr": round(v["cost_inr"], 2), "revenue_inr": round(v["revenue_inr"], 2),
                    "profit_inr": round(profit, 2), "avg_cost_per_video_inr": round(v["cost_inr"] / n, 2) if n else 0.0,
                    "roi": round(profit / v["cost_inr"], 3) if v["cost_inr"] else None})
    return out


def ypp_progress(subscribers: int, watch_hours_365d: float, shorts_views_90d: int, today: str) -> dict:
    """Distance to YouTube Partner Program ads eligibility under the rules that apply on `today`."""
    y = ledger.pricing()["ypp"]
    if today >= "2027-02-01":
        need = {"longform_watch_hours_365d": y["from_2027_02_01_new_applicants"]["longform_watch_hours_365d"],
                "shorts_views_90d": y["from_2027_02_01_new_applicants"]["shorts_views_90d"], "subscribers": 0}
        rule = "new applicants from 2027-02-01"
    else:
        need = dict(y["current"])
        rule = "current (until 2027-01-31)"
    path_a = min(1.0, watch_hours_365d / need["longform_watch_hours_365d"])
    path_b = min(1.0, shorts_views_90d / need["shorts_views_90d"])
    subs_ok = subscribers >= need.get("subscribers", 0)
    return {"rule": rule, "subscribers": subscribers, "subscribers_needed": need.get("subscribers", 0),
            "watch_hours_pct": round(path_a * 100, 1), "shorts_views_pct": round(path_b * 100, 1),
            "eligible": subs_ok and (path_a >= 1.0 or path_b >= 1.0),
            "watch_hours_needed": max(0.0, need["longform_watch_hours_365d"] - watch_hours_365d),
            "shorts_views_needed": max(0, need["shorts_views_90d"] - shorts_views_90d)}


def dumps(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, indent=2)
