#!/usr/bin/env python3
"""Compare two Episode I ISOs by logical resource, not by physical sectors.

The report contains paths, hashes, sizes and layout metadata only. It never
extracts or writes decoded game text, raw resource payloads, or ISO contents.
Both ISO images are opened read-only.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
import time
from pathlib import Path
from typing import Any, Dict, Iterable, Optional


SCHEMA = "zohar-x1-iso-pair-audit-v1"
REPORT_FIELDS = (
    "kind", "path", "status", "original_logical_size", "translated_logical_size",
    "original_logical_sha256", "translated_logical_sha256",
    "original_stored_size", "translated_stored_size",
    "original_stored_sha256", "translated_stored_sha256",
    "original_chain", "translated_chain",
    "original_sector", "translated_sector",
    "original_lba", "translated_lba",
    "original_compressed", "translated_compressed",
    "layout_changed", "storage_changed",
    "original_error", "translated_error",
)


def normalize_path(path: str) -> str:
    return path.replace("\\", "/").strip("/").casefold()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def compare_records(original: Optional[dict], translated: Optional[dict]) -> dict:
    """Classify a pair of logical resources while retaining physical-layout changes."""
    if original is None:
        status = "only_translated"
    elif translated is None:
        status = "only_original"
    elif original.get("error") or translated.get("error"):
        status = "read_error"
    elif (
        original.get("logical_size") == translated.get("logical_size")
        and original.get("logical_sha256") == translated.get("logical_sha256")
    ):
        status = "logical_identical"
    else:
        status = "logical_different"

    layout_fields = ("chain", "sector", "lba")
    layout_changed = bool(
        original is not None and translated is not None
        and any(original.get(key) != translated.get(key) for key in layout_fields)
    )
    storage_changed = bool(
        original is not None and translated is not None
        and (
            original.get("stored_size") != translated.get("stored_size")
            or original.get("stored_sha256") != translated.get("stored_sha256")
            or original.get("compressed") != translated.get("compressed")
        )
    )
    return {
        "status": status,
        "layout_changed": layout_changed,
        "storage_changed": storage_changed,
    }


def _read_archive_record(reader: Any, entry: Any, arx_module: Any, chain: int) -> Dict[str, Any]:
    """Hash the bytes the game receives, matching its ARX header test."""
    stored_sha = hashlib.sha256()
    if entry.compressed:
        stored = reader.read(entry.byte_offset, entry.size)
        stored_sha.update(stored)
        is_game_arx = (
            len(stored) >= 16
            and stored[:4] == b"ARX\x00"
            and int.from_bytes(stored[12:16], "little") == 0
        )
        if is_game_arx:
            header_unpacked = int.from_bytes(stored[4:8], "little")
            if header_unpacked > 1024 * 1024 * 1024:
                raise ValueError(f"ARX logical size exceeds the 1 GiB safety limit: {header_unpacked}")
            logical = arx_module.decompress(stored)
            if entry.usize is not None and len(logical) != entry.usize:
                raise ValueError(
                    f"ARX decoded {len(logical)} bytes, TOC expects {entry.usize}"
                )
            logical_sha = sha256_bytes(logical)
            logical_size = len(logical)
        else:
            # The retail runtime copies this stored payload unchanged when the
            # TOC packed bit is set but the ARX magic/flags test does not match.
            logical_sha = sha256_bytes(stored)
            logical_size = len(stored)
        stored_size = len(stored)
    else:
        logical = hashlib.sha256()
        total = 0
        for block in reader.read_iter(entry.byte_offset, entry.size):
            logical.update(block)
            total += len(block)
        if total != entry.size:
            raise ValueError(f"read {total} bytes, TOC expects {entry.size}")
        logical_sha = logical.hexdigest()
        logical_size = total
        stored_size = entry.size
        stored_sha = logical

    return {
        "kind": "archive_resource",
        "path": normalize_path("data/" + entry.path),
        "chain": chain,
        "sector": entry.sector,
        "lba": None,
        "stored_size": stored_size,
        "stored_sha256": stored_sha.hexdigest(),
        "logical_size": logical_size,
        "logical_sha256": logical_sha,
        "compressed": bool(entry.compressed),
        "error": None,
    }


def _archive_records(iso: Any, chains_module: Any, toc_module: Any, arx_module: Any) -> tuple[dict, list[str], dict]:
    resources: Dict[str, dict] = {}
    duplicates: list[str] = []
    counts: Dict[str, int] = {}
    readers: Dict[int, Any] = {}
    parsed_entries: Dict[int, list[Any]] = {}
    for chain in chains_module.available_chains(iso):
        readers[chain] = chains_module.ChainReader(iso, chain)
        parsed_entries[chain] = toc_module.parse_toc(
            readers[chain].toc_bytes(), chains_module.CHAINS[chain][0]
        )
        counts[str(chain)] = len(parsed_entries[chain])
    total_entries = sum(counts.values())
    completed = 0
    last_progress = time.monotonic()
    for chain in chains_module.available_chains(iso):
        reader = readers[chain]
        for entry in parsed_entries[chain]:
            completed += 1
            now = time.monotonic()
            if completed == 1 or completed == total_entries or now - last_progress >= 1.0:
                print(
                    f"  TOC {chain}: {completed:,}/{total_entries:,} recursos percorridos...",
                    flush=True,
                )
                last_progress = now
            key = normalize_path("data/" + entry.path)
            if key in resources:
                duplicates.append(key)
                continue
            try:
                resources[key] = _read_archive_record(reader, entry, arx_module, chain)
            except Exception as exc:
                resources[key] = {
                    "kind": "archive_resource",
                    "path": key,
                    "chain": chain,
                    "sector": entry.sector,
                    "lba": None,
                    "stored_size": entry.size,
                    "stored_sha256": None,
                    "logical_size": entry.usize if entry.compressed else entry.size,
                    "logical_sha256": None,
                    "compressed": bool(entry.compressed),
                    "error": f"{type(exc).__name__}: {exc}",
                }
    return resources, duplicates, counts


def _iso9660_records(iso: Any, chain_names: set[str]) -> dict:
    resources: Dict[str, dict] = {}
    for name, item in iso.files.items():
        if item.is_dir or name in chain_names:
            continue
        data = iso.read_file(name)
        key = "iso9660/" + normalize_path(name)
        resources[key] = {
            "kind": "iso9660_file",
            "path": key,
            "chain": None,
            "sector": None,
            "lba": item.lba,
            "stored_size": item.size,
            "stored_sha256": sha256_bytes(data),
            "logical_size": item.size,
            "logical_sha256": sha256_bytes(data),
            "compressed": None,
            "error": None,
        }
    return resources


def run_audit(original_iso_path: Path, translated_iso_path: Path, extractor_root: Path) -> Dict[str, Any]:
    if not original_iso_path.is_file():
        raise FileNotFoundError(f"ISO original não encontrada: {original_iso_path}")
    if not translated_iso_path.is_file():
        raise FileNotFoundError(f"ISO traduzida não encontrada: {translated_iso_path}")
    if original_iso_path.resolve() == translated_iso_path.resolve():
        raise ValueError("As duas ISOs precisam ser arquivos separados.")
    if not extractor_root.is_dir():
        raise FileNotFoundError(f"Extractor não encontrado: {extractor_root}")

    sys.path.insert(0, str(extractor_root.resolve()))
    try:
        from iso9660 import IsoImage
        import chains
        import toc
        import arx
    except Exception as exc:
        raise RuntimeError(f"Não foi possível carregar o extractor: {exc}") from exc

    # Local patched ISO filler support already used by the validated identity audit.
    import x1_resource_identity_audit as identity_audit
    identity_audit.install_local_filler_recognition(toc)

    print("[1/4] Abrindo as ISOs e verificando a edição...")
    original = IsoImage(str(original_iso_path.resolve()))
    translated = IsoImage(str(translated_iso_path.resolve()))
    try:
        original_boot = original.boot_elf_name()
        translated_boot = translated.boot_elf_name()
        if not original_boot or original_boot != translated_boot:
            raise ValueError(
                f"Edição/boot incompatível: original={original_boot!r}, traduzida={translated_boot!r}"
            )
        required_chains = {0, 1, 2}
        original_chains = set(chains.available_chains(original))
        translated_chains = set(chains.available_chains(translated))
        if original_chains != required_chains or translated_chains != required_chains:
            raise ValueError(
                f"Esperadas três cadeias (0, 1, 2); original={sorted(original_chains)}, "
                f"traduzida={sorted(translated_chains)}"
            )

        print("[2/4] Lendo e comparando todos os recursos das três TOCs...")
        original_archive, original_dupes, original_chain_counts = _archive_records(original, chains, toc, arx)
        translated_archive, translated_dupes, translated_chain_counts = _archive_records(translated, chains, toc, arx)

        chain_names = {name for group in chains.CHAINS.values() for name in group}
        original_iso_files = _iso9660_records(original, chain_names)
        translated_iso_files = _iso9660_records(translated, chain_names)

        print("[3/4] Comparando arquivos ISO9660 fora das cadeias...")
        original_all = dict(original_archive)
        translated_all = dict(translated_archive)
        original_all.update(original_iso_files)
        translated_all.update(translated_iso_files)

        rows = []
        counts: Dict[str, int] = {}
        errors = []
        layout_changed = 0
        storage_changed = 0
        for index, key in enumerate(sorted(set(original_all) | set(translated_all)), 1):
            left = original_all.get(key)
            right = translated_all.get(key)
            classification = compare_records(left, right)
            row = {
                "kind": (left or right or {}).get("kind"),
                "path": key,
                **classification,
            }
            for side, source in (("original", left), ("translated", right)):
                source = source or {}
                for field in (
                    "logical_size", "logical_sha256", "stored_size", "stored_sha256",
                    "chain", "sector", "lba", "compressed", "error",
                ):
                    row[f"{side}_{field}"] = source.get(field)
            rows.append(row)
            counts[row["status"]] = counts.get(row["status"], 0) + 1
            layout_changed += int(row["layout_changed"])
            storage_changed += int(row["storage_changed"])
            if left and left.get("error"):
                errors.append({"side": "original", "path": key, "error": left["error"]})
            if right and right.get("error"):
                errors.append({"side": "translated", "path": key, "error": right["error"]})
            if index % 500 == 0:
                print(f"  Comparados {index:,}/{len(set(original_all) | set(translated_all)):,} recursos...")

        print("[4/4] Finalizando relatório...")
        return {
            "schema": SCHEMA,
            "original_iso": str(original_iso_path.resolve()),
            "translated_iso": str(translated_iso_path.resolve()),
            "original_iso_size": original.image_size,
            "translated_iso_size": translated.image_size,
            "original_volume_end": original.volume_end,
            "translated_volume_end": translated.volume_end,
            "original_boot": original_boot,
            "translated_boot": translated_boot,
            "original_chain_counts": original_chain_counts,
            "translated_chain_counts": translated_chain_counts,
            "summary": {
                "original_archive_resources": len(original_archive),
                "translated_archive_resources": len(translated_archive),
                "original_iso9660_files": len(original_iso_files),
                "translated_iso9660_files": len(translated_iso_files),
                "total_logical_paths": len(rows),
                "counts": counts,
                "layout_changed": layout_changed,
                "storage_changed": storage_changed,
                "original_duplicate_paths": len(original_dupes),
                "translated_duplicate_paths": len(translated_dupes),
                "read_errors": len(errors),
            },
            "original_duplicate_paths": original_dupes,
            "translated_duplicate_paths": translated_dupes,
            "errors": errors,
            "resources": rows,
            "safety": [
                "Both ISO images are read-only inputs.",
                "Archive resources are compared by logical path and runtime-visible payload, not physical sectors.",
                "Valid ARX payloads are expanded exactly as the game/converter expects; raw non-ARX payloads stay raw.",
                "No game text, executable strings, or raw resource bytes are included in the report.",
                "A matching boot serial does not by itself prove the original ISO is the exact xdelta source revision.",
            ],
        }
    finally:
        original.close()
        translated.close()


def write_csv(path: Path, rows: Iterable[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=REPORT_FIELDS, extrasaction="ignore", lineterminator="\r\n")
        writer.writeheader()
        writer.writerows(rows)


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original-iso", required=True, type=Path)
    parser.add_argument("--translated-iso", required=True, type=Path)
    parser.add_argument("--extractor-root", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path, help="JSON report outside the Git checkout")
    parser.add_argument("--csv-out", type=Path, help="CSV summary (defaults beside JSON with .csv extension)")
    parser.add_argument("--force", action="store_true", help="replace existing report files")
    args = parser.parse_args(argv)

    try:
        output = args.out.expanduser().resolve()
        csv_output = args.csv_out.expanduser().resolve() if args.csv_out else output.with_suffix(".csv")
        input_paths = {args.original_iso.expanduser().resolve(), args.translated_iso.expanduser().resolve()}
        if output in input_paths or csv_output in input_paths or output == csv_output:
            raise ValueError("Relatórios devem usar caminhos separados das ISOs e entre si.")
        if not args.force and (output.exists() or csv_output.exists()):
            raise ValueError("Relatório já existe; escolha outro caminho ou use --force.")
        report = run_audit(
            args.original_iso.expanduser().resolve(),
            args.translated_iso.expanduser().resolve(),
            args.extractor_root.expanduser().resolve(),
        )
        output.parent.mkdir(parents=True, exist_ok=True)
        csv_output.parent.mkdir(parents=True, exist_ok=True)
        output_tmp = output.with_suffix(output.suffix + ".tmp")
        csv_tmp = csv_output.with_suffix(csv_output.suffix + ".tmp")
        output_tmp.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        write_csv(csv_tmp, report["resources"])
        output_tmp.replace(output)
        csv_tmp.replace(csv_output)
    except (OSError, UnicodeError, ValueError, RuntimeError) as exc:
        print(f"ERRO: {exc}", file=sys.stderr)
        return 2

    summary = report["summary"]
    print(f"Auditoria de pares concluída: {summary['total_logical_paths']:,} caminhos lógicos.")
    for status, count in sorted(summary["counts"].items()):
        print(f"  {status}: {count:,}")
    print(
        f"Alterações de layout: {summary['layout_changed']:,}; "
        f"de armazenamento: {summary['storage_changed']:,}; "
        f"erros de leitura: {summary['read_errors']:,}."
    )
    print(f"JSON: {output}")
    print(f"CSV:  {csv_output}")
    return 1 if summary["read_errors"] or summary["original_duplicate_paths"] or summary["translated_duplicate_paths"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
