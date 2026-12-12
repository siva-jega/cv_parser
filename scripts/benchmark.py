"""Benchmark the bundled synthetic resume with a warm taxonomy and in-memory documents."""

from __future__ import annotations

import platform
import statistics
import time
from io import BytesIO
from pathlib import Path

from docx import Document
from reportlab.pdfgen.canvas import Canvas

from cv_parser.parser import parse_bytes
from cv_parser.taxonomy import load_taxonomy

RUNS = 50


def samples() -> dict[str, bytes]:
    text = (Path(__file__).resolve().parents[1] / "examples/sample_resume.txt").read_text(encoding="utf-8")
    docx = Document()
    document = BytesIO()
    pdf = BytesIO()
    canvas = Canvas(pdf, pagesize=(800, 1000))
    canvas.setFont("Helvetica", 9)
    for line, content in enumerate(text.splitlines()):
        docx.add_paragraph(content)
        canvas.drawString(20, 975 - line * 13, content)
    canvas.save()
    docx.save(document)
    return {"txt": text.encode(), "docx": document.getvalue(), "pdf": pdf.getvalue()}


def main() -> None:
    print(f"Python {platform.python_version()} on {platform.system()} | {RUNS} runs per format")
    taxonomy = load_taxonomy()
    for extension, content in samples().items():
        filename = f"sample.{extension}"
        reference = parse_bytes(content, filename, taxonomy)
        if not reference.skills:
            raise RuntimeError(f"No skills found in {filename}")
        times = []
        for _ in range(RUNS):
            start = time.perf_counter()
            result = parse_bytes(content, filename, taxonomy)
            times.append((time.perf_counter() - start) * 1000)
            if result.skills != reference.skills:
                raise RuntimeError(f"Inconsistent matches in {filename}")
        p95 = statistics.quantiles(times, n=100, method="inclusive")[94]
        print(f"{extension}: median {statistics.median(times):.2f} ms, p95 {p95:.2f} ms, {len(result.skills)} matches")


if __name__ == "__main__":
    main()
