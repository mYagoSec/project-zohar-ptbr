"""Tests for the local X1 font-aware import CSV adapter."""

from pathlib import Path
import csv
import tempfile
import unittest

import x1_text_import_adapter as adapter


class FakeCodec:
    FIELD = "field"
    BATTLE = "battle"
    ASCII = "ascii"
    FONT0 = "font0"
    FONT1 = "font1"

    def __init__(self):
        self.calls = []

    def from_display(self, text, *, font, ctl, face):
        self.calls.append((text, font, ctl, face))
        if text == "UNENCODABLE":
            raise ValueError("fake unsupported character")
        if text == "LOSSY":
            return b"LOSSY", ["would fold one character"]
        return text.encode("utf-8"), []


def base_rows():
    rows = [
        {"id": "main_key", "context": "main menu", "original": "English", "text": "English"},
        {"id": "battle_key", "context": "battle label", "original": "Enemy", "text": "Enemy"},
        {"id": "ascii_key", "context": "tag label", "original": "Current", "text": "Current"},
        {"id": "untouched", "context": "other", "original": "Leave me", "text": "Leave me"},
    ]
    return rows, {row["id"]: row for row in rows}


def report(mappings, family="main"):
    return {
        "schema": "zohar-x1-elf-text-bridge-v1",
        "family": family,
        "counts": {"unmapped_or_ambiguous": 2, "key_conflicts": 0},
        "mappings": mappings,
    }


def mapping(key, text, font, source_id=None, hide=None, lock=None):
    return {
        "source_id": source_id or f"source:{key}",
        "zohar_key": key,
        "source_text": text,
        "font": font,
        "hide": hide,
        "lock": lock,
    }


