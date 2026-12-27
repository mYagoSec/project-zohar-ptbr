#!/usr/bin/env python3
"""Build a local Zohar X1 text-table CSV from a mapped retail translation dump.

The input report comes from x1_ovl_table_bridge.py after txfam_ovl.py has dumped
the user's translated retail image. The base CSV must come from zmod extract on
the matching, unmodified base data. This tool preserves that CSV's original and
context columns while encoding each translated string with the extractor's
font-aware txcodec and storing the resulting bytes as Zohar hexadecimal tags.

It does not read an ISO, create a ZPK, or alter game files. Keep the report and
generated CSV local until they have been checked with zmod diff and zmod check.
"""

from __future__ import annotations

import argparse
import base64
import csv
import hashlib
import importlib.util
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple


FAMILY_TABLE = {
    "main": "menus.csv",
    "ov01": "battle.csv",
    "ov02": "title-and-terminal.csv",
    "ov10": "card-game.csv",
    "ov11": "casino.csv",
    "ov12": "agws-game.csv",
}
SUPPORTED_FONTS = {"field", "battle", "ascii"}
PROGRAM_FACE = "font1"
REQUIRED_COLUMNS = ("id", "context", "original", "text")


def load_txcodec(path: Path):
    """Load the extractor's txcodec.py and its sibling font.py without vendoring it."""
    path = path.resolve()
    if not path.is_file():
        raise ValueError(f"txcodec.py does not exist: {path}")
    sys.path.insert(0, str(path.parent))
    spec = importlib.util.spec_from_file_location("x1_external_txcodec", path)
    if spec is None or spec.loader is None:
        raise ValueError(f"cannot load txcodec.py: {path}")
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except Exception as exc:
        raise ValueError(f"cannot import the extractor's txcodec.py: {exc}") from exc
    for name in ("FIELD", "BATTLE", "ASCII", "FONT0", "FONT1", "from_display"):
        if not hasattr(module, name):
            raise ValueError(f"txcodec.py does not provide {name}")
    return module


def raw_bytes_tag(data: bytes) -> str:
    """Represent bytes as Zohar's {XX YY ...} form, which text_import copies verbatim."""
    if not data:
        raise ValueError("the encoded text is empty")
    if 0 in data:
        raise ValueError("the encoded text contains a zero byte")
    return "{" + " ".join(f"{byte:02x}" for byte in data) + "}"


def read_base_csv(path: Path) -> Tuple[List[Dict[str, str]], Dict[str, Dict[str, str]]]:
    """Read the authoritative zmod-extract CSV and index rows by their stable id."""
    if not path.is_file():
        raise ValueError(f"base CSV does not exist: {path}")
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames is None or tuple(reader.fieldnames[:4]) != REQUIRED_COLUMNS:
            raise ValueError(
                "the first four base CSV columns must be id,context,original,text"
            )
        rows: List[Dict[str, str]] = []
        by_id: Dict[str, Dict[str, str]] = {}
        for line, raw in enumerate(reader, start=2):
            row = {column: (raw.get(column) or "") for column in REQUIRED_COLUMNS}
            if not row["id"]:
                raise ValueError(f"base CSV line {line}: empty id")
            if row["id"] in by_id:
                raise ValueError(f"base CSV line {line}: duplicate id {row['id']}")
            rows.append(row)
            by_id[row["id"]] = row
    return rows, by_id


