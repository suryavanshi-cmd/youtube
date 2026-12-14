"""Topic ranking by expected profit per video (AC-12). Transparent: every score shows its inputs.

Candidate (JSON list in growth/data/topics.json or any file):
  {"topic": "...", "format": "shorts"|"longform", "demand_views": 50000,   # median views of top results (any language)
   "marathi_competitors": 3,      # Marathi videos already covering it well
   "fit": 0.9,                    # 0-1: audience (11th-12th / college), series fit, simple-to-explain
   "evergreen": true, "est_cost_inr": 40, "rpm_inr": null, "notes": "", "sources": ["https://..."]}

Model (assumptions are in the output; tune them with real channel data):
  gap        = 1 / (1 + marathi_competitors / 5)             # underserved Marathi audience scores higher
  reach      = channel_median_views * (1 + log10(1 + demand_views / 10_000))
  exp_views  = reach * (0.5 + gap) * fit * (1.3 if evergreen else 1.0)
  revenue    = exp_views * rpm / 1000
  sub_value  = exp_views * subs_per_1k / 1000 * value_per_sub_inr
  exp_profit = revenue + sub_value - est_cost_inr
"""
from __future__ import annotations

import math

from . import ledger

DEFAULTS = {"channel_median_views": {"shorts": 500, "longform": 300}, "subs_per_1k": {"shorts": 1.0, "longform": 4.0},
            "value_per_sub_inr": 8.0}


def score(c: dict, assumptions: dict | None = None) -> dict:
    a = {**DEFAULTS, **(assumptions or {})}
    fmt = c.get("format", "shorts")
    rpm = c.get("rpm_inr") or ledger.pricing()["rpm_inr_assumptions"][fmt]
    comp = max(0, int(c.get("marathi_competitors", 0)))
    gap = 1 / (1 + comp / 5)
    demand = max(0, float(c.get("demand_views", 0)))
    reach = a["channel_median_views"][fmt] * (1 + math.log10(1 + demand / 10_000))
    fit = max(0.0, min(1.0, float(c.get("fit", 0.5))))
    exp_views = reach * (0.5 + gap) * fit * (1.3 if c.get("evergreen") else 1.0)
    revenue = exp_views * rpm / 1000
    sub_value = exp_views * a["subs_per_1k"][fmt] / 1000 * a["value_per_sub_inr"]
    cost = float(c.get("est_cost_inr", 0))
    return {"topic": c.get("topic"), "format": fmt, "exp_views": round(exp_views), "exp_revenue_inr": round(revenue, 2),
            "exp_sub_value_inr": round(sub_value, 2), "est_cost_inr": round(cost, 2),
            "exp_profit_inr": round(revenue + sub_value - cost, 2),
            "inputs": {"demand_views": demand, "marathi_competitors": comp, "gap": round(gap, 3), "fit": fit,
                       "evergreen": bool(c.get("evergreen")), "rpm_inr": rpm}}


def rank(candidates: list[dict], assumptions: dict | None = None) -> list[dict]:
    rows = [score(c, assumptions) for c in candidates]
    rows.sort(key=lambda r: (r["exp_profit_inr"], r["exp_views"]), reverse=True)
    for i, r in enumerate(rows, 1):
        r["rank"] = i
    return rows
