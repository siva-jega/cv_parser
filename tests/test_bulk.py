import io
import zipfile

import pytest

from cv_parser import bulk


def _zip(entries: dict[str, bytes]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        for name, data in entries.items():
            zf.writestr(name, data)
    return buf.getvalue()


def test_zip_archives_are_expanded_and_unsupported_members_skipped(resume_text):
    archive = _zip({"a.txt": resume_text.encode(), "nested/b.txt": b"Python", "notes.pages": b"x", ".hidden.txt": b"x"})
    results = bulk.parse_many([("batch.zip", archive), ("c.txt", b"Docker")], workers=2)

    assert [r["filename"] for r in results] == ["a.txt", "b.txt", "c.txt"]
    assert all(r["ok"] for r in results)


def test_one_bad_file_does_not_fail_the_batch():
    results = bulk.parse_many([("good.txt", b"Python"), ("broken.pdf", b"not a pdf")])

    assert results[0]["ok"] is True
    assert results[1]["ok"] is False and results[1]["filename"] == "broken.pdf"


def test_file_count_limit(monkeypatch):
    monkeypatch.setattr(bulk, "MAX_FILES", 2)
    with pytest.raises(bulk.BulkLimitError):
        bulk.expand([("a.txt", b"x"), ("b.txt", b"x"), ("c.txt", b"x")])
