# src/mini/step3_embed.py
from sentence_transformers import SentenceTransformer
import numpy as np
from functools import lru_cache

@lru_cache
def _embedder():
    # Small, fast, good quality
    return SentenceTransformer("thenlper/gte-small")

def _normalize(m: np.ndarray) -> np.ndarray:
    # Row-wise L2 normalization
    n = np.linalg.norm(m, axis=1, keepdims=True) + 1e-8
    return m / n

def embed_texts(texts: list[str]) -> list[list[float]]:
    emb = _embedder().encode(texts, convert_to_numpy=True, batch_size=32, show_progress_bar=False, normalize_embeddings=False)
    emb = _normalize(emb)
    return emb.astype(np.float32).tolist()
