# Growth & Profit Intelligence Engine

Goal (Gaurav, 2026-12-14): a profitable Marathi educational channel. Optimise demand, CTR, retention, subscriber
conversion, revenue, cost and ROI; never bypass YouTube policy. One channel until the format is proven.
Spec: `specs/003-growth-engine/spec.md` · Decision: `docs/decisions/0009-quality-over-volume.md`.

## Weekly loop
1. **Measure** (automatic on the Mac): the dashboard worker runs `growth sync <channel>` once a day →
   `growth/data/metrics.jsonl` (views, watch time, avg view %, subs, retention curve, thumbnail CTR when offered).
2. **Review**: `python -m growth report` → P&L per video, by format and provider, videos that need a fix
   (packaging / hook / pacing at scene N / conversion), the top 5 next topics, and what data is missing.
3. **Decide next content**: the `growth-strategist` agent researches candidates into `growth/data/topics.json`
   (demand, Marathi competitors, fit, cost) and `python -m growth rank` orders them by expected profit.
4. **Make** with the existing pipeline (topic-researcher → … → render-qa). Record spend:
   `python -m growth cost add <video> marathi_sense tts 0.0 --provider google --qty 2200 --unit chars`
   (estimators: `python -m growth estimate tts google 2200`, `estimate claude claude-opus-5-5 200000 20000`).
5. **Gate**: `python -m growth gate explainers/<id>` — BLOCK stops the dashboard's public/unlisted/schedule Approve.
6. **Register** what went public: `python -m growth register <id> marathi_sense --format longform --published 2026-12-20 --youtube-id XXX --minutes 13`.

## Research and packaging (spec 004)
| Command | What | Runs |
|---|---|---|
| `growth outliers --query Q` / `--handle @h` | competitor videos far above **their own** channel median (lift) → `growth/data/outliers.md` + topic stubs | Mac (OAuth) |
| `growth lift` / `report` → `lift` | our own videos ranked by lift per format | anywhere |
| `growth keywords --seed S` | real search phrases from YouTube suggestions → `keywords.md`; put the winner in the title's first 40 chars | Mac (network) |
| `growth package explainers/<id>` | hook / title / thumbnail rules from `docs/HOOKS.md` (WARN only) using `packaging.json` | anywhere |
| `growth poll <youtube_id> --option A --option B` | counts next-part votes in comments (read-only) → `polls.jsonl` | Mac (OAuth) |
`explainer qa` also writes `qa/phone.jpg` (360 px phone test).

Credit: these ideas come from the public repo github.com/chaitanya7517/yt-agents (outlier lift, search suggestions,
hook/title/thumbnail rules, next-episode poll, QA phone test). It has no licence file, so nothing was copied: the
code and the Marathi rules are our own. Not taken from it: autopilot publishing, Instagram posting, comment posting,
Gemini image generation and multi-channel production (they conflict with ADR 0009 or our owner-approval rule).

## Growth skills (spec 007) — one per strategy
Win the two numbers the algorithm reads on every upload: click-through and watch time.
| Skill | Strategy | Helper command |
|---|---|---|
| `hook-pacing` | hook spoken by 3 s, new scene/question every 25–40 s | `growth pacing explainers/<id>` |
| `series-funnel` | Shorts → weekly lesson, "next part" tease, series playlists | `growth funnel <dir>` / `--map` |
| `repeat-guard` | no near-repeat videos across both channels | `growth repeats [--scope all]` |
| `analytics-review` | CTR, retention drops, subs/1k views → fixes + topics (needs `dashboard auth`) | `growth sync`, `review`, `lift`, `report` |
| `comment-replies` | first-hour reply drafts; Gaurav posts | `growth comments <youtube_id>` (Mac, read-only) |
| `share-kit` | WhatsApp / Instagram / college-group texts; never auto-posted | `growth sharekit <dir> --url U` |
| `schedule-keeper` | same days every week, 8-week streak, 2-week queue buffer | `growth cadence` |
| `title-thumbnail-review` | "would I click?" scored per viewer, honest first | `growth package <dir>` (`click_test`) |
| `channel-separation` | Marathi Sense = AI/tech, Fakt 60 Seconds = everyday things | `growth repeats` → `separation` |
Lanes and per-channel cadence live in `factory/channels.json` (`lane`, `cadence`). Nothing here posts, uploads or
changes privacy; the policy gate still decides what may go public.

## What each check enforces
| Area | BLOCK | WARN |
|---|---|---|
| Inauthentic / repetitive | ≥ 0.80 similar to a recent brief; AI presenter on finance/health/legal | > 2 public uploads / 24 h; declared format variant |
| AI disclosure | realistic presenter / lip-sync / realistic generated footage without `containsSyntheticMedia` | TTS voice not declared; no AI-voice note in description |
| Copyright | `rights_confirmed` false; file music or third-party asset without licence | — |
| Advertiser suitability | explicit sexual terms | violence, drugs, profanity, gambling, war … (EN + मराठी) |
| Facts | factual video without https sources or fact-check PASS | — |
| Made for kids | answer missing | — |

Declare what the brief can't show in `explainers/<id>/publish.json`
(`realistic_presenter`, `lip_sync`, `realistic_generated_footage`, `contains_synthetic_media`, `music_licence`,
`third_party_assets`, `variant_of`).

## Money
- Rates and assumptions: `growth/pricing.json` (Claude API, TTS, compute, RPM assumptions, YPP thresholds, with sources).
- Fixed monthly costs and the **premium gen-AI limit** (default ₹0 until Gaurav approves): `growth/data/fixed_costs.json`.
  `python -m growth premium-check <inr> <expected_value_inr>` must say ok before any paid generation.
- Revenue: Rs0 until YPP. After joining, re-run `python -m dashboard auth marathi_sense` with the extra scope
  `yt-analytics-monetary.readonly` and use `growth sync marathi_sense --revenue`.
- YPP distance: `python -m growth ypp <subs> <watch_hours_365d> <shorts_views_90d>` (rules switch on 2027-02-01).

## Expansion rule
A second channel only after 4 straight weeks of: gate PASS on every release, review thresholds met on the median
video, and positive contribution (revenue + subscriber value − variable cost) per video.
