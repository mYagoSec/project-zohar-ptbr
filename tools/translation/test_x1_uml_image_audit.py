#!/usr/bin/env python3
"""Synthetic regression tests for metadata-only Episode I UML image inspection."""
from __future__ import annotations

import json
import struct
import tempfile
import unittest
from pathlib import Path

from x1_uml_image_audit import audit, resolve_uml_picture


def jpeg_fixture(width: int = 64, height: int = 32) -> bytes:
    # SOI + three-component baseline SOF0 + three-component SOS + entropy + EOI.
    sof = (
        b"\xff\xc0\x00\x11\x08"
        + struct.pack(">HH", height, width)
        + b"\x03\x01\x11\x00\x02\x11\x00\x03\x11\x00"
    )
    sos = b"\xff\xda\x00\x0c\x03\x01\x00\x02\x00\x03\x00\x00\x3f\x00"
    return b"\xff\xd8" + sof + sos + b"\x11\xff\x00\xd9\x22" + b"\xff\xd9"


def rst0_jpeg_fixture() -> bytes:
    dri = b"\xff\xdd\x00\x04\x00\x06"
    sof = (
        b"\xff\xc0\x00\x11\x08"
        + struct.pack(">HH", 48, 48)
        + b"\x03\x01\x11\x00\x02\x11\x00\x03\x11\x00"
    )
    sos = b"\xff\xda\x00\x0c\x03\x01\x00\x02\x00\x03\x00\x00\x3f\x00"
    restarts = b"".join(b"\x11\xff" + bytes((0xD0 + i,)) for i in range(5))
    return b"\xff\xd8" + dri + sof + sos + restarts


def append_segment(marker: int, payload: bytes) -> bytes:
    return b"\xff" + bytes((marker,)) + struct.pack(">H", len(payload) + 2) + payload


