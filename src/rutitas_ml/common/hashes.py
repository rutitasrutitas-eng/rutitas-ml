"""Hashing helpers with explicit, documented semantics.

The project distinguishes three kinds of SHA-256 values:

* **File hash** (``sha256_file``): raw bytes of a file on disk. Used to verify
  artifact integrity and to name the exact file that was produced.
* **Content hash** (``sha256_text`` / dataset CSV hash): canonical textual
  representation of a logical object (for example, a dataset in CSV form).
  It is stable across file formats (parquet vs CSV) but not across different
  serialization rules.
* **Fingerprint** (``sha256_json``): canonical JSON of a model payload. It can
  be recomputed from the exported artifact without the fitted sklearn objects.

Mixing these definitions was the source of the previous traceability gap, so
callers must use the helper that matches the intended scope.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any


def sha256_file(path: str | Path, chunk_size: int = 1024 * 1024) -> str:
    """Return the SHA-256 of the raw bytes of ``path``."""
    sha256 = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(chunk_size), b""):
            sha256.update(chunk)
    return sha256.hexdigest()


def sha256_text(text: str) -> str:
    """Return the SHA-256 of a UTF-8 encoded string."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_json(payload: Any) -> str:
    """Return the SHA-256 of a canonical JSON representation.

    Keys are sorted and separators are compact, so the same logical payload
    yields the same digest regardless of insertion order or whitespace.
    """
    canonical = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


__all__ = ["sha256_file", "sha256_json", "sha256_text"]
