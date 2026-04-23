"""Extract raw text from an uploaded resume PDF/DOCX/TXT."""
from __future__ import annotations

import io

from pypdf import PdfReader


def extract_text_from_pdf(data: bytes) -> str:
    """Return all text concatenated page-by-page from a PDF bytes blob."""
    reader = PdfReader(io.BytesIO(data))
    return "\n".join((p.extract_text() or "") for p in reader.pages)


def extract_text_from_docx(data: bytes) -> str:
    """Return all paragraph text from a DOCX bytes blob."""
    import docx  # python-docx

    doc = docx.Document(io.BytesIO(data))
    return "\n".join(p.text for p in doc.paragraphs)


def extract_text(filename: str, data: bytes) -> str:
    """Dispatch text extraction by file extension."""
    lower = filename.lower()
    if lower.endswith(".pdf"):
        return extract_text_from_pdf(data)
    if lower.endswith(".docx"):
        return extract_text_from_docx(data)
    # fall back to plain text decode
    return data.decode("utf-8", errors="replace")
