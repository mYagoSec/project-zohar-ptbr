#!/usr/bin/env python3
"""Synthetic regression tests for the aggregate-only Episode I scene/data audit."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from x1_scene_data_audit import audit


PATTERN = r"(?i)(?<![\p{L}])(não|você)(?![\p{L}])|[ãõá]"


def write_csv(path: Path, header, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        stream.write(",".join(header) + "\n")
        for row in rows:
            stream.write(",".join(str(value) for value in row) + "\n")


class SceneDataAuditTests(unittest.TestCase):
    def test_scene_ranking_and_numeric_item_references(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            write_csv(root / "text/scenes/ST2110.csv", ["id", "text"], [
                ("1", "não avance"), ("2", "você chegou"), ("3", "English"),
                ("4", "ordinary words"),
            ])
            write_csv(root / "text/scenes/SCE0100.csv", ["id", "text"], [
                ("1", "máquina"), ("2", "ordinary words"),
            ])
            write_csv(root / "text/scenes/other.csv", ["id", "text"], [
                ("1", "á"),
            ])
            write_csv(root / "tables/field/item-boxes.csv",
                      ["id", "kind", "item", "count", "chance", "money"], [
                (467, "event_item", "73 (SYNTHETIC ITEM NAME)", 1, 0, 0),
                (468, "event_item", 90, 0, 0, 0),
                (469, "event_item", 100, 5, 0, 200),
                (470, "item", 99, 1, 0, 0),
                (471, "event_item", 72, 1, 0, 0),
            ])
            write_csv(root / "tables/field/event-items.csv",
                      ["id", "name", "description"], [
                (1, "PRIVATE SOURCE NAME", "PRIVATE SOURCE DESCRIPTION"),
                (72, "ANOTHER PRIVATE NAME", "ANOTHER PRIVATE DESCRIPTION"),
            ])

            result = audit(root, PATTERN, top_limit=10)
            self.assertEqual(result["scene"]["files"], 3)
            self.assertEqual(result["scene"]["rows"], 7)
            self.assertEqual(result["scene"]["signals"], 4)
            self.assertEqual(result["scene"]["by_kind"]["ST"]["signals"], 2)
            self.assertEqual(result["scene"]["by_kind"]["SCE"]["signals"], 1)
            self.assertEqual(result["scene"]["by_kind"]["other"]["signals"], 1)
            self.assertEqual(result["scene"]["top_files"][0]["file"], "ST2110.csv")
            self.assertEqual(result["scene"]["top_files"][0]["signals"], 2)

            boxes = result["item_boxes"]
            self.assertEqual(boxes["rows"], 5)
            self.assertEqual(boxes["effective_high_event_item_rows"], 1)
            self.assertEqual(
                boxes["high_event_item_rows"],
                [
                    {"id": 467, "item": 73, "count": 1, "money": 0},
                    {"id": 468, "item": 90, "count": 0, "money": 0},
                    {"id": 469, "item": 100, "count": 5, "money": 200},
                ],
            )
            self.assertEqual(result["event_items"], {"rows": 2, "max_id": 72})

            serialized = json.dumps(result, ensure_ascii=False)
            self.assertNotIn("PRIVATE SOURCE NAME", serialized)
            self.assertNotIn("PRIVATE SOURCE DESCRIPTION", serialized)
            self.assertNotIn("SYNTHETIC ITEM NAME", serialized)
            self.assertNotIn("não avance", serialized)

    def test_dotnet_letter_boundaries_are_respected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            write_csv(root / "text/scenes/ST0001.csv", ["id", "text"], [
                ("1", "não"), ("2", "anão"), ("3", "você"), ("4", "avocês"),
            ])
            write_csv(root / "tables/field/item-boxes.csv",
                      ["id", "kind", "item", "count", "chance", "money"], [])
            write_csv(root / "tables/field/event-items.csv",
                      ["id", "name", "description"], [])
            result = audit(root, r"(?i)(?<![\p{L}])(não|você)(?![\p{L}])")
            self.assertEqual(result["scene"]["signals"], 2)


if __name__ == "__main__":
    unittest.main()
