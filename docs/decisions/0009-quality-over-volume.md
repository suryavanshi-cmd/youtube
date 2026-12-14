# 0009 — Profit and policy over volume: cadence, formats and the publish gate

Status: accepted · cadence chosen by Gaurav on 2026-12-14 · Date: 2026-12-14 · Spec: `specs/003-growth-engine`

## Context and problem
Gaurav's standing goal (2026-12-14): a profitable educational media business, not a video factory. Facts checked
2026-12-14:
- **YPP entry is doubling.** Until 2027-01-31: 1,000 subs + 4,000 public long-form watch hours (12 mo) or 10 M Shorts
  views (90 d). From **2027-02-01, new applicants** need 8,000 watch hours (365 d) or 20 M Shorts views (90 d), and even
  members earn Shorts ad revenue only with 10 M Shorts views in 90 d. Long-form pays creators 55 %, Shorts 45 %.
  Sources: https://support.google.com/youtube/answer/72851 ,
  https://blog.youtube/news-and-events/youtube-partner-program-updates-2027-new-opportunities-earn/
- **Inauthentic content** (July 2026 clarification): generic, repetitive or template-based videos that are easy to mass
  produce with AI/templates, with little variation, cannot be monetised; AI personas of real people on
  finance/health/legal topics cannot either. https://support.google.com/youtube/answer/1311392 ,
  https://techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos/
- **Disclosure**: realistic altered/synthetic content must be declared; animation and production help are exempt.
  https://support.google.com/youtube/answer/14328491
- Assumed RPM for Marathi education: long-form ~Rs40 / 1,000 views, Shorts ~Rs3 (see `growth/pricing.json`).
  At Rs3 a Short needs ~3,300 views to repay Rs10 of variable cost; a long-form lesson at Rs40 needs ~250 views per Rs10.

So for a new Marathi channel the realistic monetisation path is **8,000 long-form watch hours**, with Shorts as the
discovery funnel. One video every hour (PR 7) multiplies template-based output, which is exactly what the
inauthentic-content policy targets, while adding Shorts that earn ~nothing before 10 M views / 90 d.

## Options
1. Keep hourly cloud builds with up to 6 YouTube uploads a day (PR 7).
2. **Quality cadence**: 1 long-form lesson per week (12–15 min, PR 10 format) + 3–5 Shorts per week cut from or
   teasing that lesson, every one through the policy gate; cloud builds stay for drafts, not for publishing volume.
3. Long-form only.

## Decision outcome
**Option 2**, chosen by Gaurav on 2026-12-14. Implemented in `factory/schedule.json` → `cadence` (lesson Sat, Shorts Mon/Tue/Thu/Fri, one build a day) and `factory/cloud_scheduler.cadence_slot`.
Accepted now, independent of cadence: every public / unlisted / scheduled release passes `python -m growth gate`
(BLOCK stops the dashboard Approve), and costs/revenue are recorded in `growth/data/`.
Expansion to a second channel only after the first shows: repeatable gate PASS, avg view % at target
(`growth/review.py` thresholds) for 4 straight weeks, and positive contribution margin per video.

## Consequences
+ Watch hours accrue where YPP counts them; less repetitive-content risk; each video gets measured and improved.
− Fewer uploads; long-form needs more script and fact-check work per video.

## Confirmation
`tests/test_growth.py` (AC-4 similarity block, AC-10 volume warn, AC-15 dashboard refusal); weekly `python -m growth report`.
