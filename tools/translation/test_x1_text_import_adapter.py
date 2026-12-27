"""Tests for the local X1 font-aware import CSV adapter."""

from pathlib import Path
import base64
import contextlib
import csv
import hashlib
import io
import json
import os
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
        self.assertEqual(summary["target_table"], "menus.csv")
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

    def test_readback_mode_imports_exact_translated_executable_bytes_without_calling_codec(self):
        payload = b"\x0c\x80\x80\x80A\x8c\xa4"
        digest = hashlib.sha256(payload).hexdigest()
        source_id = "source:main_key"
        rpt = report([mapping("main_key", "English", "field", source_id)])
        readback = {
            source_id: {
                "changed": True,
                "references_agree": True,
                "original_sha256": "0" * 64,
                "translated_sha256": digest,
                "translated_bytes_b64": base64.b64encode(payload).decode("ascii"),
            }
        }
        output, summary = adapter.prepare_rows(
            rpt, self.rows, self.by_id, None, family="main", raw_readback=readback
        )
        self.assertEqual(output[0]["text"], "{0c 80 80 80 41 8c a4}")
        self.assertEqual(self.codec.calls, [])
        self.assertEqual(summary["encoded_rows"], 1)
        self.assertEqual(summary["byte_source"], "translated-executable-readback")

    def test_readback_mode_skips_unchanged_rows_and_refuses_disagreement_or_bad_hashes(self):
        source_ids = ["source:main_key", "source:battle_key", "source:ascii_key"]
        rpt = report([
            mapping("main_key", "English", "field", source_ids[0]),
            mapping("battle_key", "Enemy", "battle", source_ids[1]),
            mapping("ascii_key", "Current", "ascii", source_ids[2]),
        ])
        same = hashlib.sha256(b"same").hexdigest()
        different = hashlib.sha256(b"changed").hexdigest()
        readback = {
            source_ids[0]: {
                "changed": False, "references_agree": True,
                "original_sha256": same, "translated_sha256": same,
            },
            source_ids[1]: {
                "changed": True, "references_agree": False,
                "original_sha256": same, "translated_sha256": different,
                "translated_bytes_b64": base64.b64encode(b"changed").decode("ascii"),
            },
            source_ids[2]: {
                "changed": False, "references_agree": True,
                "original_sha256": same, "translated_sha256": different,
            },
        }
        output, summary = adapter.prepare_rows(
            rpt, self.rows, self.by_id, None, family="main", raw_readback=readback
        )
        by_id = {row["id"]: row for row in output}
        self.assertEqual(by_id["main_key"]["text"], "English")
        self.assertEqual(by_id["battle_key"]["text"], "Enemy")
        self.assertEqual(by_id["ascii_key"]["text"], "Current")
        self.assertEqual(summary["unchanged_source_rows_skipped"], 1)
        self.assertEqual(summary["encoded_rows"], 0)
        self.assertEqual(summary["refused_rows"], 2)
        self.assertTrue(any("references do not all resolve" in x["reason"] for x in summary["refused"]))
        self.assertTrue(any("inconsistent source hashes" in x["reason"] for x in summary["refused"]))

    def test_ov01_requires_battle_csv_and_keeps_battle_profile(self):
        rpt = report([mapping("battle_key", "Batalha", "battle")], family="ov01")
        output, summary = adapter.prepare_rows(
            rpt, self.rows, self.by_id, self.codec, family="ov01"
        )
        self.assertEqual(output[1]["text"], "{42 61 74 61 6c 68 61}")
        self.assertEqual(summary["target_table"], "battle.csv")
        self.assertEqual(self.codec.calls[0][1], "battle")

    def test_ov02_terminal_rows_target_title_and_terminal_csv_with_the_program_font(self):
        rpt = report([mapping("main_key", "Aperte Start", "field")], family="ov02")
        output, summary = adapter.prepare_rows(
            rpt, self.rows, self.by_id, self.codec, family="ov02"
        )
        self.assertEqual(output[0]["text"], "{41 70 65 72 74 65 20 53 74 61 72 74}")
        self.assertEqual(summary["target_table"], "title-and-terminal.csv")
        self.assertEqual(summary["face_for_field_font"], "font1")
        self.assertEqual(self.codec.calls[0], ("Aperte Start", "field", "c0", "font1"))

    def test_ov12_agws_weapon_rows_target_agws_game_csv_with_the_program_font(self):
        rpt = report([mapping("battle_key", "Espingarda leve", "field")], family="ov12")
        output, summary = adapter.prepare_rows(
            rpt, self.rows, self.by_id, self.codec, family="ov12"
        )
        self.assertEqual(output[1]["text"], "{45 73 70 69 6e 67 61 72 64 61 20 6c 65 76 65}")
        self.assertEqual(summary["target_table"], "agws-game.csv")
        self.assertEqual(summary["face_for_field_font"], "font1")
        self.assertEqual(self.codec.calls[0], ("Espingarda leve", "field", "c0", "font1"))

    def test_ov10_card_game_rows_target_card_game_csv_with_the_program_font(self):
        rpt = report([mapping("battle_key", "Ajuda", "field")], family="ov10")
        output, summary = adapter.prepare_rows(
            rpt, self.rows, self.by_id, self.codec, family="ov10"
        )
        self.assertEqual(output[1]["text"], "{41 6a 75 64 61}")
        self.assertEqual(summary["target_table"], "card-game.csv")
        self.assertEqual(summary["face_for_field_font"], "font1")
        self.assertEqual(self.codec.calls[0], ("Ajuda", "field", "c0", "font1"))

    def test_ov11_gallery_rows_target_casino_csv_with_the_program_font(self):
        rpt = report([mapping("battle_key", "Galeria", "field")], family="ov11")
        output, summary = adapter.prepare_rows(
            rpt, self.rows, self.by_id, self.codec, family="ov11"
        )
        self.assertEqual(output[1]["text"], "{47 61 6c 65 72 69 61}")
        self.assertEqual(summary["target_table"], "casino.csv")
        self.assertEqual(summary["face_for_field_font"], "font1")
        self.assertEqual(self.codec.calls[0], ("Galeria", "field", "c0", "font1"))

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

    def test_raw_readback_still_respects_hidden_and_locked_safety(self):
        payload = b"PT"
        digest = hashlib.sha256(payload).hexdigest()
        rpt = report([
            mapping("battle_key", "Enemy", "battle", "source:hidden", hide="not confirmed"),
            mapping("ascii_key", "Current", "ascii", "source:locked", lock="shared pointer"),
        ])
        readback = {
            "source:hidden": {
                "changed": True, "references_agree": True,
                "original_sha256": "0" * 64, "translated_sha256": digest,
                "translated_bytes_b64": base64.b64encode(payload).decode("ascii"),
            },
            "source:locked": {
                "changed": True, "references_agree": True,
                "original_sha256": "0" * 64, "translated_sha256": digest,
                "translated_bytes_b64": base64.b64encode(payload).decode("ascii"),
            },
        }
        output, summary = adapter.prepare_rows(
            rpt, self.rows, self.by_id, None, family="main",
            raw_readback=readback, include_hidden=False,
        )
        self.assertEqual(summary["encoded_rows"], 0)
        self.assertEqual(summary["refused_rows"], 2)
        self.assertEqual(summary["hidden_rows_seen"], 1)
        self.assertEqual(summary["locked_rows_refused"], 1)

    def test_warnings_hidden_and_locked_rows_are_refused_by_default(self):
        rpt = report([
            mapping("main_key", "LOSSY", "field"),
            mapping("battle_key", "PT", "battle", hide="binary data"),
            mapping("ascii_key", "PT", "ascii", lock="shared address"),
        ])
        _, summary = adapter.prepare_rows(rpt, self.rows, self.by_id, self.codec)
        self.assertEqual(summary["encoded_rows"], 0)
        self.assertEqual(summary["refused_rows"], 3)
        self.assertIn("warning requires review", summary["refused"][0]["reason"])
        self.assertIn("hidden", summary["refused"][1]["reason"])
        self.assertIn("locked", summary["refused"][2]["reason"])
        self.assertEqual(summary["hidden_rows_seen"], 1)
        self.assertEqual(summary["locked_rows_refused"], 1)
        self.assertEqual(summary["hidden_rows_included"], 0)

    def test_hide_only_rows_require_opt_in_but_locked_rows_never_can_be_included(self):
        rpt = report([
            mapping("battle_key", "PT hidden", "battle", hide="debug label"),
            mapping("ascii_key", "PT locked", "ascii", hide="internal", lock="shared pointer"),
        ])
        output, summary = adapter.prepare_rows(
            rpt, self.rows, self.by_id, self.codec,
            include_hidden=True,
        )
        by_id = {row["id"]: row for row in output}
        self.assertEqual(by_id["battle_key"]["text"], "{50 54 20 68 69 64 64 65 6e}")
        self.assertEqual(by_id["ascii_key"]["text"], "Current")
        self.assertEqual(summary["encoded_rows"], 1)
        self.assertEqual(summary["refused_rows"], 1)
        self.assertEqual(summary["hidden_rows_seen"], 2)
        self.assertEqual(summary["hidden_rows_included"], 1)
        self.assertEqual(summary["locked_rows_refused"], 1)
        self.assertIn("locked", summary["refused"][0]["reason"])

    def test_hidden_and_codec_warning_opt_ins_are_independent(self):
        rpt = report([
            mapping("main_key", "LOSSY", "field"),
            mapping("battle_key", "PT", "battle", hide="hidden"),
        ])
        _, summary = adapter.prepare_rows(
            rpt, self.rows, self.by_id, self.codec,
            include_hidden=True, allow_warnings=True,
        )
        self.assertEqual(summary["encoded_rows"], 2)
        self.assertEqual(summary["refused_rows"], 0)
        self.assertEqual(summary["warning_rows"], 1)
        self.assertEqual(summary["hidden_rows_included"], 1)
        self.assertEqual(summary["locked_rows_refused"], 0)

    def test_program_table_face_is_fixed_to_font1(self):
        rpt = report([mapping("main_key", "PT", "field")])
        adapter.prepare_rows(rpt, self.rows, self.by_id, self.codec)
        self.assertEqual(self.codec.calls[0], ("PT", "field", "c0", "font1"))
        with self.assertRaisesRegex(ValueError, "use font1"):
            adapter.prepare_rows(rpt, self.rows, self.by_id, self.codec, face="font0")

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


    def test_default_report_path_is_outside_generated_mod_tree(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "PTBR-Mod" / "text" / "menus.csv"
            report_path = adapter.default_report_path(output)
            self.assertTrue(os.path.samefile(report_path.parent, Path(tmp)))
            self.assertFalse(adapter._is_within(report_path, output.parent.parent))

    def test_cli_writes_refusal_report_even_when_no_row_can_be_encoded(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            base = root / "clean" / "text" / "menus.csv"
            base.parent.mkdir(parents=True)
            adapter.write_csv(base, self.rows)
            bridge = root / "bridge.json"
            bridge.write_text(
                json.dumps(report([mapping("main_key", "UNENCODABLE", "field")])),
                encoding="utf-8",
            )
            codec_path = root / "extractor" / "txcodec.py"
            codec_path.parent.mkdir(parents=True)
            codec_path.write_text(
                "FIELD = 'field'\n"
                "BATTLE = 'battle'\n"
                "ASCII = 'ascii'\n"
                "FONT0 = 'font0'\n"
                "FONT1 = 'font1'\n"
                "def from_display(text, font=FIELD, ctl='c0', face=FONT1):\n"
                "    if text == 'UNENCODABLE':\n"
                "        raise ValueError('unsupported test glyph')\n"
                "    return text.encode('ascii'), []\n",
                encoding="utf-8",
            )
            output = root / "PTBR-Mod" / "text" / "menus.csv"
            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr):
                result = adapter.main([
                    "--report", str(bridge),
                    "--base-csv", str(base),
                    "--out-csv", str(output),
                    "--txcodec", str(codec_path),
                ])
            report_path = adapter.default_report_path(output)
            self.assertEqual(result, 1)
            self.assertFalse(output.exists())
            self.assertTrue(report_path.is_file())
            summary = json.loads(report_path.read_text(encoding="utf-8"))
            self.assertEqual(summary["encoded_rows"], 0)
            self.assertEqual(summary["refused_rows"], 1)
            self.assertIn("unsupported test glyph", summary["refused"][0]["reason"])
            self.assertIn(str(report_path), stderr.getvalue())

    def test_cli_rejects_report_inside_generated_mod_tree(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            base = root / "clean" / "menus.csv"
            output = root / "PTBR-Mod" / "text" / "menus.csv"
            unsafe_report = root / "PTBR-Mod" / "text" / "adapter-report.json"
            with self.assertRaisesRegex(ValueError, "outside the generated mod tree"):
                adapter.validate_report_path(base, output, unsafe_report)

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
