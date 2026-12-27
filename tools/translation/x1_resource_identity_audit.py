#!/usr/bin/env python3
"""Compare selected Episode I ISO resources with Zohar's local --raw extraction.

The helper is intended to run on the user's machine. It prints only file paths,
sizes, hashes and aggregate identity results; it never prints resource contents.
"""
from __future__ import annotations

import argparse
import re
import hashlib
import json
import sys
import time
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

# Inventory-backed resources that must also remain byte-identical: field map
# parameters, cutscene motion packages, minigame configuration and card-game data.
RESOURCE_PATTERNS = (
    "data/umn/*.uml",
    "data/umn/event*.txt",
    "data/scene/*.evt",
    "data/system.evt",
    "data/base.evt",
    "data/matumoto/**.dat",
    "data/mtnpack/**.arc",
    "data/nisimori/**.info",
    "data/carddata/**.dat",
    "data/carddata.new",
)

# data/base.evt is documented by the Episode I text catalog as containing no
# displayed strings. Compare it when present, but do not fail a disc that omits it.
OPTIONAL_RESOURCE_PATTERNS = (
    "data/base.evt",
)

# Files that feed Episode I's visual twins, plus containers whose members carry
# models and texture sets. Full-motion movies are kept for a separate audit.
VISUAL_RESOURCE_PATTERNS = (
    "**.xtx",                    # texture sets
    "**.tex",                    # the two font sheets
    "**.lex",                    # models, sometimes with an embedded texture set
    "**.esd",                    # effect files
    "**.esp",                    # shared/field/battle effect packs
    "**.bxx",                    # shooting-game picture/model data
    "**.npr",                    # shooting-game picture data
    "data/umn/*.uml",             # terminal pages containing embedded JPEG pictures
    "**.jpg",                     # standalone JPEG artwork throughout the data tree
    "**.jpeg",                    # standalone JPEG artwork with the alternate extension
    "data/scene/*.a",             # scene archives with model/texture members
    "data/yamamoto/map/*.bin",    # battle-stage model + texture containers
    "data/carddata/**.bin",       # chains of texture sets, including nested card-game folders
    "data/nisimori/*.rbg",        # shooting-game background containers
    "data/title.jpg",             # standalone title artwork
)

# The alternate .jpeg extension is compared when present, but its absence is not an audit failure.
OPTIONAL_VISUAL_RESOURCE_PATTERNS = (
    "**.jpeg",
)

# Movie streams are audited separately from static visual assets.
# The retail USA disc stores picture streams in more than one location:
# small in-engine clips live under movie/small/, and boot logos such as
# namco.ipu/logo_msi.ipu sit at the data root. Match every IPU regardless of
# directory so the audit follows the actual disc layout rather than the
# runtime's virtual movie/full path.
# PSS files are MPEG-2 program streams wherever the disc stores them. The five
# battle-side streams under data/yamamoto/mv are included alongside the 103
# field/event streams. CAP caption sidecars are optional and use the field path.
MEDIA_RESOURCE_PATTERNS = (
    "**.ipu",
    "**.pss",
    "data/movie/mpeg2/*.cap",
)
OPTIONAL_MEDIA_RESOURCE_PATTERNS = (
    "data/movie/mpeg2/*.cap",
)

LOCAL_ISO_FILLER = b"Hacked by BahaBulle (c)2016\x00"


def normalize_game_path(path: str) -> str:
    """Canonical, case-insensitive game path using forward slashes."""
    return path.replace("\\", "/").lstrip("/").casefold()


def matches_path_pattern(path: str, pattern: str) -> bool:
    """Match zmod path globs: * stays in one component; ** may cross folders."""
    normalized = normalize_game_path(path)
    glob = normalize_game_path(pattern)
    expression: list[str] = []
    at = 0
    while at < len(glob):
        if glob.startswith("**", at):
            expression.append(".*")
            at += 2
        elif glob[at] == "*":
            expression.append("[^/]*")
            at += 1
        elif glob[at] == "?":
            expression.append("[^/]")
            at += 1
        else:
            expression.append(re.escape(glob[at]))
            at += 1
    return re.fullmatch("".join(expression), normalized) is not None


def is_selected_resource(path: str) -> bool:
    """Whether a game path belongs to the existing text/data preservation audit."""
    normalized = normalize_game_path(path)
    fixed = {normalize_game_path(p) for p in EXACT_RESOURCES}
    return normalized in fixed or any(
        matches_path_pattern(normalized, pattern)
        for pattern in RESOURCE_PATTERNS
    )


