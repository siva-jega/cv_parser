"""Multi-format resume parser that maps resume text onto 18,141 categorized skills by default."""

from cv_parser.parser import ParsedResume, parse_file, parse_text
from cv_parser.taxonomy import SkillMatch, Taxonomy, load_taxonomy

__all__ = ["ParsedResume", "SkillMatch", "Taxonomy", "load_taxonomy", "parse_file", "parse_text"]
__version__ = "2.0.0"
