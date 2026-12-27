#!/usr/bin/env python3
"""Audit translated Episode I executable strings by following retail references.

This local-only tool uses the pinned Xenosaga1PythonExtractor read_back API.
It stores changed executable bytes as base64 for the local Zohar text adapter;
it never stores decoded game strings or modifies either ISO.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import sys
import time
from pathlib import Path
from typing import Any, Dict, Optional


SCHEMA = "zohar-x1-executable-readback-v1"
EXTRACTOR_REVISION = "6ca3cfb"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def make_row_record(
    original: Optional[bytes],
    translated: Optional[bytes],
    references_agree: bool,
    targets: list[dict[str, Any]],
) -> Dict[str, Any]:
    """Build the adapter-facing record without including decoded text."""
    original_sha = sha256_bytes(original) if original is not None else None
    translated_sha = sha256_bytes(translated) if translated is not None else None
    changed = None if original is None or translated is None else original_sha != translated_sha
    record: Dict[str, Any] = {
        "changed": changed,
        "references_agree": bool(references_agree),
        "original_sha256": original_sha,
        "translated_sha256": translated_sha,
        "original_length": len(original) if original is not None else None,
        "translated_length": len(translated) if translated is not None else None,
        "targets": targets,
    }
    if translated is not None and changed:
        record["translated_bytes_b64"] = base64.b64encode(translated).decode("ascii")
    return record


def hash_file(path: Path, label: str) -> str:
    digest = hashlib.sha256()
    size = path.stat().st_size
    done = 0
    started = time.monotonic()
    last = started
    with path.open("rb") as stream:
        while True:
            block = stream.read(8 * 1024 * 1024)
            if not block:
                break
            digest.update(block)
            done += len(block)
            now = time.monotonic()
            if now - last >= 0.75:
                percent = (100.0 * done / size) if size else 100.0
                elapsed = max(now - started, 0.001)
                rate = done / elapsed / (1024 * 1024)
                print(
                    f"\rHash {label}: {percent:5.1f}% | {done / (1024**3):.2f}/{size / (1024**3):.2f} GiB | {rate:.1f} MiB/s",
                    end="", flush=True,
                )
                last = now
    if size:
        print(f"\rHash {label}: 100.0% | {size / (1024**3):.2f} GiB concluído.{' ' * 24}")
    return digest.hexdigest()



def run_audit(original_iso: Path, translated_iso: Path, extractor_root: Path) -> Dict[str, Any]:
    if not original_iso.is_file():
        raise FileNotFoundError(f"ISO original não encontrada: {original_iso}")
    if not translated_iso.is_file():
        raise FileNotFoundError(f"ISO traduzida não encontrada: {translated_iso}")
    if not extractor_root.is_dir() or not (extractor_root / "txfam_ovl.py").is_file():
        raise FileNotFoundError(f"Extractor não encontrado: {extractor_root}")
    if original_iso.resolve() == translated_iso.resolve():
        raise ValueError("A ISO original e a traduzida precisam ser arquivos separados.")

    print("[1/5] Calculando SHA-256 das ISOs...")
    original_sha = hash_file(original_iso, "original")
    translated_sha = hash_file(translated_iso, "traduzida")
    if original_sha == translated_sha:
        raise ValueError("As ISOs têm SHA-256 idêntico; a segunda imagem não parece conter a tradução.")

    sys.path.insert(0, str(extractor_root.resolve()))
    try:
        import txfam_ovl
    except Exception as exc:
        raise RuntimeError(f"Não foi possível importar txfam_ovl.py e suas dependências: {exc}") from exc

    print("[2/5] Lendo as referências do executável original...")
    base = txfam_ovl._load(str(original_iso.resolve()))
    translated = txfam_ovl._load(str(translated_iso.resolve()))
    missing_executables = sorted(set(base.exes) - set(translated.exes))
    if missing_executables:
        raise ValueError("Executáveis ausentes na ISO traduzida: " + ", ".join(missing_executables))

    print("[3/5] Seguindo as referências com read_back...")
    back = None
    read_back_api_error = None
    try:
        back = txfam_ovl.read_back(str(translated_iso.resolve()), str(original_iso.resolve()))
    except Exception as exc:
        # read_back currently assumes every retail row has at least one reference.
        # A single unreferenced/ambiguous row must not abort the complete local audit:
        # the per-row walk below independently checks every reference and fails closed.
        read_back_api_error = f"{type(exc).__name__}: {exc}"
    if back is not None and set(back) != set(base.target):
        missing = len(set(base.target) - set(back))
        extra = len(set(back) - set(base.target))
        read_back_api_error = f"partial API coverage (missing={missing}, extra={extra})"

    print("[4/5] Conferindo cada referência e comparando as linhas traduzidas...")
    iso = txfam_ovl.IsoImage(str(translated_iso.resolve()))
    try:
        data = {name: bytes(iso.read_file(name)) for name in base.exes}
    finally:
        iso.close()
    phdrs = {name: txfam_ovl._phdrs(payload) for name, payload in data.items()}

    translated_ids = {row["id"] for row in translated.rows}
    mapped_target_ids: set[str] = set()
    report_rows: Dict[str, Dict[str, Any]] = {}
    by_executable: Dict[str, Dict[str, int]] = {}

    for row_id, writes in base.target.items():
        base_row = base.by_id[row_id]
        original_values = []
        translated_values = []
        targets = []
        references_agree = True
        for filename, old_va in writes:
            source_string = base.exes[filename].ov.strings[old_va]
            original_raw = base.exes[filename].items[old_va].raw
            original_values.append(bytes(original_raw))

            try:
                destinations = {
                    txfam_ovl._ref_target(data[filename], reference)
                    for reference in source_string.refs
                }
            except Exception:
                destinations = set()
            if len(destinations) != 1:
                references_agree = False
                continue

            new_va = next(iter(destinations))
            translated_string = translated.exes[filename].ov.strings.get(new_va)
            if translated_string is None:
                references_agree = False
            # The original pointers are the authority: every one must now point
            # to the same translated string. Do not require their instruction
            # locations to be byte-identical in the translated executable; a
            # legitimate patch may relocate code while preserving its targets.

            try:
                translated_raw = txfam_ovl._cstr(data[filename], phdrs[filename], new_va)
            except Exception:
                translated_raw = None
            if translated_raw is None:
                references_agree = False
            else:
                translated_values.append(bytes(translated_raw))
            targets.append({
                "file": filename,
                "original_va": f"{old_va:08x}",
                "translated_va": f"{new_va:08x}",
            })
            mapped_target_ids.add(txfam_ovl.row_id(filename, new_va))

        api_result = back.get(row_id) if back is not None else None
        if api_result is not None:
            api_raw, api_va, api_agree = api_result
            references_agree = references_agree and bool(api_agree)
        if not original_values or any(value != original_values[0] for value in original_values):
            references_agree = False
        if not translated_values or len(translated_values) != len(writes):
            references_agree = False
            translated_raw = None
        elif any(value != translated_values[0] for value in translated_values):
            references_agree = False
            translated_raw = translated_values[0]
        else:
            translated_raw = translated_values[0]
        if translated_raw is not None and api_result is not None:
            if api_raw != translated_raw or api_va != int(targets[0]["translated_va"], 16):
                references_agree = False

        original_raw = original_values[0] if original_values else None
        record = make_row_record(original_raw, translated_raw, references_agree, targets)
        record["file"] = row_id.split(":", 2)[1]
        record["category"] = base_row.get("cat")
        record["hidden"] = bool(base_row.get("hide"))
        record["locked"] = bool(base_row.get("lock"))
        report_rows[row_id] = record

        file_counts = by_executable.setdefault(record["file"], {
            "total": 0, "changed": 0, "unchanged": 0, "unreadable": 0,
            "reference_disagreements": 0, "hidden_or_locked_changed": 0,
        })
        file_counts["total"] += 1
        if record["changed"] is True:
            file_counts["changed"] += 1
            if record["hidden"] or record["locked"]:
                file_counts["hidden_or_locked_changed"] += 1
        elif record["changed"] is False:
            file_counts["unchanged"] += 1
        else:
            file_counts["unreadable"] += 1
        if not references_agree:
            file_counts["reference_disagreements"] += 1

    translated_only = sorted(translated_ids - mapped_target_ids)
    targets_not_found = sorted(mapped_target_ids - translated_ids)
    changed = sum(1 for item in report_rows.values() if item["changed"] is True)
    unchanged = sum(1 for item in report_rows.values() if item["changed"] is False)
    unreadable = sum(1 for item in report_rows.values() if item["changed"] is None)
    reference_disagreements = sum(1 for item in report_rows.values() if not item["references_agree"])

    print("[5/5] Montando relatório local...")
    return {
        "schema": SCHEMA,
        "extractor_revision": EXTRACTOR_REVISION,
        "original_iso_sha256": original_sha,
        "translated_iso_sha256": translated_sha,
        "original_executables": sorted(base.exes),
        "translated_executables": sorted(translated.exes),
        "summary": {
            "original_rows": len(base.target),
            "changed_rows": changed,
            "unchanged_rows": unchanged,
            "unreadable_rows": unreadable,
            "reference_disagreements": reference_disagreements,
            "read_back_api": "complete" if back is not None and not read_back_api_error else "fallback_to_per_reference_walk",
            "read_back_api_error": read_back_api_error,
            "read_back_api_rows": len(back) if back is not None else 0,
            "translated_only_rows": len(translated_only),
            "targets_not_found_as_rows": len(targets_not_found),
            "by_executable": by_executable,
        },
        "translated_only_rows": translated_only,
        "targets_not_found_as_rows": targets_not_found,
        "rows": report_rows,
        "safety": [
            "No decoded game strings are written to this report.",
            "Changed byte payloads are base64 and remain local; do not commit this report.",
            "Rows whose original references disagree on the translated destination must not be imported automatically.",
            "The read_back API is an additional cross-check; if it aborts on an edge case, the local per-reference walk remains authoritative and records the fallback.",
            "The original and translated ISO files are read-only inputs.",
        ],
    }


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original-iso", required=True, type=Path)
    parser.add_argument("--translated-iso", required=True, type=Path)
    parser.add_argument("--extractor-root", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path, help="local JSON report outside the Git checkout")
    parser.add_argument("--force", action="store_true", help="replace an existing local report")
    args = parser.parse_args(argv)

    try:
        output = args.out.expanduser().resolve()
        if output.exists() and not args.force:
            raise ValueError(f"the report already exists; choose a new path or pass --force: {output}")
        report = run_audit(
            args.original_iso.expanduser().resolve(),
            args.translated_iso.expanduser().resolve(),
            args.extractor_root.expanduser().resolve(),
        )
        output.parent.mkdir(parents=True, exist_ok=True)
        temporary = output.with_suffix(output.suffix + ".tmp")
        temporary.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        temporary.replace(output)
    except (OSError, UnicodeError, ValueError, RuntimeError) as exc:
        print(f"ERRO: {exc}", file=sys.stderr)
        return 2

    summary = report["summary"]
    print(
        f"Read-back concluído: {summary['original_rows']} linhas; "
        f"{summary['changed_rows']} alteradas, {summary['unchanged_rows']} iguais, "
        f"{summary['unreadable_rows']} sem bytes; "
        f"{summary['reference_disagreements']} divergências de referência; "
        f"{summary['translated_only_rows']} linhas só na ISO traduzida."
    )
    print(f"Relatório local: {output}")
    return 0 if not summary["unreadable_rows"] and not summary["reference_disagreements"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
