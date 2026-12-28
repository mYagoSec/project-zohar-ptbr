#!/usr/bin/env python3
"""Inspect one already-exported local X1 ZIP using bounded memory and CPU.

ZIP payloads stay on the user's computer. Resource members are hashed and CRC
checked in chunks; only explicitly selected, small text/script resources are
sampled. Candidate output has hard per-side and per-bundle limits.
"""
from __future__ import annotations

import argparse
import ctypes
import hashlib
import json
import re
import sys
import time
import unicodedata
import zipfile
from pathlib import Path
from typing import Any

BUNDLE_SCHEMA = "zohar-x1-local-analysis-bundle-v1"
REPORT_SCHEMA = "zohar-x1-local-bundle-report-v1"
DEFAULT_REPORT_BYTES = 3 * 1024 * 1024
DEFAULT_SCAN_LIMIT = 4 * 1024 * 1024
HARD_SCAN_LIMIT = 8 * 1024 * 1024
DEFAULT_MAX_CANDIDATES_PER_SIDE = 12
HARD_MAX_CANDIDATES_PER_SIDE = 24
DEFAULT_MAX_CANDIDATES_PER_BUNDLE = 128
HARD_MAX_CANDIDATES_PER_BUNDLE = 256
READ_CHUNK_BYTES = 512 * 1024
THROTTLE_SECONDS_PER_CHUNK = 0.01
MAX_CAPTURED_RUN_BYTES = 1024

SKIP_SUFFIXES = {
    ".pss", ".ipu", ".cap", ".swd", ".vds", ".vdm", ".sed", ".adx",
    ".aix", ".hca", ".at3", ".vag", ".wav", ".ogg", ".mp3",
    ".xtx", ".tex", ".jpg", ".jpeg", ".png", ".tim", ".tim2",
    ".lex", ".bxx", ".npr", ".rbg",
}
TEXT_CANDIDATE_SUFFIXES = {
    ".ovl", ".elf", ".exe", ".evt", ".uml", ".txt", ".csv", ".res",
    ".lst", ".msg", ".dat", ".str", ".tbl", ".69",
}
PROGRAM_SUFFIXES = {".ovl", ".elf", ".exe"}
MIN_STRING_LENGTH = 5


def set_low_process_priority() -> None:
    """Ask Windows to schedule this diagnostic below interactive applications."""
    if sys.platform != "win32":
        return
    try:
        kernel32 = ctypes.windll.kernel32
        kernel32.SetPriorityClass(kernel32.GetCurrentProcess(), 0x00004000)  # BELOW_NORMAL_PRIORITY_CLASS
    except (AttributeError, OSError):
        pass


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
    if suffix in PROGRAM_SUFFIXES:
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
    return unicodedata.category(ch)[0] != "C"


def _string_quality(value: str, min_length: int) -> bool:
    if len(value) < min_length:
        return False
    letters = sum(1 for ch in value if unicodedata.category(ch).startswith("L"))
    printable = sum(1 for ch in value if _is_printable_char(ch))
    return letters >= 3 and printable / max(len(value), 1) >= 0.90


def extract_strings(
    data: bytes,
    min_length: int = MIN_STRING_LENGTH,
    max_candidates: int = DEFAULT_MAX_CANDIDATES_PER_SIDE,
) -> list[dict[str, Any]]:
    """Return a small deterministic sample; never build an unbounded string list."""
    limit = max(0, min(int(max_candidates), HARD_MAX_CANDIDATES_PER_SIDE))
    if limit == 0:
        return []
    found: list[dict[str, Any]] = []
    seen: set[tuple[int, str]] = set()

    def add(offset: int, raw: bytes, encoding: str, original_length: int) -> None:
        if len(found) >= limit:
            return
        try:
            value = raw.decode("cp1252" if encoding.startswith("single") else encoding.replace("-candidate", ""), errors="replace").strip()
        except (LookupError, UnicodeError):
            return
        if not _string_quality(value, min_length):
            return
        key = (offset, value)
        if key in seen:
            return
        seen.add(key)
        found.append({
            "offset": offset,
            "encoding": encoding,
            "text": value[:512],
            "original_length": original_length,
        })

    # Single-byte candidate runs. Inspect only a bounded prefix of each run.
    start: int | None = None
    for index in range(len(data) + 1):
        byte = data[index] if index < len(data) else 0
        printable = byte in (9, 10, 13) or 0x20 <= byte <= 0x7E or 0xA0 <= byte <= 0xFF
        if printable:
            if start is None:
                start = index
        elif start is not None:
            end = index
            add(start, data[start:min(end, start + MAX_CAPTURED_RUN_BYTES)], "single-byte/cp1252-candidate", end - start)
            start = None
            if len(found) >= limit:
                return found

    # UTF-16LE/BE at both alignments. Store at most a short prefix for each run.
    for byteorder, encoding in (("little", "utf-16le-candidate"), ("big", "utf-16be-candidate")):
        for alignment in (0, 1):
            start: int | None = None
            captured = bytearray()
            run_units = 0

            def flush() -> None:
                nonlocal start, captured, run_units
                if start is not None and run_units:
                    add(start, bytes(captured), encoding, run_units)
                start = None
                captured = bytearray()
                run_units = 0

            for offset in range(alignment, len(data) - 1, 2):
                unit = int.from_bytes(data[offset:offset + 2], byteorder)
                ch = chr(unit)
                printable = _is_printable_char(ch) and (unit >= 0x20 or ch in "\t\r\n")
                if printable:
                    if start is None:
                        start = offset
                    run_units += 1
                    if len(captured) < MAX_CAPTURED_RUN_BYTES:
                        captured.extend(data[offset:offset + 2])
                else:
                    flush()
                    if len(found) >= limit:
                        return found
            flush()
            if len(found) >= limit:
                return found

    found.sort(key=lambda item: (item["offset"], item["encoding"], item["text"]))
    return found


