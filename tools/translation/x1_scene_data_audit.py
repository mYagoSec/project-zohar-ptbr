#!/usr/bin/env python3
"""Aggregate-only audit for Episode I scene text and item/event-item tables.

The output intentionally excludes every source text/name/description cell. It reports only
file names, row counts, heuristic signal counts, numeric table IDs, quantities and money.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path


# Only columns that contain player-visible text are scanned. Reference labels such as
# "[subject]" and numeric item references are deliberately excluded.
EXPECTED_PROGRAM_TEXT_TABLES = (
    "scripts/system.csv",
    "menus.csv",
    "battle.csv",
    "title-and-terminal.csv",
    "card-game.csv",
    "casino.csv",
    "agws-game.csv",
    "sound.csv",
)

HUMAN_TEXT_TABLES = {
    "tables/terminal/pages.csv": ("text",),
    "tables/terminal/mails.csv": ("subject", "sender"),
    "tables/terminal/keywords.csv": ("title",),
    "tables/terminal/plugins.csv": ("name", "description"),
    "tables/terminal/guide.csv": ("speaker", "text"),
    "tables/menus/save-places.csv": ("area", "place"),
    "tables/menus/segment-texts.csv": ("text",),
    "tables/field/event-items.csv": ("name", "description"),
    "tables/minigames/casino-prizes.csv": ("name", "description"),
    "tables/minigames/casino-offers.csv": ("description",),
    # mail-tree.csv repeats display-only subject labels from mails.csv; it has no
    # independently editable player-facing text field.
}


def _compile_pattern(dotnet_pattern: str) -> re.Pattern:
    # The diagnostic owns the canonical .NET regex. Translate only its Unicode-letter token
    # to Python's Unicode-word equivalent; all other regex syntax is shared here.
    python_pattern = dotnet_pattern.replace(r"\p{L}", r"^\W\d_")
    try:
        return re.compile(python_pattern)
    except re.error as exc:
        raise ValueError(f"Could not translate/compile the diagnostic regex: {exc}") from exc


def _rows(path: Path, required_columns):
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames is None:
            raise ValueError(f"{path}: CSV has no header")
        missing = [name for name in required_columns if name not in reader.fieldnames]
        if missing:
            raise ValueError(f"{path}: missing columns: {', '.join(missing)}")
        for row_number, row in enumerate(reader, start=2):
            yield row_number, row


def _integer(value, path: Path, row_number: int, field: str, allow_reference_label: bool = False) -> int:
    raw = str(value).strip()
    if allow_reference_label:
        # named_rows() may render a numeric reference as "73 (display name)". Keep only its ID.
        match = re.fullmatch(r"([+-]?\d+)(?:\s+\([\s\S]*\))?", raw)
        if not match:
            raise ValueError(f"{path}: invalid integer in {field} at CSV row {row_number}")
        raw = match.group(1)
    try:
        return int(raw, 10)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{path}: invalid integer in {field} at CSV row {row_number}") from exc


def _scene_kind(filename: str) -> str:
    upper = filename.upper()
    if re.match(r"^SCE\d+", upper):
        return "SCE"
    if re.match(r"^ST\d+", upper):
        return "ST"
    return "other"


def _text_table_audit(root: Path, pattern: re.Pattern):
    summary = {
        "expected_tables": len(HUMAN_TEXT_TABLES),
        "available_tables": 0,
        "missing_tables": [],
        "rows": 0,
        "nonempty_cells": 0,
        "signals": 0,
        "by_table": {},
    }
    ledger_tables = []

    for relative, fields in HUMAN_TEXT_TABLES.items():
        path = root / relative
        if not path.is_file():
            summary["missing_tables"].append(relative)
            continue

        table_rows = 0
        row_ids = []
        field_stats = {
            field: {"nonempty": 0, "signals": 0}
            for field in fields
        }
        field_ids = {field: [] for field in fields}

        for row_number, row in _rows(path, ("id", *fields)):
            table_rows += 1
            row_id = (row.get("id") or "").strip()
            if not row_id:
                raise ValueError(f"{path}: empty id at CSV row {row_number}")
            row_ids.append(row_id)
            for field in fields:
                value = row.get(field) or ""
                if value.strip():
                    field_stats[field]["nonempty"] += 1
                    if pattern.search(value):
                        field_stats[field]["signals"] += 1
                        field_ids[field].append(row_id)

        summary["available_tables"] += 1
        summary["rows"] += table_rows
        summary["nonempty_cells"] += sum(v["nonempty"] for v in field_stats.values())
        summary["signals"] += sum(v["signals"] for v in field_stats.values())
        summary["by_table"][relative] = {
            "rows": table_rows,
            "fields": field_stats,
        }
        ledger_tables.append({
            "table": relative,
            "rows": table_rows,
            "row_ids": row_ids,
            "fields": {
                field: {
                    "nonempty": field_stats[field]["nonempty"],
                    "signals": field_stats[field]["signals"],
                    "signal_ids": field_ids[field],
                }
                for field in fields
            },
        })

    return summary, ledger_tables


def _program_text_catalog_audit(root: Path, pattern: re.Pattern):
    """Map every non-scene text-table CSV by row ID, never copying its text."""
    text_root = Path(root) / "text"
    if not text_root.is_dir():
        raise ValueError(f"Program text catalog folder not found: {text_root}")

    expected = {name.casefold() for name in EXPECTED_PROGRAM_TEXT_TABLES}
    found_names = set()
    summary = {
        "expected_tables": len(EXPECTED_PROGRAM_TEXT_TABLES),
        "files": 0,
        "missing_expected": [],
        "extra_tables": [],
        "rows": 0,
        "nonempty_cells": 0,
        "signals": 0,
        "by_table": {},
    }
    ledger_tables = []

    for path in sorted(text_root.rglob("*.csv")):
        relative = path.relative_to(text_root).as_posix()
        if relative.casefold().startswith("scenes/"):
            continue

        table_rows = 0
        nonempty = 0
        signals = 0
        row_ids = []
        signal_ids = []
        for row_number, row in _rows(path, ("id", "text")):
            table_rows += 1
            row_id = (row.get("id") or "").strip()
            if not row_id:
                raise ValueError(f"{path}: empty id at CSV row {row_number}")
            row_ids.append(row_id)
            value = row.get("text") or ""
            if value.strip():
                nonempty += 1
                if pattern.search(value):
                    signals += 1
                    signal_ids.append(row_id)

        key = relative.casefold()
        found_names.add(key)
        summary["files"] += 1
        summary["rows"] += table_rows
        summary["nonempty_cells"] += nonempty
        summary["signals"] += signals
        summary["by_table"][relative] = {
            "rows": table_rows,
            "nonempty": nonempty,
            "signals": signals,
        }
        ledger_tables.append({
            "table": relative,
            "rows": table_rows,
            "row_ids": row_ids,
            "signals": signals,
            "signal_ids": signal_ids,
        })

    summary["missing_expected"] = sorted(expected - found_names)
    summary["extra_tables"] = sorted(found_names - expected)
    return summary, ledger_tables


def audit(root: Path, dotnet_pattern: str, top_limit: int = 20):
    root = Path(root)
    scene_root = root / "text" / "scenes"
    item_boxes_path = root / "tables" / "field" / "item-boxes.csv"
    event_items_path = root / "tables" / "field" / "event-items.csv"
    if not scene_root.is_dir():
        raise ValueError(f"Scene CSV folder not found: {scene_root}")
    for path in (item_boxes_path, event_items_path):
        if not path.is_file():
            raise ValueError(f"Required exported table not found: {path}")

    pattern = _compile_pattern(dotnet_pattern)
    family_totals = {
        name: {"files": 0, "rows": 0, "signals": 0}
        for name in ("ST", "SCE", "other")
    }
    scene_stats = []
    scene_ledger = []
    for path in sorted(scene_root.rglob("*.csv")):
        kind = _scene_kind(path.name)
        rows = 0
        signals = 0
        row_ids = []
        signal_ids = []
        for row_number, row in _rows(path, ("id", "text")):
            rows += 1
            row_id = (row.get("id") or "").strip()
            if not row_id:
                raise ValueError(f"{path}: empty id at CSV row {row_number}")
            row_ids.append(row_id)
            value = row.get("text") or ""
            if pattern.search(value):
                signals += 1
                signal_ids.append(row_id)
        totals = family_totals[kind]
        totals["files"] += 1
        totals["rows"] += rows
        totals["signals"] += signals
        percent = round((signals * 100.0 / rows), 1) if rows else 0.0
        relative = path.relative_to(scene_root).as_posix()
        scene_stats.append({
            "file": relative,
            "kind": kind,
            "rows": rows,
            "signals": signals,
            "percent": percent,
        })
        scene_ledger.append({
            "file": relative,
            "kind": kind,
            "rows": rows,
            "signals": signals,
            "row_ids": row_ids,
            "signal_ids": signal_ids,
        })

    scene_stats.sort(key=lambda entry: (-entry["signals"], -entry["percent"], entry["file"]))
    scene_ledger.sort(key=lambda entry: entry["file"])
    scene_files = sum(group["files"] for group in family_totals.values())
    scene_rows = sum(group["rows"] for group in family_totals.values())
    scene_signals = sum(group["signals"] for group in family_totals.values())

    high_rows = []
    item_box_count = 0
    effective_high_rows = 0
    for row_number, row in _rows(item_boxes_path, ("id", "kind", "item", "count", "money")):
        item_box_count += 1
        if (row.get("kind") or "").strip().lower() != "event_item":
            continue
        item_id = _integer(row.get("item"), item_boxes_path, row_number, "item", allow_reference_label=True)
        if item_id <= 72:
            continue
        row_id = _integer(row.get("id"), item_boxes_path, row_number, "id")
        count = _integer(row.get("count"), item_boxes_path, row_number, "count")
        money = _integer(row.get("money"), item_boxes_path, row_number, "money")
        if money == 0 and count > 0:
            effective_high_rows += 1
        high_rows.append({
            "id": row_id,
            "item": item_id,
            "count": count,
            "money": money,
        })

    event_item_count = 0
    max_event_item_id = None
    for row_number, row in _rows(event_items_path, ("id",)):
        event_item_count += 1
        value = _integer(row.get("id"), event_items_path, row_number, "id")
        max_event_item_id = value if max_event_item_id is None else max(max_event_item_id, value)

    program_text_summary, program_text_ledger = _program_text_catalog_audit(root, pattern)
    human_summary, human_ledger = _text_table_audit(root, pattern)
    return {
        "scene": {
            "files": scene_files,
            "rows": scene_rows,
            "signals": scene_signals,
            "by_kind": family_totals,
            "top_files": scene_stats[:max(0, top_limit)],
        },
        "program_text_catalog": program_text_summary,
        "human_text_tables": human_summary,
        "item_boxes": {
            "rows": item_box_count,
            "high_event_item_rows": high_rows,
            "effective_high_event_item_rows": effective_high_rows,
        },
        "event_items": {
            "rows": event_item_count,
            "max_id": max_event_item_id,
        },
        "coverage_ledger": {
            "schema": "x1-local-text-coverage-ledger-v3",
            "scenes": scene_ledger,
            "program_text_tables": program_text_ledger,
            "human_text_tables": human_ledger,
        },
    }


def _is_within(path: Path, directory: Path) -> bool:
    try:
        path.resolve().relative_to(directory.resolve())
        return True
    except ValueError:
        return False


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path, help="zmod diagnostic extraction root")
    parser.add_argument("--pattern", required=True, help="the exact PT-BR regex used by the PowerShell diagnostic")
    parser.add_argument("--top", type=int, default=20, help="number of ranked scene files to emit")
    parser.add_argument(
        "--ledger-out", type=Path,
        help="optional local JSON file containing only scene/table paths, IDs and aggregate counts; must be outside --root",
    )
    args = parser.parse_args(argv)
    if args.top < 0:
        parser.error("--top must not be negative")
    try:
        result = audit(args.root, args.pattern, args.top)
        ledger = result.pop("coverage_ledger")
        if args.ledger_out:
            ledger_path = args.ledger_out.expanduser().resolve()
            if _is_within(ledger_path, args.root):
                raise ValueError("--ledger-out must be outside --root; keep the extracted files unchanged")
            ledger_path.parent.mkdir(parents=True, exist_ok=True)
            ledger_path.write_text(json.dumps(ledger, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            result["coverage_ledger"] = {
                "path": str(ledger_path),
                "scene_files": len(ledger["scenes"]),
                "program_text_tables": len(ledger["program_text_tables"]),
                "human_text_tables": len(ledger["human_text_tables"]),
                "includes_text_values": False,
            }
        else:
            result["coverage_ledger"] = {
                "written": False,
                "scene_files": len(ledger["scenes"]),
                "program_text_tables": len(ledger["program_text_tables"]),
                "human_text_tables": len(ledger["human_text_tables"]),
                "hint": "pass --ledger-out to write the ID-only ledger outside --root",
            }
    except (OSError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
