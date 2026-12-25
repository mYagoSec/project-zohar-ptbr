#!/usr/bin/env python3
"""Synthetic regression tests for the aggregate-only Episode I scene/data audit."""
from __future__ import annotations

import csv
import json
import tempfile
import unittest
from pathlib import Path

import x1_scene_data_audit as audit_module
from x1_scene_data_audit import audit


PATTERN = r"(?i)(?<![\p{L}])(não|você)(?![\p{L}])|[ãõá]"


def write_csv(path: Path, header, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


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
            self.assertEqual(result["program_text_catalog"]["files"], 0)
            self.assertEqual(
                result["program_text_catalog"]["missing_expected"],
                sorted(name.casefold() for name in audit_module.EXPECTED_PROGRAM_TEXT_TABLES),
            )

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

    def test_local_coverage_ledger_contains_only_signal_ids(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            write_csv(root / "text/scenes/ST0001.csv", ["id", "text"], [
                ("10", "Você chegou à cidade."),
                ("20", "Welcome to the city."),
            ])
            write_csv(root / "tables/field/item-boxes.csv",
                      ["id", "kind", "item", "count", "chance", "money"], [])
            write_csv(root / "tables/field/event-items.csv",
                      ["id", "name", "description"], [
                ("1", "Chave especial", "Use esta chave."),
                ("2", "PRIVATE ITEM NAME", "PRIVATE ITEM DESCRIPTION"),
            ])
            write_csv(root / "text/scripts/system.csv", ["id", "text"], [
                ("1", "Não é possível continuar."),
                ("2", "System ready."),
            ])
            write_csv(root / "tables/terminal/pages.csv", ["id", "text"], [
                ("0001", "A página está pronta."),
                ("0002", "Welcome."),
            ])
            write_csv(root / "tables/terminal/mails.csv", ["id", "subject", "sender"], [
                ("1", "Você recebeu uma mensagem", "Operadora"),
                ("2", "Meeting", "PRIVATE SENDER"),
            ])
            write_csv(root / "tables/terminal/keywords.csv", ["id", "flag", "title"], [
                ("1", "0", "Tecnologia"),
                ("2", "0", "PRIVATE KEYWORD"),
            ])
            write_csv(root / "tables/terminal/plugins.csv", ["id", "name", "description"], [
                ("0", "Correio", "Acesse suas informações."),
            ])
            write_csv(root / "tables/terminal/guide.csv", ["id", "speaker", "text"], [
                ("01:01", "Shion", "Não toque nisso."),
            ])
            write_csv(root / "tables/minigames/casino-prizes.csv",
                      ["id", "name", "description"], [
                ("prize:2", "Espada de luz", "Você recebeu um prêmio especial."),
            ])
            write_csv(root / "tables/minigames/casino-offers.csv",
                      ["id", "description"], [
                ("offer:3", "Não perca a oferta especial."),
            ])
            write_csv(root / "tables/menus/save-places.csv", ["id", "area", "place"], [
                ("1", "Nave", "Ponte de comando"),
            ])
            write_csv(root / "tables/menus/segment-texts.csv", ["id", "text"], [
                ("description:1", "Área de manutenção"),
            ])

            result = audit(root, PATTERN, top_limit=5)
            ledger = result["coverage_ledger"]

            self.assertEqual(ledger["schema"], "x1-local-text-coverage-ledger-v3")
            self.assertEqual(ledger["scenes"][0]["signal_ids"], ["10"])
            self.assertEqual(ledger["scenes"][0]["row_ids"], ["10", "20"])
            program_tables = {entry["table"]: entry for entry in ledger["program_text_tables"]}
            self.assertEqual(program_tables["scripts/system.csv"]["row_ids"], ["1", "2"])
            self.assertEqual(program_tables["scripts/system.csv"]["signal_ids"], ["1"])
            by_table = {entry["table"]: entry for entry in ledger["human_text_tables"]}
            self.assertEqual(
                by_table["tables/terminal/pages.csv"]["fields"]["text"]["signal_ids"],
                ["0001"],
            )
            self.assertEqual(
                by_table["tables/terminal/mails.csv"]["fields"]["subject"]["signal_ids"],
                ["1"],
            )
            self.assertEqual(
                by_table["tables/terminal/plugins.csv"]["fields"]["description"]["signal_ids"],
                ["0"],
            )
            self.assertEqual(
                by_table["tables/terminal/guide.csv"]["fields"]["speaker"]["nonempty"],
                1,
            )
            self.assertEqual(
                by_table["tables/minigames/casino-prizes.csv"]["fields"]["description"]["signal_ids"],
                ["prize:2"],
            )
            self.assertEqual(
                by_table["tables/minigames/casino-offers.csv"]["fields"]["description"]["signal_ids"],
                ["offer:3"],
            )
            self.assertEqual(
                by_table["tables/menus/save-places.csv"]["fields"]["place"]["signal_ids"],
                [],
            )
            self.assertEqual(result["human_text_tables"]["expected_tables"], 10)
            self.assertEqual(result["human_text_tables"]["available_tables"], 10)
            self.assertEqual(result["human_text_tables"]["missing_tables"], [])

            serialized = json.dumps(ledger, ensure_ascii=False)
            for private_value in (
                "Você chegou à cidade",
                "A página está pronta",
                "PRIVATE ITEM NAME",
                "PRIVATE ITEM DESCRIPTION",
                "PRIVATE SENDER",
                "PRIVATE KEYWORD",
                "Não toque nisso",
                "Não é possível continuar",
                "Espada de luz",
                "Você recebeu um prêmio especial",
                "Não perca a oferta especial",
            ):
                self.assertNotIn(private_value, serialized)


    def test_program_text_catalog_ledgers_every_expected_row_id(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            expected_ids = ["translated-id", "original-id"]
            for table in audit_module.EXPECTED_PROGRAM_TEXT_TABLES:
                write_csv(root / "text" / table, ["id", "text"], [
                    (expected_ids[0], "Você chegou ao destino."),
                    (expected_ids[1], "Welcome to the destination."),
                ])
            write_csv(root / "text/scenes/ST0001.csv", ["id", "text"], [
                ("scene-id", "Não avance ainda."),
            ])
            write_csv(root / "tables/field/item-boxes.csv",
                      ["id", "kind", "item", "count", "chance", "money"], [])
            write_csv(root / "tables/field/event-items.csv",
                      ["id", "name", "description"], [])

            result = audit(root, PATTERN)
            summary = result["program_text_catalog"]
            ledger = result["coverage_ledger"]
            indexed = {entry["table"]: entry for entry in ledger["program_text_tables"]}

            self.assertEqual(summary["expected_tables"], 8)
            self.assertEqual(summary["files"], 8)
            self.assertEqual(summary["rows"], 16)
            self.assertEqual(summary["nonempty_cells"], 16)
            self.assertEqual(summary["signals"], 8)
            self.assertEqual(summary["missing_expected"], [])
            self.assertEqual(summary["extra_tables"], [])
            self.assertEqual(len(indexed), 8)
            for table in audit_module.EXPECTED_PROGRAM_TEXT_TABLES:
                entry = indexed[table]
                self.assertEqual(entry["rows"], 2)
                self.assertEqual(entry["row_ids"], expected_ids)
                self.assertEqual(entry["signal_ids"], ["translated-id"])

            serialized = json.dumps(ledger, ensure_ascii=False)
            self.assertNotIn("Você chegou ao destino", serialized)
            self.assertNotIn("Welcome to the destination", serialized)
            self.assertNotIn("Não avance ainda", serialized)


if __name__ == "__main__":
    unittest.main()
