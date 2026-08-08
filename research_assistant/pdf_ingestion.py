from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass

import fitz

from .domain import Chunk, Paper


@dataclass(frozen=True, slots=True)
class ParsedPdf:
    paper: Paper
    chunks: tuple[Chunk, ...]
    page_count: int


def _clean(text: str) -> str:
    text = text.replace("\x00", " ")
    text = re.sub(r"(?<=\w)-\n(?=\w)", "", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _guess_section(text: str) -> str:
    for line in text.splitlines()[:8]:
        candidate = line.strip().strip("0123456789. ")
        if 2 <= len(candidate) <= 80 and candidate.upper() == candidate:
            return candidate.title()
    return "Document"


def _chunk_page(text: str, size: int = 1_200, overlap: int = 180) -> list[str]:
    """Split a complete page without silently discarding later pages."""
    paragraphs = [part.strip() for part in re.split(r"\n\s*\n", text) if part.strip()]
    if not paragraphs:
        return []

    chunks: list[str] = []
    current = ""
    for paragraph in paragraphs:
        if len(current) + len(paragraph) + 2 <= size:
            current = f"{current}\n\n{paragraph}".strip()
            continue
        if current:
            chunks.append(current)
        prefix = current[-overlap:] if current else ""
        current = f"{prefix}\n\n{paragraph}".strip()
        while len(current) > size:
            chunks.append(current[:size])
            current = current[size - overlap :]
    if current:
        chunks.append(current)
    return chunks


def parse_pdf(data: bytes, filename: str) -> ParsedPdf:
    if not data.startswith(b"%PDF"):
        raise ValueError("The uploaded file is not a valid PDF")

    digest = hashlib.sha256(data).hexdigest()[:16]
    paper_id = f"upload-{digest}"
    document = fitz.open(stream=data, filetype="pdf")
    if document.page_count == 0:
        raise ValueError("The PDF contains no pages")

    page_texts = [_clean(page.get_text("text")) for page in document]
    document.close()
    non_empty = [text for text in page_texts if text]
    if not non_empty:
        raise ValueError("No selectable text was found; scanned PDFs require OCR")

    first_lines = [line.strip() for line in non_empty[0].splitlines() if line.strip()]
    title = next((line for line in first_lines if 8 <= len(line) <= 180), filename.rsplit(".", 1)[0])
    abstract = " ".join(non_empty[0].split())[:800]
    paper = Paper(id=paper_id, title=title, abstract=abstract, source="uploaded_pdf")

    chunks: list[Chunk] = []
    for page_number, text in enumerate(page_texts, start=1):
        section = _guess_section(text)
        for index, content in enumerate(_chunk_page(text)):
            chunks.append(
                Chunk(
                    id=f"{paper_id}-p{page_number}-c{index}",
                    paper_id=paper_id,
                    page=page_number,
                    section=section,
                    content=content,
                )
            )
    return ParsedPdf(paper=paper, chunks=tuple(chunks), page_count=len(page_texts))

