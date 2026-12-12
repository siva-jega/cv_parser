"""Parse many resumes concurrently. ZIP archives are expanded with size and count limits."""

from __future__ import annotations

import io
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import PurePosixPath

from cv_parser.extract import SUPPORTED_EXTENSIONS
from cv_parser.parser import parse_bytes
from cv_parser.taxonomy import load_taxonomy

MAX_FILES = 200
MAX_UNCOMPRESSED_BYTES = 100 * 1024 * 1024


class BulkLimitError(ValueError):
    pass


def expand(files: list[tuple[str, bytes]]) -> list[tuple[str, bytes]]:
    """Replace any .zip entry by the supported resumes inside it (guards against zip bombs)."""
    expanded: list[tuple[str, bytes]] = []
    for name, data in files:
        if name.lower().endswith(".zip"):
            with zipfile.ZipFile(io.BytesIO(data)) as archive:
                members = [m for m in archive.infolist() if not m.is_dir()]
                if sum(m.file_size for m in members) > MAX_UNCOMPRESSED_BYTES:
                    raise BulkLimitError("ZIP archive is too large when uncompressed")
                for member in members:
                    inner = PurePosixPath(member.filename)
                    if inner.suffix.lower() in SUPPORTED_EXTENSIONS and not inner.name.startswith("."):
                        expanded.append((inner.name, archive.read(member)))
        else:
            expanded.append((name, data))
        if len(expanded) > MAX_FILES:
            raise BulkLimitError(f"At most {MAX_FILES} resumes per request")
    return expanded


def parse_many(files: list[tuple[str, bytes]], workers: int = 4) -> list[dict]:
    """Parse files in a thread pool; one failing file never fails the batch."""
    taxonomy = load_taxonomy()

    def _one(item: tuple[str, bytes]) -> dict:
        name, data = item
        try:
            return {"ok": True, **parse_bytes(data, name, taxonomy=taxonomy).to_dict()}
        except Exception as exc:  # report per-file errors instead of aborting the batch
            return {"ok": False, "filename": name, "error": str(exc)}

    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        return list(pool.map(_one, expand(files)))
