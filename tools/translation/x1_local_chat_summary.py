#!/usr/bin/env python3
"""Create a metadata-only summary from bounded local X1 bundle reports.

The reader has hard record limits so old JSONL dumps cannot exhaust memory.
Only paths, offsets, encodings, counts and lengths are emitted. Extracted game
text, ZIP/ISO payloads and other copyrighted content remain local.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

REPORT_SCHEMA = "zohar-x1-local-bundle-report-v1"
DEFAULT_MAX_RECORDS_TO_READ = 8192
HARD_MAX_RECORDS_TO_READ = 12000
CATEGORY_PRIORITY = {
    "executable_or_overlay": 0,
    "battle_think_program": 1,
    "text_or_script_resource": 2,
    "other_binary_resource": 3,
    "visual_resource": 4,
    "video_or_caption": 5,
    "audio_resource": 6,
}


def load_json(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict):
        raise ValueError(f"JSON inválido: {path}")
    return data


def load_inventory(report_dir: Path, inventory: dict[str, Any]) -> list[dict[str, Any]]:
    rows = inventory.get("resources_index")
    if isinstance(rows, list):
        result = [row for row in rows if isinstance(row, dict)]
    else:
        index_name = inventory.get("resources_index_file")
        if not isinstance(index_name, str):
            raise ValueError("Inventário sem resources_index e sem arquivo JSONL referenciado.")
        index_path = (report_dir / index_name).resolve()
        if index_path.parent != report_dir.resolve():
            raise ValueError("O caminho do índice JSONL saiu da pasta de relatórios.")
        result = []
        with index_path.open("r", encoding="utf-8-sig") as stream:
            for line in stream:
                if line.strip():
                    row = json.loads(line)
                    if not isinstance(row, dict):
                        raise ValueError("Linha inválida no índice JSONL.")
                    result.append(row)
    default_source = inventory.get("source_zip", "")
    for row in result:
        row.setdefault("source_zip", default_source)
    return result


def load_strings(
    report_dir: Path,
    max_records: int = DEFAULT_MAX_RECORDS_TO_READ,
) -> tuple[list[dict[str, Any]], bool]:
    """Read no more than max_records; return whether additional records were present."""
    limit = max(0, min(int(max_records), HARD_MAX_RECORDS_TO_READ))
    records: list[dict[str, Any]] = []
    paths = sorted(report_dir.glob("part44-strings-*.jsonl"))
    truncated = False
    for path in paths:
        with path.open("r", encoding="utf-8-sig") as stream:
            for line in stream:
                if not line.strip():
                    continue
                if len(records) >= limit:
                    truncated = True
                    return records, truncated
                row = json.loads(line)
                if not isinstance(row, dict):
                    raise ValueError(f"Linha inválida em {path.name}")
                records.append(row)
    return records, truncated


def pair_changed_strings(
    records: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], dict[str, int]]:
    grouped: dict[tuple[str, str, int, str], dict[str, dict[str, Any]]] = defaultdict(dict)
    for row in records:
        path = row.get("path")
        side = row.get("side")
        offset = row.get("offset")
        encoding = row.get("encoding")
        source_zip = row.get("source_zip", "")
        if not isinstance(path, str) or side not in {"original", "translated"}:
            continue
        if not isinstance(offset, int) or not isinstance(encoding, str):
            continue
        if not isinstance(source_zip, str):
            source_zip = ""
        grouped[(source_zip, path, offset, encoding)][side] = row

    changed: list[dict[str, Any]] = []
    counts: Counter[str] = Counter()
    for (source_zip, path, offset, encoding), sides in grouped.items():
        original = sides.get("original")
        translated = sides.get("translated")
        old_text = original.get("text") if original else None
        new_text = translated.get("text") if translated else None
        if original is not None and translated is not None and old_text == new_text:
            continue
        if original is None and translated is None:
            continue
        changed.append({
            "source_zip": source_zip,
            "path": path,
            "offset": offset,
            "encoding": encoding,
            "original_length": (
                original.get("original_length", len(old_text)) if original and old_text is not None else None
            ),
            "translated_length": (
                translated.get("original_length", len(new_text)) if translated and new_text is not None else None
            ),
        })
        counts[f"{source_zip}::{path}" if source_zip else path] += 1

    changed.sort(key=lambda row: (
        CATEGORY_PRIORITY.get(row.get("category", ""), 99),
        row.get("source_zip", "").casefold(),
        row["path"].casefold(),
        row["offset"],
    ))
    return changed, dict(counts)


def _identity_from_count_key(value: str) -> tuple[str, str]:
    if "::" in value:
        source_zip, path = value.split("::", 1)
        return source_zip, path
    return "", value


def build_summary(
    report_dir: Path,
    max_samples: int = 70,
    max_per_resource: int = 6,
    max_text_chars: int = 110,
    max_records_to_read: int = DEFAULT_MAX_RECORDS_TO_READ,
) -> str:
    report_dir = report_dir.expanduser().resolve()
    if not report_dir.is_dir():
        raise FileNotFoundError(f"Pasta de relatórios não encontrada: {report_dir}")
    inventory_path = report_dir / "part44-inventory.json"
    if not inventory_path.is_file():
        raise FileNotFoundError(f"Inventário não encontrado: {inventory_path}")

    inventory = load_json(inventory_path)
    if inventory.get("schema") != REPORT_SCHEMA:
        raise ValueError("Schema do inventário não reconhecido.")
    resource_rows = load_inventory(report_dir, inventory)
    string_rows, strings_truncated = load_strings(report_dir, max_records_to_read)
    default_source = inventory.get("source_zip", "")
    for row in string_rows:
        row.setdefault("source_zip", default_source)
    changed, per_resource_counts = pair_changed_strings(string_rows)

    category_counts = inventory.get("category_counts", {})
    extension_counts = inventory.get("extension_counts", {})
    volume_count = inventory.get("bundle_volume_count", 1)
    volume_label = (
        f"{volume_count} volumes" if isinstance(volume_count, int) and volume_count > 1
        else "1 pacote"
    )
    output: list[str] = [
        "=== RESUMO LOCAL XENOSAGA EPISODE I ===",
        f"Origem: {inventory.get('source_zip', '(desconhecido)')}",
        f"Pacotes analisados: {volume_label}",
        f"Recursos no conjunto: {inventory.get('resources', len(resource_rows))}",
        f"Lados verificados por SHA-256: {inventory.get('sides_verified', 'n/d')}",
        f"Bytes lógicos verificados: {inventory.get('logical_payload_bytes_verified', 'n/d')}",
        f"Lados varridos em busca de strings: {inventory.get('string_sides_scanned', 'n/d')}",
        f"Lados ignorados por limite de tamanho: {inventory.get('string_sides_skipped_size_limit', 'n/d')}",
        f"Registros candidatos lidos: {len(string_rows)} (limite de segurança: {min(max_records_to_read, HARD_MAX_RECORDS_TO_READ)})",
        f"Candidatos diferentes por posição/codificação: {len(changed)}",
        f"Linhas legadas ignoradas na consolidação: {inventory.get('legacy_candidate_rows_ignored', 0)}",
        "",
        "=== CATEGORIAS DE RECURSOS ===",
    ]
    for name, count in sorted(category_counts.items(), key=lambda item: (-item[1], item[0])):
        output.append(f"{name}: {count}")

    output.extend(["", "=== EXTENSÕES MAIS FREQUENTES ==="])
    for name, count in sorted(extension_counts.items(), key=lambda item: (-item[1], item[0]))[:25]:
        output.append(f"{name}: {count}")

    inventory_by_key = {
        (str(row.get("source_zip", "")), row.get("path")): row
        for row in resource_rows if isinstance(row.get("path"), str)
    }
    changed.sort(key=lambda row: (
        CATEGORY_PRIORITY.get(
            inventory_by_key.get((row["source_zip"], row["path"]), {}).get("category", ""),
            99,
        ),
        row["source_zip"].casefold(),
        row["path"].casefold(),
        row["offset"],
    ))

    ranked_resources = []
    for key, count in per_resource_counts.items():
        source_zip, path = _identity_from_count_key(key)
        ranked_resources.append((source_zip, path, count))
    ranked_resources.sort(key=lambda item: (
        CATEGORY_PRIORITY.get(
            inventory_by_key.get((item[0], item[1]), {}).get("category", ""),
            99,
        ),
        -item[2],
        item[0].casefold(),
        item[1].casefold(),
    ))

    output.extend(["", "=== ARQUIVOS COM MAIS CANDIDATOS DIFERENTES ==="])
    for source_zip, path, count in ranked_resources[:120]:
        row = inventory_by_key.get((source_zip, path), {})
        source_label = f"{source_zip} | " if source_zip and volume_count > 1 else ""
        output.append(
            f"[{row.get('category', 'unknown')}] {source_label}{path} — {count} candidato(s)"
        )

    output.extend(["", f"=== AMOSTRA DE METADADOS DE CANDIDATOS (MÁXIMO {max_samples}) ==="])
    emitted = 0
    per_resource_emitted: Counter[tuple[str, str]] = Counter()
    for item in changed:
        source_zip = item["source_zip"]
        path = item["path"]
        identity = (source_zip, path)
        if per_resource_emitted[identity] >= max_per_resource:
            continue
        row = inventory_by_key.get(identity, {})
        category = row.get("category", "unknown")
        source_label = f" | {source_zip}" if source_zip and volume_count > 1 else ""
        output.append(
            f"\n[{category}] {path}{source_label} @0x{item['offset']:X} ({item['encoding']})"
        )
        original_length = item["original_length"]
        translated_length = item["translated_length"]
        output.append(
            f"  ORIGINAL: conteúdo omitido; tamanho={original_length if original_length is not None else 'n/d'}"
        )
        output.append(
            f"  PT-BR:    conteúdo omitido; tamanho={translated_length if translated_length is not None else 'n/d'}"
        )
        emitted += 1
        per_resource_emitted[identity] += 1
        if emitted >= max_samples:
            break

    if not changed:
        output.append(
            "Nenhuma diferença de string alinhada por offset/codificação foi encontrada; "
            "revisar inventário e formatos proprietários."
        )
    else:
        output.append(f"\nAmostras exibidas: {emitted}; diferenças candidatas lidas: {len(changed)}.")
        output.append(
            "NOTA: nenhuma string extraída é incluída neste resumo; somente metadados. "
            "A extração é heurística, offsets podem mudar e formatos proprietários exigem parser específico."
        )

    if strings_truncated:
        output.append(
            f"AVISO: leitura de strings interrompida no limite de segurança "
            f"({min(max_records_to_read, HARD_MAX_RECORDS_TO_READ):,} registros). "
            "O resumo usa uma amostra inicial, não todas as linhas."
        )
    duplicate_paths = inventory.get("duplicate_resource_paths_across_volumes", [])
    if duplicate_paths:
        output.append(
            f"AVISO: {len(duplicate_paths)} caminho(s) aparecem em mais de um volume; "
            "a amostra mantém a identificação do ZIP de origem."
        )

    result = "\n".join(output) + "\n"
    if len(result.encode("utf-8")) > 256 * 1024:
        raise ValueError("Resumo excedeu 256 KiB; reduza --max-samples.")
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reports", required=True, type=Path)
    parser.add_argument("--max-samples", type=int, default=70)
    parser.add_argument("--max-per-resource", type=int, default=6)
    parser.add_argument("--max-text-chars", type=int, default=110, help=argparse.SUPPRESS)  # legacy no-op; strings are never emitted
    parser.add_argument("--max-records-to-read", type=int, default=DEFAULT_MAX_RECORDS_TO_READ)
    parser.add_argument("--output", type=Path, help="optional UTF-8 text output file")
    args = parser.parse_args(argv)
    try:
        result = build_summary(
            args.reports,
            max_samples=args.max_samples,
            max_per_resource=args.max_per_resource,
            max_text_chars=args.max_text_chars,
            max_records_to_read=args.max_records_to_read,
        )
        if args.output:
            output_path = args.output.expanduser().resolve()
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_text(result, encoding="utf-8")
    except (OSError, UnicodeError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"ERRO: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    sys.stdout.write(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
