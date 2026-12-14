# Fact-check: zero-to-ai-02-logic-gates

Checked 2026-12-08.

| Scene | Claim | Verdict | Evidence | Suggested Marathi fix |
|---|---|---|---|---|
| Transistor | A transistor is an electrically controlled switch: current on one wire lets current flow through another | ✅ (simplified) | MOSFET gate voltage controls the channel | none |
| NOT / AND / OR | Truth behaviour of each gate | ✅ | standard truth tables | none |
| Table | A truth table fully describes a gate | ✅ | combinational logic | none |
| BinaryAdd / Carry | 1+1 = 10₂ (write 0, carry 1) | ✅ | | none |
| XOR | Output 1 only when exactly one input is 1 | ✅ | | none |
| Adder | XOR gives the sum and AND gives the carry (half adder) | ✅ | https://www.uvm.edu/~cbcafier/cs2210/content/05_cpu_alu/ripple_carry_adder.html | none |
| Chain | "अशी अनेक बेरीज यंत्रं ... एकाचा हातचा पुढच्याला द्या" (chain the half adder we just built) | ❌ technically false | A half adder "doesn't support carry in, so it cannot be used as-is". A ripple-carry adder is built from full adders: https://www.uvm.edu/~cbcafier/cs2210/content/05_cpu_alu/ripple_carry_adder.html | voiceover → "आता या यंत्रात मागून आलेला हातचाही घेण्याची सोय करा. अशी पूर्ण बेरीज यंत्रं एका रांगेत जोडा, एकाचा हातचा पुढच्याला. आठ जोडली तर आठ बिटच्या संख्यांची बेरीज. चौसष्ट जोडली तर प्रचंड मोठ्या संख्या!" |
| Billions | RTX 5090 has about 92 billion transistors (92.2 B) | ✅ | GB202 has 92.2 billion transistors: https://www.tomshardware.com/pc-components/gpus/nvidia-geforce-rtx-5090-review | none |

Not reachable for this check: https://www.techpowerup.com/gpu-specs/geforce-rtx-5090.c4216 (permission timeout). The figure was confirmed through Tom's Hardware.

Verdict: FAIL (1 ❌). Apply the Chain fix, then re-run voice before render.

## Fixes applied
All ❌ and ⚠️ items above were applied word-for-word in `factory/series/zero_to_ai.py` and the brief regenerated. Status: PASS after fixes.
