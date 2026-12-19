"""
Extracts text from a PDF, page by page, using pdfplumber (better layout
handling than raw pypdf for academic papers with two-column layouts).
"""
from typing import List, Tuple

import pdfplumber


def extract_pages(file_path: str) -> List[Tuple[int, str]]:
    """
    Returns a list of (page_number, page_text) tuples, 1-indexed.
    Pages with no extractable text are skipped.
    """
    pages: List[Tuple[int, str]] = []
    with pdfplumber.open(file_path) as pdf:
        for i, page in enumerate(pdf.pages, start=1):
            text = page.extract_text() or ""
            text = text.strip()
            if text:
                pages.append((i, text))
    return pages


def get_page_count(file_path: str) -> int:
    with pdfplumber.open(file_path) as pdf:
        return len(pdf.pages)
