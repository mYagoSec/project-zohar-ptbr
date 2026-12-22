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


def jpeg_extent(data: bytes, offset: int = 0) -> tuple[int, int, int]:
    """Return (end_offset, width, height) for a JPEG starting at offset."""
    if offset < 0 or offset + 2 > len(data) or data[offset:offset + 2] != b"\xff\xd8":
        raise ValueError("JPEG SOI marker missing at referenced offset")

    pos = offset + 2
    width = height = 0
    while pos < len(data):
        if data[pos] != 0xFF:
            raise ValueError("invalid JPEG marker sequence before scan")
        while pos < len(data) and data[pos] == 0xFF:
            pos += 1
        if pos >= len(data):
            break
        marker = data[pos]
        pos += 1

        if marker == 0xD9:
            if width <= 0 or height <= 0:
                raise ValueError("JPEG ended before a valid size marker")
            return pos, width, height
        if marker in STANDALONE_MARKERS:
            continue
        if pos + 2 > len(data):
            break

        segment_length = struct.unpack_from(">H", data, pos)[0]
        if segment_length < 2 or pos + segment_length > len(data):
            raise ValueError("JPEG segment length is outside the page")
        segment_start = pos + 2
        segment_end = pos + segment_length

        if marker in SOF_MARKERS:
            if segment_length < 8:
                raise ValueError("JPEG size segment is too short")
            height = struct.unpack_from(">H", data, segment_start + 1)[0]
            width = struct.unpack_from(">H", data, segment_start + 3)[0]
            if width <= 0 or height <= 0:
                raise ValueError("JPEG dimensions are zero")
        if marker == 0xDA:  # Start of Scan; entropy bytes follow.
            if width <= 0 or height <= 0:
                raise ValueError("JPEG scan starts before its size marker")
            eoi = data.find(b"\xff\xd9", segment_end)
            if eoi < 0:
                raise ValueError("JPEG end marker is missing")
            return eoi + 2, width, height
        pos = segment_end

    raise ValueError("incomplete JPEG header")


def _image_record(path: str, data: bytes, offset: int, slot: int | None = None,
                  place: int | None = None) -> dict[str, Any]:
    end, width, height = jpeg_extent(data, offset)
    image = data[offset:end]
    record: dict[str, Any] = {
        "file": path,
        "offset": offset,
        "bytes": len(image),
        "width": width,
        "height": height,
        "sha256": hashlib.sha256(image).hexdigest(),
    }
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
                record = _image_record(relative, data, offset, slot, place)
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
        (p for p in data_root.rglob("*") if p.is_file() and p.suffix.lower() == ".jpg"),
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
    unique_bytes_by_hash: dict[str, int] = {}
    for item in [*images, *standalone]:
        unique_bytes_by_hash.setdefault(item["sha256"], item["bytes"])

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
