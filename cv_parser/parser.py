"""Turn a resume into structured data: contact details plus taxonomy skills grouped by category."""

from __future__ import annotations

import re
import time
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

from cv_parser.extract import extract_text
from cv_parser.taxonomy import SkillMatch, Taxonomy, load_taxonomy

_EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_PHONE = re.compile(r"(?<!\w)(\+?\d[\d\s().-]{8,}\d)(?!\w)")


@dataclass
class ParsedResume:
    filename: str
    emails: list[str]
    phones: list[str]
    skills: list[SkillMatch]
    characters: int
    elapsed_ms: float
    categories: dict[str, int] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "filename": self.filename,
            "emails": self.emails,
            "phones": self.phones,
            "skill_count": len(self.skills),
            "categories": self.categories,
            "skills": [m.to_dict() for m in self.skills],
            "characters": self.characters,
            "elapsed_ms": round(self.elapsed_ms, 2),
        }


def _unique(items: list[str]) -> list[str]:
    return list(dict.fromkeys(items))


def _phones(text: str) -> list[str]:
    found = []
    for raw in _PHONE.findall(text):
        digits = re.sub(r"\D", "", raw)
        if 10 <= len(digits) <= 15:
            found.append(raw.strip())
    return _unique(found)


def parse_text(text: str, filename: str = "<text>", taxonomy: Taxonomy | None = None) -> ParsedResume:
    started = time.perf_counter()
    taxonomy = taxonomy or load_taxonomy()
    skills = taxonomy.match(text)
    categories = Counter(m.skill.category for m in skills)
    return ParsedResume(
        filename=filename,
        emails=_unique(_EMAIL.findall(text)),
        phones=_phones(text),
        skills=skills,
        characters=len(text),
        elapsed_ms=(time.perf_counter() - started) * 1000,
        categories=dict(categories.most_common()),
    )


def parse_bytes(data: bytes, filename: str, taxonomy: Taxonomy | None = None) -> ParsedResume:
    started = time.perf_counter()
    result = parse_text(extract_text(data, filename), filename=filename, taxonomy=taxonomy)
    result.elapsed_ms = (time.perf_counter() - started) * 1000
    return result


def parse_file(path: str | Path, taxonomy: Taxonomy | None = None) -> ParsedResume:
    path = Path(path)
    return parse_bytes(path.read_bytes(), path.name, taxonomy=taxonomy)