class ImportAdapterTests(unittest.TestCase):
    def setUp(self):
        self.codec = FakeCodec()
        self.rows, self.by_id = base_rows()

    def test_main_rows_are_encoded_as_exact_raw_byte_tags_and_base_metadata_is_kept(self):
        rpt = report([
            mapping("main_key", "Olá", "field"),
            mapping("battle_key", "Ação", "battle"),
            mapping("ascii_key", "Current", "ascii"),
        ])
        output, summary = adapter.prepare_rows(
            rpt, self.rows, self.by_id, self.codec, family="main", face="font1"
        )
        by_id = {row["id"]: row for row in output}
        self.assertEqual(by_id["main_key"]["text"], "{4f 6c c3 a1}")
        self.assertEqual(by_id["battle_key"]["text"], "{41 c3 a7 c3 a3 6f}")
        self.assertEqual(by_id["ascii_key"]["text"], "{43 75 72 72 65 6e 74}")
        self.assertEqual(by_id["main_key"]["original"], "English")
        self.assertEqual(by_id["main_key"]["context"], "main menu")
        self.assertEqual(by_id["untouched"]["text"], "Leave me")
        self.assertEqual(summary["encoded_rows"], 3)
        self.assertEqual(summary["refused_rows"], 0)
        self.assertEqual(
            self.codec.calls,
            [
                ("Olá", "field", "c0", "font1"),
                ("Ação", "battle", "c0", "font1"),
                ("Current", "ascii", "c0", "font1"),
            ],
        )

    def test_ov01_requires_battle_csv_and_keeps_battle_profile(self):
        rpt = report([mapping("battle_key", "Batalha", "battle")], family="ov01")
        output, summary = adapter.prepare_rows(
            rpt, self.rows, self.by_id, self.codec, family="ov01"
        )
        self.assertEqual(output[1]["text"], "{42 61 74 61 6c 68 61}")
        self.assertEqual(summary["target_table"], "battle.csv")
        self.assertEqual(self.codec.calls[0][1], "battle")

    def test_duplicate_mapping_is_deduplicated_when_bytes_match(self):
        rpt = report([
            mapping("main_key", "PT-BR", "field", "source:a"),
            mapping("main_key", "PT-BR", "field", "source:b"),
        ])
        output, summary = adapter.prepare_rows(rpt, self.rows, self.by_id, self.codec)
        self.assertEqual(output[0]["text"], "{50 54 2d 42 52}")
        self.assertEqual(summary["encoded_rows"], 1)
        self.assertEqual(summary["refused_rows"], 0)

    def test_duplicate_mapping_with_different_bytes_is_refused(self):
        rpt = report([
            mapping("main_key", "PT-BR A", "field", "source:a"),
            mapping("main_key", "PT-BR B", "field", "source:b"),
        ])
        output, summary = adapter.prepare_rows(rpt, self.rows, self.by_id, self.codec)
        self.assertEqual(output[0]["text"], "{50 54 2d 42 52 20 41}")
        self.assertEqual(summary["encoded_rows"], 1)
        self.assertEqual(summary["refused_rows"], 1)
        self.assertIn("different bytes", summary["refused"][0]["reason"])

    def test_unknown_font_and_unknown_key_are_refused(self):
        rpt = report([
            mapping("main_key", "PT-BR", "vector"),
            mapping("does_not_exist", "PT-BR", "field"),
        ])
        _, summary = adapter.prepare_rows(rpt, self.rows, self.by_id, self.codec)
        self.assertEqual(summary["encoded_rows"], 0)
        self.assertEqual(summary["refused_rows"], 2)

    def test_empty_text_and_nul_byte_are_refused(self):
        class NulCodec(FakeCodec):
            def from_display(self, text, *, font, ctl, face):
                return (b"" if text == "EMPTY" else b"A\x00B"), []
        rpt = report([mapping("main_key", "EMPTY", "field")])
        _, summary = adapter.prepare_rows(rpt, self.rows, self.by_id, NulCodec())
        self.assertEqual(summary["refused_rows"], 1)
        rpt = report([mapping("main_key", "HAS NUL", "field")])
        _, summary = adapter.prepare_rows(rpt, self.rows, self.by_id, NulCodec())
        self.assertIn("zero byte", summary["refused"][0]["reason"])

    def test_warnings_and_flagged_rows_are_refused_by_default(self):
        rpt = report([
            mapping("main_key", "LOSSY", "field"),
            mapping("battle_key", "PT", "battle", hide="binary data"),
            mapping("ascii_key", "PT", "ascii", lock="shared address"),
        ])
        _, summary = adapter.prepare_rows(rpt, self.rows, self.by_id, self.codec)
        self.assertEqual(summary["encoded_rows"], 0)
        self.assertEqual(summary["refused_rows"], 3)
        self.assertIn("lossy/unsupported", summary["refused"][0]["reason"])
        self.assertIn("hidden/locked", summary["refused"][1]["reason"])

    def test_flags_and_warnings_require_explicit_opt_in(self):
        rpt = report([
            mapping("main_key", "LOSSY", "field"),
            mapping("battle_key", "PT", "battle", hide="hidden"),
        ])
        _, summary = adapter.prepare_rows(
            rpt, self.rows, self.by_id, self.codec,
            include_flagged=True, allow_warnings=True,
        )
        self.assertEqual(summary["encoded_rows"], 2)
        self.assertEqual(summary["refused_rows"], 0)
        self.assertEqual(summary["warning_rows"], 1)

    def test_face_is_passed_through_for_field_text(self):
        rpt = report([mapping("main_key", "PT", "field")])
        adapter.prepare_rows(rpt, self.rows, self.by_id, self.codec, face="font0")
        self.assertEqual(self.codec.calls[0], ("PT", "field", "c0", "font0"))

    def test_mismatched_family_or_bad_schema_is_rejected(self):
        with self.assertRaises(ValueError):
            adapter.prepare_rows(report([], "ov01"), self.rows, self.by_id, self.codec, family="main")
        with self.assertRaises(ValueError):
            adapter.prepare_rows({"family": "main", "mappings": []}, self.rows, self.by_id, self.codec)

    def test_csv_round_trip_keeps_four_columns_and_utf8(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "menus.csv"
            adapter.write_csv(path, self.rows)
            with path.open("r", encoding="utf-8-sig", newline="") as stream:
                parsed = list(csv.DictReader(stream))
            self.assertEqual(list(parsed[0]), list(adapter.REQUIRED_COLUMNS))
            self.assertEqual(parsed[0]["original"], "English")
            self.assertEqual(parsed[0]["text"], "English")

    def test_base_csv_duplicates_and_bad_header_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "menus.csv"
            path.write_text(
                "id,context,original,text\none,a,b,c\none,d,e,f\n",
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                adapter.read_base_csv(path)
            path.write_text("id,context,text,original\none,a,b,c\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                adapter.read_base_csv(path)


if __name__ == "__main__":
    unittest.main()
