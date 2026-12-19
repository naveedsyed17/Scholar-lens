"""
Splits per-page text into overlapping chunks small enough to embed and
feed to the LLM as retrieval context. Chunking is page-aware: a chunk
never spans two pages, so every chunk can always be cited back to a
single page number.
"""
from typing import List, Tuple

from app.config import settings


def chunk_pages(pages: List[Tuple[int, str]]) -> List[Tuple[int, int, str]]:
    """
    Input: list of (page_num, page_text).
    Output: list of (page_num, chunk_index_within_page, chunk_text).
    """
    size = settings.CHUNK_SIZE_CHARS
    overlap = settings.CHUNK_OVERLAP_CHARS

    chunks: List[Tuple[int, int, str]] = []
    for page_num, text in pages:
        if len(text) <= size:
            chunks.append((page_num, 0, text))
            continue

        start = 0
        idx = 0
        while start < len(text):
            end = min(start + size, len(text))
            chunk_text = text[start:end]
            chunks.append((page_num, idx, chunk_text))
            idx += 1
            if end == len(text):
                break
            start = end - overlap
    return chunks
