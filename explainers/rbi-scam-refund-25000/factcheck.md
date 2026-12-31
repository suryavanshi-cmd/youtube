# Fact-check: rbi-scam-refund-25000

Checked 2026-12-15 against the final RBI Directions (Commercial Banks – Responsible Business Conduct, Third Amendment Directions 2026, RBI/2026-27/167, issued 24 Jun 2026), the RBI press releases, and independent coverage (Business Today, The Federal, Adda247).

Primary evidence:
- RBI notification: https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=13543&Mode=0
- RBI press release (final, 24 Jun 2026): https://www.rbi.org.in/Scripts/BS_PressReleaseDisplay.aspx?prid=63011
- RBI press release (draft, 6 Mar 2026): https://www.rbi.org.in/Scripts/BS_PressReleaseDisplay.aspx?prid=62340
- Business Today (7 Dec 2026): https://www.businesstoday.in/latest/trends/photo/rbis-new-fraud-rule-85-back-on-losses-up-to-rs50000-but-only-once-in-your-life-571716-2026-12-07
- The Federal: https://thefederal.com/category/personal-finance/rbi-digital-fraud-rules-2027-who-can-claim-compensation-and-who-cant-249168

Note: both PIB links in `sources` return HTTP 403 to automated fetches, so I could not check them. The 1930 "freeze" claim was checked against independent news instead.

