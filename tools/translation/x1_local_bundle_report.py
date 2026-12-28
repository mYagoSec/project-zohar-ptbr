#!/usr/bin/env python3
"""Inspect an already-exported local X1 ZIP and emit compact text reports.

The ZIP and raw game payloads stay on the user's computer. Outputs are small
JSON/JSONL reports intended for Dropbox's text reader (5 MiB maximum).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import unicodedata
import zipfile
from pathlib import Path
from typing import Any

BUNDLE_SCHEMA = "zohar-x1-local-analysis-bundle-v1"
REPORT_SCHEMA = "zohar-x1-local-bundle-report-v1"
DEFAULT_REPORT_BYTES = 3 * 1024 * 1024
DEFAULT_SCAN_LIMIT = 64 * 1024 * 1024
SKIP_SUFFIXES = {
    ".pss", ".ipu", ".cap", ".swd", ".vds", ".vdm", ".sed", ".adx",
    ".aix", ".hca", ".at3", ".vag", ".wav", ".ogg", ".mp3",
    ".xtx", ".tex", ".jpg", ".jpeg", ".png", ".tim", ".tim2",
    ".lex", ".bxx", ".npr", ".rbg",
}
TEXT_CANDIDATE_SUFFIXES = {
    ".ovl", ".elf", ".exe", ".evt", ".uml", ".txt", ".csv", ".res",
    ".lst", ".msg", ".dat", ".bin", ".str", ".tbl", ".69",
}
PROGRAM_SUFFIXES = {".ovl", ".elf", ".exe"}
MIN_STRING_LENGTH = 5


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def safe_relpath(value: str) -> str:
    normalized = value.replace("\\", "/").strip("/")
    parts = normalized.split("/")
    if not normalized or any(part in {"", ".", ".."} for part in parts) or ":" in normalized:
        raise ValueError(f"Caminho inseguro no manifesto: {value!r}")
    return normalized


def classify_path(path: str) -> str:
    p = path.casefold().replace("\\", "/")
    suffix = Path(p).suffix.casefold()
    if "/yamamoto/think/" in f"/{p}/" or p.startswith("data/yamamoto/think/"):
        return "battle_think_program"
    if suffix in PROGRAM_SUFFIXES or (p.startswith("iso9660/") and suffix == ".ovl"):
        return "executable_or_overlay"
    if suffix in {".evt", ".uml", ".txt", ".csv", ".res", ".lst", ".msg", ".str", ".tbl"}:
        return "text_or_script_resource"
    if suffix in {".xtx", ".tex", ".jpg", ".jpeg", ".png", ".tim", ".tim2", ".lex", ".bxx", ".npr", ".rbg"}:
        return "visual_resource"
    if suffix in {".pss", ".ipu", ".cap"}:
        return "video_or_caption"
    if suffix in {".swd", ".vds", ".vdm", ".sed", ".adx", ".aix", ".hca", ".at3", ".vag", ".wav", ".ogg", ".mp3"}:
        return "audio_resource"
    return "other_binary_resource"


def identify_magic(data: bytes) -> str:
    tests = (
        (b"\x7fELF", "ELF executable"),
        (b"ARX\x00", "ARX compressed stream"),
        (b"XTX\x00", "XTX texture"),
        (b"TIM2", "TIM2 texture"),
        (b"PNG\r\n\x1a\n", "PNG image"),
        (b"\xff\xd8\xff", "JPEG image"),
        (b"RIFF", "RIFF container"),
        (b"OggS", "Ogg stream"),
        (b"PS2", "PS2 marker"),
    )
    for prefix, label in tests:
        if data.startswith(prefix):
            return label
    if not data:
        return "empty"
    if data[:4] == b"\x00\x00\x00\x00":
        return "zero-prefixed binary"
    return "unrecognized"


def _is_printable_char(ch: str) -> bool:
    if ch in "\t\r\n":
        return True
    category = unicodedata.category(ch)
    return category[0] != "C"


def _string_quality(value: str, min_length: int) -> bool:
    if len(value) < min_length:
        return False
    letters = sum(1 for ch in value if unicodedata.category(ch).startswith("L"))
    printable = sum(1 for ch in value if _is_printable_char(ch))
    if letters < 3 or printable / max(len(value), 1) < 0.90:
        return False
    # Avoid reporting long runs consisting almost entirely of numbers/punctuation.
    return True


def extract_strings(data: bytes, min_length: int = MIN_STRING_LENGTH) -> list[dict[str, Any]]:
    """Extract conservative single-byte and UTF-16 printable runs with offsets."""
    found: list[dict[str, Any]] = []
    seen: set[tuple[int, str]] = set()

    # Single-byte (ASCII plus extended Latin) candidates. C1 controls are excluded.
    start = None
    for index, byte in enumerate(data + b"\x00"):
        printable = byte in (9, 10, 13) or 0x20 <= byte <= 0x7E or 0xA0 <= byte <= 0xFF
        if printable:
            if start is None:
                start = index
        elif start is not None:
            raw = data[start:index]
            try:
                value = raw.decode("cp1252", errors="replace").strip()
            except Exception:
                value = ""
            if _string_quality(value, min_length):
                key = (start, value)
                if key not in seen:
                    seen.add(key)
                    found.append({
                        "offset": start,
                        "encoding": "single-byte/cp1252-candidate",
                        "text": value[:512],
                        "original_length": len(value),
                    })
            start = None

    # UTF-16LE/BE candidates. Only aligned printable code units are considered.
    for byteorder, encoding in (("little", "utf-16le-candidate"), ("big", "utf-16be-candidate")):
        for alignment in (0, 1):
            start_unit = None
            units: list[int] = []
            last_offset = 0

            def flush() -> None:
                nonlocal start_unit, units
                if start_unit is None or not units:
                    start_unit = None
                    units = []
                    return
                try:
                    value = bytes().join(
                        int(unit).to_bytes(2, byteorder) for unit in units
                    ).decode("utf-16le" if byteorder == "little" else "utf-16be").strip()
                except Exception:
                    value = ""
                if _string_quality(value, min_length):
                    offset = start_unit
                    key = (offset, value)
                    if key not in seen:
                        seen.add(key)
                        found.append({
                            "offset": offset,
                            "encoding": encoding,
                            "text": value[:512],
                            "original_length": len(value),
                        })
                start_unit = None
                units = []

            for offset in range(alignment, len(data) - 1, 2):
                unit = int.from_bytes(data[offset:offset + 2], byteorder)
                ch = chr(unit)
                if _is_printable_char(ch) and (unit >= 0x20 or ch in "\t\r\n"):
                    if start_unit is None:
                        start_unit = offset
                    units.append(unit)
                    last_offset = offset
                else:
                    flush()
            flush()

    found.sort(key=lambda item: (item["offset"], item["encoding"], item["text"]))
    return found


def _append_jsonl_chunks(
    records: list[dict[str, Any]],
    out_dir: Path,
    stem: str,
    max_bytes: int,
) -> list[dict[str, Any]]:
    if max_bytes < 64 * 1024:
        raise ValueError("Limite de relatório precisa ser pelo menos 64 KiB.")
    chunks: list[dict[str, Any]] = []
    current: list[bytes] = []
    current_size = 0
    part = 1

    def write_chunk(lines: list[bytes], index: int) -> dict[str, Any]:
        name = f"{stem}-{index:03d}.jsonl"
        path = out_dir / name
        payload = b"".join(lines)
        path.write_bytes(payload)
        return {"file": name, "size_bytes": len(payload), "records": len(lines)}

    for record in records:
        line = (json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")
        if len(line) > max_bytes:
            raise ValueError(f"Um registro excede o limite do relatório: {record.get('path')}")
        if current and current_size + len(line) > max_bytes:
            chunks.append(write_chunk(current, part))
            part += 1
            current = []
            current_size = 0
        current.append(line)
        current_size += len(line)

    if current:
        chunks.append(write_chunk(current, part))
    return chunks


def inspect_bundle(
    zip_path: Path,
    out_dir: Path,
    max_report_bytes: int = DEFAULT_REPORT_BYTES,
    scan_limit: int = DEFAULT_SCAN_LIMIT,
    min_string_length: int = MIN_STRING_LENGTH,
) -> dict[str, Any]:
    zip_path = zip_path.expanduser().resolve()
    out_dir = out_dir.expanduser().resolve()
    if not zip_path.is_file():
        raise FileNotFoundError(f"ZIP local não encontrado: {zip_path}")
    if out_dir.exists() and any(out_dir.iterdir()):
        raise FileExistsError(f"A pasta de relatórios não está vazia: {out_dir}")
    out_dir.mkdir(parents=True, exist_ok=True)

    print("[1/4] Verificando integridade do ZIP...")
    inventory: list[dict[str, Any]] = []
    string_records: list[dict[str, Any]] = []
    string_stats: list[dict[str, Any]] = []
    total_sides = 0
    total_payload_bytes = 0
    scanned_sides = 0
    skipped_sides = 0

    with zipfile.ZipFile(zip_path, "r") as archive:
        # Reading every declared member below verifies its ZIP CRC and SHA-256 in
        # one pass. archive.testzip() here would decompress the complete 12+ GiB
        # export once, then immediately decompress every payload a second time.
        names = {name for name in archive.namelist() if not name.endswith("/")}
        if "LOCAL_EXPORT_MANIFEST.json" not in names:
            raise ValueError("ZIP sem LOCAL_EXPORT_MANIFEST.json")
        manifest = json.loads(archive.read("LOCAL_EXPORT_MANIFEST.json").decode("utf-8"))
        if manifest.get("schema") != BUNDLE_SCHEMA:
            raise ValueError("Schema do manifesto interno não reconhecido")
        files = manifest.get("files")
        if not isinstance(files, list):
            raise ValueError("Manifesto sem lista de recursos")

        checked_members = {"LOCAL_EXPORT_MANIFEST.json"}
        if "LEIA-ME.txt" in names:
            archive.read("LEIA-ME.txt")
            checked_members.add("LEIA-ME.txt")

        print(f"[2/4] Conferindo {len(files):,} recursos dos dois lados...")
        seen_paths: set[str] = set()
        for index, item in enumerate(files, 1):
            if not isinstance(item, dict) or not isinstance(item.get("path"), str):
                raise ValueError(f"Entrada inválida no manifesto: índice {index}")
            path = safe_relpath(item["path"])
            normalized = path.casefold()
            if normalized in seen_paths:
                raise ValueError(f"Caminho duplicado no manifesto: {path}")
            seen_paths.add(normalized)
            category = classify_path(path)
            row: dict[str, Any] = {
                "path": path,
                "kind": item.get("kind"),
                "status": item.get("status"),
                "category": category,
                "sides": {},
            }

            for side in ("original", "translated"):
                side_meta = (item.get("sides") or {}).get(side)
                if side_meta is None:
                    continue
                member = f"{side}/{path}"
                if member not in names:
                    raise ValueError(f"Payload declarado mas ausente no ZIP: {member}")
                checked_members.add(member)
                info = archive.getinfo(member)
                if info.file_size != side_meta.get("size"):
                    raise ValueError(f"Tamanho divergente no manifesto: {member}")
                payload = archive.read(member)
                digest = sha256_bytes(payload)
                if digest != side_meta.get("sha256"):
                    raise ValueError(f"SHA-256 divergente no manifesto: {member}")
                total_sides += 1
                total_payload_bytes += len(payload)
                magic = identify_magic(payload[:32])
                side_record = {
                    "size": len(payload),
                    "sha256": digest,
                    "magic": magic,
                }

                if Path(path).suffix.casefold() not in SKIP_SUFFIXES and category not in {
                    "visual_resource", "video_or_caption", "audio_resource"
                }:
                    if len(payload) <= scan_limit:
                        candidates = extract_strings(payload, min_string_length)
                        scanned_sides += 1
                        side_record["string_candidates"] = len(candidates)
                        for candidate in candidates:
                            string_records.append({
                                "path": path,
                                "side": side,
                                "category": category,
                                **candidate,
                            })
                    else:
                        skipped_sides += 1
                        side_record["string_scan"] = "skipped-over-size-limit"
                else:
                    side_record["string_scan"] = "skipped-by-resource-type"

                row["sides"][side] = side_record
            inventory.append(row)
            if index == 1 or index % 100 == 0 or index == len(files):
                print(f"  Recursos validados: {index:,}/{len(files):,}", flush=True)

        unexpected_members = names - checked_members
        if unexpected_members:
            preview = sorted(unexpected_members)[:10]
            raise ValueError(f"ZIP contém membros não declarados no manifesto: {preview}")

    # Deterministic summaries for assistant-side review.
    category_counts: dict[str, int] = {}
    extension_counts: dict[str, int] = {}
    for row in inventory:
        category_counts[row["category"]] = category_counts.get(row["category"], 0) + 1
        suffix = Path(row["path"]).suffix.casefold() or "(sem extensão)"
        extension_counts[suffix] = extension_counts.get(suffix, 0) + 1

    index_report = {
        "schema": REPORT_SCHEMA,
        "source_zip": zip_path.name,
        "source_zip_size": zip_path.stat().st_size,
        "bundle_volume": manifest.get("volume"),
        "bundle_volume_count": manifest.get("volume_count"),
        "resources": len(inventory),
        "sides_verified": total_sides,
        "logical_payload_bytes_verified": total_payload_bytes,
        "string_sides_scanned": scanned_sides,
        "string_sides_skipped_size_limit": skipped_sides,
        "category_counts": dict(sorted(category_counts.items())),
        "extension_counts": dict(sorted(extension_counts.items())),
        "resources_index": inventory,
        "notes": [
            "Relatório gerado localmente a partir do ZIP já exportado.",
            "Cada payload foi validado por tamanho e SHA-256 do manifesto do ZIP.",
            "Strings são candidatos heurísticos single-byte/UTF-16, não um parser definitivo dos formatos do jogo.",
            "PSS/IPU/áudio e visuais conhecidos não são varridos como texto.",
            "Bytes de recursos e ISOs permanecem locais; não foram enviados ao GitHub.",
        ],
    }
    index_bytes = (json.dumps(index_report, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    if len(index_bytes) > max_report_bytes:
        # If the path index exceeds the chosen cap, spill rows into deterministic JSONL files.
        compact_rows = [
            json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n"
            for row in inventory
        ]
        index_report["resources_index"] = []
        index_report["resources_index_file"] = "part44-resource-index.jsonl"
        index_report["resources_index_records"] = len(compact_rows)
        index_bytes = (json.dumps(index_report, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        if len(index_bytes) > max_report_bytes:
            raise ValueError("Até o resumo do inventário excede o limite de relatório.")
        (out_dir / "part44-resource-index.jsonl").write_text(
            "".join(compact_rows), encoding="utf-8"
        )
    (out_dir / "part44-inventory.json").write_bytes(index_bytes)

    print(f"[3/4] Gravando {len(string_records):,} strings candidatas em relatórios compactos...")
    string_chunks = _append_jsonl_chunks(
        string_records, out_dir, "part44-strings", max_report_bytes
    ) if string_records else []

    summary = {
        "schema": REPORT_SCHEMA,
        "source_zip": zip_path.name,
        "resources": len(inventory),
        "sides_verified": total_sides,
        "logical_payload_bytes_verified": total_payload_bytes,
        "string_sides_scanned": scanned_sides,
        "string_candidates": len(string_records),
        "string_sides_skipped_size_limit": skipped_sides,
        "reports": [
            {
                "file": "part44-inventory.json",
                "size_bytes": len(index_bytes),
                "purpose": "inventário, categorias, extensões, hashes, formatos e contagens",
            },
            *[
                {
                    "file": chunk["file"],
                    "size_bytes": chunk["size_bytes"],
                    "records": chunk["records"],
                    "purpose": "strings candidatas com lado e offset",
                }
                for chunk in string_chunks
            ],
        ],
    }
    (out_dir / "RESUMO-PART44.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print("[4/4] Relatórios locais concluídos.")
    print(f"Recursos: {len(inventory):,}; lados verificados: {total_sides:,}")
    print(f"Bytes lógicos validados: {total_payload_bytes:,}")
    print(f"Strings candidatas: {len(string_records):,}")
    print(f"Relatórios: {out_dir}")
    for item in summary["reports"]:
        print(f"  {item['file']}: {item['size_bytes']:,} bytes")
    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zip", required=True, type=Path, help="ZIP local exportado anteriormente")
    parser.add_argument("--out-dir", required=True, type=Path)
    parser.add_argument("--max-report-mib", type=int, default=3)
    parser.add_argument("--scan-limit-mib", type=int, default=64)
    parser.add_argument("--min-string-length", type=int, default=MIN_STRING_LENGTH)
    args = parser.parse_args(argv)
    try:
        inspect_bundle(
            args.zip,
            args.out_dir,
            max_report_bytes=args.max_report_mib * 1024 * 1024,
            scan_limit=args.scan_limit_mib * 1024 * 1024,
            min_string_length=args.min_string_length,
        )
    except (OSError, UnicodeError, ValueError, KeyError, zipfile.BadZipFile) as exc:
        print(f"ERRO: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