def is_selected_visual_resource(path: str) -> bool:
    """Whether a game path feeds an Episode I texture/model/effect twin or visual container."""
    return any(
        matches_path_pattern(path, pattern)
        for pattern in VISUAL_RESOURCE_PATTERNS
    )


def is_selected_media_resource(path: str) -> bool:
    """Whether a game path is a movie stream or an optional sidecar caption script."""
    return any(matches_path_pattern(path, pattern) for pattern in MEDIA_RESOURCE_PATTERNS)


def matches_any_path_pattern(path: str, patterns: tuple[str, ...] | list[str]) -> bool:
    """Whether a game path matches at least one explicitly supplied zmod-style glob."""
    return any(matches_path_pattern(path, pattern) for pattern in patterns)


def unmatched_required_patterns(
    source_paths: Any,
    patterns: tuple[str, ...],
    optional_patterns: tuple[str, ...] = (),
) -> list[str]:
    """Return unmatched patterns except explicitly optional filename variants."""
    optional = {normalize_game_path(pattern) for pattern in optional_patterns}
    return [
        pattern for pattern in patterns
        if normalize_game_path(pattern) not in optional
        and not any(matches_path_pattern(path, pattern) for path in source_paths)
    ]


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


def _game_arx_header_matches(data: bytes) -> bool:
    """Match the Episode I runtime's ARX header test (magic and zero flags word).

    The TOC's compressed bit alone is insufficient: patched discs can mark a raw
    XTX payload as packed. The game and this fork copy that payload unchanged.
    """
    return (
        len(data) >= 16
        and data[:4] == b"ARX\x00"
        and int.from_bytes(data[12:16], "little") == 0
    )


def _read_source_entry(reader: Any, entry: Any, arx_module: Any) -> bytes:
    stored = reader.read(entry.byte_offset, entry.size)
    if entry.compressed and _game_arx_header_matches(stored):
        payload = arx_module.decompress(stored)
        if entry.usize is not None and len(payload) != entry.usize:
            raise ValueError(
                f"ARX size mismatch: decoded {len(payload)} bytes, TOC expects {entry.usize}"
            )
        return payload
    # Mirror x1_convert.cpp: if the game would not recognize the ARX header,
    # it reads the stored bytes as the actual file, regardless of the TOC bit.
    return stored


def validate_report_path(report_out: Path, iso_path: Path, extract_root: Path) -> Path:
    """Keep the metadata report separate from game data, raw exports and the checkout."""
    report = report_out.expanduser().resolve()
    iso = iso_path.expanduser().resolve()
    extracted = extract_root.expanduser().resolve()
    repository = Path(__file__).resolve().parents[2]

    if report == iso:
        raise ValueError("report output must not overwrite the source ISO")
    if report.is_relative_to(extracted):
        raise ValueError("report output must be outside the raw extraction tree")
    if report.is_relative_to(repository):
        raise ValueError("report output must be outside the Git checkout")
    if report.exists():
        raise FileExistsError(f"report output already exists: {report}")
    return report


