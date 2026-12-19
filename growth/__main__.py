"""python -m growth <command>  —  Growth & Profit Intelligence Engine (spec 003).

  report                          one-page business report (P&L, YPP progress, reviews, next topics, missing data)
  gate <brief_dir>                pre-publish policy gate (PASS / WARN / BLOCK); exit 2 on BLOCK
  pnl <video>                     one video's P&L and break-even views
  rollup --by channel|engine|provider|category|month|format
  breakeven --cost INR --rpm INR  views needed to cover a cost
  cost add <video> <channel> <category> <inr> [--provider P --engine E --qty N --unit U --source S --note T]
  revenue add <video> <channel> <stream> <inr> [--views N --period P --source S]
  estimate tts <provider> <chars> | estimate claude <model> <in_tokens> <out_tokens> [--batch]
  premium-check <inr> <expected_incremental_inr>
  register <video> <channel> [--format shorts|longform --engine E --published YYYY-MM-DD --youtube-id ID --minutes M]
  rank [candidates.json]          rank topics by expected profit (default growth/data/topics.json)
  review <video>                  diagnose CTR / retention / conversion from synced metrics
  sync <channel> [--revenue]      pull YouTube Analytics (on the Mac, needs dashboard OAuth)
  ypp <subs> <watch_hours_365d> <shorts_views_90d>
  outliers --query Q | --handle @h [--shorts]   competitor videos far above their own channel's median (Mac)
  lift                            our own videos' lift vs our median per format (from synced metrics)
  keywords --seed S [--seed S]    real search phrases from YouTube suggestions (Mac)
  package <brief_dir>             hook / title / thumbnail checks (WARN only), reads packaging.json
  poll <youtube_id> --option A --option B   count next-part votes in comments (Mac, read-only)
  pacing <brief_dir>              hook by 3 s, a new scene/question at least every 40 s (spec 007)
  funnel <brief_dir> | --map      series "next part" + playlist, Shorts -> full lesson links (spec 007)
  repeats [--scope queue|all]     near-repeat pairs across both channels + channel-lane overlap (spec 007)
  cadence                         weekly rhythm per channel, missed weeks, slots due, queue buffer (spec 007)
  comments <youtube_id>           fetch + sort comments to answer (Mac, read-only; replies are drafts) (spec 007)
  sharekit <brief_dir> [--url U]  ready-to-paste WhatsApp / Instagram / college-group messages (spec 007)
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

from . import cadence, economics, funnel, ledger, outliers, overlap, packaging, pacing, policy, review, sharekit, topics

ROOT = Path(__file__).resolve().parent.parent


def _p(obj) -> None:
    print(json.dumps(obj, ensure_ascii=False, indent=2))


def _lift_summary(metrics: dict, vids: dict) -> dict:
    """Our top / bottom videos by lift (views / our median per format), so reviews compare ideas, not channel size."""
    rows = outliers.own_lift(metrics, vids)
    slim = lambda r: {"video": r["video"], "format": r["format"], "views": r["views"], "lift": r["lift"]}
    return {"top": [slim(r) for r in rows[:3]], "bottom": [slim(r) for r in rows[-3:][::-1]] if len(rows) > 3 else []}


def build_report(data_dir: Path | None = None, today: str | None = None) -> dict:
    """AC-14: always returns; lists missing data instead of failing."""
    today = today or date.today().isoformat()
    vids = economics.videos(data_dir)
    cost_rows = ledger.costs(data_dir)
    rev_rows = ledger.revenue(data_dir)
    ids = sorted(set(vids) | {c["video"] for c in cost_rows} | {r["video"] for r in rev_rows})
    pnl = [economics.video_pnl(v, data_dir) for v in ids]
    missing = []
    if not vids:
        missing.append("no videos registered: python -m growth register <video> <channel> --format ... --published ...")
    if not cost_rows:
        missing.append("no cost entries: record TTS/LLM/render/gen-AI spend with `python -m growth cost add` or estimators")
    if not rev_rows:
        missing.append("no revenue yet: expected until YPP; after joining, add the monetary scope and run `sync --revenue`")
    from . import analytics_sync
    metrics = analytics_sync.latest_metrics(data_dir)
    if not metrics:
        missing.append("no analytics synced: on the Mac run `python -m growth sync marathi_sense`")
    reviews = []
    for vid, m in metrics.items():
        brief_p = ROOT / "explainers" / vid / "brief.json"
        brief = json.loads(brief_p.read_text(encoding="utf-8")) if brief_p.exists() else None
        rv = review.review(m, brief)
        if rv["fixes"]:
            reviews.append(rv)
    cand_p = Path(data_dir or ledger.DATA) / "topics.json"
    ranked = topics.rank(json.loads(cand_p.read_text(encoding="utf-8")))[:5] if cand_p.exists() else []
    if not ranked:
        missing.append("no topic candidates: growth-strategist agent writes growth/data/topics.json")
    total_cost = round(sum(p["cost_inr"] for p in pnl), 2)
    total_rev = round(sum(p["revenue_inr"] for p in pnl), 2)
    return {"as_of": today, "videos": len(ids), "total_cost_inr": total_cost, "total_revenue_inr": total_rev,
            "operating_profit_inr": round(total_rev - total_cost, 2),
            "by_format": economics.rollup("format", data_dir), "by_provider": economics.rollup("provider", data_dir),
            "videos_pnl": pnl, "lift": _lift_summary(metrics, vids), "reviews_needing_action": reviews, "next_topics": ranked, "missing_data": missing}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m growth", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("report")
    g = sub.add_parser("gate"); g.add_argument("brief_dir"); g.add_argument("--public-last-24h", type=int, default=0)
    g.add_argument("--not-declared", action="store_true", help="containsSyntheticMedia will NOT be set")
    sub.add_parser("pnl").add_argument("video")
    sub.add_parser("rollup").add_argument("--by", default="channel")
    b = sub.add_parser("breakeven"); b.add_argument("--cost", type=float, required=True); b.add_argument("--rpm", type=float, required=True)
    c = sub.add_parser("cost"); c.add_argument("action", choices=["add"]); c.add_argument("video"); c.add_argument("channel")
    c.add_argument("category"); c.add_argument("inr", type=float)
    for k in ("--provider", "--engine", "--unit", "--note"):
        c.add_argument(k, default="")
    c.add_argument("--qty", type=float); c.add_argument("--source", default="estimate")
    r = sub.add_parser("revenue"); r.add_argument("action", choices=["add"]); r.add_argument("video"); r.add_argument("channel")
    r.add_argument("stream"); r.add_argument("inr", type=float); r.add_argument("--views", type=int)
    r.add_argument("--period", default=""); r.add_argument("--source", default="manual")
    e = sub.add_parser("estimate"); e.add_argument("kind", choices=["tts", "claude"]); e.add_argument("args", nargs="+")
    e.add_argument("--batch", action="store_true")
    pc = sub.add_parser("premium-check"); pc.add_argument("inr", type=float); pc.add_argument("expected", type=float)
    rg = sub.add_parser("register"); rg.add_argument("video"); rg.add_argument("channel")
    rg.add_argument("--format", default="shorts"); rg.add_argument("--engine", default="html")
    rg.add_argument("--published", default=""); rg.add_argument("--youtube-id", default=""); rg.add_argument("--minutes", type=float)
    sub.add_parser("rank").add_argument("file", nargs="?")
    sub.add_parser("review").add_argument("video")
    s = sub.add_parser("sync"); s.add_argument("channel"); s.add_argument("--revenue", action="store_true")
    s.add_argument("--days", type=int, default=90)
    y = sub.add_parser("ypp"); y.add_argument("subs", type=int); y.add_argument("hours", type=float); y.add_argument("shorts", type=int)
    o = sub.add_parser("outliers"); o.add_argument("--query", action="append", default=[])
    o.add_argument("--handle", action="append", default=[]); o.add_argument("--channel", default="marathi_sense")
    o.add_argument("--shorts", action="store_true", default=None); o.add_argument("--min-lift", type=float, default=2.0)
    sub.add_parser("lift")
    k = sub.add_parser("keywords"); k.add_argument("--seed", action="append", required=True); k.add_argument("--hl", default="mr")
    sub.add_parser("package").add_argument("brief_dir")
    pl = sub.add_parser("poll"); pl.add_argument("youtube_id"); pl.add_argument("--option", action="append", required=True)
    pl.add_argument("--channel", default="marathi_sense")
    sub.add_parser("pacing").add_argument("brief_dir")
    fn = sub.add_parser("funnel"); fn.add_argument("brief_dir", nargs="?"); fn.add_argument("--map", action="store_true")
    sub.add_parser("repeats").add_argument("--scope", choices=["queue", "all"], default="queue")
    sub.add_parser("cadence")
    cm = sub.add_parser("comments"); cm.add_argument("youtube_id"); cm.add_argument("--channel", default="marathi_sense")
    sk = sub.add_parser("sharekit"); sk.add_argument("brief_dir"); sk.add_argument("--url")
    a = ap.parse_args(argv)

    if a.cmd == "report":
        _p(build_report())
    elif a.cmd == "gate":
        res = policy.gate_brief_dir(a.brief_dir, root=ROOT, public_last_24h=a.public_last_24h,
                                    synthetic_declared=not a.not_declared)
        _p(res.to_dict())
        return 2 if res.status == "BLOCK" else 0
    elif a.cmd == "pnl":
        _p(economics.video_pnl(a.video))
    elif a.cmd == "rollup":
        _p(economics.rollup(a.by))
    elif a.cmd == "breakeven":
        bev = economics.break_even_views(a.cost, a.rpm)
        _p({"cost_inr": a.cost, "rpm_inr": a.rpm, "break_even_views": bev})
    elif a.cmd == "cost":
        _p(ledger.add_cost(a.video, a.channel, a.category, a.inr, provider=a.provider, engine=a.engine, quantity=a.qty,
                           unit=a.unit, source=a.source, note=a.note))
    elif a.cmd == "revenue":
        _p(ledger.add_revenue(a.video, a.channel, a.stream, a.inr, views=a.views, period=a.period, source=a.source))
    elif a.cmd == "estimate":
        if a.kind == "tts":
            _p({"inr": ledger.estimate_tts_inr(a.args[0], int(a.args[1]))})
        else:
            _p({"inr": ledger.estimate_claude_inr(a.args[0], int(a.args[1]), int(a.args[2]), batch=a.batch)})
    elif a.cmd == "premium-check":
        res = ledger.check_premium(a.inr, a.expected)
        _p(res)
        return 0 if res["ok"] else 3
    elif a.cmd == "register":
        _p(economics.register_video(a.video, a.channel, format=a.format, engine=a.engine, published=a.published,
                                    youtube_id=a.youtube_id, minutes=a.minutes))
    elif a.cmd == "rank":
        f = Path(a.file) if a.file else ledger.DATA / "topics.json"
        _p(topics.rank(json.loads(f.read_text(encoding="utf-8"))))
    elif a.cmd == "review":
        from . import analytics_sync
        m = analytics_sync.latest_metrics().get(a.video)
        if not m:
            print(f"no synced metrics for {a.video}; run `python -m growth sync <channel>` first", file=sys.stderr)
            return 1
        bp = ROOT / "explainers" / a.video / "brief.json"
        _p(review.review(m, json.loads(bp.read_text(encoding="utf-8")) if bp.exists() else None))
    elif a.cmd == "sync":
        from . import analytics_sync
        _p(analytics_sync.sync(a.channel, days=a.days, with_revenue=a.revenue))
    elif a.cmd == "ypp":
        _p(economics.ypp_progress(a.subs, a.hours, a.shorts, date.today().isoformat()))
    elif a.cmd == "outliers":
        _p(outliers.run(a.channel, a.query, a.handle, shorts=a.shorts, min_lift=a.min_lift))
    elif a.cmd == "lift":
        from . import analytics_sync
        _p(outliers.own_lift(analytics_sync.latest_metrics(), economics.videos()))
    elif a.cmd == "keywords":
        from . import keywords
        rows = keywords.run(a.seed, hl=a.hl)
        _p(rows[:25])
    elif a.cmd == "package":
        res = packaging.check_dir(a.brief_dir)
        _p(res)
    elif a.cmd == "poll":
        from . import poll
        _p(poll.run(a.channel, a.youtube_id, a.option))
    elif a.cmd == "pacing":
        _p(pacing.check_dir(a.brief_dir, root=ROOT))
    elif a.cmd == "funnel":
        if a.map or not a.brief_dir:
            _p(funnel.map_all(ROOT))
        else:
            _p(funnel.check_dir(a.brief_dir))
    elif a.cmd == "repeats":
        res = overlap.report(ROOT, a.scope)
        _p(res)
        return 2 if res["status"] == "BLOCK" else 0
    elif a.cmd == "cadence":
        _p(cadence.report(ROOT))
    elif a.cmd == "comments":
        from . import comments
        _p(comments.run(a.channel, a.youtube_id))
    elif a.cmd == "sharekit":
        _p(sharekit.write_dir(a.brief_dir, a.url))
    return 0


if __name__ == "__main__":
    sys.exit(main())
