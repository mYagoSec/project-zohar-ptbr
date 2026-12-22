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


def _compile_pattern(dotnet_pattern: str) -> re.Pattern:
    # The diagnostic owns the canonical .NET regex. Translate only its Unicode-letter token
    # to Python's Unicode word-letter equivalent; all other regex syntax is shared here.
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
        match = re.fullmatch(r"([+-]?\\d+)(?:\\s+\\([\\s\\S]*\\))?", raw)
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
    for path in sorted(scene_root.rglob("*.csv")):
        kind = _scene_kind(path.name)
        rows = 0
        signals = 0
        for row_number, row in _rows(path, ("id", "text")):
            rows += 1
            if pattern.search(row.get("text") or ""):
                signals += 1
        totals = family_totals[kind]
        totals["files"] += 1
        totals["rows"] += rows
        totals["signals"] += signals
        percent = round((signals * 100.0 / rows), 1) if rows else 0.0
        scene_stats.append({
            "file": path.relative_to(scene_root).as_posix(),
            "kind": kind,
            "rows": rows,
            "signals": signals,
            "percent": percent,
        })

    scene_stats.sort(key=lambda entry: (-entry["signals"], -entry["percent"], entry["file"]))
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

    return {
        "scene": {
            "files": scene_files,
            "rows": scene_rows,
            "signals": scene_signals,
            "by_kind": family_totals,
            "top_files": scene_stats[:max(0, top_limit)],
        },
        "item_boxes": {
            "rows": item_box_count,
            "high_event_item_rows": high_rows,
            "effective_high_event_item_rows": effective_high_rows,
        },
        "event_items": {
            "rows": event_item_count,
            "max_id": max_event_item_id,
        },
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path, help="zmod diagnostic extraction root")
    parser.add_argument("--pattern", required=True, help="the exact PT-BR regex used by the PowerShell diagnostic")
    parser.add_argument("--top", type=int, default=20, help="number of ranked scene files to emit")
    args = parser.parse_args(argv)
    if args.top < 0:
        parser.error("--top must not be negative")
    try:
        result = audit(args.root, args.pattern, args.top)
    except (OSError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
