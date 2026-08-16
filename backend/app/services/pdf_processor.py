"""
PDF ingestion: extract text per page, then split into overlapping chunks
sized for the embedding model's context window.
"""
from dataclasses import dataclass

import pdfplumber
from langchain.text_splitter import RecursiveCharacterTextSplitter

from app.core.config import settings


@dataclass
class Chunk:
    text: str
    page: int
    chunk_index: int


@dataclass
class ExtractedDocument:
    full_text: str
    num_pages: int
    chunks: list[Chunk]
    title: str | None = None


def extract_pdf(path: str) -> ExtractedDocument:
    pages_text: list[str] = []
    title = None

    with pdfplumber.open(path) as pdf:
        num_pages = len(pdf.pages)
        meta_title = (pdf.metadata or {}).get("Title")
        if meta_title:
            title = meta_title.strip()
        for page in pdf.pages:
            text = page.extract_text() or ""
            pages_text.append(text)

    full_text = "\n".join(pages_text)

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.CHUNK_SIZE,
        chunk_overlap=settings.CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    chunks: list[Chunk] = []
    idx = 0
    for page_num, page_text in enumerate(pages_text, start=1):
        if not page_text.strip():
            continue
        for piece in splitter.split_text(page_text):
            if piece.strip():
                chunks.append(Chunk(text=piece.strip(), page=page_num, chunk_index=idx))
                idx += 1

    if title is None and pages_text:
        # heuristic fallback: first non-empty line of page 1, capped in length
        first_line = next((l.strip() for l in pages_text[0].splitlines() if l.strip()), None)
        title = first_line[:150] if first_line else None

    return ExtractedDocument(full_text=full_text, num_pages=num_pages, chunks=chunks, title=title)
