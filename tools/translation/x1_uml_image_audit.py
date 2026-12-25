#!/usr/bin/env python3
"""Metadata-only audit of JPEG pictures embedded in Episode I terminal pages.

The input is a zmod extract --raw tree. This tool never writes or prints picture
bytes or page text; its JSON contains only paths, slot IDs, offsets, dimensions,
sizes, SHA-256 hashes and structural errors.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import struct
import sys
from pathlib import Path
from typing import Any

PAGE_HEADER = 0x60
PICTURE_SLOTS = 8
SOF_MARKERS = {
    0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
    0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF,
}
STANDALONE_MARKERS = {0x01, 0xD8, 0xD9, *range(0xD0, 0xD8)}


def _probe_runtime_jpeg_header(
    data: bytes, start: int, limit: int | None = None
) -> tuple[str, dict[str, int] | None]:
    """Return valid, no-frame-wrapper, or invalid for the retail Episode I JPEG path."""
    if limit is None:
        limit = len(data)
    limit = min(limit, len(data))
    if start < 0 or start + 2 > limit or data[start:start + 2] != b"\xff\xd8":
        return "no-frame", None
    if start + 4 > limit:
        return "invalid", None

    pos = start + 2
    width = height = sampling = restart_interval = 0
    marker_count = 0
    frame_seen = False
    while pos < limit and marker_count < 128:
        if data[pos] != 0xFF:
            return ("invalid" if frame_seen else "no-frame"), None
        while pos < limit and data[pos] == 0xFF:
            pos += 1
        if pos >= limit:
            return "invalid", None

        marker = data[pos]
        pos += 1
        marker_count += 1
        if marker == 0xD9:
            return ("invalid" if frame_seen else "no-frame"), None
        if marker in STANDALONE_MARKERS - {0xD9}:
            continue
        if pos + 2 > limit:
            return "invalid", None
        segment_length = struct.unpack_from(">H", data, pos)[0]
        if segment_length < 2 or pos + segment_length > limit:
            return "invalid", None
        segment_end = pos + segment_length

        if marker in SOF_MARKERS:
            if frame_seen or marker != 0xC0 or segment_length != 17 or data[pos + 7] != 3:
                return "invalid", None
            height = struct.unpack_from(">H", data, pos + 3)[0]
            width = struct.unpack_from(">H", data, pos + 5)[0]
            sampling = data[pos + 9]
            if width <= 0 or height <= 0:
                return "invalid", None
            frame_seen = True
        elif marker == 0xDD:
            if segment_length != 4:
                return "invalid", None
            restart_interval = struct.unpack_from(">H", data, pos + 2)[0]

        if marker == 0xDA:
            if not frame_seen or segment_length != 12 or data[pos + 2] != 3:
                return "invalid", None
            return "valid", {
                "width": width,
                "height": height,
                "sampling": sampling,
                "restart_interval": restart_interval,
                "scan_start": segment_end,
            }
        pos = segment_end

    if frame_seen or (marker_count >= 128 and pos < limit):
        return "invalid", None
    return "no-frame", None


def _parse_jpeg_header(data: bytes, start: int, limit: int | None = None, runtime_only: bool = False) -> dict[str, int] | None:
    """Parse one JPEG from SOI through SOS, respecting every segment length."""
    if runtime_only:
        status, header = _probe_runtime_jpeg_header(data, start, limit)
        return header if status == "valid" else None
    if limit is None:
        limit = len(data)
    limit = min(limit, len(data))
    if start < 0 or start + 4 > limit or data[start:start + 2] != b"\xff\xd8":
        return None

    pos = start + 2
    width = height = sampling = restart_interval = 0
    marker_count = 0
    while pos < limit and marker_count < 128:
        if data[pos] != 0xFF:
            return None
        while pos < limit and data[pos] == 0xFF:
            pos += 1
        if pos >= limit:
            return None
        marker = data[pos]
        pos += 1
        marker_count += 1

        if marker == 0xD9:
            return None
        if marker == 0xD8 or marker == 0x01 or 0xD0 <= marker <= 0xD7:
            continue
        if pos + 2 > limit:
            return None
        segment_length = struct.unpack_from(">H", data, pos)[0]
        if segment_length < 2 or pos + segment_length > limit:
            return None
        segment_end = pos + segment_length

        if marker in SOF_MARKERS:
            if segment_length < 10:
                return None
            height = struct.unpack_from(">H", data, pos + 3)[0]
            width = struct.unpack_from(">H", data, pos + 5)[0]
            sampling = data[pos + 9]
            if width <= 0 or height <= 0:
                return None
        elif marker == 0xDD:
            if segment_length != 4:
                return None
            restart_interval = struct.unpack_from(">H", data, pos + 2)[0]

        if marker == 0xDA:
            if width <= 0 or height <= 0:
                return None
            return {
                "width": width,
                "height": height,
                "sampling": sampling,
                "restart_interval": restart_interval,
                "scan_start": segment_end,
            }
        pos = segment_end
    return None


def _scan_jpeg_entropy(data: bytes, scan_start: int, limit: int) -> dict[str, Any]:
    """Find the first terminal marker while recording unstuffed restart markers."""
    restarts: list[int] = []
    pos = scan_start
    limit = min(limit, len(data))
    while pos < limit:
        if data[pos] != 0xFF:
            pos += 1
            continue
        code_pos = pos + 1
        while code_pos < limit and data[code_pos] == 0xFF:
            code_pos += 1
        if code_pos >= limit:
            break
        code = data[code_pos]
        if code == 0x00:
            pos = code_pos + 1
            continue
        if 0xD0 <= code <= 0xD7:
            restarts.append(code)
            pos = code_pos + 1
            continue
        if code == 0xD9:
            return {"terminal": "EOI", "end": code_pos + 1, "restarts": restarts}
        return {"terminal": f"FF{code:02X}", "end": None, "restarts": restarts}
    return {"terminal": "no-marker-before-limit", "end": None, "restarts": restarts}


def _rst0_runtime_compatible(header: dict[str, int], scan: dict[str, Any]) -> bool:
    """Validate the exact RST0 stop convention used by the X1 runtime decoder."""
    if scan["terminal"] != "no-marker-before-limit" or not scan["restarts"]:
        return False
    if scan["restarts"][0] != 0xD0:
        return False
    interval = header["restart_interval"]
    sampling = header["sampling"]
    if interval <= 0:
        return False
    if sampling == 0x11:
        mcu_width, mcu_height = 8, 8
    elif sampling == 0x21:
        mcu_width, mcu_height = 16, 8
    elif sampling == 0x22:
        mcu_width, mcu_height = 16, 16
    else:
        return False
    mcu_count = ((header["width"] + mcu_width - 1) // mcu_width) * (
        (header["height"] + mcu_height - 1) // mcu_height
    )
    expected = (mcu_count - 1) // interval
    if expected <= 0 or len(scan["restarts"]) != expected:
        return False
    return scan["restarts"] == [0xD0 + (i % 8) for i in range(expected)]


def _jpeg_target(data: bytes, start: int, limit: int, require_eoi: bool = False,
                 runtime_only: bool = False) -> dict[str, Any] | None:
    header = _parse_jpeg_header(data, start, limit, runtime_only=runtime_only)
    if header is None:
        return None
    scan = _scan_jpeg_entropy(data, header["scan_start"], limit)
    if scan["terminal"] == "EOI":
        return {
            "offset": start, "end": scan["end"], "width": header["width"], "height": header["height"],
            "terminal": "EOI",
        }
    if not require_eoi and _rst0_runtime_compatible(header, scan):
        end = header["scan_start"]
        if scan["restarts"]:
            # The end recorded for hashing includes the final verified restart marker.
            last = data.find(bytes((0xFF, scan["restarts"][-1])), header["scan_start"], min(limit, len(data)))
            if last >= 0:
                end = last + 2
        return {
            "offset": start, "end": end, "width": header["width"], "height": header["height"],
            "terminal": "RST0-runtime-compatible",
        }
    return None


def _wrapper_app13_candidates(data: bytes, wrapper_start: int, limit: int) -> list[dict[str, Any]]:
    if wrapper_start < 0 or wrapper_start + 2 > limit or data[wrapper_start:wrapper_start + 2] != b"\xff\xd8":
        return []
    candidates: list[dict[str, Any]] = []
    pos = wrapper_start + 2
    marker_count = 0
    while pos < limit and marker_count < 64:
        if data[pos] != 0xFF:
            break
        while pos < limit and data[pos] == 0xFF:
            pos += 1
        if pos >= limit:
            return []
        marker = data[pos]
        pos += 1
        marker_count += 1
        if marker in (0xDA, 0xD9):
            return []
        if marker == 0xD8 or marker == 0x01 or 0xD0 <= marker <= 0xD7:
            continue
        if pos + 2 > limit:
            return []
        segment_length = struct.unpack_from(">H", data, pos)[0]
        if segment_length < 2 or pos + segment_length > limit:
            return []
        segment_end = pos + segment_length
        if marker == 0xED:
            payload_start = pos + 2
            for candidate in range(payload_start, segment_end - 1):
                if data[candidate:candidate + 2] != b"\xff\xd8":
                    continue
                target = _jpeg_target(data, candidate, segment_end, require_eoi=True, runtime_only=True)
                if target is not None and target["width"] == 48 and target["height"] == 48:
                    candidates.append(target)
        pos = segment_end
    if marker_count >= 64 and pos < limit and data[pos] == 0xFF:
        return []
    return candidates

def resolve_uml_picture(data: bytes, table_offset: int) -> dict[str, Any]:
    """Resolve one table entry using direct, nearby, then APP13 nested conventions."""
    if table_offset < 0 or table_offset + 2 > len(data):
        raise ValueError("picture offset is outside the page")

    direct_status, direct_header = _probe_runtime_jpeg_header(data, table_offset, len(data))
    if direct_status == "invalid":
        # A SOI followed by an unsupported or malformed frame owns this table offset.
        # Do not hide the bad source by accepting a nearby JPEG or APP13 thumbnail.
        raise ValueError("direct JPEG frame is malformed or unsupported")
    if direct_status == "valid" and direct_header is not None:
        direct = _jpeg_target(data, table_offset, len(data), runtime_only=True)
        if direct is not None:
            direct["resolution"] = "direct"
            return direct
        # A structurally valid direct SOF0 header owns the table offset. Do not hide
        # a malformed/unsupported scan by accepting a different nearby thumbnail.
        raise ValueError("direct JPEG header has no supported EOI/RST0 terminator")

    first = max(0, table_offset - 16)
    last = min(len(data) - 2, table_offset + 16)
    nearby: list[dict[str, Any]] = []
    for candidate in range(first, last + 1):
        if candidate == table_offset or data[candidate:candidate + 2] != b"\xff\xd8":
            continue
        target = _jpeg_target(data, candidate, len(data), require_eoi=True, runtime_only=True)
        if target is not None:
            target["resolution"] = "nearby"
            nearby.append(target)
    if len(nearby) == 1:
        return nearby[0]
    if len(nearby) > 1:
        raise ValueError("ambiguous nearby JPEG candidates")

    wrapper_first = max(0, table_offset - 16)
    wrapper_last = min(len(data) - 2, table_offset + 64)
    nested: list[dict[str, Any]] = []
    for wrapper_start in range(wrapper_first, wrapper_last + 1):
        if data[wrapper_start:wrapper_start + 2] != b"\xff\xd8":
            continue
        for candidate in _wrapper_app13_candidates(data, wrapper_start, len(data)):
            candidate["resolution"] = "APP13"
            nested.append(candidate)
    if len(nested) == 1:
        return nested[0]
    if len(nested) > 1:
        raise ValueError("ambiguous APP13 thumbnail candidates")
    raise ValueError("JPEG SOI marker missing at referenced offset or supported nearby/APP13 layout")


def jpeg_extent(data: bytes, offset: int = 0) -> tuple[int, int, int]:
    """Return (end_offset, width, height) for an EOI- or verified RST0-ended JPEG."""
    target = _jpeg_target(data, offset, len(data))
    if target is None:
        raise ValueError("JPEG EOI or verified RST0 terminator is missing")
    return target["end"], target["width"], target["height"]


def _image_record(path: str, data: bytes, offset: int, slot: int | None = None,
                  place: int | None = None, target: dict[str, Any] | None = None,
                  table_offset: int | None = None) -> dict[str, Any]:
    if target is None:
        end, width, height = jpeg_extent(data, offset)
        terminal = "EOI"
        resolution = "standalone"
    else:
        end, width, height = int(target["end"]), int(target["width"]), int(target["height"])
        terminal = str(target["terminal"])
        resolution = str(target["resolution"])
    image = data[offset:end]
    record: dict[str, Any] = {
        "file": path,
        "offset": offset,
        "bytes": len(image),
        "width": width,
        "height": height,
        "sha256": hashlib.sha256(image).hexdigest(),
        "terminal": terminal,
        "resolution": resolution,
    }
    if table_offset is not None:
        record["table_offset"] = table_offset
    if slot is not None:
        record["slot"] = slot
    if place is not None:
        record["place"] = place
    return record


def audit(root: Path) -> dict[str, Any]:
    root = root.expanduser().resolve()
    if not root.is_dir():
        raise ValueError(f"raw extraction root does not exist: {root}")

    files_root = root / "files"
    page_root = files_root / "data" / "umn"
    page_paths = sorted(
        (p for p in page_root.iterdir() if p.is_file() and p.suffix.lower() == ".uml"),
        key=lambda p: p.name.lower(),
    ) if page_root.is_dir() else []

    images: list[dict[str, Any]] = []
    issues: list[dict[str, Any]] = []
    pages_with_images: set[str] = set()
    pages_valid = 0
    slots_referenced = 0

    for page in page_paths:
        relative = page.relative_to(files_root).as_posix()
        try:
            data = page.read_bytes()
        except OSError as exc:
            issues.append({"file": relative, "problem": f"read failed: {exc.__class__.__name__}"})
            continue
        if len(data) < PAGE_HEADER or data[:3] != b"UML":
            issues.append({"file": relative, "problem": "invalid UML header"})
            continue
        pages_valid += 1

        for slot in range(PICTURE_SLOTS):
            offset, place = struct.unpack_from("<II", data, 32 + slot * 8)
            if offset == 0:
                continue
            slots_referenced += 1
            if offset < PAGE_HEADER or offset >= len(data):
                issues.append({
                    "file": relative,
                    "slot": slot,
                    "offset": offset,
                    "problem": "picture offset is outside the page",
                })
                continue
            try:
                target = resolve_uml_picture(data, offset)
                record = _image_record(
                    relative, data, int(target["offset"]), slot, place,
                    target=target, table_offset=offset,
                )
            except ValueError as exc:
                issues.append({
                    "file": relative,
                    "slot": slot,
                    "offset": offset,
                    "problem": str(exc),
                })
                continue
            images.append(record)
            pages_with_images.add(relative)

    standalone: list[dict[str, Any]] = []
    data_root = files_root / "data"
    standalone_paths = sorted(
        (p for p in data_root.rglob("*") if p.is_file() and p.suffix.lower() in {".jpg", ".jpeg"}),
        key=lambda p: p.as_posix().lower(),
    ) if data_root.is_dir() else []
    for image_path in standalone_paths:
        relative = image_path.relative_to(files_root).as_posix()
        try:
            data = image_path.read_bytes()
            standalone.append(_image_record(relative, data, 0))
        except (OSError, ValueError) as exc:
            issues.append({
                "file": relative,
                "problem": f"standalone JPEG invalid: {exc.__class__.__name__}: {exc}",
            })

    unique_hashes = {item["sha256"] for item in images}
    unique_hashes.update(item["sha256"] for item in standalone)
    total_bytes = sum(item["bytes"] for item in images)

    return {
        "schema": "x1-uml-image-audit-v1",
        "raw_root": "files/",
        "pages_found": len(page_paths),
        "pages_valid": pages_valid,
        "pages_with_pictures": len(pages_with_images),
        "picture_slots_referenced": slots_referenced,
        "picture_references_valid": len(images),
        "unique_picture_hashes": len(unique_hashes),
        "referenced_picture_bytes": total_bytes,
        "images": images,
        "standalone_images": standalone,
        "issues": issues,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True,
                        help="zmod extract --raw output folder")
    args = parser.parse_args(argv)
    try:
        result = audit(args.root)
    except (OSError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
