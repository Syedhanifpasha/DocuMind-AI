"""Deterministic text cleaning and overlapping chunk creation."""
from dataclasses import dataclass
@dataclass(frozen=True)
class TextChunk:
    text: str
    source: str
    page: int | None
    chunk_index: int
def clean_text(text: str) -> str:
    return " ".join((text or "").replace("\x00", " ").split())
def split_text(text: str, source: str, page: int | None = None, chunk_size: int = 900, overlap: int = 150) -> list[TextChunk]:
    text = clean_text(text)
    if not text: return []
    if chunk_size < 1 or overlap < 0 or overlap >= chunk_size: raise ValueError("Require chunk_size > overlap >= 0.")
    chunks, start, index = [], 0, 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        if end < len(text):
            boundary = text.rfind(" ", start + chunk_size // 2, end)
            if boundary > start: end = boundary
        piece = text[start:end].strip()
        if piece: chunks.append(TextChunk(piece, source, page, index)); index += 1
        if end >= len(text): break
        start = max(end - overlap, start + 1)
    return chunks
