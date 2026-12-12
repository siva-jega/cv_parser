"""Multi-format resume parser that maps resume text onto a 36,000-skill taxonomy."""

from cv_parser.parser import ParsedResume, parse_file, parse_text
from cv_parser.taxonomy import SkillMatch, Taxonomy, load_taxonomy

__all__ = ["ParsedResume", "SkillMatch", "Taxonomy", "load_taxonomy", "parse_file", "parse_text"]
__version__ = "2.0.0"
