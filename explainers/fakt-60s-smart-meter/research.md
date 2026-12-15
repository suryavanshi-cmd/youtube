# Research: Maharashtra smart meters (MSEDCL / Mahavitaran), how they work

id: fakt-60s-smart-meter · channel: fakt_60_seconds · facts checked 2026-12-15 (all pages opened that day via fetch;
mahadiscom.in PDF read through a fetch tool, direct download blocked by network policy).

## Core story (beats)
1. Hook: your new smart meter keeps a 15-minute account of your power use.
2. Old way: a person came monthly to note the reading; now the meter records by itself, all day.
3. Inside: two sensing paths measure voltage (pressure, like water pressure in a tap) and current (flow).
4. A chip (ADC + DSP) multiplies them into power and adds it up over time into units (kWh).
5. Usage is visible in 15-minute blocks (per MSEDCL, June 2026).
6. A communication module sends the data over a network to the utility's head-end system / server.
7. Myth vs fact: "prepaid, power cut when recharge ends" vs MSEDCL: these meters are postpaid, same billing system;
   check meters installed alongside some smart meters to verify accuracy.
8. Wow number: more than 1 crore consumers in Maharashtra have smart meters (MSEDCL figures 1.21 to 1.42 crore, see table).
9. Tip: compare the kWh number on the meter display with the bill reading; check usage in MSEDCL's app.

## Facts table
| # | Claim | Number / date | Source (https, opened) | Confidence |
|---|---|---|---|---|
| 1 | MSEDCL newsletter: about 1.42 crore consumers in the state have smart meters; MD Lokesh Chandra stressed these meters are **postpaid** | ~1.42 crore; newsletter "Vidyut Varta", May 2026 upload, item undated | https://www.mahadiscom.in/wp-content/uploads/2026/05/Varta-May-2026-1.pdf | med (primary, but undated item) |
| 2 | Government statement in court (Nagpur report): 1.21 crore meters replaced of a 2.44 crore target; meters run postpaid, prepaid only if the consumer opts; 15 days' notice before any disconnection | 18 Jun 2026 | https://navbharatlive.com/maharashtra/nagpur/smart-meter-confusion-postpaid-not-prepaid-meter-replacement-mandatory-nagpur-1805494.html | med |
| 3 | Press reports: Maharashtra crossed 1.5 crore smart meters ("nearly half" of meters identified). No official source named; text says MSEDCL "with BEST, Adani, Tata Power", so may include other utilities | 22 Jun 2026 / 25 Jun 2026 | https://www.angelone.in/news/Economy/maharashtra-smart-meter-installations-cross-1-5-crore-mark , https://www.constructionworld.in/policy-updates-and-economic-news/maharashtra-crosses-15-million-smart-meter-installations/93427 | low (unsourced) |
| 4 | Maharashtra 87.57 lakh smart meters as of 10 Feb 2026, 1st in India (MSEDCL 85.85 lakh); meters free of cost; MSEDCL urged consumers to use the official app to track hourly usage | 10 Feb 2026 | https://www.nagpurtoday.in/maharashtra-tops-india-in-smart-meter-rollout/ | high (for that date) |
| 5 | MSEDCL: smart meters are postpaid, not prepaid, follow existing billing; installation free; usage trackable hourly/daily/monthly in a mobile app; ToD rebate 80 paise to Re 1/unit for 9 am-5 pm use (domestic, from 1 Jul 2025, phased) | 10 Feb 2026 | https://www.freepressjournal.in/mumbai/msedcl-urges-consumers-to-adopt-smart-meters-citing-accuracy-rebates-and-transparency-benefits | high |
| 6 | MSEDCL (Navi Mumbai): no prepaid system; consumption can be viewed **every 15 minutes**; automated billing; MSEDCL owns meters and data | 17 Jun 2026 | https://www.freepressjournal.in/mumbai/msedcl-clarifies-smart-meter-fears-no-prepaid-system-transparent-billing-and-15-minute-usage-tracking | high |
| 7 | MSEDCL Thane: old meters installed as "check meters" next to 20-25% of new smart meters, readings compared over 2-3 months; chief engineer: both record usage identically | 31 Jul 2026 | https://www.freepressjournal.in/amp/mumbai/thane-msedcl-steps-in-as-smart-meter-complaints-rise-check-meters-to-be-installed-for-accuracy-audits | high |
| 8 | Ministry of Power (RDSS): 20.33 crore smart meters sanctioned; 4.69 crore installed under RDSS; 6.13 crore across all schemes. Prepaid prioritised for govt, commercial, industrial, high-load consumers first; check meters to build confidence | 30 Mar 2026 | https://pib.gov.in/PressReleasePage.aspx?PRID=2246897 | high |
| 9 | India: about 7.9 crore smart meters by Nov 2026 vs 19.79 crore sanctioned by Mar 2028 (CEEW-Prayas study) | 3 Dec 2026 | https://www.ceew.in/sites/default/files/ceew-smart-meters-study-press-release-3dec26.pdf | high |
| 10 | Electronic meters measure instantaneous voltage and current, digitise them (ADC) and a DSP calculates metering parameters; display on LCD | general | https://en.wikipedia.org/wiki/Electricity_meter | high |
| 11 | Smart meters do two-way communication with a central system; links include cellular, RF mesh, PLC etc. | general | https://en.wikipedia.org/wiki/Smart_meter | high |
| 12 | Meter readings sent by GPRS to a Head End System; app shows consumption pattern (NDMC example of AMI) | general | https://www.ndmc.gov.in/departments/Departments/Commercial/Advanced_Metering_Infrastructure_Solution.pdf | high |

