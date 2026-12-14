# 003 — Growth & Profit Intelligence Engine

Status: active   ·   Owner: Gaurav   ·   Related: ADR 0009 (quality over volume), spec 002 (video done),
`/mnt/project-files/research/` (growth plan, long-form teaching report)

## Problem
The pipeline optimises for *how many* videos it renders. Gaurav's standing goal (2026-12-14) is a profitable
educational media business: demand, CTR, retention, subscriber conversion, revenue, cost and ROI — and never a
YouTube policy bypass. Today nothing records what a video cost, what it earned, whether it broke even, or whether it
is safe to monetise before it goes public.

## Scope
- `growth/` package (stdlib only, offline-testable) with CLI `python -m growth`.
- **Ledger**: append-only cost and revenue entries per video / channel / engine / provider, plus monthly fixed costs.
- **Economics**: cost, revenue, profit, ROI, RPM, break-even views, cost per finished minute, cost per 1k views,
  cost per subscriber, rolled up by video, channel, engine, provider and month.
- **Policy gate**: pre-publish checks for monetisation (inauthentic/repetitive content), AI disclosure,
  copyright, advertiser suitability, made-for-kids answer, sources and fact-check. Result PASS / WARN / BLOCK.
- **Review**: per-video diagnosis from CTR, average view %, first-30-s retention, subs per 1k views, with the scene that
  loses viewers.
- **Topic ranking**: expected value per topic (demand × gap × fit × RPM − cost) to recommend the next content.
- **Analytics sync**: YouTube Analytics API pull (existing `dashboard` OAuth); revenue only with the monetary scope.
- **Premium spend guard**: premium gen-AI cost only inside approved monthly limits and only with a positive expected
  incremental value.

## Out of scope
- Making any video public, scheduled or unlisted (owner only, ADR 0004).
- Buying ads or spending money. Changing the cloud cadence of PR 7 (recommended in ADR 0009, owner decides).
- Scraping YouTube pages. Competitor data comes from the Data API, vidIQ, or the topic-researcher's notes.

## Acceptance criteria
- **AC-1** Given cost entries for a video, when `economics.video_pnl` runs, then cost, revenue, profit and ROI equal
  the sum of entries (INR, 2 dp) and fixed monthly costs are allocated to videos published that month.
- **AC-2** Given a video's total cost C and RPM R (INR per 1,000 monetised views), when break-even is computed, then
  `break_even_views = ceil(C / R * 1000)`; with R = 0 or unknown it is `None` and the report says why.
- **AC-3** Given TTS characters, Claude token usage, render minutes or Actions minutes, when an estimate is recorded,
  then the cost uses `growth/pricing.json` and the entry is marked `source: "estimate"` (invoices override estimates).
- **AC-4** Given a brief that is ≥ 0.80 similar (text + scene-template sequence) to one of the channel's recent briefs,
  when the policy gate runs, then it BLOCKs with the inauthentic/repetitive-content reason.
- **AC-5** Given a brief with a realistic human presenter or lip-sync, or realistic generated footage, when the gate
  runs and `contains_synthetic_media` is not true, then it BLOCKs (AI disclosure).
- **AC-6** Given an AI presenter on a finance/health/legal/medical topic, when the gate runs, then it BLOCKs.
- **AC-7** Given music from a file without a licence note, or `rights_confirmed` false, when the gate runs, then it BLOCKs.
- **AC-8** Given title/description/voiceover/ost words from the advertiser-unfriendly list (EN + Marathi), when the gate
  runs, then it WARNs with each hit (BLOCK for explicit sexual/hate terms).
- **AC-9** Given a factual brief without https sources or without `factcheck.md` ending in PASS, when the gate runs, then
  it BLOCKs.
- **AC-10** Given a channel with more public uploads in the last 24 h than `max_public_per_day` (default 2), when the
  gate runs, then it WARNs that volume risks the repetitive-content policy.
- **AC-11** Given analytics for a video (impressions CTR, avg view %, retention at 30 s, subs gained), when reviewed,
  then each metric below its threshold yields a named fix (thumbnail/title, hook, pacing at scene N, CTA).
- **AC-12** Given topic candidates with demand, competition, fit, RPM and cost estimates, when ranked, then the order
  follows expected profit per video and every row shows its inputs.
- **AC-13** Given a premium gen-AI spend that would exceed the approved monthly limit (default ₹0), when
  `ledger.check_premium` runs, then it refuses and states the remaining limit.
- **AC-14** Given `python -m growth report`, when run with no data, then it exits 0 and says which data is missing.
- **AC-15** Given the dashboard Approve action for public/unlisted/schedule, when the gate result is BLOCK, then the
  approval is refused with the reasons (private drafts are unaffected).

## Verification
`python -m unittest tests.test_growth -v` names each AC (`test_ac<n>_*`). AC-15 also in `tests.test_growth`.