def run_audit(
    iso_path: Path,
    extractor_root: Path,
    extract_root: Path,
    scope: str = "data",
    custom_patterns: tuple[str, ...] = (),
    report_out: Path | None = None,
) -> int:
    if not iso_path.is_file():
        raise FileNotFoundError(f"ISO not found: {iso_path}")
    if not extractor_root.is_dir():
        raise FileNotFoundError(f"Extractor source folder not found: {extractor_root}")
    if not extract_root.is_dir():
        raise FileNotFoundError(f"Zohar raw extraction folder not found: {extract_root}")
    if report_out is not None:
        report_out = validate_report_path(report_out, iso_path, extract_root)

    files_root = extract_root / "files"
    if not files_root.is_dir():
        raise FileNotFoundError(
            f"Expected zmod --raw output folder not found: {files_root}"
        )

    if scope not in ("data", "visual", "media", "custom", "all"):
        raise ValueError(f"Unknown audit scope: {scope}")
    if scope == "all":
        # The complete archive view: every logical resource in all three TOC chains.
        selected = lambda _path: True
        selected_patterns = ()
        expected_exact = ()
        optional_patterns = ()
    elif scope == "custom":
        if not custom_patterns or any(not pattern.strip() for pattern in custom_patterns):
            raise ValueError("Custom identity scope requires one or more non-empty --pattern values.")
        selected_patterns = tuple(custom_patterns)
        selected = lambda path: matches_any_path_pattern(path, selected_patterns)
        expected_exact = ()
        optional_patterns = ()
    else:
        if custom_patterns:
            raise ValueError("Custom --pattern values cannot be combined with a named audit scope.")
        selected = (
            is_selected_visual_resource if scope == "visual"
            else is_selected_media_resource if scope == "media"
            else is_selected_resource
        )
        selected_patterns = (
            VISUAL_RESOURCE_PATTERNS if scope == "visual"
            else MEDIA_RESOURCE_PATTERNS if scope == "media"
            else RESOURCE_PATTERNS
        )
        expected_exact = () if scope in ("visual", "media") else EXACT_RESOURCES
        optional_patterns = (
            OPTIONAL_VISUAL_RESOURCE_PATTERNS if scope == "visual"
            else OPTIONAL_MEDIA_RESOURCE_PATTERNS if scope == "media"
            else OPTIONAL_RESOURCE_PATTERNS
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
                if not selected(game_path):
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
            if not selected(game_path):
                continue
            # zmod --raw also exports synthetic scene-archive members as path#N;
            # they have no independent TOC entry and are covered by their parent archive.
            if scope == "all" and "#" in game_path:
                continue
            if game_path in raw_files:
                duplicate_raw.append(game_path)
            else:
                raw_files[game_path] = file_path

        source_duplicates = sorted(
            path for path, entries in source_entries.items() if len(entries) != 1
        )
        exact_missing = [
            path for path in expected_exact
            if normalize_game_path(path) not in source_entries
        ]
        if scope == "all":
            empty_patterns = []
            unmatched_optional_patterns = []
        else:
            empty_patterns = unmatched_required_patterns(
                source_entries, selected_patterns, optional_patterns
            )
            unmatched_optional_patterns = [
                pattern for pattern in optional_patterns
                if not any(matches_path_pattern(path, pattern) for path in source_entries)
            ]

        identical: list[tuple[str, int, str]] = []
        different: list[tuple[str, int, int, str, str]] = []
        missing_from_pack: list[str] = []
        raw_only: list[str] = []
        decode_errors: list[tuple[str, str]] = []

        last_progress = time.monotonic()
        for index, (path, candidates) in enumerate(sorted(source_entries.items()), 1):
            now = time.monotonic()
            if index == 1 or index == len(source_entries) or now - last_progress >= 1.0:
                print(f"  Comparando {index:,}/{len(source_entries):,} recursos...", flush=True)
                last_progress = now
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
                identical.append((path, len(source), sha256(source)))
            else:
                different.append(
                    (path, len(source), len(converted), sha256(source), sha256(converted))
                )

        for path in sorted(raw_files):
            if path not in source_entries:
                raw_only.append(path)

        scope_title = {
            "visual": "VISUAL SOURCE IDENTITY AUDIT",
            "media": "MOVIE AND CAPTION SOURCE IDENTITY AUDIT",
            "data": "RESOURCE IDENTITY AUDIT",
            "custom": "TARGETED RESOURCE IDENTITY AUDIT",
            "all": "COMPLETE ARCHIVE RESOURCE IDENTITY AUDIT",
        }[scope]
        print("XENOSAGA EPISODE I - ISO -> ZOHAR " + scope_title)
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
        print("Selected path patterns: ALL archive TOC resources" if scope == "all"
              else f"Selected path patterns: {len(selected_patterns)}")
        print(f"Wildcard patterns with no ISO matches: {len(empty_patterns)}")
        print(f"Optional path patterns absent from ISO: {len(unmatched_optional_patterns)}")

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
            ("OPTIONAL PATH PATTERNS ABSENT FROM ISO (not an error)", unmatched_optional_patterns),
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
        if report_out is not None:
            report = {
                "schema": "zohar-x1-resource-identity-report-v1",
                "scope": scope,
                "iso_path": str(iso_path.resolve()),
                "extract_root": str(extract_root.resolve()),
                "complete": complete,
                "summary": {
                    "selected_iso_resources": len(source_entries),
                    "selected_raw_files": len(raw_files),
                    "chain_counts": {str(k): v for k, v in chain_counts.items()},
                    "byte_identical": len(identical),
                    "different_bytes": len(different),
                    "missing_from_pack": len(missing_from_pack),
                    "raw_only": len(raw_only),
                    "decode_errors": len(decode_errors),
                    "duplicate_iso_paths": len(source_duplicates),
                    "duplicate_raw_paths": len(duplicate_raw),
                    "expected_exact_absent": len(exact_missing),
                    "empty_patterns": len(empty_patterns),
                    "optional_patterns_absent": len(unmatched_optional_patterns),
                },
                "identical": [
                    {"path": resource_path, "size": size, "sha256": digest}
                    for resource_path, size, digest in identical
                ],
                "different": [
                    {"path": resource_path, "iso_size": iso_size, "zohar_size": zohar_size,
                     "iso_sha256": iso_hash, "zohar_sha256": zohar_hash}
                    for resource_path, iso_size, zohar_size, iso_hash, zohar_hash in different
                ],
                "missing_from_pack": missing_from_pack,
                "raw_only": raw_only,
                "decode_errors": [{"path": resource_path, "error": error} for resource_path, error in decode_errors],
                "duplicate_iso_paths": source_duplicates,
                "duplicate_raw_paths": duplicate_raw,
                "expected_exact_absent": exact_missing,
                "empty_patterns": empty_patterns,
                "optional_patterns_absent": unmatched_optional_patterns,
                "safety": [
                    "The report contains paths, sizes and hashes only; no raw resource bytes or decoded game strings.",
                    "The ISO and zmod raw extraction are read-only inputs.",
                ],
            }
            report_out.parent.mkdir(parents=True, exist_ok=True)
            temporary = report_out.with_suffix(report_out.suffix + ".tmp")
            temporary.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            temporary.replace(report_out)
            print(f"Identity report: {report_out}")
        print("\nAUDIT_COMPLETE: YES")
        result_label = {
            "visual": "ALL_SELECTED_VISUAL_SOURCES_BYTE_IDENTICAL",
            "media": "ALL_SELECTED_MEDIA_SOURCES_BYTE_IDENTICAL",
            "data": "ALL_SELECTED_RESOURCES_BYTE_IDENTICAL",
            "custom": "ALL_SELECTED_CUSTOM_SOURCES_BYTE_IDENTICAL",
            "all": "ALL_ARCHIVE_RESOURCES_BYTE_IDENTICAL",
        }[scope]
        print("AUDIT_RESULT: " + (result_label if complete else "REVIEW_REQUIRED"))
        return 0
    finally:
        iso.close()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Compare selected local Episode I ISO resources with zmod --raw output."
    )
    parser.add_argument("--iso", type=Path, help="Local translated Episode I ISO")
    parser.add_argument("--extractor-root", type=Path,
                        help="Folder containing iso9660.py, chains.py, toc.py and arx.py")
    parser.add_argument("--extract-root", type=Path,
                        help="Folder passed to zmod extract; it must contain files/data/...")
    parser.add_argument("--report-out", type=Path,
                        help="optional local JSON report containing path-level sizes and hashes only")
    scopes = parser.add_mutually_exclusive_group()
    scopes.add_argument("--all", dest="all_resources", action="store_true",
                        help="Audit every logical resource in all three archive TOC chains.")
    scopes.add_argument("--visual", action="store_true",
                        help="Audit visual source files and containers instead of text/data resources.")
    scopes.add_argument("--media", action="store_true",
                        help="Audit picture streams, MPEG-2 program streams and optional caption sidecars.")
    parser.add_argument("--pattern", action="append", dest="custom_patterns", metavar="GLOB",
                        help="Audit only this explicit zmod-style path glob; may be repeated. Cannot be combined with --visual or --media.")
    manifests = parser.add_mutually_exclusive_group()
    manifests.add_argument("--list-visual-patterns", action="store_true",
                           help="Print the visual source manifest as a JSON array for local automation.")
    manifests.add_argument("--list-media-patterns", action="store_true",
                           help="Print the movie/caption source manifest as a JSON array for local automation.")
    args = parser.parse_args(argv)
    if args.list_visual_patterns:
        print(json.dumps(VISUAL_RESOURCE_PATTERNS, ensure_ascii=False))
        return 0
    if args.list_media_patterns:
        print(json.dumps(MEDIA_RESOURCE_PATTERNS, ensure_ascii=False))
        return 0
    if args.custom_patterns and (args.visual or args.media or args.all_resources):
        parser.error("--pattern cannot be combined with --all, --visual or --media")
    missing = [
        name for name, value in (
            ("--iso", args.iso),
            ("--extractor-root", args.extractor_root),
            ("--extract-root", args.extract_root),
        ) if value is None
    ]
    if missing:
        parser.error("required unless --list-visual-patterns is used: " + ", ".join(missing))
    try:
        return run_audit(
            args.iso, args.extractor_root, args.extract_root,
            scope="all" if args.all_resources else "custom" if args.custom_patterns else "visual" if args.visual else "media" if args.media else "data",
            custom_patterns=tuple(args.custom_patterns or ()),
            report_out=args.report_out,
        )
    except Exception as exc:
        print(f"AUDIT_ERROR: {exc}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
