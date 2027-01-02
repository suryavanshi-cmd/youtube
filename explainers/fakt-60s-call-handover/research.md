# Research: फोन कॉल चालू असताना tower कसा बदलतो? (call handover)

id: fakt-60s-call-handover · channel: fakt_60_seconds · checked: 2026-12-15

## Core story (beats)
1. Hook: धावत्या लोकलमध्ये फोन tower बदलतो, तरी कॉल कट होत नाही — कसं?
2. Cells: शहर छोट्या भागांत (cells) वाटलेलं; प्रत्येक cell ला एक base station / tower.
3. Measure: कॉल चालू असताना फोन शेजारच्या cells चा signal मोजून network ला measurement report पाठवतो.
4. Decide: शेजारचा cell ठराविक फरकाने, ठराविक वेळ जास्त strong राहिला (LTE A3 event) की network handover ठरवतो.
5. Analogy: रिले शर्यतीतला बॅटन.
6. Wow: switch फक्त काही दहा मिलिसेकंदांचा (सेकंदाच्या दहाव्या भागापेक्षा कमी).
7. Break vs make: 4G (LTE) handover "break before make"; 5G Release 16 मध्ये dual active protocol stack ने "0 ms" शक्य (vendor claim).
8. Drops: बोगदे, डोंगर, metal डबा signal अडवतात; वेग जास्त तर signal झपाट्याने बदलतो.
9. India: TRAI ने मुंबई drive test मध्ये CSMT–खोपोली 115 km लोकल मार्गही तपासला.
10. Tip + outro.

## Facts table
| # | Claim | Number / date | Source (opened) | Conf. |
|---|---|---|---|---|
| 1 | Coverage area is divided into cells, each served by at least one fixed transceiver (base station); handover keeps the call going as the phone moves between cells | — | https://en.wikipedia.org/wiki/Cellular_network | high |
| 2 | LTE handover is network-controlled and UE-assisted: phone sends Measurement Reports; source cell sends Handover Request to target, target does admission control, then Handover Command | — | https://vbn.aau.dk/ws/files/232547880/Mobility_Performance_in_Slow_and_High_Speed_LTE_Real_Scenarios.pdf (Giménez et al., IEEE VTC Spring 2016) | high |
| 3 | In that live LTE network the A3 event (neighbour RSRP better than serving) used 2 dB offset/hysteresis and time-to-trigger 320, 1024 or 1280 ms | 2 dB; 320–1280 ms | same AAU paper | high (one network) |
| 4 | LTE uses "break before make"; measured data interruption avg 24.5–28.9 ms (city, 80 km/h, 100 km/h drives); ~5% city handovers > 55 ms | 24–29 ms | same AAU paper | high |
| 5 | Legacy L3 handover interruption 50–90 ms in a well-tuned network (Ericsson, 22 Apr 2025); L1/L2 triggered mobility ~20 ms | 50–90 ms | https://www.ericsson.com/en/reports-and-papers/ericsson-technology-review/articles/reducing-handover-interruption-l1l2-triggered-mobility | high (vendor) |
| 6 | Hard handover = break-before-make (source released, then target engaged); soft = make-before-break (both in parallel), used by CDMA-based 2G/3G | — | https://en.wikipedia.org/wiki/Handover | high |
| 7 | 3GPP Rel-16: "0ms handover enabled by dual active protocol stack with concurrent source/target cell transmissions/reception"; beneficial for trains | 0 ms; Rel-16 (2020) | https://www.qualcomm.com/content/dam/qcomm-martech/dm-assets/documents/propelling_5g_forward_-_a_closer_look_at_r16.pdf | med (vendor, deployment unknown) |
| 8 | Ericsson: DAPS was difficult to implement and had significant limitations | — | Ericsson LTM article (fact 5 URL) | med |
| 9 | Conditional handover (Rel-16): ~40% fewer mobility failures at ~50 km/h in one scenario | 40% | https://www.ericsson.com/en/blog/2020/5/the-key-to-mobility-robustness-5g-networks | med (vendor, one scenario) |
| 10 | Signal drops on trains: tunnels, mountains, buildings block line of sight; metal train bodies block signal; faster train = faster signal change = more lost connections (IKERLAN expert, 12 Apr 2022) | — | https://cordis.europa.eu/article/id/436158-why-does-my-mobile-signal-drop-when-i-m-on-a-train | high |
| 11 | TRAI Independent Drive Test, Mumbai, 3–7 Nov 2025: 320.2 km incl. 115 km local railway drive CSMT → Khopoli | 115 km | https://trai.gov.in/sites/default/files/2026-01/PR_No.06of2026.pdf | high |
| 12 | UK DfT-commissioned study (2022) on 2G/3G/4G/mmWave propagation loss inside rail tunnels, measured in 3 tunnels | — | https://www.gov.uk/government/publications/rail-tunnel-signal-propagation-and-wireless-connectivity-options | med (summary page only) |

## Hook angles
1. "धावत्या लोकलमध्ये फोन tower बदलतो — तरी कॉल कट का होत नाही?"
2. "तुमचा कॉल एका सेकंदाच्या दहाव्या भागात दुसऱ्या tower वर उडी मारतो!"
3. "बोगदा आला की कॉल कट — tower ची चूक नाही!"

## Viral / retention
- Personal stakes: every commuter on local / expressway loses calls in tunnels; knowing why + simple tip.
- OST triggers: "Tower बदलला!", "०.१ सेकंदात", "बोगदा = कॉल कट".
- Re-hooks: ~25% "फोन सतत मोजत असतो"; ~55% "किती वेगात? —"; ~80% "मग कॉल कट का होतो?"
- Long-form: cells, frequency reuse, A3/TTT tuning, ping-pong, DAPS/CHO/LTM, tunnel leaky feeder, TRAI drive-test metrics.

## Misconceptions
- "Tower फोनला पकडतो" — actually phone measures, network decides (UE-assisted, network-controlled).
- "Handover म्हणजे कॉल पुन्हा लागतो" — no re-dial; same call continues.
- "4G मध्ये दोन towers एकाच वेळी" — no, LTE is break-before-make (tiny gap).
- "कॉल ड्रॉप = नेहमी tower कमी" — often blockage (tunnel/ghat/metal) or timing at high speed.

## Do not say (not verified)
- Any exact "handovers per minute/km" for Mumbai local or Expressway (only derived estimates from a Danish drive test).
- How often the phone measures neighbours (exact ms period) — say "सतत".
- That 5G DAPS / 0 ms handover is deployed by Indian operators.
- Exact number of tunnels on Pune–Mumbai Expressway / Missing Link, or local train top speeds.
- Operator-wise TRAI call drop figures (avoid brand comparison).
- Blink duration comparisons.
