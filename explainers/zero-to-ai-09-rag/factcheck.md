# Fact-check: zero-to-ai-09-rag

Checked: 2026-12-10. Scope: `voiceover`, `ost`, visual `params`, title and description in `brief.json`.
There is no `spoken_voiceover` field, so there are no number mismatches between it and `voiceover` to check.

Sources opened:
- [S1] Lewis et al., "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks", arXiv 2005.11401 (v1 22 May 2020, NeurIPS 2020): https://arxiv.org/abs/2005.11401
- [S2] Pinecone, "Retrieval-Augmented Generation": https://www.pinecone.io/learn/retrieval-augmented-generation/
- [S3] OpenAI embeddings guide. The brief's URL now returns a 301 redirect to https://developers.openai.com/api/docs/guides/embeddings
- [S4] Independent: AWS, "What is RAG": https://aws.amazon.com/what-is/retrieval-augmented-generation/

| # | Scene | Claim | Verdict | Evidence | Suggested Marathi fix |
|---|-------|-------|---------|----------|-----------------------|
| 1 | Hook (VO) | "चॅटजीपीटीला तुमच्या कंपनीची रजेची पॉलिसी माहीत नाही." | ✅ | S2: public models don't have a company's internal policies because that data was never in training. Note: if you upload a file to ChatGPT or connect a data source, it uses retrieval, which is RAG itself. The hook still holds. | — |
| 2 | Hook (VO) | "उत्तर आहे — रॅग!" | ✅ (simplified) | S2, S4: RAG is the standard low-cost way to add private data without retraining. Fine-tuning and long context are alternatives, but "an answer" is fair for a Short. | — |
| 3 | Problem (VO) | "एलएलएमचं ज्ञान ट्रेनिंगच्या दिवशी थांबतं." | ⚠️ imprecise | S4: the training data is static, so knowledge stops at a certain date (the knowledge cutoff). That cutoff is the date of the data, which usually comes months before the training run or the release. "The day of training" is technically wrong. The description says "training च्या तारखेला" too. | VO: "एलएलएमचं ज्ञान त्याच्या ट्रेनिंग डेटाच्या शेवटच्या तारखेला थांबतं." Description: "LLM चं ज्ञान training data च्या cut-off तारखेला थांबतं" |
| 4 | Problem (VO) | "माहीत नसलं, तरी कधी कधी आत्मविश्वासाने चुकीचं उत्तर देतं." (Hallucination) | ✅ | S2: "confident but inaccurate" output. "कधी कधी" hedges it correctly. | — |
| 5 | Problem (params) | LLM alone: old knowledge, doesn't know private data, hallucination. LLM + RAG: fresh information, your documents, answer with source | ✅ | S2, S4 | — |
| 6 | Idea (VO/ost) | RAG = रिट्रिव्हल ऑगमेंटेड जनरेशन. First find the information, then answer. Like an open-book exam | ✅ | S1 (name and method: retriever plus generator). The open-book analogy is common. | — |
| 7 | Idea (params) | `by: "— Retrieval-Augmented Generation"` | ✅ | It names a term, not a person, so this is not a misattributed quote. | — |
| 8 | Chunk | Split documents into small pieces called chunks | ✅ | S2: documents are split into smaller chunks | — |
| 9 | Embed (VO) | An embedding is "अर्थाचे आकडे". Pieces with similar meaning sit close together on the map | ✅ | S3: an embedding is a vector of floats, and a shorter distance means more related. S2: a numerical representation of meaning | — |
| 10 | Embed (params) | रजा, सुट्टी and Leave sit close together, as do पगार, बोनस and Salary | ✅ (illustrative) | A multilingual embedding model places these together. The 2-D map is a schematic, not real coordinates. | — |
| 11 | Search (VO) | Store the vectors in a vector database. The question is also embedded, and the nearest chunks are found | ✅ | S2, S4: the query becomes a vector and is matched against the vector DB. S3: ranking by cosine similarity | — |
| 12 | Search (params) | "Top 3 Chunks" | ✅ (illustrative) | top-k is a configurable setting, and 3 is a typical example value. | — |
| 13 | Prompt (VO/params) | Add the chunks and the question to the prompt, with "answer only from this information". The answer comes with its source. "वर्षाला 24 रजा" → "२४ रजा [Chunk 2]" | ✅ | S2: the context and question are combined, with the instruction "Keep your answer grounded in the facts of the CONTEXT". The leave count is a made-up example and stays consistent (24 = २४). | Optional: write the prompt line as "वर्षाला २४ रजा…" so the digits match the output line. |
| 14 | Benefits (VO) | "मॉडेल पुन्हा ट्रेन न करता नवी माहिती." | ✅ | S4: adds knowledge "without retraining the model". S2 agrees | — |
| 15 | Benefits (VO/params) | "डॉक्युमेंट बदलला, की उत्तर बदललं." / "Docs अपडेट = उत्तर अपडेट" | ⚠️ imprecise | S4: the documents **and their embeddings** have to be updated, in real time or in batches. S2: the index is updated. Changing the file alone does not change the answer. The new version has to be re-indexed (re-embedded). | VO: "डॉक्युमेंट बदलून पुन्हा इंडेक्स केला, की उत्तरही बदलतं." Param: "Docs + index अपडेट = उत्तर अपडेट" |
| 16 | Benefits (VO) | "सोर्सही दाखवता येतो." | ✅ | S2: RAG supports source citations. S4: citations. S1: provenance | — |
| 17 | Limits (VO) | "शोध चुकला, तर उत्तरही चुकतं." Good chunks and good search are the real work | ✅ | S2: chunking strategy and reranking drive the quality of the answer | — |
| 18 | Recap | 5 steps: chunks, embedding, search, prompt, answer | ✅ | S2, S4. This is a valid simplification of the pipeline. | — |
| 19 | Outro | Next episode: AI agents | ✅ | `explainers/zero-to-ai-10-ai-agents/` exists in this worktree. | — |
| 20 | Title/desc | "भाग ९" | ✅ | It matches id `zero-to-ai-09-rag`. | — |

## Non-factual notes
- The source URL `https://platform.openai.com/docs/guides/embeddings` now 301-redirects to
  `https://developers.openai.com/api/docs/guides/embeddings`. Update it in `sources` and `description`, since the redirect may break later.
- Pinecone (S2) is a vector-database vendor, so its framing of the benefits is not neutral. The AWS page (S4) gives the same core claims independently.

## Summary
0 ❌, 2 ⚠️ (#3 knowledge cutoff ≠ the training day; #15 a document update needs re-indexing), 0 ❓.

**Verdict: PASS** (no ❌, ≤2 ⚠️). Applying both fixes is still recommended before the final render.
