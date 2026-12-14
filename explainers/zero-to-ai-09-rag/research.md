# शून्य ते AI — भाग ९: RAG — AI ला तुमची documents कशी वाचायला द्यायची? #Shorts

## Facts used
- RAG (Retrieval-Augmented Generation) combines a retriever over a document index with a generator; introduced by Lewis et al. 2020 (arXiv 2005.11401).
- RAG lets knowledge be updated by changing the index without retraining, and retrieved passages can be shown as provenance — same paper.
- LLM knowledge is fixed at training time; models can produce confident but wrong answers (hallucination) — Lewis et al. motivation; Pinecone RAG guide.
- Typical pipeline: split documents into chunks, embed each chunk, store vectors, embed the query, retrieve nearest chunks, add them to the prompt — Pinecone guide; OpenAI embeddings guide.
- Embeddings: texts with similar meaning have nearby vectors (OpenAI embeddings guide).
- If retrieval returns wrong or outdated chunks, the answer can be wrong — retrieval quality is the main lever (Pinecone guide).

## Sources
- https://arxiv.org/abs/2005.11401
- https://www.pinecone.io/learn/retrieval-augmented-generation/
- https://developers.openai.com/api/docs/guides/embeddings
