PASS

# Fact-check: fakt-60s-gold-purity

Checked 2026-12-15 against the brief's sources plus independent sources. Rights/synthetic-media flags ignored (owner decides).

Summary: 0 ❌, 2 ⚠️ (both minor wording precision), rest ✅. Numbers in `spoken_voiceover` match `voiceover` in every scene (२०२६ = दोन हजार सव्वीस, १ = एक, 10K/18K = दहा/अठरा कॅरेट, 916 = नऊशे सोळा, ९१.६ = एक्याण्णव पूर्णांक सहा, ६० = साठ).

| # | Scene / field | Claim | Verdict | Evidence | Suggested Marathi fix |
|---|---|---|---|---|---|
| 1 | Hook vo/ost/params | XRF checks gold purity without cutting, in a few seconds | ✅ | https://documents.thermofisher.com/TFS-Assets/CAD/Reference-Materials/XRF-in-Jewelry-Verification.pdf ("non-destructive", "typically within a few seconds"); https://ims.evidentscientific.com/en/insights/faqs-about-testing-jewelry-with-benchtop-xrf-analyzers | none (the plating caveat in scene 7 keeps it honest) |
| 2 | TrendNo1 vo/ost/params | "Gold rate today" was India's #1 trending search on Google in 2026 (Year in Search) | ✅ | https://www.deccanherald.com/technology/google-year-in-search-2026-gold-rate-ipl-claude-ai-trends-in-india-4248017 (list "1) Gold rate today, 2) Indian Premier League"); https://ppc.land/gold-price-checks-outrank-the-ipl-in-indias-2026-google-searches/ ; independent: https://gadgets.beebom.com/news/india-year-in-search-2026 | none. Note: the fetched copy of the Google blog post only says "Checking gold and silver rates" and has no ranked list. The #1 rank comes from press coverage of Google's list. The wording says "trending", not "most searched", which is correct. Keep it that way. |
| 3 | WhichPure | Jewellers use an XRF machine | ✅ | https://ims.evidentscientific.com/en/insights/faqs-about-testing-jewelry-with-benchtop-xrf-analyzers (benchtop XRF for jewellery) | none |
| 4 | XrayGlow | The machine shines X-rays on the piece. Atoms emit their own X-rays back (fluorescence). | ✅ | https://www.lbma.org.uk/wonders-of-gold/items/a-handheld-xrf-scanner ; Thermo PDF above | none |
| 5 | Fingerprint | Each metal has its own distinct signal ("आवाज"), and the machine identifies gold from it. Au/Ag/Cu labels. | ✅ | Thermo PDF: secondary X-rays are "a 'fingerprint' for the element" | none (the analogy is fine) |
| 6 | NoCut vo/params | Fire assay melts a sample, takes time and is the most accurate. XRF leaves the piece intact, answers in seconds and runs in the shop. | ✅ | https://en.wikipedia.org/wiki/Fire_assay ("completely destructive", "the accepted standard"); independent: https://www.xau.ca/blogs/blog/xrf-testing-vs-fire-assay-what-s-the-difference ("oldest and most accurate", "sample is consumed", "hours to days") | none |
| 7 | PlatingTwist vo | XRF reads only the top layer | ✅ | https://www.lbma.org.uk/wonders-of-gold/items/a-handheld-xrf-scanner (measures the outermost surface layer only); xau.ca ("can be affected by plating") | none |
| 8 | PlatingTwist vo + bar_chart (10 vs 18, unit K) | Per GIA, a plated 10K piece can read like 18K | ✅ | https://www.gia.edu/gems-gemology/summer-2025-lab-notes-gold-plated-gold (Fig. 2: submitted as 18K; surface XRF 18K, base layer 10K) | none. Attribution to GIA is correct. "दिसू शकतो" is the right hedge. |
| 9 | ThreeMarks vo/ost/params | The hallmark has 3 marks: BIS logo, purity, HUID | ✅ | https://www.bis.gov.in/hallmarking-overview/hallmarking-faqs/hallmarking-faq/?lang=en ; https://pib.gov.in/PressReleasePage.aspx?PRID=1904262 (3 marks since 1 July 2021) | none |
| 10 | ThreeMarks vo/params + description | "सहा अक्षरांचा HUID कोड" / "HUID: ६ अक्षरी कोड" | ⚠️ | BIS FAQ and PIB 1904262: HUID is a "six-digit **alphanumeric**" code. In Marathi "अक्षर" usually means a letter, so viewers may expect letters only, but the code mixes digits and letters. | vo: "…आणि सहा अंक-अक्षरांचा HUID कोड." / spoken: "…आणि सहा अंक-अक्षरांचा एच-यू-आय-डी कोड." / params: "HUID: ६ अंक-अक्षरी कोड" / description: "६ अंक-अक्षरी HUID" |
| 11 | ThreeMarks vo/params | The purity mark is presented as "22K916" | ⚠️ | BIS FAQ: the mark is the "purity of the article in caratage as well as fineness". 22K916 applies only to 22-carat pieces; 18K shows 18K750, 14K shows 14K585, and so on. As scripted it sounds like every hallmark reads 22K916. | vo: "म्हणून hallmark बघा: BIS लोगो, शुद्धता — उदा. 22K916, आणि …" / spoken: "…बी-आय-एस लोगो, शुद्धता — उदाहरणार्थ बावीस के नऊशे सोळा, आणि …" / params: "शुद्धता (उदा. 22K916)" |
| 12 | Fineness916 vo/ost/params | 916 = 916 parts gold per 1000 = 91.6% (22K) | ✅ | BIS FAQ (fineness in parts per thousand); https://www.adityabirlacapital.com/abc-of-money/what-is-916-gold | none |
| 13 | BisCare vo/params | "Verify HUID" in the BIS CARE app shows the jeweller, the purity and the hallmarking centre | ✅ | https://pib.gov.in/PressReleasePage.aspx?PRID=1904262 (shows jeweller name and registration no., purity, article type and the hallmarking centre); https://www.bis.gov.in/hallmarking-overview/consumer-protection/?lang=en | none |
| 14 | Description | If purity is below the hallmark, BIS gives compensation of twice the difference plus testing charges | ✅ | https://www.bis.gov.in/hallmarking-overview/consumer-protection/?lang=en ("two times the amount of difference … plus testing charges") | none |
| 15 | Title variants | "Hallmark च्या ३ खुणा", "X-ray ने सोनं कसं तपासतात" | ✅ | as in rows 4 and 9 | none |
| 16 | Outro | "सोनं न कापता, सेकंदात तपासणी" | ✅ | as in row 1 | none |

## Notes
- No hook exaggeration: the "seconds, without cutting" promise is real, and scene 7 adds the honest caveat (surface only, can be fooled by plating).
- Fire assay "most accurate" is not Wikipedia-only. xau.ca supports it independently.
- Sources are https and fit the claims. Suggestion: add a Beebom or Business Today link for the #1 trend claim, because the Google blog post itself has no ranked list in the fetched copy.

PASS
