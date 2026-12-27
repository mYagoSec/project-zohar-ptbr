#!/usr/bin/env python3
"""Offline tests for the logical Episode I ISO pair auditor."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import x1_iso_pair_audit as audit


def check(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def main() -> int:
    left = {
        "logical_size": 100, "logical_sha256": "a" * 64,
        "stored_size": 80, "stored_sha256": "b" * 64,
        "chain": 0, "sector": 12, "lba": None, "compressed": True,
    }
    moved_same = dict(left, sector=77)
    same_result = audit.compare_records(left, moved_same)
    check(same_result["status"] == "logical_identical",
          "repacked resources with identical logical bytes remain identical")
    check(same_result["layout_changed"],
          "changed physical sectors are reported as layout changes")
    check(not same_result["storage_changed"],
          "a sector-only relocation is not mislabeled as a storage-byte change")

    recompressed_same = dict(left, stored_size=82, stored_sha256="c" * 64, sector=12)
    recompressed_result = audit.compare_records(left, recompressed_same)
    check(recompressed_result["status"] == "logical_identical",
          "different compression with identical runtime bytes stays logically identical")
    check(recompressed_result["storage_changed"],
          "different stored compressed bytes are independently reported")

    changed = dict(left, logical_sha256="d" * 64)
    check(audit.compare_records(left, changed)["status"] == "logical_different",
          "changed decoded resource payload is distinguished from layout changes")
    check(audit.compare_records(left, None)["status"] == "only_original",
          "removed logical resource is reported")
    check(audit.compare_records(None, left)["status"] == "only_translated",
          "new logical resource is reported")
    check(audit.compare_records(dict(left, error="bad ARX"), left)["status"] == "read_error",
          "decode/read failures cannot be mislabeled as content differences")
    check(audit.normalize_path(r"DATA\CardData\CARD.DAT") == "data/carddata/card.dat",
          "logical resource paths compare case-insensitively with normalized separators")

    print("X1 logical ISO pair audit tests passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
