PASS

# Fact-check: fakt-60s-kavach-mumbai-local

Checked 2026-12-15 against the brief's sources plus independent sources. `rights_confirmed` / `synthetic_media_reviewed` were not checked (the owner decides those).

Result: 0 ❌, 1 ⚠️, 0 ❓.

| # | Scene | Claim | Verdict | Evidence | Suggested Marathi fix |
|---|---|---|---|---|---|
| 1 | Hook | "मोटरमन चुकला, तरी ट्रेन थांबेल" (Kavach brakes on its own when the pilot fails to) | ✅ | https://pib.gov.in/PressReleasePage.aspx?PRID=2112824 ("If the loco pilot fails to apply brakes... Kavach automatically applies"), https://pib.gov.in/PressReleasePage.aspx?PRID=2221028 | None. The hook is about Kavach in general, not current Mumbai locals, and scenes 8–9 say clearly that locals are still a plan. |
| 2 | LocalRisk | "मुंबई लोकल दर काही मिनिटांनी धावते"; risk of passing a red signal (SPAD) | ✅ | https://swarajyamag.com/news-brief/mumbai-local-trains-may-run-every-2-minutes-as-indian-railways-develops-kavach-50-safety-system (about 3-minute headway); PIB 2221028 (SPAD prevention) | None |
| 3 | WhatIsKavach | Kavach is RDSO's indigenous Automatic Train Protection (ATP) system | ✅ | https://pib.gov.in/PressReleasePage.aspx?PRID=1802968 ("indigenously developed by RDSO"), PIB 2112824 | None |
| 4 | WhatIsKavach param | "SIL-4 सुरक्षा" | ✅ | PIB 1802968 ("Safety Integrity Level-4"), PIB 2112824 | None |
| 5 | WhatIsKavach params | RFID tags and radio towers are parts of Kavach | ✅ | PIB 2112824 (RFID tags along the whole track, telecom towers); PIB 2221028 (57 radio communication towers); https://en.wikipedia.org/wiki/Kavach_(train_protection_system) | None |
| 6 | RfidPosition | VO "रुळांमध्ये RFID tags असतात... इंजिनला अचूक जागा सांगतात" | ✅ | Wikipedia: "RFID Tags are fastened to the track sleepers at predetermined intervals", each with a track ID; PIB 2112824 | None. "रुळांमध्ये" (between the rails) is correct. |
| 7 | RfidPosition param | Node label "RFID tag (रुळात)" ("inside the rail") | ⚠️ | Wikipedia (fixed on the sleepers between the rails, not inside the rail) | `"RFID tag (रुळांमध्ये)"` or `"RFID tag (स्लीपरवर)"` |
| 8 | RadioTalk | Loco Kavach talks to Station Kavach continuously by radio; the next signal and the speed limit show in the cab | ✅ | Wikipedia ("All messaging between trains and the trackside infrastructure is handled through radio communication"); PIB 2221028 (in-cab signal aspect repetition); PIB 2112824 (Station Kavach, Loco Kavach) | None |
| 9 | AutoBrake | Kavach only watches when the pilot is in control, and brakes by itself on overspeed or near a red signal | ✅ | PIB 2112824; PIB 2221028 ("additional layer of safety... human error") | None. The driving-school analogy fits. |
| 10 | HeadOnTrial | Two locomotives head-on in the 2022 trial stopped 380 m apart; counter 380 m; sub "४ मार्च २०२२" | ✅ | https://pib.gov.in/PressReleasePage.aspx?PRID=1802968 (4 Mar 2022, Gullaguda–Chitgidda, "380 metres apart"); independent: https://en.wikipedia.org/wiki/Kavach_(train_protection_system) (4 Mar 2022 head-on demo, no distance given) | None. Note: the OST "३८० मीटर आधीच थांबली" and the title variant "३८० मीटर आधी" both mean the engines stopped 380 m short of each other, which is correct. |
| 11 | MumbaiTrial timeline | "२०२२ समोरासमोर चाचणी यशस्वी" | ✅ | PIB 1802968 | None |
| 12 | MumbaiTrial timeline | "जाने २०२६ विरार–वडोदरा मुख्य मार्ग सुरू" | ✅ | https://pib.gov.in/PressReleasePage.aspx?PRID=2221028 (30 Jan 2026, 344 km Virar–Surat–Vadodara commissioned for passenger services); independent: https://www.mumbailive.com/en/civic/virar-section-becomes-first-on-mumbai-suburban-route-to-get-kavach-system-91549 | None |
| 13 | MumbaiTrial | "Western Railway नुसार, नोव्हेंबर 2026 मध्ये Virar ते Mumbai Central मार्गावर इंजिनची Kavach चाचणी पूर्ण झाली" | ✅ | https://www.freepressjournal.in/mumbai/mumbai-local-trains-set-for-safety-upgrade-as-western-railway-completes-kavach-trial-on-50-km-stretch (27 Nov 2026: locomotive trial on 20–22 Nov 2026 over the 50 km Virar–Mumbai Central stretch, all six lines) | None. Optional precision: the trial excluded the Bandra section. This is not needed in a 60 s video. I found only one outlet (FPJ) reporting this trial. |
| 14 | LocalPlan | "सगळ्या लोकलमध्ये Kavach अजून योजनाच आहे" (as of Dec 2026) | ✅ | FPJ, 4 Aug 2025: WR aimed to fit all locals by end of 2026 (https://www.freepressjournal.in/mumbai/mumbai-locals-to-get-kavach-anti-collision-system-by-end-of-2026-western-railway). FPJ, 27 Nov 2026: only a locomotive trial so far, with no EMU fitment reported. | None |
| 15 | LocalPlan | Kavach 5.0 aims to run locals about every 2 minutes; bars show about 3 min today and 2 min as the target | ✅ | Swarajya (23 Jul 2026: "roughly two minutes rather than the present three"); independent: https://theprint.in/india/railway-minister-announces-launch-of-kavach-5-0-for-mumbais-suburban-trains/2586950 and https://www.theweek.in/wire-updates/national/2025/04/11/bom35-mh-rail-mumbai-vaishnaw.html (Vaishnaw, 11 Apr 2025) | None. "लक्ष्य", "सुमारे" and "(योजना)" label it correctly as a plan. |
| 16 | All | `voiceover` and `spoken_voiceover` numbers match: 2022 = दोन हजार बावीस, 380 = तीनशे ऐंशी, 2026 = दोन हजार सव्वीस, 5.0 = पाच पॉइंट ओ, 2 = दोन, 60 = साठ | ✅ | (internal check) | None |
| 17 | Description | "Western Railway नुसार नोव्हेंबर २०२६ मध्ये विरार–मुंबई सेंट्रल इंजिन चाचणी पूर्ण झाली"; locals still a plan | ✅ | Same as rows 13–14 | None |

## Notes
- No superlatives ("first", "largest", "only") appear in the VO or OST.
- Marathi technical terms are correct: ATP = Automatic Train Protection, "इंजिन" for locomotive, "वेग मर्यादा" for speed restriction.
- The 380 m figure comes from PIB only. Wikipedia confirms the 4 Mar 2022 head-on demo but gives no distance. PIB is the primary official source, so this is acceptable.

PASS
