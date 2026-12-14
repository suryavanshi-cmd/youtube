"""Append-only cost and revenue ledger (JSON Lines in growth/data/), plus estimators and the premium spend guard.

Every entry is one money event in INR:
  cost:    {"video": id, "channel": ch, "category": llm|tts|render|compute|gen_ai|music|stock|human|tool|other,
            "provider": "google", "engine": "html"|"blender"|..., "inr": 12.5, "quantity": 2200, "unit": "chars",
            "source": "estimate"|"invoice"|"api", "at": ISO time, "note": ""}
  revenue: {"video": id, "channel": ch, "stream": ads|shorts|premium|members|sponsor|affiliate|course|other,
            "inr": 0.0, "views": 1234, "period": "2026-12", "source": "youtube_analytics"|"manual"|"invoice", "at": ...}

Invoices override estimates for the same (video, category, provider): see `costs_for`.
"""
from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path

PKG = Path(__file__).resolve().parent
DATA = Path(os.environ.get("MX_GROWTH_DATA", PKG / "data"))
PRICING = PKG / "pricing.json"

COST_CATEGORIES = {"llm", "tts", "render", "compute", "gen_ai", "music", "stock", "human", "tool", "storage", "research", "other"}
REVENUE_STREAMS = {"ads", "shorts", "premium", "members", "supers", "sponsor", "affiliate", "course", "other"}
PREMIUM_CATEGORIES = {"gen_ai"}


def pricing() -> dict:
    return json.loads(PRICING.read_text(encoding="utf-8"))


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _path(kind: str, data_dir: Path | None = None) -> Path:
    return Path(data_dir or DATA) / f"{kind}.jsonl"


def _read(kind: str, data_dir: Path | None = None) -> list[dict]:
    p = _path(kind, data_dir)
    if not p.exists():
        return []
    out = []
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            out.append(json.loads(line))
    return out


def _append(kind: str, entry: dict, data_dir: Path | None = None) -> dict:
    p = _path(kind, data_dir)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False, sort_keys=True) + "\n")
    return entry


def add_cost(video: str, channel: str, category: str, inr: float, *, provider: str = "", engine: str = "",
             quantity: float | None = None, unit: str = "", source: str = "estimate", note: str = "",
             at: str | None = None, data_dir: Path | None = None) -> dict:
    if category not in COST_CATEGORIES:
        raise ValueError(f"category must be one of {sorted(COST_CATEGORIES)}")
    if source not in {"estimate", "invoice", "api"}:
        raise ValueError("source must be estimate | invoice | api")
    if inr < 0:
        raise ValueError("cost must be >= 0 INR")
    return _append("costs", {"video": video, "channel": channel, "category": category, "provider": provider,
                             "engine": engine, "inr": round(float(inr), 4), "quantity": quantity, "unit": unit,
                             "source": source, "note": note, "at": at or _now()}, data_dir)


def add_revenue(video: str, channel: str, stream: str, inr: float, *, views: int | None = None, period: str = "",
                source: str = "manual", note: str = "", at: str | None = None, data_dir: Path | None = None) -> dict:
    if stream not in REVENUE_STREAMS:
        raise ValueError(f"stream must be one of {sorted(REVENUE_STREAMS)}")
    return _append("revenue", {"video": video, "channel": channel, "stream": stream, "inr": round(float(inr), 4),
                               "views": views, "period": period, "source": source, "note": note, "at": at or _now()},
                   data_dir)


def costs(data_dir: Path | None = None) -> list[dict]:
    """All cost entries, with estimates dropped where an invoice exists for the same (video, category, provider)."""
    rows = _read("costs", data_dir)
    invoiced = {(r["video"], r["category"], r.get("provider", "")) for r in rows if r.get("source") == "invoice"}
    return [r for r in rows if r.get("source") == "invoice" or (r["video"], r["category"], r.get("provider", "")) not in invoiced]


