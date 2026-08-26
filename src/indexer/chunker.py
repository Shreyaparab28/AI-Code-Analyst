from typing import List, Dict

def chunk_by_lines(text: str, max_lines: int = 100, overlap: int = 5, file_path: str = "") -> List[Dict]:
    lines = text.splitlines()
    chunks: List[Dict] = []
    i, n = 0, len(lines)
    while i < n:
        j = min(i + max_lines, n)
        chunk = "\n".join(lines[i:j])
        chunks.append({
            "text": chunk,
            "start_line": i+1,
            "end_line": j,
            "meta": {"path": file_path}
        })
        i = j - overlap
        if i <= 0: i = j
    return chunks
