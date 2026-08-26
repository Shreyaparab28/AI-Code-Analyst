import numpy as np
from typing import List, Dict
from .step3_embed import embed_texts

def _cos_sim(a: np.ndarray, b: np.ndarray) -> float:
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-8))

def topk(query: str, chunks: List[Dict], chunk_vecs: List[List[float]], k: int = 5) -> List[Dict]:
    qv = np.array(embed_texts([query])[0], dtype=np.float32)
    sims = []
    for ch, v in zip(chunks, chunk_vecs):
        sims.append((ch, _cos_sim(qv, np.array(v, dtype=np.float32))))
    sims.sort(key=lambda x: x[1], reverse=True)
    return [c for c,_ in sims[:k]]

if __name__ == "__main__":
    from pathlib import Path
    from .step2_chunk import chunk_by_lines
    text = Path("path/to/your.py").read_text()
    chunks = chunk_by_lines(text, 80, 5, "your.py")
    vecs = embed_texts([c["text"] for c in chunks])
    hits = topk("Where is authentication handled?", chunks, vecs, 5)
    for h in hits:
        print(h["meta"]["path"], h["start_line"], h["end_line"])
