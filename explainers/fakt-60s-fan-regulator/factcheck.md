PASS

# Fact-check: fakt-60s-fan-regulator

Checked 2026-12-15 against the brief's six sources plus independent sources (Mongabay India 2023, Deccan Herald / Business Standard Jan 2023, Ministry of Power PDF listing).
`rights_confirmed` / `synthetic_media_reviewed` ignored as instructed (owner decides).

| # | Scene / field | Claim | Verdict | Evidence URL | Suggested Marathi fix |
|---|---|---|---|---|---|
| 1 | Hook (vo, ost, params) | Slowing the fan does not always lower the bill ("नेहमीच नाही") | ✅ | https://electricalvolt.com/2019/05/what-is-the-effect-of-the-speed-regulator-of-a-ceiling-fan-on-power-consumption ("saves electricity only when it's an electronic type") | none |
| 2 | WarmRegulator | An old regulator feels warm at low speed | ✅ | https://www.circuitbread.com/ee-faq/how-is-the-electronic-fan-regulator-different-from-the-conventional-fan-regulator ("energy ... lost in heating up the resistors") | none |
| 3 | ResistorPath | A resistor regulator blocks the extra power and wastes it as heat | ✅ | https://eshop.se.com/in/blog/post/types-of-fan-regulators.html ("dispose of the excess energy as heat"); electricalvolt (above) | none |
| 4 | TapAnalogy / OldVsNew left | Resistor regulator: "बचत थोडीच" (only a small saving) | ✅ | circuitbread + electricalvolt (above). "अर्धं पाणी" is an analogy, not a measured figure. | Optional: "नळ पूर्ण उघडा" suggests full-speed consumption, which overstates it a little. Acceptable as an analogy. |
| 5 | OldVsNew vo + right items | Electronic regulator (TRIAC or capacitor) "उष्णता करत नाही" / "उष्णता नाही" | ⚠️ | Sources say "without generating heat" (electricalvolt) and "do not waste energy in the form of heat" (Schneider), but CircuitBread says the heat loss is "much less", not zero. A TRIAC still gives off about 1 W. Saying no heat at all goes too far. | vo: "...कपॅसिटर वाला, जवळपास उष्णता करत नाही." / item: "उष्णता जवळपास नाही" |
| 6 | OldVsNew | With an electronic regulator, lower speed really means lower power | ✅ | electricalvolt ("almost all the input power is used directly by the fan"); Schneider ("distinctly more energy-saving") | none |
| 7 | BLDCWatts vo + bar 75 | A regular fan uses about 75 W at full speed | ⚠️ | https://www.ceew.in/blogs/how-mandatory-standard-and-labelling-programme-affects-indian-fan-market ("typical induction motor fan ... ~75W at top speed") and the consumeraffairs PDF (50–80 W, 75 W example) back it up for older/unrated fans. But CEEW adds that since the 2023 mandate, induction fans can be at "the minimum 53W now mandated". A new non-BLDC 1-star fan bought today uses well under 75 W. Without "old", the label is somewhat out of date. | vo: "जुना साधा फॅन पूर्ण स्पीडला साधारण 75 watt…" (spoken: "जुना साधा फॅन … पंचाहत्तर वॅट"); bar label: "जुना साधा फॅन" |
| 8 | BLDCWatts vo + bar 30 + ost "७५W विरुद्ध ३०W" + description "२५-३५ watt" | A BLDC fan uses 25–35 W (bar shows 30) | ✅ | https://consumeraffairs.nic.in/sites/default/files/file-uploads/ctocpas/BLDC_Ceiling_Fans_Choosing_Efficiency.pdf ("25-35 watts", 30 W example); independent source, Mongabay: 5-star fans "between 30 and 35 watts" | none |
| 9 | HouseShare vo, ost, counter 20 / ring 0.2, sub "Tribune, २०२३" | About 20% of home electricity goes to fans (per a news report) | ✅ | https://www.tribuneindia.com/news/business/ceiling-fans-get-costlier-by-8-to-20-per-cent-as-bees-revised-norms-mandate-star-labelling-468576 (dated New Delhi, 8 Jan 2023: "ceiling fans account for 20 per cent of the electricity consumed by an average Indian household"); independent source: https://india.mongabay.com/2023/08/the-humble-ceiling-fan-could-save-money-and-emissions-but-mainstreaming-its-energy-efficiency-is-a-work-in-progress/ ("around 20 percent", "according to some estimates"). The script correctly hedges it as "एका बातमीनुसार" and "जवळपास". | none |
| 10 | StarLabel vo, ost, item "जाने. २०२३ पासून" | The BEE star label has been mandatory on new fans since January 2023 | ✅ | Tribune (above: mandatory "from January 1"); Mongabay (unstarred fans banned "January 1, 2023 onwards"); https://www.deccanherald.com/amp/story/business%2Fceiling-fans-to-get-costlier-as-bees-revised-norms-mandate-star-labelling-1178996.html. Note: the mandate covers the sweep sizes listed in the notification, not literally every fan. That is fine for a 60 s short. | none |
| 11 | StarLabel | 5 star = lower watts, more air | ✅ | The rating is based on service value (air delivery per watt) (Tribune); 5-star saves "over 50 per cent" energy (Tribune). The more precise reading is "more air per watt", and the wording is close enough. | Optional: "५ star म्हणजे कमी watt मध्ये जास्त हवा." |
| 12 | Tips vo + points | CEEW: savings of up to ₹500 a year | ✅ | CEEW blog (above): "an average Indian household can save up to INR 500 per year" (5-star vs unrated fan). Correctly attributed, and "पर्यंत" keeps the ceiling. | none |
| 13 | Tips | Replace the resistor regulator and buy a 5-star BLDC fan | ✅ | Follows from rows 3, 6, 8 and 12 | none |
| 14 | Title variants | "७५ watt vs ३० watt" | ⚠️ (same issue as row 7, not counted twice) | Same as row 7 | "जुना ७५ watt फॅन vs ३० watt BLDC" |
| 15 | All scenes | `spoken_voiceover` and `voiceover` numbers match (75/पंचाहत्तर, 25/पंचवीस, 35/पस्तीस, 20/वीस, 2023/दोन हजार तेवीस, 5/पाच, 500/पाचशे, 60/साठ) | ✅ | n/a (internal check) | none |
| 16 | Marathi terms | रेग्युलेटर, रेझिस्टर, कपॅसिटर, ट्रायॅक, कोमट, मोरी, बंधनकारक are all used correctly | ✅ | n/a | none |

## Summary
- ❌ wrong: 0
- ⚠️ imprecise: 2 (row 5 "no heat at all" is absolute; row 7 "regular fan 75 W" does not hold for new post-2023 non-BLDC fans. Add "जुना"/"जवळपास").
- Superlatives: "खरी मोठी बचत" (the biggest saving is from BLDC) is supported. BLDC saves about 50–70% versus about 0 to a little with a regulator change.
- Hook: truthful, not exaggerated.
- Recommended (not blocking): apply the fixes in rows 5 and 7 before the final render.

PASS
