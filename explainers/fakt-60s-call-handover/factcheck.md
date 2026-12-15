PASS

# Fact-check: fakt-60s-call-handover

Checked 2026-12-15. I read each source in the brief and checked every number against at least one independent source. I did not assess the `rights_confirmed` and `synthetic_media_reviewed` flags because the owner decides those.

Summary: 0 ❌, 2 ⚠️, 0 ❓. The result is PASS. Both ⚠️ items are simplifications, and fixing them is recommended but not required.

| # | Scene | Claim | Verdict | Evidence | Suggested Marathi fix |
|---|---|---|---|---|---|
| 1 | Hook / title | The phone's tower changes on a local train and the call still doesn't drop | ✅ | https://en.wikipedia.org/wiki/Handover ; https://vbn.aau.dk/ws/files/232547880/Mobility_Performance_in_Slow_and_High_Speed_LTE_Real_Scenarios.pdf (LTE handover on trains measured in real networks) | None needed |
| 2 | Cells | The city is divided into small areas called cells | ✅ | https://en.wikipedia.org/wiki/Cellular_network | None needed |
| 3 | Cells | "प्रत्येक cell चा एक tower" (one tower per cell) | ⚠️ | https://en.wikipedia.org/wiki/Handover says two cells can be served "from one and the same cell site" as sectors. A tower usually carries about 3 sectors, so it serves several cells. | "प्रत्येक cell ला एक tower सेवा देतो, जसा वॉर्डचा पोस्टमन." Or leave the line as an analogy-level simplification. |
| 4 | Measure | During a call the phone keeps measuring neighbouring towers' signal and sends reports to the network | ✅ | AAU paper: LTE handover is "network controlled and UE assisted", and the UE sends measurement reports. Wikipedia Handover makes the same point. | None needed |
| 5 | Measure (params) | Bars 45/70/20 | ✅ | The chart title says "(उदाहरण)" (example), so these are illustrative values, not data | None needed |
| 6 | Decide | When the next tower looks stronger for a few moments, the network decides to hand the call over | ✅ | AAU paper: A3 event with 2 dB hysteresis and a time-to-trigger of 320–1280 ms, so "काही क्षण" (a few moments) is accurate. The network makes the decision. | None needed. Rel-16 conditional handover lets the UE choose when to execute, but that is too niche for a 60 s video. |
| 7 | Baton | The process is called "handover" | ✅ | https://en.wikipedia.org/wiki/Handover | None needed |
| 8 | Speed | "Ericsson नुसार 50 ते 90 मिलिसेकंद" (50–90 ms according to Ericsson) | ✅ | Ericsson Technology Review (22 Apr 2025): "The interruption caused by an L3 handover is 50 to 90ms in a well-tuned network." The attribution and the "चांगल्या network मध्ये" (in a good network) qualifier match the source. AAU measured an average of 24–29 ms independently, with occasional cases over 100 ms. | None needed |
| 9 | Speed (OST/params) | "०.१ सेकंदापेक्षा कमी" (under 0.1 s); counter 50–90 ms; ring 0.09 | ✅ | 90 ms is under 100 ms, and 0.09 is 90 ms out of 1 s. The voiceover's "50 ते 90" matches the spoken_voiceover's "पन्नास ते नव्वद". | None needed |
| 10 | BreakMake | "4G मध्ये फोन आधी जुना tower सोडतो, मग नवा पकडतो. 5G च्या नव्या standard मध्ये दोन्ही एकत्र शक्य" (in 4G the phone drops the old tower first; the new 5G standard allows both at once) | ⚠️ | Standard LTE handover is break-before-make (AAU paper; Ericsson). Make-before-break and Rel-16 are not 5G-only, though. LTE added optional make-before-break in Rel-14, and Rel-16 brought DAPS to both LTE and NR (https://devopediaorg.github.io/daps-handover). Qualcomm's R16 deck describes "0ms handover enabled by dual active protocol stack". Ericsson says DAPS "was difficult to implement and had significant limitations", so it is rarely deployed. The "सगळ्या network मध्ये नसेलही" (may not be in every network) hedge helps, but the 4G-vs-5G framing is misleading. | VO: "साध्या handover मध्ये फोन आधी जुना tower सोडतो, मग नवा पकडतो. नव्या Release 16 standard मध्ये दोन्ही एकत्र शक्य — पण अजून फार कमी network मध्ये." OST: "जुनी पद्धत विरुद्ध नवा नियम". Left title: "साधा Handover"; right title: "Release 16 (DAPS)". |
| 11 | BreakMake (params) | "काही ms चा खंड" (a gap of a few ms) | ✅ | This matches the 50–90 ms figure in a loose sense. "काही दहा ms" (a few tens of ms) would be more precise, but this is fine. | Optional: "काही दहा ms चा खंड" |
| 12 | WhyDrop | Tunnels, ghat hills and metal carriages block the signal, so the next tower isn't visible | ✅ | CORDIS: trains are "big metal tubes", signals are blocked by tunnels and by "mountains, trees, buildings", and faster trains lose signal more easily | None needed |
| 13 | TipTRAI | TRAI also tested calls along the Mumbai local route | ✅ | TRAI PR No. 06/2026 (13 Jan 2026): IDT for Mumbai LSA, 3–7 Nov 2025; "Local Railway drive test route covered CSMT to Khopoli" (115 km). Call drop rates ranged from 0.00% to 22.47% by operator. | None needed. Possible stronger angle: "TRAI ने CSMT ते खोपोली लोकल मार्गावर कॉल तपासले". |
| 14 | TipTRAI | Tip: finish important talk before a tunnel | ✅ | This is advice, not a factual claim. It follows from claim 12. | None needed |
| 15 | Outro | "६० सेकंद" / "साठ" | ✅ | The voiceover number matches the spoken_voiceover | None needed |
| 16 | Title variant | "तुमचा कॉल ०.१ सेकंदात दुसऱ्या Tower वर!" (your call moves to another tower in 0.1 s) | ✅ | Consistent with claim 8 (handover interruption under 100 ms). It reads as the interruption time rather than the whole handover process, which is acceptable. | Optional: "०.१ सेकंदापेक्षा कमी खंड!" |

## Notes
- The voiceover and spoken_voiceover numbers match in every scene (50/90 → पन्नास/नव्वद, ६० → साठ).
- The technical terms are rendered correctly in Marathi: handover → हँडओव्हर, signal → सिग्नल, cell → सेल.
- I found no superlatives or "first/only" claims. The single third-party figure, 50–90 ms, is attributed to Ericsson.
- The Wikipedia-only claims (cells, handover definition) are basic definitions, and the AAU paper and Ericsson back them up.

PASS
