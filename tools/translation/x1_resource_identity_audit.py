#!/usr/bin/env python3
"""Compare selected Episode I ISO resources with Zohar's local --raw extraction.

The helper is intended to run on the user's machine. It prints only file paths,
sizes, hashes and aggregate identity results; it never prints resource contents.
"""
from __future__ import annotations

import argparse
import fnmatch
import hashlib
import sys
from pathlib import Path
from typing import Any

EXACT_RESOURCES = (
    "data/yamamoto/batdat.bin",
    "data/endou/shop/shopdata.bin",
    "data/endou/skill/skilldat.bin",
    "data/endou/tec/tecdata.bin",
    "data/endou/tec/tecinit.bin",
    "data/endou/para/paraup.bin",
    "data/endou/ether/etree.bin",
    "data/endou/mapex.bin",
    "data/endou/savemap.bin",
    "data/karakama/itembox.dat",
    "data/karakama/evtitem.dat",
    "data/tanaka/CASINO.res",
    "data/umn/header.lst",
    "data/umn/dbheader.lst",
    "data/umn/db_fileno.txt",
    "data/endou/umn/umntxt.bin",
    "data/endou/umn/histree.bin",
)

RESOURCE_PATTERNS = (
    "data/umn/*.uml",
    "data/umn/event*.txt",
    "data/scene/*.evt",
)

LOCAL_ISO_FILLER = b"Hacked by BahaBulle (c)2016\x00"


def normalize_game_path(path: str) -> str:
    """Canonical, case-insensitive game path using forward slashes."""
    return path.replace("\\", "/").lstrip("/").casefold()


def matches_path_pattern(path: str, pattern: str) -> bool:
    """Match each path component separately so * never crosses a directory."""
    path_parts = normalize_game_path(path).split("/")
    pattern_parts = normalize_game_path(pattern).split("/")
    return len(path_parts) == len(pattern_parts) and all(
        fnmatch.fnmatchcase(part, pattern_part)
        for part, pattern_part in zip(path_parts, pattern_parts)
    )


def is_selected_resource(path: str) -> bool:
    """Whether a normalized game path belongs to this audit."""
    normalized = normalize_game_path(path)
    fixed = {normalize_game_path(p) for p in EXACT_RESOURCES}
    return normalized in fixed or any(
        matches_path_pattern(normalized, pattern)
        for pattern in RESOURCE_PATTERNS
    )


