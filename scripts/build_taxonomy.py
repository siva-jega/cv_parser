"""Convert the original MySQL dump of the skill taxonomy into the compact CSV used at runtime.

Usage:
    python scripts/build_taxonomy.py parser_reference_assoc.sql cv_parser/data/skills.csv.gz
"""

import csv
import gzip
import re
import sys

TOKEN = re.compile(r"'((?:[^'\\]|\\.)*)'|(NULL)|(-?\d+)")


def _rows(path: str):
    with open(path, encoding="latin-1") as f:
        for line in f:
            if not line.startswith("("):
                continue
            values = []
            for m in TOKEN.finditer(line.rstrip().rstrip(",;").strip()[1:-1]):
                if m.group(1) is not None:
                    values.append(m.group(1).replace("\\'", "'").replace('\\"', '"').replace("\\\\", "\\"))
                elif m.group(2):
                    values.append("")
                else:
                    values.append(m.group(3))
            yield values


def main(src: str, dst: str) -> None:
    seen: set[tuple[str, str]] = set()
    count = 0
    with gzip.open(dst, "wt", newline="", encoding="utf-8") as out:
        writer = csv.writer(out)
        writer.writerow(["id", "name", "path", "synonyms", "is_discrete"])
        for _id, _assoc, hash_id, name, _anc_ids, anc_names, synonyms, is_discrete, _p_disc in _rows(src):
            key = (name.strip().lower(), anc_names)
            if key in seen:
                continue
            seen.add(key)
            writer.writerow([hash_id, name.strip(), anc_names, synonyms, is_discrete])
            count += 1
    print(f"wrote {count} skills to {dst}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
