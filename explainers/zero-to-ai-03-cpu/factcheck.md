# Fact-check: zero-to-ai-03-cpu

Checked 2026-12-08.

| Scene | Claim | Verdict | Evidence | Suggested Marathi fix |
|---|---|---|---|---|
| Clerk / Program | A program is a list of small instructions that the CPU follows in order | ✅ (simplified) | instruction cycle | none |
| Numbers | Instructions are binary codes; `00000011` is labelled "उदा." | ✅ | it is marked as an example (0x03 is in fact an x86 ADD opcode) | none |
| Cycle | fetch → decode → execute → store/write-back | ✅ | classic instruction cycle | none |
| ALU | The addition happens in the ALU, which is built from gates and adders | ✅ | | none |
| Clock | 5 GHz = 500 crore ticks per second | ✅ | 5×10⁹ = 500 कोटी; current desktop CPUs boost to 5–6 GHz | none |
| Memory | RAM is slower and "farther", so the CPU waits | ✅ | memory latency | none |
| Cache | With the cache "कपाटापर्यंत जायची गरजच नाही" | ⚠️ absolute | Cache misses still go to RAM | voiceover → "...नेहमी लागणारं सामान हाताशी ठेवलं, की बहुतेक वेळा कपाटापर्यंत जावं लागत नाही. जसं स्वयंपाकात मीठ-मसाल्याचा डबा जवळच." |
| Cores | 8 cores = 8 workers running in parallel | ✅ | | (style only: the ost "अनेक आचारी" mixes analogies with the voiceover's कारकून; optional ost → "अनेक कोअर्स = अनेक कारकून") |
| Strength | The CPU is weaker at massively parallel identical math such as AI workloads | ✅ | | none |

Verdict: PASS (0 ❌, 1 ⚠️).

## Fixes applied
All ❌ and ⚠️ items above were applied word-for-word in `factory/series/zero_to_ai.py` and the brief regenerated. Status: PASS after fixes.
