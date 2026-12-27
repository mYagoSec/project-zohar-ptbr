#!/usr/bin/env python3
"""Synthetic tests for the metadata-only uncovered X1 path triage."""
from __future__ import annotations

import unittest

from x1_uncovered_path_triage import classify_rows, SCHEMA


class FakeManifest:
    @staticmethod
    def is_selected_resource(path: str) -> bool:
        return path == "data/covered/table.dat"

    @staticmethod
    def is_selected_visual_resource(path: str) -> bool:
        return path == "data/covered/picture.xtx"

    @staticmethod
    def is_selected_media_resource(path: str) -> bool:
        return path == "data/covered/movie.pss"


def make_report(rows: list[dict]) -> dict:
    counts: dict[str, int] = {}
    for row in rows:
        counts[row["status"]] = counts.get(row["status"], 0) + 1
    return {
        "schema": SCHEMA,
        "summary": {
            "total_logical_paths": len(rows),
            "counts": counts,
            "read_errors": counts.get("read_error", 0),
            "original_duplicate_paths": 0,
            "translated_duplicate_paths": 0,
        },
        "original_duplicate_paths": [],
        "translated_duplicate_paths": [],
        "errors": [],
        "resources": rows,
    }


class UncoveredPathTriageTests(unittest.TestCase):
    def setUp(self) -> None:
        self.rows = [
            {"kind": "archive_resource", "path": "data/yamamoto/snd/sed/effect.bin", "status": "logical_different"},
            {"kind": "archive_resource", "path": "data/yamamoto/wpn/mmo_rd15.bin", "status": "logical_different"},
            {"kind": "archive_resource", "path": "data/yamamoto/think/think001.bin", "status": "logical_different"},
            {"kind": "archive_resource", "path": "data/yamamoto/other/mystery.bin", "status": "logical_different"},
            {"kind": "archive_resource", "path": "data/yamamoto/wpn/other.bin", "status": "logical_different"},
            {"kind": "archive_resource", "path": "data/sound/voice.vds", "status": "logical_different"},
            {"kind": "archive_resource", "path": "data/sound/bank.swd", "status": "logical_different"},
            {"kind": "archive_resource", "path": "data/covered/table.dat", "status": "logical_different"},
            {"kind": "archive_resource", "path": "data/covered/picture.xtx", "status": "logical_different"},
            {"kind": "archive_resource", "path": "data/covered/movie.pss", "status": "logical_different"},
            {"kind": "iso9660_file", "path": "iso9660/system.ovl", "status": "logical_different"},
            {"kind": "iso9660_file", "path": "iso9660/serial.69", "status": "logical_different"},
            {"kind": "archive_resource", "path": "data/unchanged/file.bin", "status": "logical_identical"},
        ]
        self.report = make_report(self.rows)

    def test_distinguishes_yamamoto_sound_think_weapon_and_unknown_bins(self) -> None:
        result = classify_rows(self.report, FakeManifest)
        categories: dict[str, int] = {}
        for item in result["yamamoto_bin_groups"]:
            categories[item["category"]] = categories.get(item["category"], 0) + item["count"]
        self.assertEqual(result["yamamoto_bin_total"], 5)
        self.assertEqual(categories["known_battle_sound_container_deferred"], 1)
        self.assertEqual(categories["known_battle_think_program_data_requires_message_inventory"], 1)
        self.assertEqual(categories["known_weapon_model_container"], 1)
        self.assertEqual(categories["unclassified_yamamoto_bin"], 2)

    def test_keeps_iso9660_and_audio_counts_separate(self) -> None:
        result = classify_rows(self.report, FakeManifest)
        self.assertEqual(result["outside_iso9660_files"], 2)
        self.assertEqual(result["outside_archive_resources"], 7)
        self.assertEqual(result["outside_all_manifests"], 9)
        self.assertEqual(result["deferred_audio_extensions"], {".swd": 1, ".vds": 1})
        self.assertEqual(result["iso9660_extensions"], {".69": 1, ".ovl": 1})

    def test_report_summary_must_match_rows(self) -> None:
        bad = dict(self.report)
        bad["summary"] = dict(self.report["summary"])
        bad["summary"]["total_logical_paths"] += 1
        with self.assertRaises(ValueError):
            classify_rows(bad, FakeManifest)

    def test_duplicate_logical_paths_are_rejected(self) -> None:
        bad = make_report(self.rows + [dict(self.rows[0], path="DATA\\YAMAMOTO\\SND\\SED\\EFFECT.BIN")])
        with self.assertRaises(ValueError):
            classify_rows(bad, FakeManifest)


if __name__ == "__main__":
    unittest.main()
