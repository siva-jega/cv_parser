import json
from pathlib import Path

from cv_parser.__main__ import main

SAMPLE = str(Path(__file__).resolve().parent.parent / "examples" / "sample_resume.txt")


def test_cli_text_output(capsys):
    assert main([SAMPLE]) == 0
    out = capsys.readouterr().out
    assert "sample_resume.txt" in out and "priya.natarajan@example.com" in out


def test_cli_json_output(capsys):
    assert main([SAMPLE, "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload[0]["skill_count"] > 15


def test_cli_reports_missing_file(capsys):
    assert main(["does-not-exist.pdf"]) == 1
