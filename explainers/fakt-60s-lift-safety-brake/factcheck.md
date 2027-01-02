PASS

# Fact-check: fakt-60s-lift-safety-brake

Checked 2026-12-15 against the brief's sources plus independent sources. Rights/synthetic-media flags ignored (owner decides).
Result: 0 ❌, 1 ⚠️, rest ✅.

| # | Claim (scene / field) | Verdict | Evidence | Suggested Marathi fix |
|---|---|---|---|---|
| 1 | Hook: "Lift चा दोर तुटला, तर Lift धाडकन पडेल?" (posed as a question, answered "no" later) | ✅ | https://www.tkelevator.com/us-en/tools/classroom-on-demand/governor-module.html , https://en.wikipedia.org/wiki/Elevator | none. It's a question, not an exaggerated claim. |
| 2 | FourLayers: "चार सुरक्षा थर" (ropes, Governor, Safety gear, Buffer) save the lift from falling | ✅ (simplified) | https://en.wikipedia.org/wiki/Elevator | Optional: the machine brake is another layer, so "चार मुख्य सुरक्षा थर" is more exact. Not required. |
| 3 | ManyRopes: lifts hang on several steel ropes, not one; if one breaks the rest hold the load; each rope has a large safety margin | ✅ | https://elevatorworld.com/?p=66857 (rope safety factor ≥12–16), https://en.wikipedia.org/wiki/Elevator ("typically 2 to 6 … up to 12 or more … redundant hoist cables") | none. Note: hydraulic lifts and some small lifts have no ropes or a single rope (IS 14665 allows "one or more"). That's fine for a typical passenger traction lift. |
| 4 | Governor: a speed-measuring wheel (sheave) that trips at about 15% above rated speed; counter 115 % "(किमान)", sub "EN 81 / US नियमांनुसार" | ✅ | https://www.dir.ca.gov/Title8/3036.html ("At not less than 115 percent of rated speed"), EN 81-20 §5.6.2.2.1 (≥115 %), https://www.tkelevator.com/us-en/tools/classroom-on-demand/governor-module.html | none. "सुमारे" plus "(किमान)" correctly treats 115 % as the lower trip limit. |
| 5 | SafetyGear flow: governor trips → governor rope stops → safety gear jaws grip the steel guide rails → car stops | ✅ | https://www.tkelevator.com/us-en/tools/classroom-on-demand/governor-module.html (rope-gripping jaw seizes the governor rope, actuates safety jaws that clamp the guide rails) | none |
| 6 | Buffers: spring or oil buffers in the pit, presented as the last layer that stops a *fall* | ⚠️ | https://en.wikipedia.org/wiki/Elevator (buffers "somewhat cushion any impact". Stopping a falling car is the governor plus safety gear's job), https://elevatorworld.com/?p=66857 (buffers are designed for a limited design speed) | Buffers are sized for overtravel near rated speed, not a free fall. Suggested VO: "आणि शेवटचा थर, अगदी तळाशी: spring किंवा oil चे Buffers — Lift जास्त खाली गेली तर धक्का शोषणारी गादी." Grid label "Pit मध्ये शेवटचा आधार" can stay. |
| 7 | Otis1854: in 1854 Elisha Otis stood on the platform and had the rope cut; the platform fell only a few inches | ✅ | https://www.asme.org/topics-resources/content/elisha-graves-otis (1854, NY Crystal Palace, stood on the hoist, "fell only a few inches"), https://www.scientificamerican.com/blog/anecdotes-from-the-archive/hold-the-elevator-how-otis-s-early-systems-worked/ | none |
| 8 | Timeline: १९३९ "महाराष्ट्र Lifts कायदा" | ✅ (note) | https://prsindia.org/files/bills_acts/acts_states/maharashtra/2018/2018MH15.pdf (s.39 repeals "the Maharashtra Lifts Act", X of 1939) | Originally enacted as the *Bombay* Lifts Act, 1939 (Maharashtra was formed in 1960). Its current title is Maharashtra Lifts Act, so the label is acceptable. Optional: "मुंबई (आता महाराष्ट्र) Lifts कायदा". |
| 9 | Timeline: २०१७ "नवा Lifts, Escalators कायदा" | ✅ | https://prsindia.org/files/bills_acts/acts_states/maharashtra/2018/2018MH15.pdf (short title "…Act, 2017", Mah. Act XV of 2018, published 17 Jan 2018) | none |
| 10 | MaharashtraLaw: under the 2017 Act every lift needs a licence and inspection at least once a year | ✅ | PRS PDF s.11 (no lift worked without licence), s.17(1) ("inspected periodically at least once in a year"). In force from **1 Nov 2026**: https://www.scconline.com/blog/post/2026/10/28/maharashtra-lifts-escalators-moving-walks-act-2017-comes-into-force/ , https://www.corpseed.com/law-update/maharashtra-lifts-act-2026-licence-safety-requirements | none. Current as of Dec 2026 because the Act commenced on 1 Nov 2026 (2026 amendment changes only the administering authority). Before that date it was not in force, so don't reuse this script for anything dated earlier. Consider adding the scconline URL to `sources`. |
| 11 | StuckTip: stay calm (air comes in), press Alarm/Intercom, don't force the door, wait for technician | ✅ | https://www.otis.com/en/us/w/5-steps-to-take-if-your-elevator-stops (air circulation openings, emergency button/intercom, "do not try to force the doors open", wait for qualified assistance), https://blog.technicalsafetybc.ca/stuck-elevator-3-things-you-must-know?hsLang=en | none |
| 12 | Outro: "चार थर", "60 सेकंद" | ✅ | consistent with scene 2 | none |

## voiceover vs spoken_voiceover number check
- 15% → "पंधरा टक्के" ✅ · 1854 → "अठराशे चौपन्न" ✅ · 2017 → "दोन हजार सतरा" ✅ · 60 → "साठ" ✅ · "चार" ✅
- ost/params use Devanagari digits (१८५४, १९३९, २०१७, ४, ६०) ✅. Counter value 115 matches the "15% above" VO ✅.
- Pronunciation "EN 81" → "ई एन एक्याऐंशी" ✅ (81 = एक्याऐंशी).

## Marathi technical terms
- "Governor, वेग मोजणारं चाक": correct (governor sheave senses speed).
- "Safety gear … जबडे … rails ना घट्ट पकडतात": correct (safety jaws clamp the guide rails). The bicycle-brake analogy is apt.
- "Buffer (तळाशी गादी)": fine as an analogy. See row 6 for scope.

## Summary
No ❌. One ⚠️ (buffers framed as fall protection), within the ≤2 limit. Optional improvements: rows 2, 8, 10 (add the commencement source).

PASS