def make_page(path: Path, text: bytes, images: list[tuple[int, int, bytes]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    header = bytearray(0x60)
    header[:3] = b"UML"
    body = bytearray(text + b"\0")
    offsets: list[tuple[int, int, bytes]] = []
    for slot, place, jpeg in images:
        offsets.append((slot, place, jpeg))
    data = header + body
    for slot, place, jpeg in offsets:
        offset = len(data)
        struct.pack_into("<II", data, 32 + slot * 8, offset, place)
        data.extend(jpeg)
    path.write_bytes(data)


class UmlImageAuditTests(unittest.TestCase):
    def test_page_picture_slots_are_indexed_without_reading_page_text(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            page = root / "files/data/umn/0001.uml"
            first = jpeg_fixture()
            make_page(page, b"PRIVATE PAGE TEXT", [
                (0, 0x1234, first),
                (3, 0x5678, first),
            ])

            result = audit(root)
            self.assertEqual(result["pages_found"], 1)
            self.assertEqual(result["pages_valid"], 1)
            self.assertEqual(result["pages_with_pictures"], 1)
            self.assertEqual(result["picture_slots_referenced"], 2)
            self.assertEqual(result["picture_references_valid"], 2)
            self.assertEqual(result["unique_picture_hashes"], 1)
            self.assertEqual([item["slot"] for item in result["images"]], [0, 3])
            self.assertEqual(result["images"][0]["place"], 0x1234)
            self.assertEqual(result["images"][0]["width"], 64)
            self.assertEqual(result["images"][0]["height"], 32)
            self.assertEqual(len(result["images"][0]["sha256"]), 64)

            serialized = json.dumps(result)
            self.assertNotIn("PRIVATE PAGE TEXT", serialized)
            self.assertNotIn(first.hex(), serialized)

    def test_rejects_jpeg_modes_not_supported_by_x1_runtime(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            page = root / "files/data/umn/0006.uml"
            progressive = bytearray(jpeg_fixture(48, 48))
            progressive[3] = 0xC2  # SOF2; the X1 decoder handles SOF0 only.
            make_page(page, b"MAIL TEXT", [(0, 0, bytes(progressive))])

            result = audit(root)
            self.assertEqual(result["picture_slots_referenced"], 1)
            self.assertEqual(result["picture_references_valid"], 0)
            self.assertEqual(len(result["issues"]), 1)
            self.assertIn("direct JPEG frame is malformed or unsupported", result["issues"][0]["problem"])

    def test_rejects_uml_component_counts_and_scan_lengths_not_supported_by_runtime(self):
        valid = bytearray(jpeg_fixture(48, 48))
        scan = valid.index(b"\xff\xda")

        invalid_cases = []
        one_frame_component = bytearray(valid)
        one_frame_component[11] = 1  # SOF0 Nf must be three.
        invalid_cases.append(("SOF0 component count", one_frame_component))

        one_scan_component = bytearray(valid)
        one_scan_component[scan + 4] = 1  # SOS Ns must be three.
        invalid_cases.append(("SOS component count", one_scan_component))

        oversized_scan = bytearray(valid)
        struct.pack_into(">H", oversized_scan, scan + 2, 13)  # Runtime skips exactly 12 bytes.
        invalid_cases.append(("SOS segment length", oversized_scan))

        for description, payload in invalid_cases:
            with self.subTest(description=description):
                with self.assertRaisesRegex(ValueError, "direct JPEG frame is malformed or unsupported"):
                    resolve_uml_picture(bytes(payload), 0)

    def test_invalid_direct_frame_does_not_fall_back_to_app13(self):
        valid = jpeg_fixture(48, 48)
        scan = valid.index(b"\xff\xda")
        invalid_frames = []

        progressive = bytearray(valid)
        progressive[3] = 0xC2  # Unsupported SOF2.
        invalid_frames.append(("unsupported SOF", progressive))

        bad_sof = bytearray(valid)
        bad_sof[11] = 1  # SOF0 with one component instead of three.
        invalid_frames.append(("malformed SOF0", bad_sof))

        bad_sos_count = bytearray(valid)
        bad_sos_count[scan + 4] = 1  # SOS with one component.
        invalid_frames.append(("malformed SOS component count", bad_sos_count))

        bad_sos_length = bytearray(valid)
        struct.pack_into(">H", bad_sos_length, scan + 2, 13)
        invalid_frames.append(("malformed SOS length", bad_sos_length))

        thumbnail = jpeg_fixture(48, 48)
        wrapper = (
            b"\xff\xd8"
            + append_segment(0xE0, bytes(14))
            + append_segment(0xED, bytes(406) + thumbnail + bytes(20))
        )
        direct_offset = 100
        wrapper_offset = direct_offset + 64

        for description, direct in invalid_frames:
            with self.subTest(description=description):
                data = bytearray(wrapper_offset + len(wrapper))
                data[direct_offset:direct_offset + len(direct)] = direct
                data[wrapper_offset:wrapper_offset + len(wrapper)] = wrapper
                with self.assertRaisesRegex(ValueError, "direct JPEG frame is malformed or unsupported"):
                    resolve_uml_picture(bytes(data), direct_offset)

    def test_app13_wrapper_at_exact_table_offset_remains_eligible(self):
        thumbnail = jpeg_fixture(48, 48)
        wrapper = (
            b"\xff\xd8"
            + append_segment(0xE0, bytes(14))
            + append_segment(0xED, bytes(406) + thumbnail + bytes(20))
            + append_segment(0xE2, bytes(40))
        )
        wrapper_start = 300
        data = bytearray(wrapper_start + len(wrapper))
        data[wrapper_start:wrapper_start + len(wrapper)] = wrapper

        # This reproduces the page-0079 boundary: the table points at the wrapper SOI.
        result = resolve_uml_picture(bytes(data), wrapper_start)
        self.assertEqual(result["resolution"], "APP13")
        self.assertEqual(result["offset"], wrapper_start + 2 + 18 + 4 + 406)
        self.assertEqual((result["width"], result["height"]), (48, 48))

    def test_invalid_offsets_and_non_jpeg_references_are_reported(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            page = root / "files/data/umn/0002.uml"
            header = bytearray(0x60)
            header[:3] = b"UML"
            struct.pack_into("<II", header, 32, 0x1000, 0)
            struct.pack_into("<II", header, 40, 0x60, 0)
            page.parent.mkdir(parents=True, exist_ok=True)
            page.write_bytes(header + b"\0" + b"not a JPEG")

            result = audit(root)
            self.assertEqual(result["picture_slots_referenced"], 2)
            self.assertEqual(result["picture_references_valid"], 0)
            self.assertEqual(len(result["issues"]), 2)
            self.assertIn("outside the page", result["issues"][0]["problem"])
            self.assertIn("SOI marker missing", result["issues"][1]["problem"])

    def test_nearby_jpeg_is_resolved_without_changing_the_table_offset(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            page = root / "files/data/umn/0003.uml"
            header = bytearray(0x60)
            header[:3] = b"UML"
            body = b"MAIL TEXT\0"
            jpeg = jpeg_fixture(48, 48)
            candidate_offset = len(header) + len(body) + 8
            data = header + body + b"12345678" + jpeg
            table_offset = candidate_offset + 8
            struct.pack_into("<II", data, 32, table_offset, 0)
            page.parent.mkdir(parents=True, exist_ok=True)
            page.write_bytes(data)

            result = audit(root)
            self.assertEqual(result["picture_references_valid"], 1)
            self.assertEqual(result["issues"], [])
            self.assertEqual(result["images"][0]["resolution"], "nearby")
            self.assertEqual(result["images"][0]["table_offset"], table_offset)
            self.assertEqual(result["images"][0]["offset"], candidate_offset)
            self.assertEqual((result["images"][0]["width"], result["images"][0]["height"]), (48, 48))

    def test_nested_app13_thumbnail_is_resolved_from_wrapper(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            page = root / "files/data/umn/0004.uml"
            header = bytearray(0x60)
            header[:3] = b"UML"
            body = b"MAIL TEXT\0"
            thumbnail = jpeg_fixture(48, 48)
            wrapper = (
                b"\xff\xd8"
                + append_segment(0xE0, bytes(14))
                + append_segment(0xED, bytes(406) + thumbnail + bytes(20))
                + append_segment(0xE2, bytes(40))
            )
            wrapper_start = len(header) + len(body) + 5
            data = header + body + b"PAD!!" + wrapper
            struct.pack_into("<II", data, 32, wrapper_start - 5, 0)
            page.parent.mkdir(parents=True, exist_ok=True)
            page.write_bytes(data)

            result = audit(root)
            self.assertEqual(result["picture_references_valid"], 1)
            self.assertEqual(result["issues"], [])
            self.assertEqual(result["images"][0]["resolution"], "APP13")
            self.assertEqual(result["images"][0]["offset"], wrapper_start + 2 + 18 + 4 + 406)
            self.assertEqual((result["images"][0]["width"], result["images"][0]["height"]), (48, 48))

    def test_ambiguous_nearby_candidates_do_not_fall_through_to_app13(self):
        thumbnail = jpeg_fixture(48, 48)
        wrapper = (
            b"\xff\xd8"
            + append_segment(0xE0, bytes(14))
            + append_segment(0xED, bytes(406) + thumbnail + bytes(20))
        )
        app_payload = bytes(26) + thumbnail + bytes(2) + wrapper
        outer = (
            b"\xff\xd8"
            + append_segment(0xE0, app_payload)
            + jpeg_fixture(64, 32)[2:]
        )
        data = bytearray(484 + len(outer))
        data[484:484 + len(outer)] = outer

        # Both valid JPEGs begin inside the ±16-byte search window. The APP13
        # wrapper is separately discoverable, but ambiguity must win first.
        with self.assertRaisesRegex(ValueError, "ambiguous nearby JPEG candidates"):
            resolve_uml_picture(bytes(data), 500)

    def test_multiple_app13_segments_are_rejected_as_ambiguous(self):
        thumbnail = jpeg_fixture(48, 48)
        wrapper = (
            b"\xff\xd8"
            + append_segment(0xE0, bytes(14))
            + append_segment(0xED, bytes(406) + thumbnail + bytes(20))
            + append_segment(0xED, bytes(406) + thumbnail + bytes(20))
        )
        wrapper_start = 300
        data = bytearray(wrapper_start + len(wrapper))
        data[wrapper_start:wrapper_start + len(wrapper)] = wrapper

        with self.assertRaisesRegex(ValueError, "ambiguous APP13 thumbnail candidates"):
            resolve_uml_picture(bytes(data), wrapper_start + 5)

    def test_valid_direct_header_with_bad_scan_does_not_fall_back_to_app13(self):
        direct = jpeg_fixture(48, 48)[:-2]  # Valid SOF0/SOS, but no EOI or supported RST0 end.
        thumbnail = jpeg_fixture(48, 48)
        wrapper = (
            b"\xff\xd8"
            + append_segment(0xE0, bytes(14))
            + append_segment(0xED, bytes(406) + thumbnail + bytes(20))
        )
        direct_offset = 100
        wrapper_offset = 164
        data = bytearray(wrapper_offset + len(wrapper))
        data[direct_offset:direct_offset + len(direct)] = direct
        data[wrapper_offset:wrapper_offset + len(wrapper)] = wrapper

        with self.assertRaisesRegex(ValueError, "direct JPEG header has no supported EOI/RST0 terminator"):
            resolve_uml_picture(bytes(data), direct_offset)

    def test_verified_rst0_sequence_is_not_reported_as_missing_eoi(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            page = root / "files/data/umn/0005.uml"
            make_page(page, b"MAIL TEXT", [(0, 0, rst0_jpeg_fixture())])

            result = audit(root)
            self.assertEqual(result["picture_references_valid"], 1)
            self.assertEqual(result["issues"], [])
            self.assertEqual(result["images"][0]["terminal"], "RST0-runtime-compatible")
            self.assertEqual((result["images"][0]["width"], result["images"][0]["height"]), (48, 48))

    def test_standalone_title_jpeg_is_hashed_without_serializing_pixels(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            jpeg = jpeg_fixture(128, 64)
            title = root / "files/data/title.jpg"
            title.parent.mkdir(parents=True, exist_ok=True)
            title.write_bytes(jpeg)

            result = audit(root)
            self.assertEqual(result["standalone_images"][0]["file"], "data/title.jpg")
            self.assertEqual(result["standalone_images"][0]["width"], 128)
            self.assertEqual(result["standalone_images"][0]["height"], 64)
            self.assertEqual(result["standalone_images"][0]["bytes"], len(jpeg))
            self.assertNotIn(jpeg.hex(), json.dumps(result))

    def test_nested_jpg_and_jpeg_assets_under_data_are_inventoried(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            first = jpeg_fixture(320, 200)
            second = jpeg_fixture(96, 48)
            first_path = root / "files/data/umn/pictures/terminal.jpg"
            second_path = root / "files/data/title/credits.jpeg"
            first_path.parent.mkdir(parents=True, exist_ok=True)
            second_path.parent.mkdir(parents=True, exist_ok=True)
            first_path.write_bytes(first)
            second_path.write_bytes(second)

            result = audit(root)
            self.assertEqual(
                [item["file"] for item in result["standalone_images"]],
                ["data/title/credits.jpeg", "data/umn/pictures/terminal.jpg"],
            )
            self.assertEqual(
                [(item["width"], item["height"]) for item in result["standalone_images"]],
                [(96, 48), (320, 200)],
            )


if __name__ == "__main__":
    unittest.main()