def revenue(data_dir: Path | None = None) -> list[dict]:
    """Revenue entries; for youtube_analytics rows only the latest per (video, stream, period) counts (re-syncs)."""
    rows = _read("revenue", data_dir)
    latest: dict[tuple, dict] = {}
    other = []
    for r in rows:
        if r.get("source") == "youtube_analytics":
            latest[(r["video"], r["stream"], r.get("period", ""))] = r
        else:
            other.append(r)
    return other + list(latest.values())


def fixed_costs(data_dir: Path | None = None) -> dict:
    p = Path(data_dir or DATA) / "fixed_costs.json"
    if not p.exists():
        return {"items": [], "premium_gen_ai_limit_inr_per_month": 0}
    return json.loads(p.read_text(encoding="utf-8"))


# ---------- estimators (AC-3) ----------

def estimate_tts_inr(provider: str, chars: int, chars_already_this_month: int = 0) -> float:
    """List-price TTS cost, honouring the provider's monthly free characters."""
    p = pricing()
    t = p["tts_usd_per_mchar"].get(provider.split("+")[0], {"rate": 0.0})
    free_left = max(0, int(t.get("free_chars_per_month", 0)) - chars_already_this_month)
    billable = max(0, chars - free_left)
    if "rate_inr" in t:
        return round(billable * t["rate_inr"] / 1_000_000, 4)
    return round(billable * t.get("rate", 0.0) * p["usd_to_inr"] / 1_000_000, 4)


def estimate_claude_inr(model: str, input_tokens: int, output_tokens: int, cache_read_tokens: int = 0,
                        batch: bool = False) -> float:
    p = pricing()
    table = p["claude_api_usd_per_mtok"]
    if model not in table:
        raise ValueError(f"unknown Claude model '{model}' in growth/pricing.json")
    r = table[model]
    usd = (input_tokens * r["input"] + output_tokens * r["output"] + cache_read_tokens * r["cache_read"]) / 1_000_000
    if batch:
        usd *= table.get("batch_discount", 1.0)
    return round(usd * p["usd_to_inr"], 4)


def estimate_render_inr(mac_minutes: float = 0.0, actions_minutes: float = 0.0, actions_free_left: float = 0.0) -> float:
    c = pricing()["compute"]
    billable_actions = max(0.0, actions_minutes - actions_free_left)
    return round(mac_minutes * c["mac_render_inr_per_minute"]
                 + billable_actions * c["github_actions_usd_per_minute"] * pricing()["usd_to_inr"], 4)


# ---------- premium spend guard (AC-13) ----------

def premium_spent(month: str, data_dir: Path | None = None) -> float:
    return round(sum(r["inr"] for r in costs(data_dir) if r["category"] in PREMIUM_CATEGORIES and r["at"].startswith(month)), 2)


def check_premium(inr: float, expected_incremental_inr: float, month: str | None = None,
                  data_dir: Path | None = None) -> dict:
    """Allow a premium gen-AI spend only inside the approved monthly limit AND with positive expected value."""
    month = month or datetime.now(timezone.utc).strftime("%Y-%m")
    limit = float(fixed_costs(data_dir).get("premium_gen_ai_limit_inr_per_month", 0) or 0)
    spent = premium_spent(month, data_dir)
    remaining = round(limit - spent, 2)
    if inr > remaining:
        return {"ok": False, "reason": f"over the approved premium limit: Rs{inr:.2f} asked, Rs{max(remaining, 0):.2f} left "
                                       f"of Rs{limit:.2f} for {month}", "remaining_inr": max(remaining, 0.0)}
    if expected_incremental_inr <= inr:
        return {"ok": False, "reason": f"expected incremental value Rs{expected_incremental_inr:.2f} does not exceed the "
                                       f"cost Rs{inr:.2f}", "remaining_inr": remaining}
    return {"ok": True, "reason": "within limit and value-positive", "remaining_inr": round(remaining - inr, 2)}
