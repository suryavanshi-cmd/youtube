"""Estimated running costs: TTS characters per provider (with monthly free tier), server power, YouTube quota."""
from __future__ import annotations

from collections import defaultdict

from . import config, db


def _rate_inr(provider: str) -> tuple[float, int]:
    p = config.pricing()
    t = p["tts"].get(provider) or p["tts"]["none"]
    rate = t["per_million_chars"] * (p["usd_to_inr"] if t["currency"] == "USD" else 1.0)
    return rate, int(t.get("free_chars_per_month", 0))


def tts_cost_inr(provider: str, chars: int) -> float:
    """List-price cost of one video, ignoring the free tier (the monthly view applies the free tier)."""
    rate, _ = _rate_inr(provider.split("+")[0] if provider else "none")
    return chars * rate / 1_000_000


def summary() -> dict:
    p = config.pricing()
    rows = db.q("SELECT brief_id, created_at, voice_provider, tts_chars FROM videos ORDER BY created_at")
    months: dict[str, dict] = defaultdict(lambda: defaultdict(int))
    seen = set()  # a rebuild that reused cached voice is not billed again
    for r in rows:
        sig = (r["brief_id"], r["voice_provider"], r["tts_chars"])
        if sig in seen:
            continue
        seen.add(sig)
        prov = (r["voice_provider"] or "none").split("+")[0]
        months[r["created_at"][:7]][prov] += r["tts_chars"] or 0
    out_months = []
    total = 0.0
    for m in sorted(months, reverse=True):
        line = {"month": m, "providers": [], "total_inr": 0.0}
        for prov, chars in sorted(months[m].items()):
            if prov in ('none', 'file') and not chars:
                continue
            rate, free = _rate_inr(prov)
            billable = max(0, chars - free)
            cost = billable * rate / 1_000_000
            line["providers"].append({"provider": prov, "label": p["tts"].get(prov, {}).get("label", prov), "chars": chars,
                                      "free_chars": free, "billable_chars": billable, "inr": round(cost, 2)})
            line["total_inr"] += cost
        line["total_inr"] = round(line["total_inr"], 2)
        total += line["total_inr"]
        out_months.append(line)
    s = p["server"]
    server_month = s["watts"] * 24 * 30 / 1000 * s["inr_per_kwh"]
    per_video = [{"provider": k, "label": v["label"], "inr_per_1000_chars": round(_rate_inr(k)[0] / 1000, 3),
                  "typical_video_inr": round(2200 * _rate_inr(k)[0] / 1_000_000, 2), "free_chars_per_month": v.get("free_chars_per_month", 0),
                  "source": v["source"]} for k, v in p["tts"].items() if k not in ("none",)]
    return {"as_of": p["as_of"], "usd_to_inr": p["usd_to_inr"], "months": out_months, "total_tts_inr": round(total, 2),
            "server_inr_per_month": round(server_month, 0), "rates": per_video, "youtube": p["youtube"],
            "note": "Estimates from list prices; your Google/Sarvam billing pages are the source of truth."}