def iso_entry_game_path(path: str) -> str:
    """The chain TOC omits the leading data/ used by Zohar's virtual paths."""
    normalized = normalize_game_path(path)
    return normalized if normalized.startswith("data/") else "data/" + normalized


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def is_repeated_filler_tail(data: bytes, pos: int, filler: bytes) -> bool:
    """Recognize a filler run beginning exactly at pos, regardless of file alignment.

    Some patched Episode I discs replace the stock 32-byte-phase filler with
    a shorter repeated marker. Its first occurrence can start at an arbitrary
    TOC byte offset, so a global offset modulo the marker length is incorrect.
    """
    if not filler or pos < 0 or pos >= len(data):
        return False
    remaining = data[pos:]
    repeats = (filler * ((len(remaining) + len(filler) - 1) // len(filler)))[:len(remaining)]
    return remaining == repeats


def install_local_filler_recognition(toc_module: Any) -> None:
    """Extend the extractor's TOC parser for an arbitrarily aligned local filler."""
    toc_module.FILLERS = tuple(dict.fromkeys((*toc_module.FILLERS, LOCAL_ISO_FILLER)))
    original_is_filler = toc_module._is_filler

    def recognizes_filler(data: bytes, pos: int) -> bool:
        return original_is_filler(data, pos) or any(
            is_repeated_filler_tail(data, pos, filler)
            for filler in toc_module.FILLERS
        )

    toc_module._is_filler = recognizes_filler


def _read_source_entry(reader: Any, entry: Any, arx_module: Any) -> bytes:
    stored = reader.read(entry.byte_offset, entry.size)
    if entry.compressed:
        payload = arx_module.decompress(stored)
        if entry.usize is not None and len(payload) != entry.usize:
            raise ValueError(
                f"ARX size mismatch: decoded {len(payload)} bytes, TOC expects {entry.usize}"
            )
        return payload
    return stored


def run_audit(iso_path: Path, extractor_root: Path, extract_root: Path) -> int:
    if not iso_path.is_file():
        raise FileNotFoundError(f"ISO not found: {iso_path}")
    if not extractor_root.is_dir():
        raise FileNotFoundError(f"Extractor source folder not found: {extractor_root}")
    if not extract_root.is_dir():
        raise FileNotFoundError(f"Zohar raw extraction folder not found: {extract_root}")

    files_root = extract_root / "files"
    if not files_root.is_dir():
        raise FileNotFoundError(
            f"Expected zmod --raw output folder not found: {files_root}"
        )

    sys.path.insert(0, str(extractor_root))
    from iso9660 import IsoImage
    from chains import CHAINS, ChainReader, available_chains
    import toc
    import arx

    install_local_filler_recognition(toc)

    iso = IsoImage(str(iso_path))
    try:
        source_entries: dict[str, list[tuple[str, int, Any, Any]]] = {}
        chain_counts: dict[int, int] = {}

        for chain in available_chains(iso):
            reader = ChainReader(iso, chain)
            entries = toc.parse_toc(reader.toc_bytes(), CHAINS[chain][0])
            selected_count = 0
            for entry in entries:
                game_path = iso_entry_game_path(entry.path)
                if not is_selected_resource(game_path):
                    continue
                selected_count += 1
                source_entries.setdefault(game_path, []).append(
                    (game_path, chain, reader, entry)
                )
            chain_counts[chain] = selected_count

        raw_files: dict[str, Path] = {}
        duplicate_raw: list[str] = []
        for file_path in files_root.rglob("*"):
            if not file_path.is_file():
                continue
            game_path = normalize_game_path(file_path.relative_to(files_root).as_posix())
            if not is_selected_resource(game_path):
                continue
            if game_path in raw_files:
                duplicate_raw.append(game_path)
            else:
                raw_files[game_path] = file_path

        source_duplicates = sorted(
            path for path, entries in source_entries.items() if len(entries) != 1
        )
        exact_missing = [
            path for path in EXACT_RESOURCES
            if normalize_game_path(path) not in source_entries
        ]
        empty_patterns = [
            pattern for pattern in RESOURCE_PATTERNS
            if not any(
                matches_path_pattern(path, pattern)
                for path in source_entries
            )
        ]

        identical: list[tuple[str, int]] = []
        different: list[tuple[str, int, int, str, str]] = []
        missing_from_pack: list[str] = []
        raw_only: list[str] = []
        decode_errors: list[tuple[str, str]] = []

        for path, candidates in sorted(source_entries.items()):
            if len(candidates) != 1:
                continue
            if path not in raw_files:
                missing_from_pack.append(path)
                continue

            _, _chain, reader, entry = candidates[0]
            try:
                source = _read_source_entry(reader, entry, arx)
            except Exception as exc:
                decode_errors.append((path, str(exc)))
                continue

            converted = raw_files[path].read_bytes()
            if source == converted:
                identical.append((path, len(source)))
            else:
                different.append(
                    (path, len(source), len(converted), sha256(source), sha256(converted))
                )

        for path in sorted(raw_files):
            if path not in source_entries:
                raw_only.append(path)

        print("XENOSAGA EPISODE I - ISO -> ZOHAR RESOURCE IDENTITY AUDIT")
        print(f"ISO: {iso_path}")
        print(f"Raw extraction: {extract_root}")
        print(f"Source resources selected: {len(source_entries)}")
        print(f"Zohar raw files selected: {len(raw_files)}")
        print("Selected ISO entries by chain: " + ", ".join(
            f"chain {chain}={count}" for chain, count in sorted(chain_counts.items())
        ))
        print(f"Byte-identical: {len(identical)}")
        print(f"Different bytes: {len(different)}")
        print(f"Missing from Zohar raw extraction: {len(missing_from_pack)}")
        print(f"Raw files without ISO entry: {len(raw_only)}")
        print(f"Compressed entries with read/decode errors: {len(decode_errors)}")
        print(f"Duplicate ISO paths: {len(source_duplicates)}")
        print(f"Duplicate raw paths: {len(duplicate_raw)}")
        print(f"Expected exact resources absent from ISO: {len(exact_missing)}")
        print(f"Wildcard patterns with no ISO matches: {len(empty_patterns)}")

        if different:
            print("\nDIFFERENT RESOURCES (path, ISO size, Zohar size, ISO SHA-256, Zohar SHA-256):")
            for item in different[:40]:
                print("  " + " | ".join(str(part) for part in item))
            if len(different) > 40:
                print(f"  ... {len(different) - 40} additional differences")

        for heading, paths in (
            ("MISSING FROM ZOHAR", missing_from_pack),
            ("RAW-ONLY", raw_only),
            ("DUPLICATE ISO PATHS", source_duplicates),
            ("DUPLICATE RAW PATHS", duplicate_raw),
            ("MISSING EXACT ISO RESOURCES", exact_missing),
            ("EMPTY ISO PATTERNS", empty_patterns),
        ):
            if paths:
                print(f"\n{heading}:")
                for path in paths[:40]:
                    print(f"  {path}")
                if len(paths) > 40:
                    print(f"  ... {len(paths) - 40} additional entries")

        if decode_errors:
            print("\nARX DECODE ERRORS:")
            for path, error in decode_errors[:20]:
                print(f"  {path}: {error}")
            if len(decode_errors) > 20:
                print(f"  ... {len(decode_errors) - 20} additional errors")

        complete = not any((
            different, missing_from_pack, raw_only, decode_errors,
            source_duplicates, duplicate_raw, exact_missing, empty_patterns,
        ))
        print("\nAUDIT_COMPLETE: YES")
        print("AUDIT_RESULT: " + ("ALL_SELECTED_RESOURCES_BYTE_IDENTICAL" if complete else "REVIEW_REQUIRED"))
        return 0
    finally:
        iso.close()


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Compare selected local Episode I ISO resources with zmod --raw output."
    )
    parser.add_argument("--iso", required=True, type=Path, help="Local translated Episode I ISO")
    parser.add_argument("--extractor-root", required=True, type=Path,
                        help="Folder containing iso9660.py, chains.py, toc.py and arx.py")
    parser.add_argument("--extract-root", required=True, type=Path,
                        help="Folder passed to zmod extract; it must contain files/data/...")
    args = parser.parse_args()
    try:
        return run_audit(args.iso, args.extractor_root, args.extract_root)
    except Exception as exc:
        print(f"AUDIT_ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
