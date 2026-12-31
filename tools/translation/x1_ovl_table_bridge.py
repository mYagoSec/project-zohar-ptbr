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
OV10_TEXT_TABLE = ROOT / "games" / "x1" / "text" / "ov10.en.txt"
OV10_ADDRESS_MAP = ROOT / "tools" / "translation" / "x1_ov10_elf_text_addresses.json"
OV11_ADDRESS_MAP = ROOT / "tools" / "translation" / "x1_ov11_elf_text_addresses.json"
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
OV12_TEXT_TABLE = ROOT / "games" / "x1" / "text" / "ov12.en.txt"
OV12_ADDRESS_MAP = ROOT / "tools" / "translation" / "x1_ov12_elf_text_addresses.json"
OV12_RG_DISP_SOURCE = ROOT / "games" / "x1" / "src" / "ov12" / "rg_disp.c"
OV12_XRG_EVENT_SOURCE = ROOT / "games" / "x1" / "src" / "ov12" / "xrg_event.c"
OV12_RG_WPN_PIC_COUNT = 36
OV12_RG_WPN_PIC_RECORD_BYTES = 32
OV12_RG_WPN_PIC_RECORD_WORDS = 8
OV12_EVENT_WEAPON_COUNT = 41
OV12_EVENT_WEAPON_RECORD_BYTES = 8
OV12_EVENT_WEAPON_RECORD_WORDS = 2

# Retail extractor group labels differ from the decompiled C owners only by
# punctuation. Keep this allow-list explicit; never normalize arbitrary names.
# Retail readback labels use dotted owner names; alias only the source group
# whose exact pointer initializer and registrations prove the C owner.
MAIN_OWNER_ALIASES = {
    "msg00.1": "msg00_1_0036DB30",
}
OV02_OWNER_ALIASES = {
    "moji00.0": "moji00_0",
    "moji01.1": "moji01_1",
    "mes.7": "mes_7",
    "text2.2": "text2_2",
    "text2.4": "text2_4",
    "sikaku.1": "sikaku_1",
    "text.2": "text_2",
    "msg00.1.00A10C48": "msg00_1_00A10C48",
    "msg00.4": "msg00_4",
}
OV12_OWNER_ALIASES = {
    # The event-weapon names are cross-checked against recovered ELF addresses.
    # s_aWepPicTbl.0 is intentionally omitted: those are picture lookup IDs,
    # not player-facing text (rg_disp.c compares them with strcasecmp).
    "s_aWepTbl.0": "s_aWepTbl_0",
}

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

STATIC_TEXT_ARRAY_DECL = re.compile(
    r"\b(?:(?:static|extern|const)\s+)*(?:unsigned\s+)?char\s+([A-Za-z_]\w*)"
    r"\s*\[\s*(\d+)\s*\]\s*=\s*X1_TEXT_ARRAY\s*\(\s*X1_TEXT_([A-Z0-9]+)_([A-Z0-9_]+)\s*\)\s*;"
)

POINTER_CELL_REG = re.compile(
    r"X1_TEXT_POINTER_CELL\s*\(\s*([A-Za-z_]\w*)(?:\s*\[\s*(\d+)\s*\])?\s*,"
    r"\s*X1_TEXT_([A-Z0-9]+)_([A-Z0-9_]+)\s*\)"
)

DIRECT_TEXT_CALL = re.compile(
    r"x1_text\s*\(\s*X1_TEXT_([A-Z0-9]+)_([A-Z0-9_]+)\s*\)"
)
FUNCTION_DECL = re.compile(
    r"(?m)^[ \t]*(?:(?:static|inline|extern|const|unsigned|signed|volatile|struct|enum)\s+)*"
    r"(?:[A-Za-z_]\w*\s+|\*\s*)+([A-Za-z_]\w*)\s*\("
)

NESTED_POINTER_CELL_REG = re.compile(
    r"X1_TEXT_POINTER_CELL\s*\(\s*([A-Za-z_]\w*)\s*\.\s*([A-Za-z_]\w*)"
    r"\s*\[\s*(\d+)\s*\]\s*,\s*X1_TEXT_([A-Z0-9]+)_([A-Z0-9_]+)\s*\)"
)
STRUCT_POINTER_OBJECT = re.compile(
    r"\bstruct\s+([A-Za-z_]\w*)\s+([A-Za-z_]\w*)\s*=\s*\{"
)
STRUCT_POINTER_LAYOUT = re.compile(
    r"\bstruct\s+{type_name}\s*\{{\s*const\s+char\s*\*\s*{member}\s*"
    r"\[\s*(\d+)\s*\]\s*;\s*\}}",
    re.DOTALL,
)


