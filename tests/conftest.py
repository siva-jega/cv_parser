import io
from pathlib import Path

import pytest

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


@pytest.fixture(scope="session")
def resume_text() -> str:
    return (EXAMPLES / "sample_resume.txt").read_text(encoding="utf-8")


@pytest.fixture(scope="session")
def docx_bytes(resume_text) -> bytes:
    from docx import Document

    doc = Document()
    for line in resume_text.splitlines():
        doc.add_paragraph(line)
    table = doc.add_table(rows=1, cols=2)
    table.rows[0].cells[0].text = "Tools"
    table.rows[0].cells[1].text = "Jenkins"
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


@pytest.fixture(scope="session")
def pdf_bytes(resume_text) -> bytes:
    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas

    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=letter)
    y = 750
    for line in resume_text.encode("latin-1", "replace").decode("latin-1").splitlines():
        c.drawString(40, y, line)
        y -= 14
    c.save()
    return buf.getvalue()
