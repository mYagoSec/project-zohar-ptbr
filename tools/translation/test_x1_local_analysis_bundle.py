#!/usr/bin/env python3
"""Synthetic tests for the local-only changed-resource X1 bundle builder."""
from __future__ import annotations

import unittest

from x1_local_analysis_bundle import (
    _safe_archive_name,
    is_audio_only,
    plan_volumes,
    select_changed_rows,
    verify_payload,
)


def row(path: str, status: str = "logical_different", size: int = 10, kind: str = "archive_resource") -> dict:
    return {
        "path": path,
        "kind": kind,
        "status": status,
        "original_logical_size": size,
        "original_logical_sha256": "a" * 64,
        "translated_logical_size": size + 1,
        "translated_logical_sha256": "b" * 64,
    }


def report(rows: list[dict]) -> dict:
    return {"schema": "zohar-x1-iso-pair-audit-v1", "resources": rows}


class LocalAnalysisBundleTests(unittest.TestCase):
    def test_selects_all_changed_resources_except_known_audio_only(self) -> None:
        rows = [
            row("data/yamamoto/think/think001.bin"),
            row("iso9660/ov01.ovl", kind="iso9660_file"),
            row("data/movie/mpeg2/scene.cap"),
            row("data/char/citi/translated.xtx"),
            row("data/movie/scene.pss"),
            row("data/sound/voice.vds"),
            row("data/yamamoto/snd/sed/battle.bin"),
            row("data/umn/unchanged.uml", status="logical_identical"),
        ]
        selected, deferred = select_changed_rows(report(rows))
        selected_paths = {item["path"] for item in selected}
        self.assertEqual(
            selected_paths,
            {
                "data/yamamoto/think/think001.bin",
                "iso9660/ov01.ovl",
                "data/movie/mpeg2/scene.cap",
                "data/char/citi/translated.xtx",
                "data/movie/scene.pss",
            },
        )
        self.assertEqual(len(deferred), 2)
        self.assertTrue(any(item["path"].endswith("voice.vds") for item in deferred))
        self.assertTrue(any("snd/sed" in item["path"] for item in deferred))

    def test_missing_side_is_valid_for_one_sided_resources(self) -> None:
        item = {
            "path": "data/only-translated.bin",
            "kind": "archive_resource",
            "status": "only_translated",
            "original_logical_size": None,
            "original_logical_sha256": None,
            "translated_logical_size": 4,
            "translated_logical_sha256": "c" * 64,
        }
        selected, deferred = select_changed_rows(report([item]))
        self.assertEqual(len(selected), 1)
        self.assertEqual(deferred, [])

    def test_read_errors_and_duplicate_paths_are_rejected(self) -> None:
        with self.assertRaises(ValueError):
            select_changed_rows(report([row("data/bad.bin", status="read_error")]))
        with self.assertRaises(ValueError):
            select_changed_rows(report([
                row("data/Foo.bin"),
                row("DATA/foo.BIN"),
            ]))

    def test_volume_planning_uses_both_iso_sides_and_keeps_rows_together(self) -> None:
        rows = [
            row("data/a.bin", size=400 * 1024),
            row("data/b.bin", size=400 * 1024),
            row("data/c.bin", size=10 * 1024),
        ]
        volumes = plan_volumes(rows, max_part_bytes=1024 * 1024)
        self.assertEqual([[item["path"] for item in group] for group in volumes], [
            ["data/a.bin"], ["data/b.bin", "data/c.bin"]
        ])

    def test_payload_integrity_is_checked(self) -> None:
        good = row("data/file.bin", size=3)
        good["original_logical_sha256"] = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
        verify_payload(b"abc", good, "original")
        with self.assertRaises(ValueError):
            verify_payload(b"abd", good, "original")

    def test_archive_names_are_normalized_and_traversal_is_rejected(self) -> None:
        self.assertEqual(_safe_archive_name("DATA\\Scene\\TEXT.EVT"), "data/scene/text.evt")
        with self.assertRaises(ValueError):
            _safe_archive_name("../../outside.bin")

    def test_audio_filter_is_narrow_and_keeps_video(self) -> None:
        self.assertTrue(is_audio_only("data/yamamoto/snd/sed/battle.bin"))
        self.assertTrue(is_audio_only("data/sound/test.swd"))
        self.assertFalse(is_audio_only("data/movie/test.pss"))
        self.assertFalse(is_audio_only("data/char/font.xtx"))


if __name__ == "__main__":
    unittest.main()
