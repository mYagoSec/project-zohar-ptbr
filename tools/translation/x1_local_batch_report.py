#!/usr/bin/env python3
"""Inspect all 44 local X1 bundle ZIPs in one run.

All ZIP payloads stay on the user's PC. The script creates one combined
inventory and string report so the existing chat-summary tool can produce
one paste-ready text result.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
from collections import Counter
from pathlib import Path
from typing import Any, Iterable

from x1_local_bundle_report import (
    BUNDLE_SCHEMA,
    REPORT_SCHEMA,
    DEFAULT_REPORT_BYTES,
    DEFAULT_SCAN_LIMIT,
    MIN_STRING_LENGTH,
    inspect_bundle,
)

VOLUME_COUNT = 44
ZIP_PATTERN = re.compile(r"^x1-local-analysis-part-(\d+)-of-44\.zip$", re.IGNORECASE)


def _read_manifest(zip_path: Path) -> dict[str, Any]:
    with zipfile.ZipFile(zip_path, "r") as archive:
        names = {name for name in archive.namelist() if not name.endswith("/")}
        if "LOCAL_EXPORT_MANIFEST.json" not in names:
            raise ValueError(f"{zip_path.name}: manifesto interno ausente")
        raw = archive.read("LOCAL_EXPORT_MANIFEST.json")
    manifest = json.loads(raw.decode("utf-8"))
    if not isinstance(manifest, dict) or manifest.get("schema") != BUNDLE_SCHEMA:
        raise ValueError(f"{zip_path.name}: schema de manifesto inválido")
    files = manifest.get("files")
    if not isinstance(files, list):
        raise ValueError(f"{zip_path.name}: manifesto sem lista de recursos")
    if manifest.get("volume_count") != VOLUME_COUNT:
        raise ValueError(
            f"{zip_path.name}: volume_count={manifest.get('volume_count')!r}, esperado {VOLUME_COUNT}"
        )
    return manifest


def discover_bundles(zip_dir: Path) -> list[tuple[int, Path, dict[str, Any]]]:
    zip_dir = zip_dir.expanduser().resolve()
    if not zip_dir.is_dir():
        raise FileNotFoundError(f"Pasta dos 44 ZIPs não encontrada: {zip_dir}")

    found: dict[int, Path] = {}
    for path in zip_dir.iterdir():
        match = ZIP_PATTERN.match(path.name)
        if match and path.is_file():
            volume = int(match.group(1))
            if volume in found:
                raise ValueError(f"Dois ZIPs encontrados para o volume {volume}")
            found[volume] = path

    expected = set(range(1, VOLUME_COUNT + 1))
    actual = set(found)
    missing = sorted(expected - actual)
    unexpected = sorted(actual - expected)
    if missing or unexpected or len(found) != VOLUME_COUNT:
        raise ValueError(
            "Lotes incompletos: "
            f"encontrados {len(found)}/{VOLUME_COUNT}; "
            f"faltando={missing}; fora_da_faixa={unexpected}"
        )

    bundles = []
    seen_manifest_volumes: set[int] = set()
    for filename_volume, path in sorted(found.items()):
        manifest = _read_manifest(path)
        manifest_volume = manifest.get("volume")
        if manifest_volume != filename_volume:
            raise ValueError(
                f"{path.name}: número no nome ({filename_volume}) não corresponde "
                f"ao manifesto ({manifest_volume!r})"
            )
        if manifest_volume in seen_manifest_volumes:
            raise ValueError(f"Volume repetido no manifesto: {manifest_volume}")
        seen_manifest_volumes.add(manifest_volume)
        bundles.append((filename_volume, path, manifest))

    if seen_manifest_volumes != expected:
        raise ValueError("Os manifestos não cobrem exatamente os volumes 1 a 44.")
    return bundles


def _iter_index_rows(report_dir: Path, inventory: dict[str, Any]) -> Iterable[dict[str, Any]]:
    rows = inventory.get("resources_index")
    if isinstance(rows, list):
        for row in rows:
            if isinstance(row, dict):
                yield row
        return

    name = inventory.get("resources_index_file")
    if not isinstance(name, str):
        raise ValueError(f"{report_dir.name}: inventário sem índice de recursos")
    index_path = (report_dir / name).resolve()
    if index_path.parent != report_dir.resolve():
        raise ValueError("O índice de recursos aponta para fora da pasta do relatório.")
    with index_path.open("r", encoding="utf-8-sig") as stream:
        for line in stream:
            if line.strip():
                row = json.loads(line)
                if not isinstance(row, dict):
                    raise ValueError(f"Linha inválida em {index_path.name}")
                yield row


def _write_jsonl_chunks(
    out_dir: Path,
    stem: str,
    records: Iterable[dict[str, Any]],
    max_bytes: int,
) -> list[dict[str, Any]]:
    if max_bytes < 64 * 1024:
        raise ValueError("Limite de relatório precisa ser pelo menos 64 KiB.")
    chunks: list[dict[str, Any]] = []
    current_path: Path | None = None
    current_stream = None
    current_size = 0
    current_records = 0
    index = 0

    def close_chunk() -> None:
        nonlocal current_stream, current_path, current_size, current_records
        if current_stream is not None and current_path is not None:
            current_stream.close()
            chunks.append({
                "file": current_path.name,
                "size_bytes": current_size,
                "records": current_records,
            })
        current_stream = None
        current_path = None
        current_size = 0
        current_records = 0

    try:
        for record in records:
            line = (
                json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n"
            ).encode("utf-8")
            if len(line) > max_bytes:
                raise ValueError(f"Um registro excede o limite: {record.get('path')}")
            if current_stream is None or current_size + len(line) > max_bytes:
                close_chunk()
                index += 1
                current_path = out_dir / f"{stem}-{index:03d}.jsonl"
                current_stream = current_path.open("wb")
            current_stream.write(line)
            current_size += len(line)
            current_records += 1
    finally:
        close_chunk()
    return chunks


def inspect_all_bundles(
    zip_dir: Path,
    out_dir: Path,
    max_report_bytes: int = DEFAULT_REPORT_BYTES,
    scan_limit: int = DEFAULT_SCAN_LIMIT,
    min_string_length: int = MIN_STRING_LENGTH,
) -> dict[str, Any]:
    bundles = discover_bundles(zip_dir)
    out_dir = out_dir.expanduser().resolve()
    if out_dir.exists() and any(out_dir.iterdir()):
        raise FileExistsError(f"A pasta de relatórios não está vazia: {out_dir}")
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"Pacotes encontrados e manifestos conferidos: {len(bundles)}/{VOLUME_COUNT}.")
    print("Iniciando a análise sequencial dos 44 ZIPs; nenhum payload será enviado.")

    volume_reports: list[dict[str, Any]] = []
    category_counts: Counter[str] = Counter()
    extension_counts: Counter[str] = Counter()
    total_resources = 0
    total_sides = 0
    total_payload_bytes = 0
    total_scanned_sides = 0
    total_skipped_sides = 0
    total_string_candidates = 0
    index_path = out_dir / "all-resource-index.jsonl"
    indexed_rows = 0
    seen_paths: set[str] = set()
    duplicate_paths: set[str] = set()

    with index_path.open("w", encoding="utf-8", newline="\n") as index_stream:
        for volume, zip_path, _manifest in bundles:
            print(f"\n===== VOLUME {volume:02d}/{VOLUME_COUNT}: {zip_path.name} =====")
            part_dir = out_dir / f"volume-{volume:02d}"
            result = inspect_bundle(
                zip_path,
                part_dir,
                max_report_bytes=max_report_bytes,
                scan_limit=scan_limit,
                min_string_length=min_string_length,
            )
            part_inventory = json.loads(
                (part_dir / "part44-inventory.json").read_text(encoding="utf-8")
            )
            source_zip = zip_path.name
            for row in _iter_index_rows(part_dir, part_inventory):
                path = row.get("path")
                if isinstance(path, str):
                    folded = path.casefold()
                    if folded in seen_paths:
                        duplicate_paths.add(path)
                    seen_paths.add(folded)
                enriched = dict(row)
                enriched["source_zip"] = source_zip
                enriched["bundle_volume"] = volume
                index_stream.write(
                    json.dumps(enriched, ensure_ascii=False, separators=(",", ":")) + "\n"
                )
                indexed_rows += 1

            for name, count in part_inventory.get("category_counts", {}).items():
                category_counts[name] += int(count)
            for name, count in part_inventory.get("extension_counts", {}).items():
                extension_counts[name] += int(count)

            total_resources += int(part_inventory.get("resources", 0))
            total_sides += int(part_inventory.get("sides_verified", 0))
            total_payload_bytes += int(part_inventory.get("logical_payload_bytes_verified", 0))
            total_scanned_sides += int(part_inventory.get("string_sides_scanned", 0))
            total_skipped_sides += int(part_inventory.get("string_sides_skipped_size_limit", 0))
            total_string_candidates += int(result.get("string_candidates", 0))
            volume_reports.append({
                "volume": volume,
                "source_zip": source_zip,
                "resources": int(part_inventory.get("resources", 0)),
                "sides_verified": int(part_inventory.get("sides_verified", 0)),
                "logical_payload_bytes_verified": int(
                    part_inventory.get("logical_payload_bytes_verified", 0)
                ),
                "string_sides_scanned": int(part_inventory.get("string_sides_scanned", 0)),
                "string_candidates": int(result.get("string_candidates", 0)),
                "string_sides_skipped_size_limit": int(
                    part_inventory.get("string_sides_skipped_size_limit", 0)
                ),
            })

    def all_string_records() -> Iterable[dict[str, Any]]:
        for volume, zip_path, _manifest in bundles:
            part_dir = out_dir / f"volume-{volume:02d}"
            for string_path in sorted(part_dir.glob("part44-strings-*.jsonl")):
                with string_path.open("r", encoding="utf-8-sig") as stream:
                    for line in stream:
                        if not line.strip():
                            continue
                        row = json.loads(line)
                        if not isinstance(row, dict):
                            raise ValueError(f"Linha inválida em {string_path.name}")
                        row["source_zip"] = zip_path.name
                        row["bundle_volume"] = volume
                        yield row

    string_chunks = _write_jsonl_chunks(
        out_dir, "part44-strings", all_string_records(), max_report_bytes
    )

    global_inventory = {
        "schema": REPORT_SCHEMA,
        "source_zip": "44 ZIPs — análise consolidada",
        "source_zip_count": VOLUME_COUNT,
        "bundle_volume": "all",
        "bundle_volume_count": VOLUME_COUNT,
        "resources": total_resources,
        "sides_verified": total_sides,
        "logical_payload_bytes_verified": total_payload_bytes,
        "string_sides_scanned": total_scanned_sides,
        "string_sides_skipped_size_limit": total_skipped_sides,
        "string_candidates": total_string_candidates,
        "category_counts": dict(sorted(category_counts.items())),
        "extension_counts": dict(sorted(extension_counts.items())),
        "resources_index": None,
        "resources_index_file": index_path.name,
        "resources_index_records": indexed_rows,
        "duplicate_resource_paths_across_volumes": sorted(duplicate_paths),
        "notes": [
            "Os 44 volumes foram pré-validados e analisados sequencialmente.",
            "Cada recurso foi conferido por tamanho, CRC do ZIP e SHA-256 do manifesto.",
            "Strings são candidatos heurísticos single-byte/UTF-16, não parser definitivo.",
            "Recursos audiovisuais conhecidos foram inventariados, não varridos como texto.",
            "ZIPs, ISOs e payloads permanecem no computador local.",
        ],
    }
    inventory_bytes = (
        json.dumps(global_inventory, ensure_ascii=False, indent=2) + "\n"
    ).encode("utf-8")
    (out_dir / "part44-inventory.json").write_bytes(inventory_bytes)

    result = {
        "schema": REPORT_SCHEMA,
        "volumes_expected": VOLUME_COUNT,
        "volumes_inspected": len(volume_reports),
        "resources": total_resources,
        "sides_verified": total_sides,
        "logical_payload_bytes_verified": total_payload_bytes,
        "string_sides_scanned": total_scanned_sides,
        "string_candidates": total_string_candidates,
        "string_sides_skipped_size_limit": total_skipped_sides,
        "duplicate_resource_paths_across_volumes": sorted(duplicate_paths),
        "resource_index_records": indexed_rows,
        "volume_reports": volume_reports,
        "reports": [
            {
                "file": "part44-inventory.json",
                "size_bytes": len(inventory_bytes),
                "purpose": "inventário consolidado dos 44 volumes",
            },
            {
                "file": index_path.name,
                "size_bytes": index_path.stat().st_size,
                "records": indexed_rows,
                "purpose": "índice completo de recursos, incluindo volume de origem",
            },
            *[
                {
                    "file": item["file"],
                    "size_bytes": item["size_bytes"],
                    "records": item["records"],
                    "purpose": "strings candidatas combinadas dos 44 volumes",
                }
                for item in string_chunks
            ],
        ],
    }
    (out_dir / "RESUMO-44-PARTES.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    print("\n===== ANÁLISE CONSOLIDADA CONCLUÍDA =====")
    print(f"Volumes: {len(volume_reports)}/{VOLUME_COUNT}")
    print(f"Recursos: {total_resources:,}; lados verificados: {total_sides:,}")
    print(f"Bytes lógicos verificados: {total_payload_bytes:,}")
    print(f"Strings candidatas: {total_string_candidates:,}")
    print(f"Caminhos repetidos entre volumes: {len(duplicate_paths)}")
    print(f"Relatórios consolidados: {out_dir}")
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zip-dir", required=True, type=Path, help="pasta contendo os 44 ZIPs")
    parser.add_argument("--out-dir", required=True, type=Path)
    parser.add_argument("--max-report-mib", type=int, default=3)
    parser.add_argument("--scan-limit-mib", type=int, default=64)
    parser.add_argument("--min-string-length", type=int, default=MIN_STRING_LENGTH)
    args = parser.parse_args(argv)
    try:
        inspect_all_bundles(
            args.zip_dir,
            args.out_dir,
            max_report_bytes=args.max_report_mib * 1024 * 1024,
            scan_limit=args.scan_limit_mib * 1024 * 1024,
            min_string_length=args.min_string_length,
        )
    except (
        OSError,
        UnicodeError,
        ValueError,
        KeyError,
        zipfile.BadZipFile,
        json.JSONDecodeError,
    ) as exc:
        print(f"ERRO: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
