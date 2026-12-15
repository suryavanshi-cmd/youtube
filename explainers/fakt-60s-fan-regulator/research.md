# Research: फॅनचा स्पीड कमी केला तर वीज वाचते का? (fakt-60s-fan-regulator)

Checked: 2026-12-15. All sources below were opened during research.

## Core story (beats)
1. Hook: speed down = bill down? Not always.
2. Everyday: fan on "1" at night; the old regulator box feels warm.
3. Mechanism (old resistor regulator): it drops voltage across resistors; the extra energy becomes heat in the regulator, so the saving is small.
4. Analogy: tap fully open, part of the water drains away; bucket fills slowly, water is still spent.
5. Electronic (TRIAC/phase-control) and capacitor-step regulators do not burn the extra as heat, so lower speed really means lower power.
6. Big saver: BLDC fans. Conventional ~75 W at top speed vs BLDC ~25-35 W.
7. Wow: fans ~20 % of an average Indian household's electricity (news report).
8. BEE star label mandatory for ceiling fans from 1 Jan 2023; 5 star = more air per watt (service value).
9. Tip: swap old resistor regulator; buy 5-star (BLDC) when replacing; CEEW: up to ₹500/yr saving.

## Facts table
| # | Claim | Number/date | Source | Confidence |
|---|---|---|---|---|
| 1 | Resistor regulator: total consumption = fan power + heat lost in regulator; at low speed energy is still wasted as heat | qualitative | https://electricalvolt.com/2019/05/what-is-the-effect-of-the-speed-regulator-of-a-ceiling-fan-on-power-consumption ; https://www.circuitbread.com/ee-faq/how-is-the-electronic-fan-regulator-different-from-the-conventional-fan-regulator | high |
| 2 | Resistance regulators dispose excess energy as heat; "almost out of use today because of low efficiency and generation of heat"; capacitive ones "do not waste energy in the form of heat" | qualitative | https://eshop.se.com/in/blog/post/types-of-fan-regulators.html | high |
| 3 | Electronic (SCR/TRIAC phase-control) regulator: speed changes without heat, almost all input goes to the fan; fan power falls roughly with cube of speed (20 % slower ≈ 49 % less power, if regulator wastes nothing) | 0.8³ ≈ 0.51 | electricalvolt (above); circuitbread (TRIAC/DIAC) | high (physics), example number illustrative |
| 4 | Conventional ceiling fan 50-80 W (example 75 W); BLDC 25-35 W (example 30 W); BLDC uses 50-70 % less power; tested 5-star BLDC fans 26.9-35.42 W | Consumer VOICE, Mar 2023, hosted on consumeraffairs.nic.in | https://consumeraffairs.nic.in/sites/default/files/file-uploads/ctocpas/BLDC_Ceiling_Fans_Choosing_Efficiency.pdf | high |
| 5 | Typical induction fan "~75W at top speed"; minimum now mandated 53 W-class improvement; ~40 million ceiling fans sold per year in India; only 3 % of fan-owning households had star-rated fans (2020 survey); 5-star vs unrated saves "up to INR 500 per year" | CEEW blog, Oct 2023 | https://www.ceew.in/blogs/how-mandatory-standard-and-labelling-programme-affects-indian-fan-market | high |
| 6 | BEE star labelling for ceiling fans mandatory from 1 January 2023; rating based on service value (air delivery m³/min ÷ watt); fans ~20 % of average household electricity; prices up 8-20 % | Tribune, 8 Jan 2023 | https://www.tribuneindia.com/news/business/ceiling-fans-get-costlier-by-8-to-20-per-cent-as-bees-revised-norms-mandate-star-labelling-468576 | high (date), med (20 % share: one news source, industry quote) |
| 7 | Star label displayed from January 2023; 5 star = service value ≥ 6.0 for 1200 mm fans | Crompton blog (vendor) | https://www.crompton.co.in/blogs/fans/mandatory-bee-star-rating-for-ceiling-fans/ | med (vendor page, matches Tribune date) |

Two independent sources for "~75 W conventional": consumeraffairs.nic.in PDF + CEEW. Two for "Jan 2023 mandatory": Tribune + Crompton.

## Hook angles (≤ 12 words)
1. फॅन हळू केला, तर बिल कमी? नेहमीच नाही! (contradiction)
2. तुमचा regulator कोमट लागतो? तिथेच तुमची वीज जळतेय! (question)
3. ७५ watt विरुद्ध ३० watt — फॅन तोच, बिल वेगळं! (number)

## Visual ideas
hook_burst (speed? bill?) · icon_grid night/fan/warm regulator · flow_chain meter → regulator (sun = heat) → fan · quote_card tap analogy · compare_split old vs new regulator · bar_chart 75 vs 30 W · counter_stat 20 % · icon_grid star label · list_reveal tips · outro_cta.

## Misconceptions
- "Any regulator at low speed saves a lot" — only true for electronic/capacitor types; resistor types waste the difference as heat.
- "Fan at speed 1 uses almost nothing" — with a resistor regulator, the meter still counts the regulator's heat.
- "Resistor regulator saves zero" — not exactly; total current falls somewhat, so there is some saving, just small. Say "बचत थोडीच", never "शून्य".
- "Star rating = BLDC" — 5-star models are mostly BLDC, but the rating is about service value, not motor type.

## Do not say (not verified)
- No exact watt figure for a resistor regulator's loss at each step (no reliable source found).
- No exact % saving of electronic vs resistor regulator.
- Don't claim the resistor regulator saves "nothing" or "same bill as full speed".
- Don't present the 20 % household share as an official BEE number; it's a news report (attribute "एका बातमीनुसार").
- Don't name or rank fan brands. Don't quote fan prices.
- "₹500/yr" is CEEW's "up to" figure for 5-star vs unrated; always say "पर्यंत".

## Retention triggers
- Personal stakes: summer bill; every home has 2-4 fans running 8+ hours.
- OST triggers: "regulator गरम?", "७५W vs ३०W", "बिलाचा २०%".
- Re-hooks: ~25 % "regulator गरम का?"; ~55 % "पण खरी मोठी बचत…"; ~80 % ₹५०० tip.
- Long-form angle: induction vs BLDC motor internals, service value math, inverter/solar running time.
