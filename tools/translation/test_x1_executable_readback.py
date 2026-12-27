#!/usr/bin/env python3
"""Offline tests for the local executable-string read-back report."""
from __future__ import annotations

import base64
import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import x1_executable_readback as readback


def check(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def main() -> int:
    original = b"English\x01"
    translated = b"\x0c\x80\x80\x80PT-BR"
    row = readback.make_row_record(
        original, translated, True,
        [{"file": "OV10.OVL", "original_va": "00123456", "translated_va": "00124567"}],
    )
    check(row["changed"] is True, "different source/translated bytes are marked changed")
    check(row["references_agree"] is True, "reference agreement is preserved")
    check(row["original_sha256"] == hashlib.sha256(original).hexdigest(),
          "original raw bytes are hashed")
    check(row["translated_sha256"] == hashlib.sha256(translated).hexdigest(),
          "translated raw bytes are hashed")
    check(base64.b64decode(row["translated_bytes_b64"]) == translated,
          "changed translated bytes are stored losslessly as base64")
    check("text" not in row and "source_text" not in row,
          "decoded game text is never serialized")

    unchanged = readback.make_row_record(original, original, True, [])
    check(unchanged["changed"] is False, "identical source bytes are marked unchanged")
    check("translated_bytes_b64" not in unchanged,
          "unchanged rows do not duplicate bytes in the report")

    missing = readback.make_row_record(original, None, False, [])
    check(missing["changed"] is None, "unreadable destinations are not mislabeled as changes")
    check(missing["translated_sha256"] is None, "unreadable destinations have no fake digest")
    check(missing["references_agree"] is False, "unreadable destinations are unsafe to import")

    # Empty source references must never be treated as a successfully mapped row.
    check(not missing["references_agree"],
          "rows without one agreeing translated destination are marked unsafe")

    print("X1 executable read-back tests passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