def prepare_rows(
    report: Dict[str, Any],
    base_rows: List[Dict[str, str]],
    base_by_id: Dict[str, Dict[str, str]],
    codec: Any,
    *,
    family: Optional[str] = None,
    face: str = "font1",
    include_hidden: bool = False,
    allow_warnings: bool = False,
    raw_readback: Optional[Dict[str, Any]] = None,
) -> Tuple[List[Dict[str, str]], Dict[str, Any]]:
    """Return a complete CSV table and a report of applied/refused mapping rows."""
    if report.get("schema") != "zohar-x1-elf-text-bridge-v1":
        raise ValueError("input report does not have the expected X1 bridge schema")
    report_family = report.get("family")
    selected_family = family or report_family
    if selected_family not in FAMILY_TABLE or selected_family != report_family:
        raise ValueError(
            f"report family {report_family!r} does not match the requested family {selected_family!r}"
        )
    face_constant = getattr(codec, face.upper(), None) if codec is not None else None
    if raw_readback is None and face_constant is None:
        raise ValueError(f"txcodec.py does not provide the requested face {face!r}")
    if raw_readback is not None and not isinstance(raw_readback, dict):
        raise ValueError("raw executable read-back rows must be a JSON object keyed by source id")

    if face != PROGRAM_FACE:
        raise ValueError(
            "MAIN and OV01 program tables use font1; font0 is reserved for scene dialogue "
            "and is not supported by this bridge"
        )

    counts = report.get("counts")
    if counts is not None and not isinstance(counts, dict):
        raise ValueError("bridge report counts must be an object")

    mappings = report.get("mappings")
    if not isinstance(mappings, list):
        raise ValueError("bridge report has no mappings array")

    updated = {row["id"]: dict(row) for row in base_rows}
    applied: Dict[str, Tuple[bytes, str]] = {}
    refused: List[Dict[str, str]] = []
    warning_rows: List[Dict[str, str]] = []
    hidden_rows = 0
    locked_rows = 0
    included_hidden_rows = 0
    unchanged_rows_skipped = 0
    readback_rows_missing = 0

    for item in mappings:
        if not isinstance(item, dict):
            refused.append({"source_id": "", "key": "", "reason": "mapping row is not an object"})
            continue
        source_id = str(item.get("source_id") or "")
        key = str(item.get("zohar_key") or "")
        text = item.get("source_text")
        font_name = str(item.get("font") or "").lower()
        hide = str(item.get("hide") or "").strip()
        lock = str(item.get("lock") or "").strip()

        if not key or key not in base_by_id:
            refused.append({
                "source_id": source_id, "key": key,
                "reason": "the mapped key is absent from the base zmod-extract CSV",
            })
            continue
        if not isinstance(text, str) or not text:
            refused.append({"source_id": source_id, "key": key, "reason": "source text is empty"})
            continue
        if hide:
            hidden_rows += 1
        if lock:
            locked_rows += 1
            refused.append({
                "source_id": source_id, "key": key,
                "reason": f"source row is locked ({lock}); locked rows are reference-only and cannot be imported",
            })
            continue
        if hide and not include_hidden:
            refused.append({
                "source_id": source_id, "key": key,
                "reason": f"source row is hidden ({hide}); pass --include-hidden only after confirming it appears in game",
            })
            continue
        if font_name not in SUPPORTED_FONTS:
            refused.append({
                "source_id": source_id, "key": key,
                "reason": f"unknown source font {font_name!r}; expected field, battle or ascii",
            })
            continue

        if raw_readback is not None:
            record = raw_readback.get(source_id)
            if not isinstance(record, dict):
                readback_rows_missing += 1
                refused.append({
                    "source_id": source_id, "key": key,
                    "reason": "the executable read-back has no record for this source id",
                })
                continue
            if record.get("references_agree") is not True:
                refused.append({
                    "source_id": source_id, "key": key,
                    "reason": "retail references do not all resolve to one agreeing translated string",
                })
                continue
            original_sha = record.get("original_sha256")
            translated_sha = record.get("translated_sha256")
            valid_hashes = all(
                isinstance(value, str) and len(value) == 64 and
                all(ch in "0123456789abcdef" for ch in value.lower())
                for value in (original_sha, translated_sha)
            )
            changed = record.get("changed")
            if not valid_hashes or not isinstance(changed, bool) or changed != (original_sha != translated_sha):
                refused.append({
                    "source_id": source_id, "key": key,
                    "reason": "the executable read-back has inconsistent source hashes/change status",
                })
                continue
            if not changed:
                unchanged_rows_skipped += 1
                continue
            payload = record.get("translated_bytes_b64")
            if not isinstance(payload, str):
                refused.append({
                    "source_id": source_id, "key": key,
                    "reason": "the changed executable read-back row has no base64 byte payload",
                })
                continue
            try:
                raw = base64.b64decode(payload, validate=True)
            except (ValueError, base64.binascii.Error) as exc:
                refused.append({
                    "source_id": source_id, "key": key,
                    "reason": f"the executable read-back byte payload is invalid base64: {exc}",
                })
                continue
            if hashlib.sha256(raw).hexdigest() != translated_sha:
                refused.append({
                    "source_id": source_id, "key": key,
                    "reason": "the executable read-back payload does not match its translated SHA-256",
                })
                continue
            warnings = []
        else:
            try:
                font = getattr(codec, font_name.upper())
                raw, warnings = codec.from_display(text, font=font, ctl="c0", face=face_constant)
                raw = bytes(raw)
            except Exception as exc:
                refused.append({
                    "source_id": source_id, "key": key,
                    "reason": f"{font_name or 'unknown'} font encoding failed: {exc}",
                })
                continue

        if warnings:
            message = "; ".join(str(w) for w in warnings)
            if not allow_warnings:
                refused.append({
                    "source_id": source_id, "key": key,
                    "reason": f"font codec warning requires review: {message}",
                })
                continue
            warning_rows.append({"source_id": source_id, "key": key, "warning": message})

        try:
            tagged = raw_bytes_tag(raw)
        except ValueError as exc:
            refused.append({"source_id": source_id, "key": key, "reason": str(exc)})
            continue

        prior = applied.get(key)
        if prior is not None:
            prior_bytes, prior_source_id = prior
            if prior_bytes != raw:
                refused.append({
                    "source_id": source_id, "key": key,
                    "reason": f"another source row ({prior_source_id}) maps to this key with different bytes",
                })
            continue
        applied[key] = (raw, source_id)
        updated[key]["text"] = tagged
        if hide:
            included_hidden_rows += 1

    ordered = [updated[row["id"]] for row in base_rows]
    summary = {
        "schema": "zohar-x1-font-aware-import-adapter-v1",
        "family": selected_family,
        "target_table": FAMILY_TABLE[selected_family],
        "face_for_field_font": face,
        "control_mode": "c0",
        "base_rows": len(base_rows),
        "bridge_mappings": len(mappings),
        "encoded_rows": len(applied),
        "refused_rows": len(refused),
        "warning_rows": len(warning_rows),
        "byte_source": "translated-executable-readback" if raw_readback is not None else "txcodec-font-aware-encoding",
        "unchanged_source_rows_skipped": unchanged_rows_skipped,
        "readback_rows_missing": readback_rows_missing,
        "hidden_rows_seen": hidden_rows,
        "locked_rows_refused": locked_rows,
        "hidden_rows_included": included_hidden_rows,
        "bridge_unmapped_rows": (report.get("counts") or {}).get("unmapped_or_ambiguous"),
        "bridge_key_conflicts": (report.get("counts") or {}).get("key_conflicts"),
        "refused": refused,
        "warnings": warning_rows,
        "notes": [
            "The base CSV's id, context and original fields are preserved from zmod extract.",
            "The text field contains raw-byte tags so Zohar text_import preserves the txcodec bytes exactly.",
            "Run zmod diff and zmod check on the generated tree; the game hook still validates ids, conversions and cell sizes.",
            "This adapter does not create a ZPK and does not change any ISO or game data.",
        ],
    }
    return ordered, summary



