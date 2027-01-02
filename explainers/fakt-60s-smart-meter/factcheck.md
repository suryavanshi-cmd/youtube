PASS

# Fact-check: fakt-60s-smart-meter

Checked 2026-12-15. Every claim was checked against the brief's sources and at least one independent source where one exists. rights_confirmed and synthetic_media_reviewed were not checked (the owner decides those).

Result: 0 wrong, 1 imprecise, so PASS. There is one recommended fix (scene ReadTip).

| # | Scene | Claim | Verdict | Evidence | Suggested Marathi fix |
|---|---|---|---|---|---|
| 1 | Hook (vo, ost, params.big) | A smart meter records usage every 15 minutes | ✅ (attributed in scene 5) | FPJ, quoting MSEDCL: consumers "can view consumption every 15 minutes" https://www.freepressjournal.in/mumbai/msedcl-clarifies-smart-meter-fears-no-prepaid-system-transparent-billing-and-15-minute-usage-tracking | None. The hook is a question, not an exaggeration. |
| 2 | OldVsNew | Old meter: a person came to note the reading, about once a month. Smart meter: reads automatically through the day | ✅ | FPJ: "automated and accurate billing" replaces manual readings (same URL as #1). MSEDCL bills monthly: https://www.mahadiscom.in/en/billing-faqs/ | None |
| 3 | VoltCurrent | Voltage is like water pressure and current like flowing water. Sensors inside measure both | ✅ (simplified) | Standard hydraulic analogy. Meters sense voltage and current (shunt/CT plus voltage divider): https://en.wikipedia.org/wiki/Electricity_meter | Optional: "वाहणारं पाणी" → "पाण्याचा प्रवाह" so it matches the OST label "प्रवाह". "दोन sensor" is a fair simplification; some single-phase meters have a second current sensor on neutral. |
| 4 | ChipMath | The chip multiplies V × I to get power, then adds it up over time to get units (kWh) | ✅ (simplified) | Energy = power integrated over time, and 1 unit = 1 kWh: https://en.wikipedia.org/wiki/Electricity_meter , https://en.wikipedia.org/wiki/Smart_meter | None |
| 5 | FifteenMin | "MSEDCL नुसार" usage is shown in 15-minute slots. Timeline 6:00/6:15/6:30/6:45 | ✅ (attributed). The times are only an illustration | FPJ / MSEDCL (URL as #1). Independent: navbharatlive (MSEDCL, Bhandup/Thane) says the app shows hourly consumption, so the 15-minute granularity comes only from MSEDCL's statement in FPJ. Attribution handles this. https://navbharatlive.com/maharashtra/mumbai/mahavitaran-smart-meter-tod-discount-electricity-bill-relief-bhandup-thane-vashi-circle-1690006.html | None. Keep "MSEDCL नुसार". |
| 6 | SendData | A communication module sends the data over a network to MSEDCL. MSEDCL owns the data | ✅ | FPJ: MSEDCL owns the meters, infrastructure and consumer data (URL as #1). https://en.wikipedia.org/wiki/Smart_meter | None |
| 7 | MythFact | MSEDCL says the meters are postpaid and billing works as before | ✅ | FPJ: "postpaid, not prepaid, and follow the existing billing system" https://www.freepressjournal.in/mumbai/msedcl-urges-consumers-to-adopt-smart-meters-citing-accuracy-rebates-and-transparency-benefits ; MSEDCL Varta May 2026 (postpaid) https://www.mahadiscom.in/wp-content/uploads/2026/05/Varta-May-2026-1.pdf ; Navbharat (installed in postpaid mode; prepaid only for consumers who opt in) https://navbharatlive.com/maharashtra/nagpur/smart-meter-confusion-postpaid-not-prepaid-meter-replacement-mandatory-nagpur-1805494.html | None. The "घरगुती मीटर postpaid" wording is accurate. |
| 8 | MythFact params | "शंका? check meter तपासणी" | ✅ (see note) | Thane: check meters for consumers who complained about high bills https://www.freepressjournal.in/amp/mumbai/thane-msedcl-steps-in-as-smart-meter-complaints-rise-check-meters-to-be-installed-for-accuracy-audits ; Navi Mumbai: independent verification on request and old/new meter comparison (URL as #1) | Optional, to avoid implying the service exists everywhere: "शंका? तक्रार करा, तपासणी मागा" |
| 9 | CroreMeters (vo, ost, counter 10000000+, sub "महाराष्ट्र • महावितरण, २०२६") | More than 1 crore consumers in the state have smart meters | ✅ (conservative) | MSEDCL Varta May 2026: "सुमारे १.४२ कोटी वीज ग्राहकांना स्मार्ट मिटर" https://www.mahadiscom.in/wp-content/uploads/2026/05/Varta-May-2026-1.pdf ; Navbharat Jun 2026: 1 crore 21 lakh replaced (URL as #7) ; Angel One Jun 2026: over 1.5 crore in Maharashtra https://www.angelone.in/news/economy/maharashtra-smart-meter-installations-cross-1-5-crore-mark | Optional, to make it more precise: "महावितरणच्या माहितीनुसार, सुमारे दीड कोटी ग्राहकांकडे smart meter बसले आहेत" (counter 14200000, ost "१.४ कोटी+ मीटर"). The current text is true. |
| 10 | ReadTip | "MSEDCL च्या app मध्ये रोजचा वापर तपासा" | ⚠️ imprecise | MSEDCL says usage is visible "through a mobile application" (hourly/daily). It doesn't say this is the main MSEDCL app. The official MSEDCL app page lists only bill, history and reading features and doesn't mention smart-meter consumption. https://www.mahadiscom.in/msedcl_mobile_app/ ; https://www.freepressjournal.in/mumbai/msedcl-urges-consumers-to-adopt-smart-meters-citing-accuracy-rebates-and-transparency-benefits | vo: "आणि smart meter च्या मोबाईल app मध्ये रोजचा वापर तपासा." spoken: "आणि स्मार्ट मीटरच्या मोबाईल ॲप मध्ये रोजचा वापर तपासा." points[1]: "मोबाईल app मध्ये रोजचा वापर" |
| 11 | ReadTip | The kWh reading on the meter display should match the reading on the bill | ✅ | 1 unit = 1 kWh. The display shows the cumulative kWh register, which is the billed reading (MSEDCL lets consumers submit their own reading: https://www.mahadiscom.in/msedcl_mobile_app/) | None |
| 12 | Title variant 3 / description | "१ कोटीहून जास्त Smart Meter" | ✅ | Same as #9 | None |

## Number consistency: voiceover vs spoken_voiceover
- १५ ↔ पंधरा (Hook, FifteenMin, Outro), ६० ↔ साठ (Outro), एक कोटीहून ↔ एक कोटीहून (CroreMeters): all match.
- Counter 10000000 = 1 crore, which matches "एक कोटीहून जास्त".
- Minor delivery issue in FifteenMin spoken text: "वापर दर — पंधरा मिनिटांच्या" adds a pause inside "दर पंधरा". Suggest "वापर — दर पंधरा मिनिटांच्या तुकड्यांत दिसतो". This doesn't affect the facts.

## Notes
- Wikipedia is used only for the general physics (V × I, kWh). The Maharashtra-specific claims rest on MSEDCL's own Varta and press statements.
- The PIB source (30 Mar 2026) has only national figures: 6.13 crore installed across India, 4.69 crore under RDSS. The script doesn't use these, so no conflict.
- The data is current as of Dec 2026. The 1.42 crore figure is from May 2026 and later reports say 1.5 crore+, so "१ कोटीहून जास्त" will stay true.

PASS
