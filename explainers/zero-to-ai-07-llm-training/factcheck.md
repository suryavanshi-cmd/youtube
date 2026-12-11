# Fact-check: zero-to-ai-07-llm-training (re-check)

**Verdict: PASS** (0 ❌, 2 ⚠️). Re-checked 2026-12-11 after the brief was edited. All 6 earlier findings are fixed. There are 2 new minor ⚠️ items (below), and fixing them is recommended. The brief still has no `spoken_voiceover` field, so a number mismatch between the two cannot happen.

## Earlier findings

| # | Earlier finding | Now in brief | Verdict |
|---|---|---|---|
| 1 | ❌ Hook: "no teacher taught ChatGPT" | "चॅटजीपीटीचं बहुतेक शिक्षण कोणत्याही शिक्षकाशिवाय झालं." Pre-training is self-supervised and uses most of the compute, so "most of it" is true. | ✅ fixed |
| 2 | ⚠️ Hook: "अब्जावधी वेळा" was too low | Now "लाखो कोटी वेळा". See new item N1. | ✅ fixed (new ⚠️ N1) |
| 8 | ⚠️ Clean: ads (जाहिराती) | Now "मेनू, सूचना असा कचरा", which matches the Llama 3 paper (navigation menus, cookie warnings, boilerplate) | ✅ fixed |
| 13 | ❌ Loss: "कोट्यवधी पावलं" | Now "लाखो पावलांनंतर". Llama 3 405B took about 1.2M steps, which is about 12 लाख: https://ar5iv.labs.arxiv.org/html/2407.21783 | ✅ fixed |
| 14 | ❌ Recap: "कोट्यवधी वेळा" | Now "लाखो वेळा, हजारो जीपीयूवर" | ✅ fixed |
| 16 | ⚠️ Math: "हजारो वर्षं" | Now "लाखो वर्षंसुद्धा पुरणार नाहीत". See new item N2. | ✅ fixed (new ⚠️ N2) |
| 19 | ⚠️ GPU counter "16,000+" | The `suffix` is removed. The counter shows 16,000, which matches "up to 16K H100" and the VO "सोळा हजारपर्यंत" | ✅ fixed |

Unchanged claims that were ✅ before are still ✅: next-token game, data sources, dedup and cleaning, 15T tokens = १५ लाख कोटी (Llama 3, Meta 2024), loss and backprop, billions of weights, GPU cores, 16K H100 for 405B, weeks to months, the 3 training stages, base vs chat, LoRA. New hook OST "ChatGPT कसं शिकलं?" is a question and makes no claim, so ✅.

## New items

| # | Scene | Claim | Verdict | Evidence | Suggested Marathi fix |
|---|---|---|---|---|---|
| N1 | Hook (VO) | ChatGPT played the game "लाखो कोटी वेळा" (at least 10^12 times) | ⚠️ cannot be checked for ChatGPT | OpenAI has not published token counts for GPT-3.5 or GPT-4. The only official OpenAI figure is GPT-3 with 300B tokens (= 30,000 कोटी), which is below "लाखो कोटी": https://ar5iv.labs.arxiv.org/html/2005.14165. The figure is true for Llama 3 (15T), but the hook names ChatGPT. | "…त्याने फक्त एकच खेळ खेळला, पण शेकडो अब्ज वेळा." (backed by the GPT-3 figure). Or: "आजची मोठी मॉडेल्स हा खेळ लाखो कोटी वेळा खेळतात." |
| N2 | Math (VO) | "प्रत्येक पावलात… हे काम एकेक करत बसलं तर लाखो वर्षंसुद्धा पुरणार नाहीत" | ⚠️ unclear what "हे काम" refers to | For the whole run: 3.8×10^25 FLOPs at about 10^9 per second is hundreds of millions of years, so true. For one step: about 6 × 405B × 16M tokens ≈ 4×10^19 FLOPs, which is about 1,200 years, so not lakhs. The sentence comes right after "प्रत्येक पावलात", so viewers may read it as one step. | "संपूर्ण ट्रेनिंग एकेक गुणाकार करत केलं तर लाखो वर्षंसुद्धा पुरणार नाहीत." |

Notes: no claim relies only on Wikipedia. The Marathi terms (लॉस, टोकन, वजनं, प्री-ट्रेनिंग, फाइन-ट्यूनिंग) are correct. The `ost` lines use Devanagari digits.

**PASS**: 0 ❌, 2 ⚠️ (N1 ChatGPT token count is unpublished, N2 "हे काम" is unclear). Fixing both before the final render is recommended.

Follow-up (orchestrator): N1 and N2 applied verbatim from the suggested fixes above.
