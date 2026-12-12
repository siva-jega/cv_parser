"""Skill taxonomy loading and fast phrase matching.

The taxonomy has ~36k skills. Instead of testing every skill against every line
(O(lines x skills)), skill names are normalised into token tuples and stored in a
dict; matching slides an n-gram window over the resume tokens, so the cost is
O(tokens x longest_skill_name) regardless of taxonomy size.
"""

from __future__ import annotations

import csv
import gzip
import json
import re
from collections.abc import Iterable
from dataclasses import dataclass, field
from functools import lru_cache
from importlib import resources

# Keep characters that are part of skill names: C++, C#, Node.js, CI/CD, .NET
_TOKEN = re.compile(r"[a-z0-9][a-z0-9+#.]*|\.[a-z0-9]+", re.IGNORECASE)
# Names this short (e.g. "C", "R", "Go"-like abbreviations) only match when the case is identical
_CASE_SENSITIVE_MAX_LEN = 2
_MAX_NGRAM = 8
UNCATEGORISED = "Uncategorised Skills Dump"


def tokenize(text: str) -> list[str]:
    tokens = []
    for raw in _TOKEN.findall(text):
        token = raw.rstrip(".")  # sentence-final dots: "Python." -> "Python"
        if token:
            tokens.append(token)
    return tokens


@dataclass(frozen=True)
class Skill:
    id: str
    name: str
    path: tuple[str, ...]  # nearest parent first, top-level category last
    discrete: bool

    @property
    def category(self) -> str:
        return self.path[-1] if self.path else "Uncategorised"

    @property
    def parent(self) -> str | None:
        return self.path[0] if self.path else None


@dataclass(frozen=True)
class SkillMatch:
    skill: Skill
    matched_text: str

    def to_dict(self) -> dict:
        return {
            "id": self.skill.id,
            "name": self.skill.name,
            "parent": self.skill.parent,
            "category": self.skill.category,
            "matched_text": self.matched_text,
        }


@dataclass
class Taxonomy:
    skills: list[Skill]
    _index: dict[tuple[str, ...], list[Skill]] = field(default_factory=dict, repr=False)
    _case_sensitive: dict[tuple[str, ...], list[Skill]] = field(default_factory=dict, repr=False)

    def __post_init__(self) -> None:
        for skill in self.skills:
            self.add_alias(skill.name, skill)

    def add_alias(self, alias: str, skill: Skill, case_sensitive: bool = False) -> None:
        tokens = tokenize(alias)
        if not tokens or len(tokens) > _MAX_NGRAM:
            return
        if case_sensitive and len(tokens) > 1:
            raise ValueError("case-sensitive aliases must be a single token")
        if case_sensitive or len(alias.strip()) <= _CASE_SENSITIVE_MAX_LEN:
            self._case_sensitive.setdefault(tuple(tokens), []).append(skill)
        else:
            self._index.setdefault(tuple(t.lower() for t in tokens), []).append(skill)

    def __len__(self) -> int:
        return len(self.skills)

    def match(self, text: str) -> list[SkillMatch]:
        """Return every taxonomy skill mentioned in ``text`` (first mention wins, order preserved)."""
        tokens = tokenize(text)
        lowered = [t.lower() for t in tokens]
        seen: set[str] = set()
        matches: list[SkillMatch] = []
        for i in range(len(tokens)):
            for n in range(min(_MAX_NGRAM, len(tokens) - i), 0, -1):
                key = tuple(lowered[i : i + n])
                candidates = self._index.get(key, [])
                if n == 1:
                    candidates = candidates + self._case_sensitive.get((tokens[i],), [])
                for skill in candidates:
                    if skill.id not in seen:
                        seen.add(skill.id)
                        matches.append(SkillMatch(skill, " ".join(tokens[i : i + n])))
        return matches


def _read_rows(lines: Iterable[str]) -> list[Skill]:
    skills = []
    for row in csv.DictReader(lines):
        path = tuple(p.strip() for p in row["path"].split("<=") if p.strip())
        skills.append(Skill(id=row["id"], name=row["name"], path=path, discrete=row["is_discrete"] == "1"))
    return skills


@lru_cache(maxsize=2)
def load_taxonomy(include_uncategorised: bool = False) -> Taxonomy:
    """Load the bundled taxonomy (cached after the first call, ~0.2 s).

    About half of the 36k entries sit in an "Uncategorised Skills Dump" bucket that
    contains many generic words; it is excluded unless ``include_uncategorised`` is set.
    """
    data = resources.files("cv_parser").joinpath("data/skills.csv.gz")
    with data.open("rb") as raw, gzip.open(raw, "rt", encoding="utf-8") as lines:
        skills = _read_rows(lines)
    if not include_uncategorised:
        skills = [s for s in skills if s.category != UNCATEGORISED]
    taxonomy = Taxonomy(skills)
    by_name = {s.name: s for s in skills}
    aliases = json.loads(resources.files("cv_parser").joinpath("data/aliases.json").read_text(encoding="utf-8"))
    for entry in aliases["aliases"]:
        if entry["skill"] in by_name:
            taxonomy.add_alias(entry["alias"], by_name[entry["skill"]], entry.get("case_sensitive", False))
    return taxonomy
