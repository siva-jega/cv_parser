"""Text extraction for the supported resume formats."""

from __future__ import annotations

import io
from pathlib import Path

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md", ".rtf"}


class UnsupportedFormatError(ValueError):
    pass


def extract_text(data: bytes, filename: str) -> str:
    """Return plain text from a resume file given its bytes and original filename."""
    suffix = Path(filename).suffix.lower()
    if suffix == ".pdf":
        return _pdf(data)
    if suffix == ".docx":
        return _docx(data)
    if suffix in {".txt", ".md"}:
        return _decode(data)
    if suffix == ".rtf":
        from striprtf.striprtf import rtf_to_text

        return rtf_to_text(_decode(data))
    raise UnsupportedFormatError(
        f"Unsupported file type '{suffix or filename}'. Supported: {', '.join(sorted(SUPPORTED_EXTENSIONS))}"
    )


def _decode(data: bytes) -> str:
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        import chardet

        encoding = chardet.detect(data)["encoding"] or "latin-1"
        return data.decode(encoding, errors="replace")


def _pdf(data: bytes) -> str:
    import pdfplumber

    with pdfplumber.open(io.BytesIO(data)) as pdf:
        return "\n".join(page.extract_text() or "" for page in pdf.pages)


def _docx(data: bytes) -> str:
    from docx import Document

    document = Document(io.BytesIO(data))
    parts = [p.text for p in document.paragraphs]
    for table in document.tables:
        for row in table.rows:
            parts.append(" | ".join(cell.text for cell in row.cells))
    return "\n".join(parts)