### Installed-number reconciliation (the "1.5 crore" hint)
- 1.5 crore = press reports (June 2026), Maharashtra-level, no official source named, may include BEST/Adani/Tata. **Do not say 1.5 crore.**
- MSEDCL's own newsletter: ~1.42 crore; govt statement in court (18 Jun 2026): 1.21 crore. India-wide (not Maharashtra): ~7.9 crore (Nov 2026).
- Script says only "एक कोटीहून जास्त" (more than 1 crore), attributed to Mahavitaran. All sources support that.

## Hook angles (Marathi, <= 12 words)
1. तुमचा smart meter दर १५ मिनिटांनी काय लिहून ठेवतो? (question) ← used
2. Smart meter म्हणजे prepaid? महावितरण काय म्हणतं ते ऐका. (contradiction)
3. महाराष्ट्रात एक कोटीहून जास्त smart meter, आत नेमकं काय आहे? (number)

## Visual ideas
hook_burst (meter + clock icons) · compare_split old vs smart · icon_grid voltage/current as water pressure/flow ·
flow_chain sensors → chip → power → units · timeline of 15-minute blocks · flow_chain meter → module → network → MSEDCL ·
compare_split myth vs fact · counter_stat 1 crore+ · list_reveal tips · outro_cta.

## Misconceptions
- "Smart meter = prepaid, light cuts when balance ends." MSEDCL: residential smart meters are postpaid (Feb, May, Jun 2026); prepaid optional.
- "Smart meter runs faster / bills more." MSEDCL chief engineer: same recording as old meters; check meters being installed to compare (Jul 2026). (Independent tests not found: don't claim "proven".)
- "It records live, second by second, sends everything instantly." Verified only: usage visible in 15-minute blocks; exact transmission schedule not verified.
- "1.5 crore smart meters" is not an official MSEDCL figure.

## Do not say
- "1.5 कोटी" or any exact Maharashtra count (sources conflict: 1.21 / 1.42 / 1.5 crore).
- Exact ToD discount figure (sources say 80 p, up to 85 p, 80 p-Re 1 phased).
- Which network MSEDCL meters use (RF mesh vs cellular vs NB-IoT): not verified for MSEDCL. Say just "network".
- Exact app name (several vendor apps, e.g. "Mahavitaran Smart" by Genus; not confirmed as official). Say "MSEDCL चं app".
- Cost per meter / tariff hike claims (activist estimates, contested).
- That consumers can refuse the meter, or that it is mandatory (legal claim; political). Leave out.
- Anything about political parties, Adani, or the CM.

## Retention triggers
- Personal stakes: every MSEDCL bill payer; knowing the meter is postpaid removes fear; daytime (9-5) use earns a rebate.
- OST triggers: "दर १५ मिनिटं!", "Prepaid? नाही!", "१ कोटी+ मीटर".
- Re-hooks: ~25% "आत दोन sensor"; ~55% "पण मग भीती कसली?"; ~80% "१ कोटीहून जास्त".
- Long-form: full AMI chain (meter → RF/cellular → HES → MDM → bill), ToD tariff maths, prepaid pros/cons, check-meter results.
