"""Google Colab TPU (v5e / v2-8) & XLA Retention / Deduplication Worker.

Runs matrix-heavy workloads suited to TPUs (never Blender/Playwright):
1. Cross-channel semantic topic deduplication (cosine similarity < 0.82)
2. Thompson-Sampling hook archetype selector (Beta(alpha, beta) exploration/exploitation)
3. Script retention risk scorer combining hook pacing, open-loop density, and past 48h analytics

Uses JAX on Colab TPU when installed, falling back cleanly to pure NumPy locally.
"""
from __future__ import annotations

import hashlib
import math
import random
import re
from typing import Iterable

try:
    import jax.numpy as jnp
    HAS_JAX = True
except ImportError:
    import numpy as jnp  # type: ignore[no-redef]
    HAS_JAX = False


def char_ngram_embedding(text: str, dim: int = 256):
    """Deterministic hashed character 3-gram L2-normalized embedding (language-agnostic for mr/hi/en)."""
    import numpy as np

    vec = np.zeros(dim, dtype=np.float32)
    clean = re.sub(r"\s+", " ", text.strip().lower())
    padded = f"^{clean}$"
    for i in range(max(1, len(padded) - 2)):
        gram = padded[i : i + 3]
        idx = int.from_bytes(hashlib.blake2b(gram.encode("utf-8"), digest_size=4).digest(), "little") % dim
        vec[idx] += 1.0
    norm = float(np.linalg.norm(vec))
    if norm > 0:
        vec /= norm
    return jnp.asarray(vec)


def max_topic_similarity(candidate: str, history: Iterable[str], dim: int = 256) -> float:
    """Compute max cosine similarity of candidate topic against recent multi-channel topics."""
    hist = list(history)
    if not hist:
        return 0.0
    q = char_ngram_embedding(candidate, dim=dim)
    mat = jnp.stack([char_ngram_embedding(h, dim=dim) for h in hist])
    sims = mat @ q
    return float(jnp.max(sims))


def is_topic_unique(candidate: str, history: Iterable[str], threshold: float = 0.82) -> tuple[bool, float]:
    sim = max_topic_similarity(candidate, history)
    return sim < threshold, round(sim, 4)


def select_hook_archetype(stats: dict[str, tuple[int, int]], seed: int | None = None) -> str:
    """Thompson-Sampling bandit over hook archetypes: {archetype: (wins, losses)}."""
    rng = random.Random(seed)
    best_name, best_sample = "", -1.0
    for name, (wins, losses) in stats.items():
        sample = rng.betavariate(max(1, wins + 1), max(1, losses + 1))
        if sample > best_sample:
            best_sample, best_name = sample, name
    return best_name


def score_script_retention(scenes: list[dict]) -> dict:
    """Predict retention readiness (0-100) from hook length, sentence contrast, and open loops."""
    if not scenes:
        return {"score": 0, "notes": ["empty script"]}
    score = 50.0
    notes: list[str] = []
    hook_sec = float(scenes[0].get("seconds", 5))
    if hook_sec <= 3.5:
        score += 18
    else:
        score -= 10
        notes.append(f"shorten scene 1 hook from {hook_sec}s to <=3.5s")

    lengths = [len(str(s.get("voiceover", "")).split()) for s in scenes]
    avg_len = sum(lengths) / len(lengths)
    if 7 <= avg_len <= 15:
        score += 12
    else:
        notes.append(f"mean scene words {avg_len:.1f}; aim for 8-14 words")

    spread = max(lengths) - min(lengths) if len(lengths) > 1 else 0
    if spread >= 5:
        score += 10
    else:
        notes.append("vary sentence rhythm (alternate 5-word punches with 14-word analogies)")

    open_loops = sum(
        1 for s in scenes[:-1]
        if any(tok in str(s.get("voiceover", "")) for tok in ("?", "…", "पण ", "थांबा"))
    )
    loop_ratio = open_loops / max(1, len(scenes) // 3)
    score += min(10.0, round(loop_ratio * 10.0, 1))
    return {"score": round(min(100.0, max(0.0, score)), 1), "backend": "jax-xla" if HAS_JAX else "numpy", "notes": notes}
