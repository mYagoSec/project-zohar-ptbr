#!/usr/bin/env python3
"""Synthetic tests for paste-ready local X1 summary generation."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from x1_local_chat_summary import REPORT_SCHEMA, build_summary, pair_changed_strings


class LocalChatSummaryTests(unittest.TestCase):
    def test_pairs_changed_candidates_by_path_offset_and_encoding(self) -> None:
        records = [
            {"path": "data/scene/a.evt", "side": "original", "offset": 12, "encoding": "cp1252", "text": "HELLO"},
            {"path": "data/scene/a.evt", "side": "translated", "offset": 12, "encoding": "cp1252", "text": "OLA"},
            {"path": "data/scene/a.evt", "side": "original", "offset": 30, "encoding": "cp1252", "text": "UNCHANGED"},
            {"path": "data/scene/a.evt", "side": "translated", "offset": 30, "encoding": "cp1252", "text": "UNCHANGED"},
        ]
        changed, counts = pair_changed_strings(records)
        self.assertEqual(len(changed), 1)
        self.assertEqual(counts, {"data/scene/a.evt": 1})
        self.assertEqual(changed[0]["original_length"], 5)
        self.assertEqual(changed[0]["translated_length"], 3)
        self.assertNotIn("original", changed[0])
        self.assertNotIn("translated", changed[0])

    def test_builds_short_paste_ready_summary(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            inventory = {
                "schema": REPORT_SCHEMA,
                "source_zip": "part44.zip",
                "resources": 1,
                "sides_verified": 2,
                "logical_payload_bytes_verified": 100,
                "string_sides_scanned": 2,
                "string_sides_skipped_size_limit": 0,
                "category_counts": {"executable_or_overlay": 1},
                "extension_counts": {".ovl": 1},
                "resources_index": [{
                    "path": "iso9660/ov01.ovl",
                    "category": "executable_or_overlay",
                    "sides": {},
                }],
            }
            (root / "part44-inventory.json").write_text(
                json.dumps(inventory), encoding="utf-8"
            )
            rows = [
                {"path": "iso9660/ov01.ovl", "side": "original", "offset": 8, "encoding": "single-byte/cp1252-candidate", "text": "ORIGINAL MENU"},
                {"path": "iso9660/ov01.ovl", "side": "translated", "offset": 8, "encoding": "single-byte/cp1252-candidate", "text": "MENU TRADUZIDO"},
            ]
            (root / "part44-strings-001.jsonl").write_text(
                "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows),
                encoding="utf-8",
            )
            result = build_summary(root)
            self.assertIn("Recursos no conjunto: 1", result)
            self.assertIn("iso9660/ov01.ovl", result)
            self.assertIn("conteúdo omitido; tamanho=13", result)
            self.assertIn("conteúdo omitido; tamanho=14", result)
            self.assertNotIn("ORIGINAL MENU", result)
            self.assertNotIn("MENU TRADUZIDO", result)
            self.assertLess(len(result.encode("utf-8")), 256 * 1024)

    def test_empty_candidate_set_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "part44-inventory.json").write_text(json.dumps({
                "schema": REPORT_SCHEMA,
                "resources": 0,
                "category_counts": {},
                "extension_counts": {},
                "resources_index": [],
            }), encoding="utf-8")
            result = build_summary(root)
            self.assertIn("Nenhuma diferença de string", result)


    def test_summary_stops_reading_at_hard_record_budget(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            inventory = {
                "schema": REPORT_SCHEMA,
                "source_zip": "all.zip",
                "resources": 0,
                "bundle_volume_count": 44,
                "category_counts": {},
                "extension_counts": {},
                "resources_index": [],
            }
            (root / "part44-inventory.json").write_text(
                json.dumps(inventory), encoding="utf-8"
            )
            rows = [
                {"path": "data/scene/a.evt", "side": "original", "offset": i, "encoding": "cp1252", "text": f"ORIGINAL TEXT {i}"}
                for i in range(20)
            ]
            (root / "part44-strings-001.jsonl").write_text(
                "".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8"
            )
            result = build_summary(root, max_records_to_read=5)
            self.assertIn("Registros candidatos lidos: 5", result)
            self.assertIn("limite de segurança (5 registros)", result)
            self.assertNotIn("ORIGINAL TEXT", result)
            self.assertIn("conteúdo omitido", result)

if __name__ == "__main__":
    unittest.main()
