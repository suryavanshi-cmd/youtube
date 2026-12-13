# Research Notes: Transformers, Vector DB, Attention & FFNN (`transformer-vector-db-marathi`)

Date verified: 2026-12-10
Voice: `google` / `mr-IN-Chirp3-HD-Charon`
Format: `16:9` (`1920×1080`, `longform_documentary`)

## Primary Sources (HTTPS)
1. **Vaswani et al. (2017) — "Attention Is All You Need"**
   - URL: https://arxiv.org/abs/1706.03762
   - Verified facts used:
     - Base Transformer hyperparameters: $N = 6$ layers, $d_{\text{model}} = 512$, $d_{\text{ff}} = 2048$ (4× expansion in FFNN), $h = 8$ attention heads ($d_k = d_v = 64$), ~65M parameters.
     - Scaled Dot-Product Attention formula: $\text{Attention}(Q, K, V) = \text{softmax}(Q K^\top / \sqrt{d_k}) V$.
     - Positional Encoding required because self-attention processes all tokens without sequential recurrence.
     - Residual connections + LayerNorm stabilize deep multi-layer forward signal propagation.

2. **Lewis et al. (2020) — "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks"**
   - URL: https://arxiv.org/abs/2005.11401
   - Verified facts used:
     - RAG bridges **parametric memory** (neural network weights) with **non-parametric external memory** (dense vector index over documents retrieved at query time).

3. **Malkov & Yashunin (2016) — "Efficient and robust approximate nearest neighbor search using Hierarchical Navigable Small World graphs"**
   - URL: https://arxiv.org/abs/1603.09320
   - Verified facts used:
     - HNSW organizes proximity graphs in a hierarchy of layers so approximate nearest-neighbor retrieval scales logarithmically rather than scanning every vector linearly.

4. **Geva et al. (2021) — "Transformer Feed-Forward Layers Are Key-Value Memories"**
   - URL: https://arxiv.org/abs/2012.14913
   - Verified facts used:
     - Feed-forward networks (FFNN / MLP layers) account for approximately two-thirds (~2/3) of Transformer parameters.
     - First projection acts as pattern-detecting **keys**; second projection outputs distributions / **values** over vocabulary (parametric factual memory).
