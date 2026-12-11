# Research: शून्य ते AI भाग ७ — LLM training

Audience: 11th/12th and college students. Follows भाग ६ (next-token game, tokens, attention) and leads to भाग ८ (LoRA).

## Facts used (with sources)
- Pre-training objective is next-token prediction over large text corpora; loss is cross-entropy between the predicted
  distribution and the true next token. https://arxiv.org/abs/2005.14165 , https://en.wikipedia.org/wiki/Cross-entropy ,
  https://en.wikipedia.org/wiki/Large_language_model
- Training data: web pages, books, Wikipedia, code; deduplicated and quality-filtered before tokenization.
  https://arxiv.org/abs/2407.21783 (Llama 3 data section), https://arxiv.org/abs/2005.14165 (GPT-3 data mix)
- Llama 3 pre-trained on over 15 trillion tokens (Meta). https://ai.meta.com/blog/meta-llama-3/ , https://arxiv.org/abs/2407.21783
  15 trillion = 15 × 10^12 = १५ लाख कोटी.
- Llama 3 405B trained on up to 16K H100 GPUs. https://arxiv.org/abs/2407.21783
- Post-training: supervised fine-tuning on human-written demonstrations, then learning from human preference
  feedback (RLHF in InstructGPT). A base model may continue a prompt (e.g. with more questions) instead of answering.
  https://arxiv.org/abs/2203.02155

## Hook angles
1. "ChatGPT ला कोणत्याही शिक्षकाने शिकवलं नाही" (used)
2. "१५ लाख कोटी शब्दांचे तुकडे वाचून शिकलं"
3. "हजारो GPU, महिने, एकच खेळ"