def parse_registered_struct_pointer_tables(
    source: str, unit: str = "OV02"
) -> Dict[str, List[Optional[str]]]:
    """Map nested member pointers only when their complete C layout is proven.

    This accepts only one-member structs whose sole field is a fixed-size
    const-char pointer array, and verifies every initializer against its
    explicit X1_TEXT_POINTER_CELL registration. It does not infer arbitrary
    struct offsets or member layouts from naming alone.
    """
    registrations: Dict[str, List[Optional[str]]] = {}
    registered_members: Dict[str, str] = {}
    for match in NESTED_POINTER_CELL_REG.finditer(source):
        owner, member, raw_index, found_unit, suffix = match.groups()
        if found_unit != unit.upper():
            continue
        prior_member = registered_members.setdefault(owner, member)
        if prior_member != member:
            raise ValueError(
                f"{owner}: nested pointer registrations name more than one struct member"
            )
        _merge_registered_cell(registrations, owner, int(raw_index), suffix.lower())

    tables: Dict[str, List[Optional[str]]] = {}
    for owner, registered in registrations.items():
        objects = [
            match for match in STRUCT_POINTER_OBJECT.finditer(source)
            if match.group(2) == owner
        ]
        if len(objects) != 1:
            raise ValueError(
                f"{owner}: expected exactly one initialized struct object, found {len(objects)}"
            )
        declaration = objects[0]
        type_name = declaration.group(1)
        member = registered_members[owner]
        layout_pattern = STRUCT_POINTER_LAYOUT.pattern.format(
            type_name=re.escape(type_name), member=re.escape(member)
        )
        layout = re.search(layout_pattern, source, re.DOTALL)
        if layout is None:
            raise ValueError(
                f"{owner}: {type_name} must be a one-member struct containing "
                f"only const char *{member}[N]"
            )
        declared_count = int(layout.group(1))
        open_at = declaration.end() - 1
        close_at = _matching_brace(source, open_at)
        fields = _split_top_level(source[open_at + 1:close_at])
        if len(fields) != 1:
            raise ValueError(
                f"{owner}: struct initializer no longer contains exactly one pointer-array member"
            )
        field = fields[0]
        designated = re.fullmatch(
            rf"\.{re.escape(member)}\s*=\s*(.+)", field, re.DOTALL
        )
        initializer = designated.group(1).strip() if designated else field
        if not initializer.startswith("{"):
            raise ValueError(f"{owner}: expected an initializer for {member}[N]")
        initializer_end = _matching_brace(initializer, 0)
        if initializer[initializer_end + 1:].strip():
            raise ValueError(f"{owner}: unexpected expression after {member} initializer")
        entries = _split_top_level(initializer[1:initializer_end])
        if len(entries) != declared_count:
            raise ValueError(
                f"{owner}.{member}: declaration has {declared_count} pointer slots "
                f"but initializes {len(entries)}"
            )
        initialized = [_cell_key(entry, unit) for entry in entries]
        if any(key is None for key in initialized):
            raise ValueError(
                f"{owner}.{member}: every pointer slot must be an explicit {unit.upper()} text cell"
            )
        if len(registered) != declared_count or any(key is None for key in registered):
            raise ValueError(
                f"{owner}.{member}: registrations do not cover all {declared_count} pointer slots"
            )
        if registered != initialized:
            raise ValueError(
                f"{owner}.{member}: pointer initializer keys disagree with "
                "X1_TEXT_POINTER_CELL registrations"
            )
        tables[owner] = initialized
    return tables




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
    """Map static pointers only when their initializers match explicit registrations.

    Simple arrays/scalars and nested structs with one proven fixed-size pointer
    array are supported. X1_TEXT_ARRAY_CELL remains excluded because it registers
    writable character buffers, not pointer slots.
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

        nested_structs = parse_registered_struct_pointer_tables(source, unit)
        for owner, entries in nested_structs.items():
            if owner in initialized or owner in registered:
                raise ValueError(f"{owner}: nested struct owner collides with a simple pointer owner")
            initialized[owner] = entries
            registered[owner] = entries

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


def _mask_c_comments_and_literals(source: str) -> str:
    """Keep source offsets while replacing C comments and quoted literals with spaces."""
    chars = list(source)
    quote: Optional[str] = None
    escaped = False
    line_comment = False
    block_comment = False
    i = 0
    while i < len(chars):
        ch = source[i]
        nxt = source[i + 1] if i + 1 < len(source) else ""
        if line_comment:
            if ch == "\n":
                line_comment = False
            else:
                chars[i] = " "
        elif block_comment:
            if ch == "*" and nxt == "/":
                chars[i] = chars[i + 1] = " "
                block_comment = False
                i += 1
            elif ch != "\n":
                chars[i] = " "
        elif quote:
            if ch == "\n":
                chars[i] = "\n"
            else:
                chars[i] = " "
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == quote:
                quote = None
        elif ch == "/" and nxt == "/":
            chars[i] = chars[i + 1] = " "
            line_comment = True
            i += 1
        elif ch == "/" and nxt == "*":
            chars[i] = chars[i + 1] = " "
            block_comment = True
            i += 1
        elif ch in ("'", '"'):
            chars[i] = " "
            quote = ch
        i += 1
    return "".join(chars)


def _matching_parenthesis(source: str, opening: int) -> int:
    """Return the matching ')' for an opening '(' in comment/literal-masked C."""
    if opening >= len(source) or source[opening] != "(":
        raise ValueError("expected an opening parenthesis")
    depth = 0
    for index in range(opening, len(source)):
        if source[index] == "(":
            depth += 1
        elif source[index] == ")":
            depth -= 1
            if depth == 0:
                return index
    raise ValueError("unclosed function parameter list")


def parse_single_direct_text_call_functions(
    paths: Sequence[Path], unit: str = "OV02"
) -> Dict[str, str]:
    """Map only functions whose visible text calls resolve to one distinct table key.

    A txfam_ovl row owned by a function uses its instruction offset as its order,
    not an array index. Such rows are safe to map only when the decompiled function
    contains one distinct x1_text(X1_TEXT_<UNIT>_...) key and the local dump has
    exactly one string row owned by that function (the latter is checked by
    build_report). Functions with multiple distinct text keys are intentionally
    omitted rather than assigning source strings by guessed instruction order.
    """
    tables: Dict[str, str] = {}
    for path in paths:
        source = Path(path).read_text(encoding="utf-8-sig")
        masked = _mask_c_comments_and_literals(source)
        for declaration in FUNCTION_DECL.finditer(masked):
            owner = declaration.group(1)
            open_at = declaration.end() - 1
            try:
                close_at = _matching_parenthesis(masked, open_at)
            except ValueError:
                continue
            body_open = close_at + 1
            while body_open < len(masked) and masked[body_open].isspace():
                body_open += 1
            if body_open >= len(masked) or masked[body_open] != "{":
                continue  # a prototype, not a function definition
            try:
                body_close = _matching_brace(source, body_open)
            except ValueError:
                continue
            body = masked[body_open + 1:body_close]
            keys = {
                match.group(2).lower()
                for match in DIRECT_TEXT_CALL.finditer(body)
                if match.group(1) == unit.upper()
            }
            if len(keys) != 1:
                continue
            key = next(iter(keys))
            previous = tables.get(owner)
            if previous is not None and previous != key:
                raise ValueError(
                    f"{owner}: direct text function maps to conflicting {unit.upper()} keys"
                )
            tables[owner] = key
    return tables



def parse_registered_static_text_arrays_from_source(
    source: str, unit: str = "OV02", source_name: str = "<memory>"
) -> Dict[str, str]:
    """Validate and map registered fixed char arrays from one source file."""
    masked = _mask_c_comments_and_literals(source)
    declared: Dict[str, Tuple[int, str]] = {}
    for match in STATIC_TEXT_ARRAY_DECL.finditer(masked):
        owner, raw_size, found_unit, suffix = match.groups()
        if found_unit != unit.upper():
            continue
        if owner in declared:
            raise ValueError(f"{owner}: more than one initialized static text-array declaration")
        size = int(raw_size)
        if size <= 0:
            raise ValueError(f"{owner}: static text-array size must be positive")
        declared[owner] = (size, suffix.lower())

    registered: Dict[str, str] = {}
    for match in ARRAY_CELL_REG.finditer(masked):
        owner, found_unit, suffix = match.groups()
        if found_unit != unit.upper():
            continue
        if owner in registered:
            raise ValueError(f"{owner}: more than one X1_TEXT_ARRAY_CELL registration")
        registered[owner] = suffix.lower()

    if set(declared) != set(registered):
        missing = sorted(set(registered) - set(declared))
        unregistered = sorted(set(declared) - set(registered))
        raise ValueError(
            f"{source_name}: static text-array declarations and registrations differ "
            f"(registration without proven array: {missing}; array without registration: {unregistered})"
        )
    tables: Dict[str, str] = {}
    for owner, (_, key) in declared.items():
        if registered[owner] != key:
            raise ValueError(
                f"{owner}: X1_TEXT_ARRAY initializer key {key!r} disagrees with "
                f"X1_TEXT_ARRAY_CELL key {registered[owner]!r}"
            )
        # Two mail captions are rewritten at fixed byte offsets by the game.
        # Their translated layouts need a separate byte-position proof.
        if owner in {"x1_mailSetCancelCaption", "x1_mailReplyBackCaption"}:
            continue
        tables[owner] = key
    return tables


def parse_registered_static_text_arrays(
    paths: Sequence[Path], unit: str = "OV02"
) -> Dict[str, str]:
    """Map only registered fixed char arrays whose owner/key metadata agrees."""
    tables: Dict[str, str] = {}
    for path in paths:
        local = parse_registered_static_text_arrays_from_source(
            Path(path).read_text(encoding="utf-8-sig"), unit, str(path)
        )
        for owner, key in local.items():
            if owner in tables:
                raise ValueError(f"{owner}: static text-array owner is registered in more than one source file")
            tables[owner] = key
    return tables



def _parse_ov12_registered_struct_pointer_table(
    source: str,
    *,
    source_label: str,
    owner: str,
    declaration_type: str,
    count_macro: str,
    expected_count: int,
    expected_record_fields: int,
    record_bytes: int,
    record_words: int,
    type_layout: re.Pattern[str],
    pointer_member: str,
) -> List[Optional[str]]:
    """Read a fixed-layout 32-bit struct array whose first field is a registered text pointer.

    The extractor reports generic OV12 pointer references in four-byte word order.
    Keep every non-pointer word as None so a row's order remains the byte offset
    of the pointer within the original array, not the logical C record index.
    """
    if record_bytes != record_words * 4:
        raise ValueError(f"{owner}: record size is not an exact number of 32-bit words")
    if not type_layout.search(source):
        raise ValueError(f"{source_label}: {owner} record layout changed; refusing the old pointer stride")

    count_match = re.search(
        rf"^\s*#\s*define\s+{re.escape(count_macro)}\s+(\d+)\b",
        source,
        re.MULTILINE,
    )
    if count_match is None or int(count_match.group(1)) != expected_count:
        raise ValueError(
            f"{source_label}: {count_macro} must remain {expected_count} for {owner}"
        )

    declaration = re.search(
        rf"static\s+{re.escape(declaration_type)}\s+{re.escape(owner)}"
        rf"\s*\[\s*{re.escape(count_macro)}\s*\]\s*=\s*\{{",
        source,
    )
    if declaration is None:
        raise ValueError(f"{source_label}: expected the {owner}[{count_macro}] initializer")

    open_at = declaration.end() - 1
    close_at = _matching_brace(source, open_at)
    records = _split_top_level(source[open_at + 1:close_at])
    if len(records) != expected_count:
        raise ValueError(
            f"{source_label}: {owner} declares {expected_count} records but has {len(records)} initializers"
        )

    initializer_keys: List[str] = []
    for index, record in enumerate(records):
        if not record.startswith("{"):
            raise ValueError(f"{source_label}: {owner}[{index}] is not a struct initializer")
        record_end = _matching_brace(record, 0)
        fields = _split_top_level(record[1:record_end])
        if len(fields) != expected_record_fields:
            raise ValueError(
                f"{source_label}: {owner}[{index}] has {len(fields)} initializer fields; "
                f"expected {expected_record_fields}"
            )
        key = _cell_key(fields[0], "OV12")
        if key is None:
            raise ValueError(f"{source_label}: {owner}[{index}].{pointer_member} is not an OV12 X1_TEXT_CELL")
        initializer_keys.append(key)

    owner_pointer_uses = len(re.findall(
        rf"X1_TEXT_POINTER_CELL\s*\(\s*{re.escape(owner)}\s*\[",
        source,
    ))
    registration = re.compile(
        rf"X1_TEXT_POINTER_CELL\s*\(\s*{re.escape(owner)}\s*\[\s*(\d+)\s*\]"
        rf"\s*\.\s*{re.escape(pointer_member)}\s*,\s*X1_TEXT_OV12_([A-Z0-9_]+)\s*\)"
    )
    registered: Dict[int, str] = {}
    for match in registration.finditer(source):
        index = int(match.group(1))
        key = match.group(2).lower()
        if index >= expected_count:
            raise ValueError(f"{source_label}: {owner}[{index}] registration is outside the array")
        if index in registered:
            raise ValueError(f"{source_label}: {owner}[{index}] has duplicate text-pointer registrations")
        registered[index] = key

    if owner_pointer_uses != expected_count or len(registered) != expected_count:
        raise ValueError(
            f"{source_label}: expected exactly {expected_count} registrations of "
            f"{owner}[index].{pointer_member}; found {owner_pointer_uses} pointer-cell uses "
            f"and {len(registered)} matching registrations"
        )
    if set(registered) != set(range(expected_count)):
        raise ValueError(f"{source_label}: {owner} registrations do not cover every array index")
    for index, key in enumerate(initializer_keys):
        if registered[index] != key:
            raise ValueError(
                f"{source_label}: {owner}[{index}] initializer key {key} disagrees with "
                f"its {pointer_member} registration {registered[index]}"
            )

    slots: List[Optional[str]] = [None] * (expected_count * record_words)
    for index, key in enumerate(initializer_keys):
        slots[index * record_words] = key
    return slots


def parse_ov12_weapon_pointer_tables(
    rg_disp_source: str, xrg_event_source: str
) -> Dict[str, List[Optional[str]]]:
    """Build sparse four-byte pointer-slot maps for the two explicitly registered OV12 weapon arrays."""
    rg_disp_layout = re.compile(
        r"typedef\s+struct\s*\{\s*const\s+char\s*\*\s*name\s*;"
        r"\s*unsigned\s+char\s+unmodeled_04\s*\[\s*12\s*\]\s*;"
        r"\s*unsigned\s+int\s+uvwh\s*\[\s*4\s*\]\s*;\s*\}\s*RgWpnPicEntry\s*;",
        re.DOTALL,
    )
    event_layout = re.compile(
        r"struct\s+XrgEventWeaponEntry\s*\{\s*const\s+char\s*\*\s*weapon_name\s*;"
        r"\s*int\s+weapon_id\s*;\s*\}",
        re.DOTALL,
    )
    tables = {
        "s_aWepPicTbl_0": _parse_ov12_registered_struct_pointer_table(
            rg_disp_source,
            source_label="ov12/rg_disp.c",
            owner="s_aWepPicTbl_0",
            declaration_type="RgWpnPicEntry",
            count_macro="RG_WPN_PIC_COUNT",
            expected_count=OV12_RG_WPN_PIC_COUNT,
            expected_record_fields=3,
            record_bytes=OV12_RG_WPN_PIC_RECORD_BYTES,
            record_words=OV12_RG_WPN_PIC_RECORD_WORDS,
            type_layout=rg_disp_layout,
            pointer_member="name",
        ),
        "s_aWepTbl_0": _parse_ov12_registered_struct_pointer_table(
            xrg_event_source,
            source_label="ov12/xrg_event.c",
            owner="s_aWepTbl_0",
            declaration_type="struct XrgEventWeaponEntry",
            count_macro="XRG_EVENT_WEAPON_COUNT",
            expected_count=OV12_EVENT_WEAPON_COUNT,
            expected_record_fields=2,
            record_bytes=OV12_EVENT_WEAPON_RECORD_BYTES,
            record_words=OV12_EVENT_WEAPON_RECORD_WORDS,
            type_layout=event_layout,
            pointer_member="weapon_name",
        ),
    }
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


def load_ov10_address_map(
    address_data: Any, valid_keys: Set[str]
) -> Tuple[Dict[str, str], Dict[str, str]]:
    """Validate and combine the proven OV10 .rodata and registered static .data maps.

    The .data entries are accepted only when the pinned ELF extent, current fork
    array declaration, and exact X1_TEXT_ARRAY_CELL registration agree. Unproven
    cells and writable/bss buffers remain outside this map.
    """
    if not isinstance(address_data, dict):
        raise ValueError("ov10-address-map must be a JSON object")
    if address_data.get("schema") != "zohar-x1-elf-text-address-map-v2":
        raise ValueError("ov10-address-map has an unknown schema")

    source = address_data.get("source")
    layout_source = address_data.get("layout_source")
    registration_source = address_data.get("cell_registration_source")
    if not isinstance(source, dict) or not isinstance(layout_source, dict):
        raise ValueError("OV10 address map is missing its pinned ELF source metadata")
    source_commit = source.get("commit")
    if (
        source.get("repository") != "OpokXeno/xsg-i-decomp"
        or source.get("path") != "config/symbols/ov10.renames.json"
        or not isinstance(source_commit, str)
        or not re.fullmatch(r"[0-9a-f]{40}", source_commit)
        or layout_source.get("repository") != "OpokXeno/xsg-i-decomp"
        or layout_source.get("path") != "config/objects/ov10.layout.json"
        or layout_source.get("commit") != source_commit
    ):
        raise ValueError("OV10 symbol/layout provenance is inconsistent or unpinned")
    if (
        not isinstance(registration_source, dict)
        or registration_source.get("repository") != "mYagoSec/project-zohar-ptbr"
        or not isinstance(registration_source.get("commit"), str)
        or not re.fullmatch(r"[0-9a-f]{40}", registration_source["commit"])
    ):
        raise ValueError("OV10 X1_TEXT_ARRAY_CELL registration provenance is missing or unpinned")

    rodata_map = address_data.get("addresses")
    rodata_evidence = address_data.get("evidence")
    data_map = address_data.get("data_addresses")
    data_evidence = address_data.get("data_evidence")
    for label, mapping, evidence in (
        (".rodata", rodata_map, rodata_evidence),
        (".data", data_map, data_evidence),
    ):
        if not isinstance(mapping, dict) or not isinstance(evidence, dict):
            raise ValueError(f"OV10 {label} map has no address/evidence dictionaries")
        if set(mapping) != set(evidence):
            raise ValueError(f"OV10 {label} evidence does not cover every address")
        for address, key in mapping.items():
            if not re.fullmatch(r"[0-9a-fA-F]{8}", str(address)) or not isinstance(key, str):
                raise ValueError(f"OV10 {label} map contains an invalid address or key")
            if key not in valid_keys:
                raise ValueError(f"OV10 address {address} maps to a missing text-table key {key!r}")

    combined_map: Dict[str, str] = {}
    address_sections: Dict[str, str] = {}
    seen_keys: Set[str] = set()
    for mapping, evidence_map, section_name in (
        (rodata_map, rodata_evidence, ".rodata"),
        (data_map, data_evidence, ".data"),
    ):
        for raw_address, key in mapping.items():
            address = str(raw_address).lower()
            if address in combined_map:
                raise ValueError(f"OV10 address {address} is registered more than once")
            if key in seen_keys:
                raise ValueError(f"OV10 key {key!r} is mapped from more than one ELF address")
            evidence = evidence_map[raw_address]
            if not isinstance(evidence, dict) or evidence.get("section") != section_name:
                raise ValueError(f"OV10 address {address} lacks {section_name} evidence")
            try:
                section_start = int(evidence["section_start"], 16)
                section_end = int(evidence["section_end"], 16)
                address_value = int(address, 16)
            except (KeyError, TypeError, ValueError) as exc:
                raise ValueError(f"OV10 address {address} has an invalid ELF section extent") from exc
            if not section_start <= address_value < section_end:
                raise ValueError(f"OV10 address {address} falls outside its recovered {section_name} extent")
            combined_map[address] = key
            address_sections[address] = section_name
            seen_keys.add(key)

    # .data cells need stronger proof than a symbol-name match: the fixed-size
    # initialized array, its current fork declaration, and the exact catalog
    # registration must all point to the same key.
    data_ranges = []
    source_cache: Dict[str, List[str]] = {}
    registration_commit = registration_source["commit"]
    listed_files = registration_source.get("files")
    if not isinstance(listed_files, list):
        raise ValueError("OV10 registered-source file list is missing")
    expected_files = set()
    for raw_address, key in data_map.items():
        address = str(raw_address).lower()
        evidence = data_evidence[raw_address]
        variable = evidence.get("cell_variable")
        symbol = evidence.get("symbol")
        cell_key = evidence.get("cell_text_key")
        cell_source_file = evidence.get("cell_source_file")
        source_file = evidence.get("source_file")
        source_size = evidence.get("source_size")
        registration_line = evidence.get("cell_registration_line")
        if (
            not isinstance(variable, str)
            or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", variable)
            or not isinstance(symbol, str)
            or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", symbol)
            or cell_key != key
            or not isinstance(cell_source_file, str)
            or not cell_source_file.startswith("games/x1/src/ov10/")
            or ".." in Path(cell_source_file).parts
            or Path(cell_source_file).is_absolute()
            or not isinstance(source_file, str)
            or cell_source_file != f"games/x1/{source_file}"
            or not isinstance(source_size, int)
            or isinstance(source_size, bool)
            or source_size <= 0
            or not isinstance(registration_line, int)
            or isinstance(registration_line, bool)
            or registration_line <= 0
            or evidence.get("source_commit") != source_commit
            or evidence.get("cell_commit") != registration_commit
            or not isinstance(evidence.get("usage_audit"), str)
            or "no direct assignment or common write-API destination reference" not in evidence["usage_audit"]
            or evidence.get("declaration_shape") != (
                f"char {symbol}[{source_size}] = <initialized literal>"
            )
        ):
            raise ValueError(f"OV10 .data address {address} has incomplete static-array proof")

        relative_source = Path(cell_source_file)
        source_path = (ROOT / relative_source).resolve()
        try:
            source_path.relative_to(ROOT.resolve())
        except ValueError as exc:
            raise ValueError(f"OV10 .data source path escapes the fork: {cell_source_file}") from exc
        cache_key = relative_source.as_posix()
        if cache_key not in source_cache:
            try:
                source_cache[cache_key] = source_path.read_text(encoding="utf-8").splitlines()
            except (OSError, UnicodeError) as exc:
                raise ValueError(f"could not read registered OV10 source {cell_source_file}: {exc}") from exc
        lines = source_cache[cache_key]
        if registration_line > len(lines):
            raise ValueError(f"OV10 .data address {address} registration line is outside {cell_source_file}")
        expected_registration = f"X1_TEXT_ARRAY_CELL({variable}, X1_TEXT_OV10_{key.upper()}),"
        if lines[registration_line - 1].strip() != expected_registration:
            raise ValueError(
                f"OV10 .data address {address} no longer matches its exact X1_TEXT_ARRAY_CELL registration"
            )
        declaration = re.compile(
            rf"\bchar\s+{re.escape(variable)}\s*\[\s*{source_size}\s*\]\s*="
        )
        if len(declaration.findall("\n".join(lines))) != 1:
            raise ValueError(
                f"OV10 .data address {address} no longer matches one fixed-size initialized char array"
            )

        address_value = int(address, 16)
        section_end = int(evidence["section_end"], 16)
        if address_value + source_size > section_end:
            raise ValueError(f"OV10 .data address {address} array extends beyond its recovered .data section")
        data_ranges.append((address_value, address_value + source_size, address))
        expected_files.add(cache_key)

    ordered_ranges = sorted(data_ranges)
    for previous, current in zip(ordered_ranges, ordered_ranges[1:]):
        if current[0] < previous[1]:
            raise ValueError(f"OV10 .data array extents overlap: {previous[2]} and {current[2]}")
    if set(listed_files) != expected_files:
        raise ValueError("OV10 registered-source file list does not match the .data evidence")

    counts = address_data.get("counts")
    if not isinstance(counts, dict):
        raise ValueError("OV10 address map has no counts")
    expected_counts = {
        "addresses": len(rodata_map),
        "rodata_addresses": len(rodata_map),
        "data_addresses": len(data_map),
        "total_addresses": len(combined_map),
        "distinct_keys": len(seen_keys),
        "keys_with_multiple_addresses": 0,
    }
    for field, actual in expected_counts.items():
        if counts.get(field) != actual:
            raise ValueError(f"OV10 address map count {field} does not match its evidence")
    registered = counts.get("registered_card_game_cells")
    unproven = counts.get("unproven_card_game_cells")
    if (
        not isinstance(registered, int)
        or isinstance(registered, bool)
        or not isinstance(unproven, int)
        or isinstance(unproven, bool)
        or registered != len(data_map) + unproven
        or unproven < 0
    ):
        raise ValueError("OV10 proven and unproven registered-cell totals do not reconcile")

    return combined_map, address_sections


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
    owner_aliases: Optional[Dict[str, str]] = None,
    address_map_sections: Optional[Dict[str, str]] = None,
    function_text_tables: Optional[Dict[str, str]] = None,
    array_text_tables: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    pointer_tables = pointer_tables or {}
    function_text_tables = function_text_tables or {}
    array_text_tables = array_text_tables or {}
    address_map = {str(k).lower(): str(v) for k, v in (address_map or {}).items()}
    address_map_sections = {str(k).lower(): str(v) for k, v in (address_map_sections or {}).items()}
    if address_map_sections and not set(address_map_sections).issubset(address_map):
        raise ValueError("address-map section metadata references an unknown address")
    if set(function_text_tables) & set(array_text_tables):
        raise ValueError("a direct function owner collides with a registered text-array owner")
    if (set(function_text_tables) | set(array_text_tables)) & (set(tables) | set(pointer_tables)):
        raise ValueError("a single-owner text row collides with a static table owner")
    all_table_names = set(tables) | set(pointer_tables) | set(function_text_tables) | set(array_text_tables)
    owner_aliases = dict(owner_aliases or {})
    for source_owner, canonical_owner in owner_aliases.items():
        if not source_owner or canonical_owner not in all_table_names:
            raise ValueError(
                f"owner alias {source_owner!r} does not target a registered source table"
            )
        if source_owner in all_table_names and source_owner != canonical_owner:
            raise ValueError(
                f"owner alias source {source_owner!r} collides with a registered table"
            )
    single_owner_text_tables = {**function_text_tables, **array_text_tables}
    single_owner_row_counts: Dict[str, int] = defaultdict(int)
    for candidate_row in rows:
        candidate_group = candidate_row.get("grp")
        if isinstance(candidate_group, str) and candidate_group.startswith(group_prefix):
            candidate_source_owner = candidate_group[len(group_prefix):].strip()
            candidate_owner = owner_aliases.get(candidate_source_owner, candidate_source_owner)
            if candidate_owner in single_owner_text_tables:
                single_owner_row_counts[candidate_owner] += 1

    mapped: List[Dict[str, Any]] = []
    unmapped: List[Dict[str, Any]] = []
    ignored: List[Dict[str, Any]] = []
    considered = 0
    family_rows = 0

    for row in rows:
        group = row.get("grp")
        if not isinstance(group, str) or not group.startswith(group_prefix):
            continue
        family_rows += 1
        source_owner = group[len(group_prefix):].strip()
        owner = owner_aliases.get(source_owner, source_owner)
        source_id = row.get("id") if isinstance(row.get("id"), str) else ""
        source_text = row.get("src") if isinstance(row.get("src"), str) else ""
        address = _address_from_row_id(source_id, source_id_prefix)
        direct_key = address_map.get(address) if address else None
        direct_section = address_map_sections.get(address) if address else None
        owner_known = owner in all_table_names
        if not owner_known and direct_key is None:
            ignored.append({
                "source_id": source_id,
                "source_address": address,
                "source_text": source_text,
                "owner_table": source_owner,
                "canonical_owner_table": owner,
                "hide": row.get("hide"),
                "lock": row.get("lock"),
                "font": row.get("font"),
                "status": "ignored_unregistered_owner",
                "reason": "owner is not registered for a Zohar text table and no recovered ELF address maps this row",
            })
            continue
        considered += 1
        base = {
            "source_id": source_id,
            "source_address": address,
            "source_text": source_text,
            "owner_table": source_owner,
            "canonical_owner_table": owner,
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
        if context_owner != source_owner:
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
        function_used = False
        array_used = False

        if owner_known:
            if owner in tables:
                try:
                    record_index = _row_index(row.get("ord"))
                except (TypeError, ValueError) as exc:
                    unmapped.append({**base, "status": "unmapped", "reason": str(exc)})
                    continue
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
            elif owner in pointer_tables:
                try:
                    record_index = _row_index(row.get("ord"))
                except (TypeError, ValueError) as exc:
                    unmapped.append({**base, "status": "unmapped", "reason": str(exc)})
                    continue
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
            else:
                if single_owner_row_counts.get(owner, 0) != 1:
                    unmapped.append({
                        **base,
                        "status": "ambiguous",
                        "reason": "single-owner text source has more than one extracted string row; index-free mapping is unsafe",
                    })
                    continue
                if _row_fields(context):
                    unmapped.append({
                        **base,
                        "status": "ambiguous",
                        "reason": "single-owner text row unexpectedly carries record-table field metadata",
                    })
                    continue
                candidates.add(single_owner_text_tables[owner])
                if owner in function_text_tables:
                    fields = ["function"]
                    function_used = True
                else:
                    fields = ["array"]
                    array_used = True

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
        if function_used:
            methods.append("function-single-key")
        if array_used:
            methods.append("array-cell-single-row")
        mapped_entry = {
            **base,
            "record_index": record_index,
            "fields": fields or ["address"],
            "zohar_key": key,
            "mapping_method": "+".join(methods) if methods else "unknown",
            "status": "mapped",
        }
        if direct_section is not None:
            mapped_entry["address_section"] = direct_section
        mapped.append(mapped_entry)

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
        "method": f"{group_prefix.strip()} symbol/index, single-key function, registered char-array cell and recovered ELF address -> X1_TEXT_CELL key",
        "counts": {
            "input_rows": len(rows),
            "family_rows": family_rows,
            "matched_rows": considered,
            "ignored_owner_rows": len(ignored),
            "record_table_rows": sum(1 for item in mapped if item["canonical_owner_table"] in tables),
            "pointer_array_rows": sum(1 for item in mapped if item["canonical_owner_table"] in pointer_tables),
            "direct_function_rows": sum(1 for item in mapped if "function-single-key" in item["mapping_method"]),
            "array_cell_rows": sum(1 for item in mapped if "array-cell-single-row" in item["mapping_method"]),
            "address_map_rows": sum(1 for item in mapped if "elf-address" in item["mapping_method"]),
            "mapped": len(mapped),
            "unmapped_or_ambiguous": len(unmapped),
            "key_conflicts": len(conflicts),
            "ignored_non_table_rows": len(rows) - considered,
        },
        "mappings": mapped,
        "unmapped": unmapped,
        "ignored": ignored,
        "notes": [
            "This is a local correlation report, not an import-ready translation mod.",
            "Hidden and locked source rows remain flagged; they are not silently promoted to importable text.",
            "Structural pointer/index and recovered ELF-address mappings are checked against each other when both are available.",
            "A direct function owner is accepted only when its source has one distinct x1_text key and the local dump has exactly one row for that owner; multi-row owners are refused.",
            "A static char-array owner is accepted only when X1_TEXT_ARRAY initializer and X1_TEXT_ARRAY_CELL registration agree, and the local dump has exactly one row; two fixed-offset runtime-mutated captions remain excluded.",
            "Only explicit, checked-in owner aliases are applied; the original executable group name is retained in each mapping.",
            "The recovered MAIN address map is metadata only; it contains addresses and text-table keys, not game text.",
            "Rows whose owner has no registered Zohar table or recovered ELF address are listed under ignored with an explicit reason; they are not silently treated as translated or irrelevant.",
            "The source text is copied only into the generated local report; do not commit that report.",
        ],
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rows-json", required=True, type=Path,
                        help="local rows.json created by txfam_ovl.py dump")
    parser.add_argument("--out", required=True, type=Path,
                        help="where to write the local mapping report JSON")
    parser.add_argument("--family", choices=("ov01", "main", "ov02", "ov10", "ov11", "ov12"), default="ov01",
                        help="executable family to correlate (default: OV01 overlay)")
    parser.add_argument("--source-ov02-c", type=Path, action="append", default=None,
                        help="OV02 source with explicit static pointer-cell registrations (repeatable)")
    parser.add_argument("--ov02-text-table", type=Path, default=OV02_TEXT_TABLE,
                        help="Zohar ov02.en.txt (default: this fork table)")
    parser.add_argument("--source-ov12-rg-disp-c", type=Path, default=OV12_RG_DISP_SOURCE,
                        help="OV12 rg_disp.c with the registered weapon-picture name pointers")
    parser.add_argument("--source-ov12-xrg-event-c", type=Path, default=OV12_XRG_EVENT_SOURCE,
                        help="OV12 xrg_event.c with the registered event-weapon name pointers")
    parser.add_argument("--ov12-text-table", type=Path, default=OV12_TEXT_TABLE,
                        help="Zohar ov12.en.txt (default: this fork table)")
    parser.add_argument("--ov12-address-map", type=Path, default=OV12_ADDRESS_MAP,
                        help="recovered OV12 ELF address-to-key metadata map")
    parser.add_argument("--ov10-text-table", type=Path, default=OV10_TEXT_TABLE,
                        help="Zohar ov10.en.txt (default: this fork table)")
    parser.add_argument("--ov10-address-map", type=Path, default=OV10_ADDRESS_MAP,
                        help="recovered OV10 ELF address-to-key metadata map")
    parser.add_argument("--source-ov11-c", type=Path, default=OV11_SOURCE,
                        help="OV11 cajino_get.c with registered gallery viewer cells")
    parser.add_argument("--ov11-text-table", type=Path, default=OV11_TEXT_TABLE,
                        help="Zohar ov11.en.txt (default: this fork table)")
    parser.add_argument("--ov11-address-map", type=Path, default=OV11_ADDRESS_MAP,
                        help="recovered OV11 ELF address-to-key metadata map")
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
                address_map=main_address_map, owner_aliases=MAIN_OWNER_ALIASES,
            )
        elif args.family == "ov02":
            ov02_source_paths = args.source_ov02_c or OV02_POINTER_SOURCES
            ov02_text_table = args.ov02_text_table.read_text(encoding="utf-8-sig")
            ov02_pointer_tables = parse_registered_pointer_cell_files(ov02_source_paths, "OV02")
            ov02_function_tables = parse_single_direct_text_call_functions(ov02_source_paths, "OV02")
            ov02_array_tables = parse_registered_static_text_arrays(ov02_source_paths, "OV02")
            ov02_valid_keys = parse_ov01_keys(ov02_text_table)
            report = build_report(
                raw_rows, {}, ov02_valid_keys, ov02_pointer_tables,
                group_prefix="OV02 ", source_id_prefix="ovl:OV02.OVL:", family="ov02",
                owner_aliases=OV02_OWNER_ALIASES, function_text_tables=ov02_function_tables,
                array_text_tables=ov02_array_tables,
            )
        elif args.family == "ov10":
            ov10_text_table = args.ov10_text_table.read_text(encoding="utf-8-sig")
            ov10_valid_keys = parse_ov01_keys(ov10_text_table)
            ov10_address_data = json.loads(args.ov10_address_map.read_text(encoding="utf-8-sig"))
            ov10_address_map, ov10_address_sections = load_ov10_address_map(
                ov10_address_data, ov10_valid_keys
            )
            report = build_report(
                raw_rows, {}, ov10_valid_keys, {},
                group_prefix="OV10 ", source_id_prefix="ovl:OV10.OVL:", family="ov10",
                address_map=ov10_address_map,
                address_map_sections=ov10_address_sections,
            )
        elif args.family == "ov11":
            ov11_source = args.source_ov11_c.read_text(encoding="utf-8-sig")
            ov11_text_table = args.ov11_text_table.read_text(encoding="utf-8-sig")
            ov11_pointer_tables = parse_ov11_viewer_cells(ov11_source)
            ov11_valid_keys = parse_ov01_keys(ov11_text_table)
            ov11_address_data = json.loads(args.ov11_address_map.read_text(encoding="utf-8-sig"))
            if ov11_address_data.get("schema") != "zohar-x1-ov11-elf-text-address-map-v1":
                raise ValueError("ov11-address-map has an unknown schema")
            ov11_address_map = ov11_address_data.get("addresses")
            if not isinstance(ov11_address_map, dict):
                raise ValueError("ov11-address-map has no address dictionary")
            if any(
                not re.fullmatch(r"[0-9a-fA-F]{8}", str(address))
                or not isinstance(key, str)
                for address, key in ov11_address_map.items()
            ):
                raise ValueError("ov11-address-map contains an invalid address or key")
            missing_keys = set(ov11_address_map.values()) - ov11_valid_keys
            if missing_keys:
                raise ValueError(f"OV11 address registrations reference missing text-table keys: {sorted(missing_keys)}")
            report = build_report(
                raw_rows, {}, ov11_valid_keys, ov11_pointer_tables,
                group_prefix="OV11 ", source_id_prefix="ovl:OV11.OVL:", family="ov11",
                address_map=ov11_address_map,
            )
        else:
            rg_disp_source = args.source_ov12_rg_disp_c.read_text(encoding="utf-8-sig")
            xrg_event_source = args.source_ov12_xrg_event_c.read_text(encoding="utf-8-sig")
            ov12_text_table = args.ov12_text_table.read_text(encoding="utf-8-sig")
            ov12_pointer_tables = parse_ov12_weapon_pointer_tables(rg_disp_source, xrg_event_source)
            ov12_valid_keys = parse_ov01_keys(ov12_text_table)
            ov12_address_data = json.loads(args.ov12_address_map.read_text(encoding="utf-8-sig"))
            if ov12_address_data.get("schema") != "zohar-x1-ov12-elf-text-address-map-v1":
                raise ValueError("ov12-address-map has an unknown schema")
            ov12_address_map = ov12_address_data.get("addresses")
            if not isinstance(ov12_address_map, dict):
                raise ValueError("ov12-address-map has no address dictionary")
            if any(
                not re.fullmatch(r"[0-9a-fA-F]{8}", str(address))
                or not isinstance(key, str)
                for address, key in ov12_address_map.items()
            ):
                raise ValueError("ov12-address-map contains an invalid address or key")
            missing_keys = {
                key
                for entries in ov12_pointer_tables.values()
                for key in entries
                if key is not None and key not in ov12_valid_keys
            }
            if missing_keys:
                raise ValueError(f"OV12 pointer registrations reference missing text-table keys: {sorted(missing_keys)}")
            report = build_report(
                raw_rows, {}, ov12_valid_keys, ov12_pointer_tables,
                group_prefix="OV12 ", source_id_prefix="ovl:OV12.OVL:", family="ov12",
                address_map=ov12_address_map, owner_aliases=OV12_OWNER_ALIASES,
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