def _scan_policy(path: str, category: str) -> tuple[bool, str]:
    suffix = Path(path).suffix.casefold()
    if suffix in SKIP_SUFFIXES or category in {"visual_resource", "video_or_caption", "audio_resource"}:
        return False, "skipped-by-resource-type"
    if suffix == ".bin":
        if category == "battle_think_program":
            return True, "think-program-sample"
        return False, "skipped-generic-bin-by-policy"
    if suffix not in TEXT_CANDIDATE_SUFFIXES:
        return False, "skipped-by-extension-policy"
    return True, "selected-text-or-program-resource"


def _read_member_streaming(
    archive: zipfile.ZipFile,
    member: str,
    expected_size: int,
    capture_for_scan: bool,
) -> tuple[int, str, bytes, bytes | None]:
    """Read to EOF in fixed chunks; zipfile verifies CRC without materializing the member."""
    digest = hashlib.sha256()
    prefix = bytearray()
    captured = bytearray() if capture_for_scan else None
    total = 0
    with archive.open(member, "r") as stream:
        while True:
            chunk = stream.read(READ_CHUNK_BYTES)
            if not chunk:
                break
            total += len(chunk)
            digest.update(chunk)
            if len(prefix) < 32:
                prefix.extend(chunk[:32 - len(prefix)])
            if captured is not None:
                captured.extend(chunk)
            # Yield regularly so a long sequential ZIP read does not monopolize the PC.
            time.sleep(THROTTLE_SECONDS_PER_CHUNK)
    if total != expected_size:
        raise ValueError(f"Tamanho real divergente após leitura: {member}")
    return total, digest.hexdigest(), bytes(prefix), bytes(captured) if captured is not None else None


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
        payload = b"".join(lines)
        (out_dir / name).write_bytes(payload)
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
    max_candidates_per_side: int = DEFAULT_MAX_CANDIDATES_PER_SIDE,
    max_candidates_per_bundle: int = DEFAULT_MAX_CANDIDATES_PER_BUNDLE,
) -> dict[str, Any]:
    zip_path = zip_path.expanduser().resolve()
    out_dir = out_dir.expanduser().resolve()
    if not zip_path.is_file():
        raise FileNotFoundError(f"ZIP local não encontrado: {zip_path}")
    if out_dir.exists() and any(out_dir.iterdir()):
        raise FileExistsError(f"A pasta de relatórios não está vazia: {out_dir}")
    out_dir.mkdir(parents=True, exist_ok=True)

    # These are hard ceilings even when a caller supplies older, larger values.
    scan_limit = max(0, min(int(scan_limit), HARD_SCAN_LIMIT))
    max_candidates_per_side = max(0, min(int(max_candidates_per_side), HARD_MAX_CANDIDATES_PER_SIDE))
    max_candidates_per_bundle = max(0, min(int(max_candidates_per_bundle), HARD_MAX_CANDIDATES_PER_BUNDLE))

    print("[1/4] Verificando manifesto e integridade dos recursos em fluxo...")
    inventory: list[dict[str, Any]] = []
    string_records: list[dict[str, Any]] = []
    total_sides = 0
    total_payload_bytes = 0
    scanned_sides = 0
    skipped_sides = 0
    policy_skipped_sides = 0
    remaining_candidates = max_candidates_per_bundle

    with zipfile.ZipFile(zip_path, "r") as archive:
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
            should_scan, scan_reason = _scan_policy(path, category)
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
                expected_size = side_meta.get("size")
                if info.file_size != expected_size:
                    raise ValueError(f"Tamanho divergente no manifesto: {member}")

                can_scan = (
                    should_scan
                    and remaining_candidates > 0
                    and max_candidates_per_side > 0
                    and info.file_size <= scan_limit
                )
                size, digest, prefix, payload = _read_member_streaming(
                    archive, member, info.file_size, can_scan
                )
                if digest != side_meta.get("sha256"):
                    raise ValueError(f"SHA-256 divergente no manifesto: {member}")
                total_sides += 1
                total_payload_bytes += size
                side_record: dict[str, Any] = {
                    "size": size,
                    "sha256": digest,
                    "magic": identify_magic(prefix),
                }

                if not should_scan:
                    policy_skipped_sides += 1
                    side_record["string_scan"] = scan_reason
                elif info.file_size > scan_limit:
                    skipped_sides += 1
                    side_record["string_scan"] = "skipped-over-hard-size-limit"
                elif remaining_candidates <= 0:
                    side_record["string_scan"] = "skipped-bundle-candidate-budget-exhausted"
                elif payload is None:
                    side_record["string_scan"] = "skipped-not-buffered"
                else:
                    candidates = extract_strings(
                        payload,
                        min_string_length,
                        min(max_candidates_per_side, remaining_candidates),
                    )
                    scanned_sides += 1
                    side_record["string_candidates"] = len(candidates)
                    side_record["string_scan"] = (
                        "bounded-sample" if candidates else "scanned-no-candidates"
                    )
                    for candidate in candidates:
                        string_records.append({
                            "path": path,
                            "side": side,
                            "category": category,
                            **candidate,
                        })
                    remaining_candidates -= len(candidates)
                row["sides"][side] = side_record

            inventory.append(row)
            if index == 1 or index % 100 == 0 or index == len(files):
                print(f"  Recursos validados: {index:,}/{len(files):,}", flush=True)

        unexpected_members = names - checked_members
        if unexpected_members:
            preview = sorted(unexpected_members)[:10]
            raise ValueError(f"ZIP contém membros não declarados no manifesto: {preview}")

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
        "string_sides_skipped_policy": policy_skipped_sides,
        "string_candidate_sample_limit_per_side": max_candidates_per_side,
        "string_candidate_sample_limit_per_bundle": max_candidates_per_bundle,
        "string_candidates_are_bounded_samples": True,
        "category_counts": dict(sorted(category_counts.items())),
        "extension_counts": dict(sorted(extension_counts.items())),
        "resources_index": inventory,
        "notes": [
            "Leitura dos payloads em blocos de 1 MiB; CRC do ZIP e SHA-256 do manifesto conferidos sem materializar o membro inteiro.",
            "Strings são amostras heurísticas limitadas, não parser definitivo nem inventário completo de texto.",
            "A varredura aplica allowlist de extensões; .bin genérico é ignorado, exceto programas em data/yamamoto/think/.",
            f"Limite efetivo de captura por recurso: {scan_limit // (1024 * 1024)} MiB; por lado: {max_candidates_per_side}; por pacote: {max_candidates_per_bundle}.",
            "Recursos visuais, de vídeo e áudio são inventariados, não varridos como texto.",
            "Bytes de recursos e ISOs permanecem locais; nenhum payload é enviado.",
        ],
    }
    index_bytes = (json.dumps(index_report, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    if len(index_bytes) > max_report_bytes:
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

    print(f"[3/4] Gravando amostra limitada de {len(string_records):,} strings candidatas...")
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
        "string_candidate_sample_limit_per_bundle": max_candidates_per_bundle,
        "string_sides_skipped_size_limit": skipped_sides,
        "string_sides_skipped_policy": policy_skipped_sides,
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
                    "purpose": "amostra limitada de strings candidatas com lado e offset",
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
    print(f"Strings candidatas amostradas: {len(string_records):,}")
    print(f"Relatórios: {out_dir}")
    return summary


def main(argv: list[str] | None = None) -> int:
    set_low_process_priority()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zip", required=True, type=Path, help="ZIP local exportado anteriormente")
    parser.add_argument("--out-dir", required=True, type=Path)
    parser.add_argument("--max-report-mib", type=int, default=3)
    parser.add_argument("--scan-limit-mib", type=int, default=4)
    parser.add_argument("--max-candidates-per-side", type=int, default=DEFAULT_MAX_CANDIDATES_PER_SIDE)
    parser.add_argument("--max-candidates-per-bundle", type=int, default=DEFAULT_MAX_CANDIDATES_PER_BUNDLE)
    parser.add_argument("--min-string-length", type=int, default=MIN_STRING_LENGTH)
    args = parser.parse_args(argv)
    try:
        inspect_bundle(
            args.zip,
            args.out_dir,
            max_report_bytes=args.max_report_mib * 1024 * 1024,
            scan_limit=args.scan_limit_mib * 1024 * 1024,
            min_string_length=args.min_string_length,
            max_candidates_per_side=args.max_candidates_per_side,
            max_candidates_per_bundle=args.max_candidates_per_bundle,
        )
    except (OSError, UnicodeError, ValueError, KeyError, zipfile.BadZipFile, json.JSONDecodeError) as exc:
        print(f"ERRO: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
