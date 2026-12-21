#!/usr/bin/env python3
"""Correlate selected Episode I executable strings with Project Zohar text-table keys.

The input is the JSON row dump produced by Godsibb's Xenosaga I extractor:
    python txfam_ovl.py dump --iso YOUR_LOCAL_DISC.iso --out rows.json

This tool is deliberately report-only. It reads that local JSON and the checked-in
Zohar source/table definitions, then writes a local JSON mapping report. It does not
read or modify an ISO, create a mod, or write extracted game text into this repository.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple

ROOT = Path(__file__).resolve().parents[2]
SOURCE_C = ROOT / "games" / "x1" / "src" / "ov01" / "data_eth_name_get.c"
TEXT_TABLE = ROOT / "games" / "x1" / "text" / "ov01.en.txt"
MAIN_SOURCE_C = ROOT / "games" / "x1" / "src" / "main" / "e_battle_win_open.c"
MAIN_POINTER_SOURCES = (
    MAIN_SOURCE_C,
    ROOT / "games" / "x1" / "src" / "main" / "menu_tec.c",
    ROOT / "games" / "x1" / "src" / "main" / "menu_para_pt_rate_get.c",
    ROOT / "games" / "x1" / "src" / "main" / "menu_skill.c",
    ROOT / "games" / "x1" / "src" / "main" / "menu_ether.c",
    ROOT / "games" / "x1" / "src" / "main" / "menu_1.c",
    ROOT / "games" / "x1" / "src" / "main" / "menu_agws_para_set.c",
    ROOT / "games" / "x1" / "src" / "main" / "menu_item.c",
    ROOT / "games" / "x1" / "src" / "main" / "menu_shop.c",
    ROOT / "games" / "x1" / "src" / "main" / "menu_system.c",
    ROOT / "games" / "x1" / "src" / "main" / "menu_top_command_check.c",
    ROOT / "games" / "x1" / "src" / "main" / "file.c",
    ROOT / "games" / "x1" / "src" / "main" / "game_disk_change.c",
    ROOT / "games" / "x1" / "src" / "main" / "game_pause_disp.c",
)
MAIN_TEXT_TABLE = ROOT / "games" / "x1" / "text" / "main.en.txt"
OV11_SOURCE = ROOT / "games" / "x1" / "src" / "ov11" / "cajino_get.c"
OV11_TEXT_TABLE = ROOT / "games" / "x1" / "text" / "ov11.en.txt"
OV11_VIEWER_RECORDS = 30
OV11_VIEWER_FIELDS = 2
OV11_VIEWER_CELL = re.compile(
    r"X1_TEXT_POINTER_CELL\s*\(\s*x1_ViewerText\s*\[\s*(\d+)\s*\]\s*\.\s*text"
    r"\s*\[\s*(\d+)\s*\]\s*,\s*X1_TEXT_OV11_([A-Z0-9_]+)\s*\)"
)
OV02_TEXT_TABLE = ROOT / "games" / "x1" / "text" / "ov02.en.txt"
OV02_POINTER_SOURCES = (
    ROOT / "games" / "x1" / "src" / "ov02" / "task_umn_top_win.c",
    ROOT / "games" / "x1" / "src" / "ov02" / "title_hdd_install.c",
    ROOT / "games" / "x1" / "src" / "ov02" / "tsk_umn_mail_pas.c",
    ROOT / "games" / "x1" / "src" / "ov02" / "tsk_umn_plugin_pas.c",
    ROOT / "games" / "x1" / "src" / "ov02" / "tsk_umn_simulation_pas.c",
    ROOT / "games" / "x1" / "src" / "ov02" / "tya_uml.c",
    ROOT / "games" / "x1" / "src" / "ov02" / "umn_guno_data_base_get.c",
)

ARRAY_DECL = re.compile(r"static\s+EthName\s+([A-Za-z_]\w*)\s*\[\s*(\d+)\s*\]\s*=\s*\{")
POINTER_ARRAY_DECL = re.compile(
    r"static\s+(?:const\s+)?char\s*\*\s*([A-Za-z_]\w*)\s*\[\s*([A-Za-z_]\w*|0[xX][0-9A-Fa-f]+|\d+)?\s*\]\s*=\s*\{"
)
POINTER_SCALAR_DECL = re.compile(
    r"static\s+(?:const\s+)?char\s*\*\s*([A-Za-z_]\w*)\s*=\s*(X1_TEXT_CELL\s*\([^;]*?\))\s*;",
    re.DOTALL,
)
ARRAY_COUNT_DEFINE = re.compile(
    r"^\s*#\s*define\s+([A-Za-z_]\w*)\s+(0[xX][0-9A-Fa-f]+|\d+)\b",
    re.MULTILINE,
)
CELL_ID = re.compile(r"X1_TEXT_CELL\s*\(\s*X1_TEXT_([A-Z0-9]+)_([A-Z0-9_]+)\s*\)")
KEY_LINE = re.compile(r"^([a-z][a-z0-9_]*)\s+", re.IGNORECASE)
FIELDS = ("name", "description", "initial")
ORDER_STRIDE = 0x100000


def _matching_brace(text: str, start: int) -> int:
    """Return the matching } for a {, ignoring comments and quoted literals."""
    if start >= len(text) or text[start] != "{":
        raise ValueError("expected an opening brace")
    depth = 0
    quote: Optional[str] = None
    escaped = False
    line_comment = False
    block_comment = False
    i = start
    while i < len(text):
        ch = text[i]
        nxt = text[i + 1] if i + 1 < len(text) else ""
        if line_comment:
            if ch == "\n":
                line_comment = False
        elif block_comment:
            if ch == "*" and nxt == "/":
                block_comment = False
                i += 1
        elif quote:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == quote:
                quote = None
        elif ch == "/" and nxt == "/":
            line_comment = True
            i += 1
        elif ch == "/" and nxt == "*":
            block_comment = True
            i += 1
        elif ch in ("'", '"'):
            quote = ch
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return i
        i += 1
    raise ValueError("unclosed initializer brace")


def _split_top_level(text: str, separator: str = ",") -> List[str]:
    """Split at separators outside braces, parentheses, brackets, comments and quotes."""
    parts: List[str] = []
    start = 0
    braces = parens = brackets = 0
    quote: Optional[str] = None
    escaped = False
    line_comment = False
    block_comment = False
    i = 0
    while i < len(text):
        ch = text[i]
        nxt = text[i + 1] if i + 1 < len(text) else ""
        if line_comment:
            if ch == "\n":
                line_comment = False
        elif block_comment:
            if ch == "*" and nxt == "/":
                block_comment = False
                i += 1
        elif quote:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == quote:
                quote = None
        elif ch == "/" and nxt == "/":
            line_comment = True
            i += 1
        elif ch == "/" and nxt == "*":
            block_comment = True
            i += 1
        elif ch in ("'", '"'):
            quote = ch
        elif ch == "{":
            braces += 1
        elif ch == "}":
            braces -= 1
        elif ch == "(":
            parens += 1
        elif ch == ")":
            parens -= 1
        elif ch == "[":
            brackets += 1
        elif ch == "]":
            brackets -= 1
        elif ch == separator and braces == 0 and parens == 0 and brackets == 0:
            parts.append(text[start:i].strip())
            start = i + 1
        i += 1
    parts.append(text[start:].strip())
    return [part for part in parts if part]


def _cell_key(expression: str, unit: str = "OV01") -> Optional[str]:
    """Convert one Zohar X1_TEXT_CELL enum expression into its unit's text-table key."""
    match = CELL_ID.search(expression)
    if not match or match.group(1) != unit.upper():
        return None
    return match.group(2).lower()


def parse_ethname_tables(source: str) -> Dict[str, List[Dict[str, Optional[str]]]]:
    """Read each static EthName array as ordered name/description/initial cells."""
    tables: Dict[str, List[Dict[str, Optional[str]]]] = {}
    for declaration in ARRAY_DECL.finditer(source):
        table_name = declaration.group(1)
        declared_count = int(declaration.group(2))
        open_at = declaration.end() - 1
        close_at = _matching_brace(source, open_at)
        body = source[open_at + 1:close_at]
        records = _split_top_level(body)
        if len(records) != declared_count:
            raise ValueError(
                f"{table_name}: declaration has {declared_count} records but parsed {len(records)}"
            )

        parsed: List[Dict[str, Optional[str]]] = []
        for index, record in enumerate(records):
            if not record.startswith("{"):
                raise ValueError(f"{table_name}[{index}]: expected a record initializer")
            record_end = _matching_brace(record, 0)
            top_fields = _split_top_level(record[1:record_end])
            if len(top_fields) != 2:
                raise ValueError(f"{table_name}[{index}]: expected name and help fields")
            help_expr = top_fields[1].strip()
            help_fields: List[str] = []
            if help_expr.startswith("{"):
                help_end = _matching_brace(help_expr, 0)
                help_fields = _split_top_level(help_expr[1:help_end])
            if len(help_fields) > 2:
                raise ValueError(f"{table_name}[{index}]: unexpected help-field count")
            values = {
                "name": _cell_key(top_fields[0], "OV01"),
                "description": _cell_key(help_fields[0], "OV01") if help_fields else None,
                "initial": _cell_key(help_fields[1], "OV01") if len(help_fields) > 1 else None,
            }
            parsed.append(values)
        tables[table_name] = parsed
    if not tables:
        raise ValueError("no static EthName tables found in the source")
    return tables


def parse_pointer_cell_arrays(source: str, unit: str = "OV01") -> Dict[str, List[Optional[str]]]:
    """Read static char-pointer arrays and singleton pointers backed by X1_TEXT_CELL."""
    tables: Dict[str, List[Optional[str]]] = {}
    count_defines = {
        name: int(value, 16 if value.lower().startswith("0x") else 10)
        for name, value in ARRAY_COUNT_DEFINE.findall(source)
    }
    for declaration in POINTER_ARRAY_DECL.finditer(source):
        table_name = declaration.group(1)
        extent = declaration.group(2)
        open_at = declaration.end() - 1
        close_at = _matching_brace(source, open_at)
        entries = _split_top_level(source[open_at + 1:close_at])
        keys = [_cell_key(entry, unit) for entry in entries]
        # Arrays of file paths and other non-text pointers are not part of this bridge.
        if not any(key is not None for key in keys):
            continue
        if extent is None:
            declared_count = len(entries)  # unsized C arrays take the initializer's length
        elif extent.isdigit() or extent.lower().startswith("0x"):
            declared_count = int(extent, 16 if extent.lower().startswith("0x") else 10)
        elif extent in count_defines:
            declared_count = count_defines[extent]
        else:
            # A symbolic extent may be defined in an included header. Map only
            # the explicitly initialized prefix; implicit trailing slots remain
            # outside this table and cannot receive a key here.
            declared_count = len(entries)
        if len(entries) != declared_count:
            raise ValueError(
                f"{table_name}: declaration has {declared_count} entries but parsed {len(entries)}"
            )
        if table_name in tables:
            raise ValueError(f"{table_name}: duplicate pointer owner in source")
        tables[table_name] = keys

    for declaration in POINTER_SCALAR_DECL.finditer(source):
        table_name = declaration.group(1)
        key = _cell_key(declaration.group(2), unit)
        if key is None:
            continue
        if table_name in tables:
            raise ValueError(f"{table_name}: pointer owner has both an array and a scalar definition")
        tables[table_name] = [key]
    return tables


ARRAY_CELL_REG = re.compile(
    r"X1_TEXT_ARRAY_CELL\s*\(\s*([A-Za-z_]\w*)\s*,\s*X1_TEXT_([A-Z0-9]+)_([A-Z0-9_]+)\s*\)"
)
POINTER_CELL_REG = re.compile(
    r"X1_TEXT_POINTER_CELL\s*\(\s*([A-Za-z_]\w*)(?:\s*\[\s*(\d+)\s*\])?\s*,"
    r"\s*X1_TEXT_([A-Z0-9]+)_([A-Z0-9_]+)\s*\)"
)


def _merge_registered_cell(
    tables: Dict[str, List[Optional[str]]], owner: str, index: int, key: str
) -> None:
    entries = tables.setdefault(owner, [])
    while len(entries) <= index:
        entries.append(None)
    old_key = entries[index]
    if old_key is not None and old_key != key:
        raise ValueError(
            f"{owner}[{index}]: initializer/registration keys conflict: {old_key} vs {key}"
        )
    entries[index] = key


def parse_registered_text_cells(source: str, unit: str = "OV01") -> Dict[str, List[Optional[str]]]:
    """Read simple identifier/array-index X1_TEXT_ARRAY_CELL and POINTER_CELL registrations."""
    tables: Dict[str, List[Optional[str]]] = {}
    for match in ARRAY_CELL_REG.finditer(source):
        owner, found_unit, suffix = match.groups()
        if found_unit == unit.upper():
            _merge_registered_cell(tables, owner, 0, suffix.lower())
    for match in POINTER_CELL_REG.finditer(source):
        owner, raw_index, found_unit, suffix = match.groups()
        if found_unit == unit.upper():
            _merge_registered_cell(tables, owner, int(raw_index) if raw_index is not None else 0, suffix.lower())
    return tables


def parse_pointer_cell_files(paths: Sequence[Path], unit: str = "OV01") -> Dict[str, List[Optional[str]]]:
    """Merge array initializers and simple registered cells from source files."""
    tables: Dict[str, List[Optional[str]]] = {}
    for path in paths:
        source = Path(path).read_text(encoding="utf-8-sig")
        source_tables = parse_pointer_cell_arrays(source, unit)
        registered = parse_registered_text_cells(source, unit)
        for owner, entries in registered.items():
            for index, key in enumerate(entries):
                if key is not None:
                    _merge_registered_cell(source_tables, owner, index, key)
        for owner, entries in source_tables.items():
            if owner in tables and tables[owner] != entries:
                raise ValueError(f"{owner}: duplicate owner has conflicting cells across source files")
            tables[owner] = entries
    return tables


def parse_registered_pointer_cell_files(
    paths: Sequence[Path], unit: str = "OV02"
) -> Dict[str, List[Optional[str]]]:
    """Map only static pointer arrays/scalars whose text initializers match explicit registrations.

    X1_TEXT_ARRAY_CELL is intentionally excluded: it registers writable character
    buffers, not pointer slots. Nested struct-member expressions are also excluded
    until their containing record layout is proven separately.
    """
    tables: Dict[str, List[Optional[str]]] = {}
    for path in paths:
        source = Path(path).read_text(encoding="utf-8-sig")
        initialized = parse_pointer_cell_arrays(source, unit)
        registered: Dict[str, List[Optional[str]]] = {}
        for match in POINTER_CELL_REG.finditer(source):
            owner, raw_index, found_unit, suffix = match.groups()
            if found_unit == unit.upper():
                _merge_registered_cell(
                    registered, owner, int(raw_index) if raw_index is not None else 0,
                    suffix.lower(),
                )

        if set(initialized) != set(registered):
            missing = sorted(set(initialized) - set(registered))
            uninitialized = sorted(set(registered) - set(initialized))
            details = []
            if missing:
                details.append("pointer initializers without registrations: " + ", ".join(missing))
            if uninitialized:
                details.append("simple registrations without parsed pointer initializers: " + ", ".join(uninitialized))
            raise ValueError(f"{path}: " + "; ".join(details))

        for owner, entries in initialized.items():
            if registered[owner] != entries:
                raise ValueError(
                    f"{path}: {owner}: pointer initializer keys disagree with X1_TEXT_POINTER_CELL registrations"
                )
            if owner in tables:
                raise ValueError(f"{owner}: duplicate static pointer owner across source files")
            tables[owner] = entries

    if not tables:
        raise ValueError(f"no registered static pointer cells found for {unit}")
    return tables


def parse_ov11_viewer_cells(source: str) -> Dict[str, List[Optional[str]]]:
    """Map the two registered pointer fields of each x1_ViewerText record by exact layout.

    OV11 declares 30 eight-byte records. Each contains text[0] and text[1],
    four-byte pointers in the original executable, so txfam_ovl reports slots 0..59.
    Only explicit X1_TEXT_POINTER_CELL registrations are accepted.
    """
    entries: List[Optional[str]] = [None] * (OV11_VIEWER_RECORDS * OV11_VIEWER_FIELDS)
    found = 0
    for match in OV11_VIEWER_CELL.finditer(source):
        record_index, field_index = int(match.group(1)), int(match.group(2))
        key = match.group(3).lower()
        if record_index >= OV11_VIEWER_RECORDS or field_index >= OV11_VIEWER_FIELDS:
            raise ValueError(
                f"x1_ViewerText[{record_index}].text[{field_index}]: outside recovered 30x2 layout"
            )
        slot = record_index * OV11_VIEWER_FIELDS + field_index
        if entries[slot] is not None:
            raise ValueError(f"x1_ViewerText pointer slot {slot}: duplicate registration")
        entries[slot] = key
        found += 1
    if not found:
        raise ValueError("no explicit x1_ViewerText text-cell registrations found")
    return {"x1_ViewerText": entries}


def parse_ov01_keys(text_table: str) -> Set[str]:
    keys: Set[str] = set()
    for line in text_table.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        match = KEY_LINE.match(stripped)
        if match:
            keys.add(match.group(1))
    return keys


def _row_index(value: Any) -> int:
    if isinstance(value, bool):
        raise ValueError("order is boolean, not an integer")
    if isinstance(value, int):
        encoded = value
    elif isinstance(value, float) and value.is_integer():
        encoded = int(value)
    elif isinstance(value, str):
        encoded = int(value, 0)
    else:
        raise ValueError("order is missing or not an integer")
    if encoded < 0:
        raise ValueError("order is negative")
    return encoded // ORDER_STRIDE


def _row_fields(context: Any) -> List[str]:
    if not isinstance(context, str):
        return []
    parts = [part.strip() for part in context.split(";")]
    if len(parts) < 2:
        return []
    # txfam_ovl writes the owner first and the record fields second.
    return [field for field in parts[1].split("/") if field in FIELDS]


def _other_table_owner(context: Any, primary: str, table_names: Set[str]) -> Optional[str]:
    """Find a second table owner, or truncated owner metadata, in txfam_ovl context."""
    if not isinstance(context, str):
        return "missing owner context"
    parts = [part.strip() for part in context.split(";")][2:]
    for part in parts:
        if not part.startswith("also ") or part.startswith("also in "):
            continue
        if "…" in part:
            return "the extractor truncated additional owner names"
        listed = [name.strip() for name in part[len("also "):].split(",")]
        other_tables = sorted(name for name in listed if name in table_names and name != primary)
        if other_tables:
            return "the string is shared with another record table: " + ", ".join(other_tables)
    return None


def _address_from_row_id(source_id: str, prefix: str) -> Optional[str]:
    if not source_id.startswith(prefix):
        return None
    raw = source_id[len(prefix):]
    if not re.fullmatch(r"[0-9A-Fa-f]{1,8}", raw):
        return None
    return f"{int(raw, 16):08x}"


def build_report(
    rows: Sequence[Dict[str, Any]],
    tables: Dict[str, List[Dict[str, Optional[str]]]],
    valid_keys: Set[str],
    pointer_tables: Optional[Dict[str, List[Optional[str]]]] = None,
    *,
    group_prefix: str = "OV01 ",
    source_id_prefix: str = "ovl:OV01.OVL:",
    family: str = "ov01",
    address_map: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    pointer_tables = pointer_tables or {}
    address_map = {str(k).lower(): str(v) for k, v in (address_map or {}).items()}
    all_table_names = set(tables) | set(pointer_tables)
    mapped: List[Dict[str, Any]] = []
    unmapped: List[Dict[str, Any]] = []
    considered = 0

    for row in rows:
        group = row.get("grp")
        if not isinstance(group, str) or not group.startswith(group_prefix):
            continue
        owner = group[len(group_prefix):].strip()
        source_id = row.get("id") if isinstance(row.get("id"), str) else ""
        source_text = row.get("src") if isinstance(row.get("src"), str) else ""
        address = _address_from_row_id(source_id, source_id_prefix)
        direct_key = address_map.get(address) if address else None
        owner_known = owner in all_table_names
        if not owner_known and direct_key is None:
            continue
        considered += 1
        base = {
            "source_id": source_id,
            "source_address": address,
            "source_text": source_text,
            "owner_table": owner,
            "hide": row.get("hide"),
            "lock": row.get("lock"),
            "font": row.get("font"),
        }

        if address is None:
            unmapped.append({**base, "status": "unmapped",
                             "reason": f"row id does not identify {source_id_prefix} plus a hexadecimal address"})
            continue

        context = row.get("ctx")
        context_owner = context.split(";", 1)[0].strip() if isinstance(context, str) else ""
        if context_owner != owner:
            unmapped.append({**base, "status": "unmapped",
                             "reason": "group owner and context owner do not agree"})
            continue
        if owner_known:
            other_owner = _other_table_owner(context, owner, all_table_names)
            if other_owner:
                unmapped.append({**base, "status": "ambiguous", "reason": other_owner})
                continue

        candidates: Set[str] = set()
        fields: List[str] = []
        record_index: Optional[int] = None
        pointer_used = False

        if owner_known:
            try:
                record_index = _row_index(row.get("ord"))
            except (TypeError, ValueError) as exc:
                unmapped.append({**base, "status": "unmapped", "reason": str(exc)})
                continue
            if owner in tables:
                fields = _row_fields(context)
                if not fields:
                    unmapped.append({**base, "record_index": record_index, "status": "unmapped",
                                     "reason": "txfam_ovl context has no recognized record field"})
                    continue
                if record_index >= len(tables[owner]):
                    unmapped.append({**base, "record_index": record_index, "status": "unmapped",
                                     "reason": "record index is outside the source table"})
                    continue
                candidates.update(
                    tables[owner][record_index][field]
                    for field in fields
                    if tables[owner][record_index].get(field)
                )
                pointer_used = True
            else:
                if _row_fields(context):
                    unmapped.append({**base, "record_index": record_index, "fields": _row_fields(context),
                                     "status": "ambiguous",
                                     "reason": "pointer-array owner unexpectedly has record-field metadata"})
                    continue
                if record_index >= len(pointer_tables[owner]):
                    unmapped.append({**base, "record_index": record_index, "status": "unmapped",
                                     "reason": "record index is outside the pointer array"})
                    continue
                pointer_key = pointer_tables[owner][record_index]
                if pointer_key:
                    candidates.add(pointer_key)
                    fields = ["text"]
                    pointer_used = True
                elif direct_key is not None:
                    unmapped.append({**base, "record_index": record_index, "status": "ambiguous",
                                     "reason": "the pointer-array slot has no X1_TEXT_CELL, but an address map proposes a key"})
                    continue

        if direct_key is not None:
            if direct_key not in valid_keys:
                unmapped.append({**base, "candidate_keys": [direct_key], "status": "unmapped",
                                 "reason": "the recovered address maps to a key absent from the selected Zohar text table"})
                continue
            candidates.add(direct_key)

        if not candidates:
            if owner_known:
                unmapped.append({**base, "record_index": record_index, "fields": fields,
                                 "status": "unmapped",
                                 "reason": "the source C cell is not backed by an X1_TEXT_CELL key"})
            continue
        if len(candidates) != 1:
            unmapped.append({**base, "record_index": record_index, "fields": fields,
                             "candidate_keys": sorted(candidates), "status": "ambiguous",
                             "reason": "the recovered ELF address and structural pointer/index mapping disagree"})
            continue

        key = next(iter(candidates))
        if key not in valid_keys:
            unmapped.append({**base, "record_index": record_index, "fields": fields,
                             "candidate_keys": [key], "status": "unmapped",
                             "reason": "the source key is absent from the selected Zohar text table"})
            continue

        methods = []
        if direct_key is not None:
            methods.append("elf-address")
        if pointer_used:
            methods.append("pointer-index")
        mapped.append({
            **base,
            "record_index": record_index,
            "fields": fields or ["address"],
            "zohar_key": key,
            "mapping_method": "+".join(methods) if methods else "unknown",
            "status": "mapped",
        })

    by_key: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for entry in mapped:
        by_key[entry["zohar_key"]].append(entry)

    conflicts: Set[str] = set()
    for key, entries in by_key.items():
        values = {entry["source_text"] for entry in entries}
        if len(values) > 1:
            conflicts.add(key)

    if conflicts:
        still_mapped = []
        for entry in mapped:
            if entry["zohar_key"] in conflicts:
                unmapped.append({
                    **entry,
                    "status": "conflict",
                    "reason": "multiple executable strings resolve to this Zohar key with different source text",
                })
            else:
                still_mapped.append(entry)
        mapped = still_mapped

    return {
        "schema": "zohar-x1-elf-text-bridge-v1",
        "family": family,
        "input_format": "JessiGodsibb Xenosaga I txfam_ovl.dump rows.json",
        "method": f"{group_prefix.strip()} symbol/index and recovered ELF address -> X1_TEXT_CELL key",
        "counts": {
            "input_rows": len(rows),
            "matched_rows": considered,
            "record_table_rows": sum(1 for item in mapped if item["owner_table"] in tables),
            "pointer_array_rows": sum(1 for item in mapped if item["owner_table"] in pointer_tables),
            "address_map_rows": sum(1 for item in mapped if "elf-address" in item["mapping_method"]),
            "mapped": len(mapped),
            "unmapped_or_ambiguous": len(unmapped),
            "key_conflicts": len(conflicts),
            "ignored_non_table_rows": len(rows) - considered,
        },
        "mappings": mapped,
        "unmapped": unmapped,
        "notes": [
            "This is a local correlation report, not an import-ready translation mod.",
            "Hidden and locked source rows remain flagged; they are not silently promoted to importable text.",
            "Structural pointer/index and recovered ELF-address mappings are checked against each other when both are available.",
            "The recovered MAIN address map is metadata only; it contains addresses and text-table keys, not game text.",
            "The source text is copied only into the generated local report; do not commit that report.",
        ],
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rows-json", required=True, type=Path,
                        help="local rows.json created by txfam_ovl.py dump")
    parser.add_argument("--out", required=True, type=Path,
                        help="where to write the local mapping report JSON")
    parser.add_argument("--family", choices=("ov01", "main", "ov02", "ov11"), default="ov01",
                        help="executable family to correlate (default: OV01 overlay)")
    parser.add_argument("--source-ov02-c", type=Path, action="append", default=None,
                        help="OV02 source with explicit static pointer-cell registrations (repeatable)")
    parser.add_argument("--ov02-text-table", type=Path, default=OV02_TEXT_TABLE,
                        help="Zohar ov02.en.txt (default: this fork table)")
    parser.add_argument("--source-ov11-c", type=Path, default=OV11_SOURCE,
                        help="OV11 cajino_get.c with registered gallery viewer cells")
    parser.add_argument("--ov11-text-table", type=Path, default=OV11_TEXT_TABLE,
                        help="Zohar ov11.en.txt (default: this fork table)")
    parser.add_argument("--source-c", type=Path, default=SOURCE_C,
                        help="Zohar data_eth_name_get.c (default: this fork's source)")
    parser.add_argument("--text-table", type=Path, default=TEXT_TABLE,
                        help="Zohar ov01.en.txt (default: this fork's table)")
    parser.add_argument("--source-menu-c", type=Path,
                        default=ROOT / "games" / "x1" / "src" / "ov01" / "menu.c",
                        help="Zohar OV01 menu.c with direct text-cell pointer arrays")
    parser.add_argument("--source-main-c", type=Path, action="append", default=None,
                        help="Zohar main-program source with direct text-cell pointer arrays (repeatable; defaults to six mapped sources)")
    parser.add_argument("--main-text-table", type=Path, default=MAIN_TEXT_TABLE,
                        help="Zohar main.en.txt (default: this fork's table)")
    parser.add_argument("--main-address-map", type=Path,
                        default=ROOT / "tools" / "translation" / "x1_main_elf_text_addresses.json",
                        help="recovered MAIN ELF address-to-key metadata map")
    args = parser.parse_args(argv)

    try:
        raw_rows = json.loads(args.rows_json.read_text(encoding="utf-8-sig"))
        if isinstance(raw_rows, dict):
            raw_rows = raw_rows.get("rows")
        if not isinstance(raw_rows, list) or not all(isinstance(r, dict) for r in raw_rows):
            raise ValueError("rows-json must contain a JSON array of row objects")
        if args.family == "ov01":
            source = args.source_c.read_text(encoding="utf-8-sig")
            menu_source = args.source_menu_c.read_text(encoding="utf-8-sig")
            text_table = args.text_table.read_text(encoding="utf-8-sig")
            tables = parse_ethname_tables(source)
            pointer_tables = parse_pointer_cell_arrays(source, "OV01")
            menu_pointer_tables = parse_pointer_cell_arrays(menu_source, "OV01")
            duplicates = set(pointer_tables) & set(menu_pointer_tables)
            if duplicates:
                raise ValueError(f"duplicate pointer-table owners across source files: {sorted(duplicates)}")
            pointer_tables.update(menu_pointer_tables)
            valid_keys = parse_ov01_keys(text_table)
            report = build_report(raw_rows, tables, valid_keys, pointer_tables, family="ov01")
        elif args.family == "main":
            main_source_paths = args.source_main_c or MAIN_POINTER_SOURCES
            main_text_table = args.main_text_table.read_text(encoding="utf-8-sig")
            address_data = json.loads(args.main_address_map.read_text(encoding="utf-8-sig"))
            if address_data.get("schema") != "zohar-x1-main-elf-text-address-map-v1":
                raise ValueError("main-address-map has an unknown schema")
            main_address_map = address_data.get("addresses")
            if not isinstance(main_address_map, dict):
                raise ValueError("main-address-map has no address dictionary")
            if any(
                not re.fullmatch(r"[0-9a-fA-F]{8}", str(address))
                or not isinstance(key, str)
                for address, key in main_address_map.items()
            ):
                raise ValueError("main-address-map contains an invalid address or key")
            main_pointer_tables = parse_pointer_cell_files(main_source_paths, "MAIN")
            main_valid_keys = parse_ov01_keys(main_text_table)
            report = build_report(
                raw_rows, {}, main_valid_keys, main_pointer_tables,
                group_prefix="SLUS_204.69 ", source_id_prefix="ovl:SLUS_204.69:", family="main",
                address_map=main_address_map,
            )
        elif args.family == "ov02":
            ov02_source_paths = args.source_ov02_c or OV02_POINTER_SOURCES
            ov02_text_table = args.ov02_text_table.read_text(encoding="utf-8-sig")
            ov02_pointer_tables = parse_registered_pointer_cell_files(ov02_source_paths, "OV02")
            ov02_valid_keys = parse_ov01_keys(ov02_text_table)
            report = build_report(
                raw_rows, {}, ov02_valid_keys, ov02_pointer_tables,
                group_prefix="OV02 ", source_id_prefix="ovl:OV02.OVL:", family="ov02",
            )
        else:
            ov11_source = args.source_ov11_c.read_text(encoding="utf-8-sig")
            ov11_text_table = args.ov11_text_table.read_text(encoding="utf-8-sig")
            ov11_pointer_tables = parse_ov11_viewer_cells(ov11_source)
            ov11_valid_keys = parse_ov01_keys(ov11_text_table)
            report = build_report(
                raw_rows, {}, ov11_valid_keys, ov11_pointer_tables,
                group_prefix="OV11 ", source_id_prefix="ovl:OV11.OVL:", family="ov11",
            )
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    counts = report["counts"]
    print(
        f"{report['family']} bridge: "
        f"{counts['mapped']} mapped, "
        f"{counts['unmapped_or_ambiguous']} unresolved, "
        f"{counts['key_conflicts']} key conflicts; "
        f"report: {args.out}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
