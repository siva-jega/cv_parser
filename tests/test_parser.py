import pytest

from cv_parser.extract import UnsupportedFormatError, extract_text
from cv_parser.parser import parse_bytes, parse_text


def test_parse_text_extracts_contacts_and_groups_categories(resume_text):
    result = parse_text(resume_text, "sample_resume.txt")
    data = result.to_dict()

    assert data["emails"] == ["priya.natarajan@example.com"]
    assert data["phones"] == ["+1 (617) 555-0199"]
    assert data["skill_count"] == len(data["skills"]) > 15
    assert data["categories"]["Information Technology Related Skills Categories"] > 10


@pytest.mark.parametrize("fixture,filename", [("docx_bytes", "cv.docx"), ("pdf_bytes", "cv.pdf")])
def test_binary_formats_give_the_same_core_skills(request, fixture, filename):
    result = parse_bytes(request.getfixturevalue(fixture), filename)
    found = {m.skill.name for m in result.skills}

    assert {"Python", "Django", "Kubernetes", "Jenkins"} <= found
    assert result.emails == ["priya.natarajan@example.com"]


def test_docx_tables_are_read(docx_bytes):
    assert "Tools | Jenkins" in extract_text(docx_bytes, "cv.docx")


def test_rtf_and_latin1_text():
    rtf = rb"{\rtf1\ansi Python and Docker\par}"
    assert "Python and Docker" in extract_text(rtf, "cv.rtf")
    assert "José" in extract_text("José knows Python".encode("latin-1"), "cv.txt")


def test_unsupported_format_is_rejected():
    with pytest.raises(UnsupportedFormatError):
        extract_text(b"...", "resume.pages")