def _is_within(path: Path, directory: Path) -> bool:
    """Return whether path is directory itself or one of its descendants."""
    try:
        path.resolve().relative_to(directory.resolve())
        return True
    except ValueError:
        return False


def default_report_path(out_csv: Path) -> Path:
    """Place the report beside the mod tree, never inside a generated mod."""
    output = out_csv.expanduser().resolve()
    output_dir = output.parent
    mod_root = output_dir.parent if output_dir.name.casefold() == "text" else output_dir
    return mod_root.parent / f"{output.stem}.adapter-report.json"


def validate_report_path(base_csv: Path, out_csv: Path, report_path: Path) -> Path:
    """Reject report destinations that could be mistaken for mod content."""
    base = base_csv.expanduser().resolve()
    output = out_csv.expanduser().resolve()
    report = report_path.expanduser().resolve()
    output_dir = output.parent
    mod_root = output_dir.parent if output_dir.name.casefold() == "text" else output_dir

    if output == base:
        raise ValueError("--out-csv must be separate from --base-csv; keep the zmod extract tree intact")
    if report in (base, output):
        raise ValueError("--report-out must be a separate file from both CSV files")
    if _is_within(report, mod_root):
        raise ValueError("--report-out must be outside the generated mod tree")
    return report

def write_csv(path: Path, rows: List[Dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(REQUIRED_COLUMNS), lineterminator="\r\n")
        writer.writeheader()
        writer.writerows(rows)


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", required=True, type=Path,
                        help="local JSON report from x1_ovl_table_bridge.py")
    parser.add_argument("--family", choices=tuple(FAMILY_TABLE),
                        help="must match the family in the bridge report; inferred when omitted")
    parser.add_argument("--base-csv", required=True, type=Path,
                        help="the matching original CSV from zmod extract (menus.csv, battle.csv, title-and-terminal.csv, card-game.csv, casino.csv or agws-game.csv)")
    parser.add_argument("--out-csv", required=True, type=Path,
                        help="destination CSV in a separate edited tree")
    parser.add_argument("--txcodec", type=Path,
                        help="txcodec.py from the Xenosaga1PythonExtractor checkout; required without --raw-readback")
    parser.add_argument("--raw-readback", type=Path,
                        help="local JSON from the patched-executable read-back; imports its exact bytes without decoding or re-encoding")
    parser.add_argument("--include-hidden", action="store_true",
                        help="also encode hide-only rows after confirming each appears in game; locked rows are always refused")
    parser.add_argument("--allow-warnings", action="store_true",
                        help="accept txcodec warnings after manual review instead of refusing those rows")
    parser.add_argument("--report-out", type=Path,
                        help="optional adapter report path; it must remain outside the generated mod tree")
    args = parser.parse_args(argv)

    try:
        report = json.loads(args.report.read_text(encoding="utf-8-sig"))
        if not isinstance(report, dict):
            raise ValueError("input report must be a JSON object")
        if report.get("schema") != "zohar-x1-elf-text-bridge-v1":
            raise ValueError("input report does not have the expected X1 bridge schema")
        family = args.family or report.get("family")
        if family not in FAMILY_TABLE:
            raise ValueError(f"unsupported bridge family: {family!r}")
        expected_name = FAMILY_TABLE[family]
        if args.base_csv.name.lower() != expected_name:
            raise ValueError(f"{family} requires a base CSV named {expected_name}")
        if args.out_csv.resolve() == args.base_csv.resolve():
            raise ValueError("--out-csv must be separate from --base-csv; keep the zmod extract tree intact")

        if args.raw_readback is None and args.txcodec is None:
            raise ValueError("--txcodec is required unless --raw-readback is supplied")
        codec = load_txcodec(args.txcodec) if args.txcodec is not None else None
        raw_readback_rows = None
        raw_readback_meta = None
        if args.raw_readback is not None:
            raw_readback_meta = json.loads(args.raw_readback.read_text(encoding="utf-8-sig"))
            if not isinstance(raw_readback_meta, dict) or raw_readback_meta.get("schema") != "zohar-x1-executable-readback-v1":
                raise ValueError("--raw-readback does not have the expected executable read-back schema")
            raw_readback_rows = raw_readback_meta.get("rows")
            if not isinstance(raw_readback_rows, dict):
                raise ValueError("--raw-readback must contain a rows object keyed by retail source id")
        base_rows, base_by_id = read_base_csv(args.base_csv)
        output_rows, summary = prepare_rows(
            report, base_rows, base_by_id, codec,
            family=family, face=PROGRAM_FACE,
            include_hidden=args.include_hidden, allow_warnings=args.allow_warnings,
            raw_readback=raw_readback_rows,
        )
        if raw_readback_meta is not None:
            summary["original_iso_sha256"] = raw_readback_meta.get("original_iso_sha256")
            summary["translated_iso_sha256"] = raw_readback_meta.get("translated_iso_sha256")

        report_path = args.report_out or default_report_path(args.out_csv)
        report_path = validate_report_path(args.base_csv, args.out_csv, report_path)
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        if summary["encoded_rows"] == 0:
            print(
                f"{family}: no rows could be encoded; details: {report_path}",
                file=sys.stderr,
            )
            return 1

        write_csv(args.out_csv, output_rows)
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    print(
        f"{family}: encoded {summary['encoded_rows']} rows to {args.out_csv}; "
        f"{summary['refused_rows']} refused, {summary['hidden_rows_included']} hidden included, "
        f"{summary['locked_rows_refused']} locked refused, {summary['warning_rows']} warning rows; "
        f"details: {report_path}"
    )
    return 1 if summary["refused_rows"] else 0


if __name__ == "__main__":
    sys.exit(main())
