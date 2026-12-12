"""Command-line interface: ``cv-parser resume.pdf`` or ``python -m cv_parser resume.pdf``."""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict

from cv_parser.parser import parse_file


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="cv-parser", description="Extract contact details and skills from resumes.")
    ap.add_argument("files", nargs="+", help="resume files (.pdf, .docx, .txt, .md, .rtf)")
    ap.add_argument("--json", action="store_true", help="print machine-readable JSON")
    args = ap.parse_args(argv)

    results = []
    for path in args.files:
        try:
            results.append(parse_file(path))
        except Exception as exc:
            print(f"{path}: {exc}", file=sys.stderr)
            return 1

    if args.json:
        print(json.dumps([r.to_dict() for r in results], indent=2))
        return 0

    for r in results:
        print(f"{r.filename}  ({len(r.skills)} skills, {r.elapsed_ms:.0f} ms)")
        if r.emails:
            print(f"  email: {', '.join(r.emails)}")
        if r.phones:
            print(f"  phone: {', '.join(r.phones)}")
        grouped: dict[str, list[str]] = defaultdict(list)
        for match in r.skills:
            grouped[match.skill.category].append(match.skill.name)
        for category, names in sorted(grouped.items(), key=lambda kv: -len(kv[1])):
            print(f"  {category}: {', '.join(names)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