| # | Scene / field | Claim | Verdict | Evidence | Suggested Marathi fix |
|---|---|---|---|---|---|
| 1 | Hook (vo, ost, params.big) | Up to ₹25,000 can come back after a scam | ✅ | RBI Id=13543: 85% of net loss or ₹25,000, whichever is less. The script says "मिळू शकतात", which is hedged correctly. Scene 2 follows straight away with the 1 Jan 2027 start date, so the hook is not misleading. | none |
| 2 | New rule tease (vo, timeline) | New rule from 1 Jan 2027 | ✅ | Id=13543 and prid=63011: applies to electronic banking transactions on or after 1 Jan 2027 (the draft had proposed 1 Jul 2026). | none |
| 3 | New rule tease / What to do / description | Customer must act within 5 days, counted from the transaction | ✅ | Id=13543: report to the bank **and** NCRP/1930 within 5 calendar days of the fraudulent transaction. | none |
| 4 | KYC link (vo, quote) | A fake KYC link tap is the kind of fraud that counts | ✅ | Business Today and The Federal: covers victims tricked into sharing an OTP or approving a payment. Id=13543 covers "customer negligence" cases (para 76N). This is an illustrative scenario. | none |
| 5 | Money gone (counter 20000) | ₹20,000 lost (hypothetical) | ✅ | Illustrative number. It is below ₹29,412, so the 85% band applies. | none |
| 6 | The rule (vo, ost, ring 0.85) | 85% of the loss, maximum ₹25,000 | ✅ | Id=13543: 85% of **net** loss (after recoveries), capped at ₹25,000. | Optional precision: "नियम: वसूल न झालेल्या नुकसानाच्या पंच्याऐंशी टक्के, जास्तीत जास्त पंचवीस हजार." (not required) |
| 7 | Example (bar chart 20000 → 17000) | ₹20,000 lost means ₹17,000 back | ✅ | 0.85 × 20,000 = 17,000 is correct, assuming nothing was recovered. Business Today gives the same kind of example (₹10,000 → ₹8,500). | none |
| 8 | Loss limit (vo, compare_split) | Only if the total loss is up to ₹50,000; above that the scheme does not apply | ✅ | Id=13543: gross loss up to ₹50,000. Business Today: a ₹60,000 loss is outside the scheme, and the normal dispute process applies. | none |
| 9 | Once only (vo, ost, grid) | Once in a lifetime | ✅ | Id=13543: payable "once during her / his lifetime". Joint holders can claim only once. | none |
| 10 | Once only (vo, grid "सुरुवातीला १ वर्ष") | The scheme runs for 1 year at first | ✅ | Id=13543: covers frauds up to one year from the effective date. Business Today says the same. | none |
| 11 | Once only (vo, grid "मग RBI आढावा") | After that, RBI will review it | ⚠️ | Only the **draft** press release (prid=62340, Mar 2026) says the mechanism will be reviewed based on experience. The final directions and the independent coverage say only that it runs for one year. A review is likely but is not in the final text. | voiceover: "मदत आयुष्यात एकदाच! आणि योजना सध्या फक्त एका वर्षासाठी." / spoken: "मदत आयुष्यात एकदाच! आणि योजना सध्या फक्त एका वर्षासाठी." / grid label 3: "पुढचं अजून ठरायचं" (or keep "मग RBI आढावा" with the source changed to "RBI च्या मसुद्यानुसार") |
| 12 | Bank pays fast (vo, ost, flow) | Bank must pay within 5 days of the application | ✅ | Id=13543: within 5 calendar days of receiving the customer's application. The Federal and Business Today agree. | none |
| 13 | What to do (vo, ost "२ तक्रारी", list) | Tell the bank AND complain on 1930 / cybercrime.gov.in | ✅ | Id=13543 requires both, the bank and NCRP or 1930. "तक्रार क्रमांक जपून ठेवा" is sensible advice, not a factual claim. | none |
| 14 | Call 1930 fast (vo) | Calling 1930 can get money frozen quickly; sooner is better | ✅ | The 1930/CFCFRMS flow puts holds on money in the fraudster's accounts. Mumbai police say 70–80% is recovered when fraud is reported in the first 2 hours, against 15–20% later (the420.in / ThePrint coverage). | none |
| 15 | Call 1930 fast (quote "by") | "राष्ट्रीय सायबर हेल्पलाइन" | ⚠️ | The official name is the National Cyber Crime Helpline 1930 (MHA/I4C). The current wording drops "crime" and could be read as a generic cyber-security line. | by: "— राष्ट्रीय सायबर गुन्हे हेल्पलाइन १९३०" |
| 16 | Description | 85%, max ₹25,000, loss ≤ ₹50,000, once in a lifetime, 5-day report, bank pays in 5 days, "as of Dec 2026" | ✅ | Same evidence as rows 3, 6, 8, 9 and 12. | Optional addition (see Notes): "फक्त व्यक्ती/प्रोप्रायटर ग्राहकांसाठी; १ जाने २०२७ नंतरच्या व्यवहारांनाच लागू." |
| 17 | Title | "₹25,000 पर्यंत परत मिळू शकतात | RBI चा नवा 5 दिवसांचा नियम" | ✅ | Same as rows 1 and 3. | none |
| 18 | spoken_voiceover vs voiceover numbers | 25 हजार, 1 Jan 2027, 5, 20,000, 85, 25,000, 17,000, 50,000, 1 वर्ष, 1930 | ✅ | Every spoken number matches: पंचवीस हजार, एक जानेवारी दोन हजार सत्तावीस, पाच, वीस हजार, पंच्याऐंशी, सतरा हजार, पन्नास हजार, एक वर्ष, एक नऊ तीन शून्य. "cybercrime.gov.in" is spelled out correctly. | none |
| 19 | OST digits | Devanagari digits in every `ost` | ✅ | All `ost` lines use Devanagari digits (२५,०००, ५, ८५%, १७,०००, ५०,०००, १९३०). | none |

## Notes (not counted as errors, worth considering)
- **Who is left out:** The Federal reports that Small Finance Banks, Payments Banks, RRBs and Local Area Banks are excluded. The scheme covers only individuals and sole proprietors. The voiceover says "बँकेला" generally. Consider adding a line to the description: "सर्व बँकांना लागू नाही — स्मॉल फायनान्स, पेमेंट्स बँक, ग्रामीण बँका वगळल्या आहेत (स्रोत पाहा)." Check this against the other six RBI Amendment Directions before publishing.
- **Bank's own check:** Payment also needs the bank to accept that the loss is genuine ("bona fide"), so "मिळू शकतात" is the right modal verb. Do not change it to "मिळतील".
- **Source quality:** The two PIB URLs were not reachable for checking. Consider adding an MHA/I4C 1930 page or a news link that supports the freeze/golden-hour claim.

**Verdict: PASS** (0 ❌, 2 ⚠️: row 11 "मग RBI आढावा" rests only on the draft, and row 15 is the helpline name.)
