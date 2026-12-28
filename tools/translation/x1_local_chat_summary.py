#!/usr/bin/env python3
"""Create a paste-ready text summary from local X1 bundle reports.

Reads the JSON/JSONL reports produced by x1_local_bundle_report.py and prints
a compact comparison summary to stdout. No files are uploaded or modified.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

REPORT_SCHEMA = "zohar-x1-local-bundle-report-v1"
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
        return rows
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
    return result


def load_strings(report_dir: Path) -> list[dict[str, Any]]:
    records = []
    for path in sorted(report_dir.glob("part44-strings-*.jsonl")):
        with path.open("r", encoding="utf-8-sig") as stream:
            for line in stream:
                if not line.strip():
                    continue
                row = json.loads(line)
                if not isinstance(row, dict):
                    raise ValueError(f"Linha inválida em {path.name}")
                records.append(row)
    return records


def pair_changed_strings(records: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], dict[str, int]]:
    grouped: dict[tuple[str, int, str], dict[str, dict[str, Any]]] = defaultdict(dict)
    for row in records:
        path = row.get("path")
        side = row.get("side")
        offset = row.get("offset")
        encoding = row.get("encoding")
        if not isinstance(path, str) or side not in {"original", "translated"}:
            continue
        if not isinstance(offset, int) or not isinstance(encoding, str):
            continue
        grouped[(path, offset, encoding)][side] = row

    changed = []
    counts: Counter[str] = Counter()
    for (path, offset, encoding), sides in grouped.items():
        original = sides.get("original")
        translated = sides.get("translated")
        old_text = original.get("text") if original else None
        new_text = translated.get("text") if translated else None
        if original is not None and translated is not None and old_text == new_text:
            continue
        if original is None and translated is None:
            continue
        changed.append({
            "path": path,
            "offset": offset,
            "encoding": encoding,
            "original": old_text,
            "translated": new_text,
        })
        counts[path] += 1

    changed.sort(key=lambda row: (
        CATEGORY_PRIORITY.get(row.get("category", ""), 99),
        row["path"].casefold(),
        row["offset"],
    ))
    return changed, dict(counts)


def _truncate(value: Any, maximum: int) -> str:
    if value is None:
        return "(sem candidato correspondente)"
    text = " ".join(str(value).split())
    if len(text) > maximum:
        return text[:maximum - 1] + "…"
    return text


def build_summary(
    report_dir: Path,
    max_samples: int = 70,
    max_per_resource: int = 6,
    max_text_chars: int = 110,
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
    string_rows = load_strings(report_dir)
    changed, per_path_counts = pair_changed_strings(string_rows)

    category_counts = inventory.get("category_counts", {})
    extension_counts = inventory.get("extension_counts", {})
    output: list[str] = [
        "=== RESUMO LOCAL XENOSAGA EPISODE I — PARTE 44 ===",
        f"ZIP de origem: {inventory.get('source_zip', '(desconhecido)')}",
        f"Recursos no pacote: {inventory.get('resources', len(resource_rows))}",
        f"Lados verificados por SHA-256: {inventory.get('sides_verified', 'n/d')}",
        f"Bytes lógicos verificados: {inventory.get('logical_payload_bytes_verified', 'n/d')}",
        f"Lados varridos em busca de strings: {inventory.get('string_sides_scanned', 'n/d')}",
        f"Lados ignorados por limite de tamanho: {inventory.get('string_sides_skipped_size_limit', 'n/d')}",
        f"Registros candidatos extraídos: {len(string_rows)}",
        f"Candidatos diferentes por posição/codificação: {len(changed)}",
        "",
        "=== CATEGORIAS DE RECURSOS ===",
    ]
    for name, count in sorted(category_counts.items(), key=lambda item: (-item[1], item[0])):
        output.append(f"{name}: {count}")

    output.extend(["", "=== EXTENSÕES MAIS FREQUENTES ==="])
    for name, count in sorted(extension_counts.items(), key=lambda item: (-item[1], item[0]))[:25]:
        output.append(f"{name}: {count}")

    output.extend(["", "=== ARQUIVOS COM MAIS CANDIDATOS DIFERENTES ==="])
    inventory_by_path = {row.get("path"): row for row in resource_rows if isinstance(row.get("path"), str)}
    changed.sort(key=lambda row: (
        CATEGORY_PRIORITY.get(inventory_by_path.get(row["path"], {}).get("category", ""), 99),
        row["path"].casefold(),
        row["offset"],
    ))
    ranked_paths = sorted(
        per_path_counts.items(),
        key=lambda item: (
            CATEGORY_PRIORITY.get(inventory_by_path.get(item[0], {}).get("category", ""), 99),
            -item[1],
            item[0].casefold(),
        ),
    )
    for path, count in ranked_paths[:100]:
        row = inventory_by_path.get(path, {})
        output.append(f"[{row.get('category', 'unknown')}] {path} — {count} candidato(s)")

    output.extend(["", f"=== AMOSTRA DE CANDIDATOS DIFERENTES (MÁXIMO {max_samples}) ==="])
    emitted = 0
    per_path_emitted: Counter[str] = Counter()
    for item in changed:
        path = item["path"]
        if per_path_emitted[path] >= max_per_resource:
            continue
        row = inventory_by_path.get(path, {})
        category = row.get("category", "unknown")
        output.append(
            f"\n[{category}] {path} @0x{item['offset']:X} ({item['encoding']})"
        )
        output.append(f"  ORIGINAL: {_truncate(item['original'], max_text_chars)}")
        output.append(f"  PT-BR:    {_truncate(item['translated'], max_text_chars)}")
        emitted += 1
        per_path_emitted[path] += 1
        if emitted >= max_samples:
            break

    if not changed:
        output.append("Nenhuma diferença de string alinhada por offset/codificação foi encontrada; revisar inventário e formatos proprietários.")
    else:
        output.append(f"\nAmostras exibidas: {emitted}; diferenças candidatas totais: {len(changed)}.")
        output.append("NOTA: extração heurística; offsets podem mudar e os formatos proprietários exigem validação por parser específico.")

    result = "\n".join(output) + "\n"
    if len(result.encode("utf-8")) > 256 * 1024:
        raise ValueError("Resumo excedeu 256 KiB; reduza --max-samples.")
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reports", required=True, type=Path)
    parser.add_argument("--max-samples", type=int, default=70)
    parser.add_argument("--max-per-resource", type=int, default=6)
    parser.add_argument("--max-text-chars", type=int, default=110)
    parser.add_argument("--output", type=Path, help="optional UTF-8 text output file")
    args = parser.parse_args(argv)
    try:
        result = build_summary(
            args.reports,
            max_samples=args.max_samples,
            max_per_resource=args.max_per_resource,
            max_text_chars=args.max_text_chars,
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
