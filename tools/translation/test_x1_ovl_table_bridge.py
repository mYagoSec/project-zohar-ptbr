#!/usr/bin/env python3
"""Tests for the local Xenosaga I OV01 table bridge."""
from pathlib import Path
import json
import unittest

import x1_ovl_table_bridge as bridge


ROOT = Path(__file__).resolve().parents[2]


class EthNameTableTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = (ROOT / "games/x1/src/ov01/data_eth_name_get.c").read_text(encoding="utf-8")
        cls.table_text = (ROOT / "games/x1/text/ov01.en.txt").read_text(encoding="utf-8")
        cls.tables = bridge.parse_ethname_tables(cls.source)
        cls.menu_source = (ROOT / "games/x1/src/ov01/menu.c").read_text(encoding="utf-8")
        cls.pointer_tables = bridge.parse_pointer_cell_arrays(cls.source)
        menu_pointer_tables = bridge.parse_pointer_cell_arrays(cls.menu_source)
        duplicates = set(cls.pointer_tables) & set(menu_pointer_tables)
        if duplicates:
            raise AssertionError(f"duplicate pointer-table owners across source files: {sorted(duplicates)}")
        cls.pointer_tables.update(menu_pointer_tables)
        cls.valid_keys = bridge.parse_ov01_keys(cls.table_text)
        cls.main_source = (ROOT / "games/x1/src/main/e_battle_win_open.c").read_text(encoding="utf-8")
        cls.main_table_text = (ROOT / "games/x1/text/main.en.txt").read_text(encoding="utf-8")
        cls.main_source_paths = bridge.MAIN_POINTER_SOURCES
        cls.main_pointer_tables = bridge.parse_pointer_cell_files(cls.main_source_paths, "MAIN")
        cls.main_pointer_arrays = {}
        for source_path in cls.main_source_paths:
            source_text = source_path.read_text(encoding="utf-8")
            for owner, entries in bridge.parse_pointer_cell_arrays(source_text, "MAIN").items():
                if owner in cls.main_pointer_arrays:
                    raise AssertionError(f"duplicate main pointer array owner: {owner}")
                cls.main_pointer_arrays[owner] = entries
        cls.main_valid_keys = bridge.parse_ov01_keys(cls.main_table_text)
        cls.main_address_data = json.loads(
            (ROOT / "tools/translation/x1_main_elf_text_addresses.json").read_text(encoding="utf-8")
        )
        cls.main_address_map = cls.main_address_data["addresses"]
        cls.main_address_by_key = {key: address for address, key in cls.main_address_map.items()}
        cls.ov10_text_table = (ROOT / "games/x1/text/ov10.en.txt").read_text(encoding="utf-8")
        cls.ov10_valid_keys = bridge.parse_ov01_keys(cls.ov10_text_table)
        cls.ov10_address_data = json.loads(
            (ROOT / "tools/translation/x1_ov10_elf_text_addresses.json").read_text(encoding="utf-8")
        )
        cls.ov10_rodata_address_map = cls.ov10_address_data["addresses"]
        cls.ov10_data_address_map = cls.ov10_address_data["data_addresses"]
        cls.ov10_address_map, cls.ov10_address_sections = bridge.load_ov10_address_map(
            cls.ov10_address_data, cls.ov10_valid_keys
        )
        cls.ov11_source = (ROOT / "games/x1/src/ov11/cajino_get.c").read_text(encoding="utf-8")
        cls.ov11_text_table = (ROOT / "games/x1/text/ov11.en.txt").read_text(encoding="utf-8")
        cls.ov11_pointer_tables = bridge.parse_ov11_viewer_cells(cls.ov11_source)
        cls.ov11_valid_keys = bridge.parse_ov01_keys(cls.ov11_text_table)
        cls.ov11_address_data = json.loads(
            (ROOT / "tools/translation/x1_ov11_elf_text_addresses.json").read_text(encoding="utf-8")
        )
        cls.ov11_address_map = cls.ov11_address_data["addresses"]
        cls.ov02_pointer_tables = bridge.parse_registered_pointer_cell_files(
            bridge.OV02_POINTER_SOURCES, "OV02"
        )
        cls.ov02_function_tables = bridge.parse_single_direct_text_call_functions(
            bridge.OV02_POINTER_SOURCES, "OV02"
        )
        cls.ov02_array_tables = bridge.parse_registered_static_text_arrays(
            bridge.OV02_POINTER_SOURCES, "OV02"
        )
        cls.ov02_valid_keys = bridge.parse_ov01_keys(
            (ROOT / "games/x1/text/ov02.en.txt").read_text(encoding="utf-8")
        )
        cls.ov12_rg_disp_source = (ROOT / "games/x1/src/ov12/rg_disp.c").read_text(encoding="utf-8")
        cls.ov12_xrg_event_source = (ROOT / "games/x1/src/ov12/xrg_event.c").read_text(encoding="utf-8")
        cls.ov12_pointer_tables = bridge.parse_ov12_weapon_pointer_tables(
            cls.ov12_rg_disp_source, cls.ov12_xrg_event_source
        )
        cls.ov12_valid_keys = bridge.parse_ov01_keys(
            (ROOT / "games/x1/text/ov12.en.txt").read_text(encoding="utf-8")
        )
        cls.ov12_address_data = json.loads(
            (ROOT / "tools/translation/x1_ov12_elf_text_addresses.json").read_text(encoding="utf-8")
        )
        cls.ov12_address_map = cls.ov12_address_data["addresses"]

    def test_all_ten_source_tables_and_declared_rows_are_parsed(self):
        expected = {
            "ethNameTbl": 79,
            "itmNameTbl": 72,
            "sklNameTbl": 67,
            "accNameTbl": 180,
            "wepNameTbl": 114,
            "bltNameTbl": 178,
            "nrmNameTbl": 44,
            "spcNameTbl": 53,
            "engNameTbl": 40,
            "frmNameTbl": 40,
        }
        self.assertEqual({name: len(rows) for name, rows in self.tables.items()}, expected)

    def test_every_project_text_cell_key_exists_in_ov01_table(self):
        referenced = {
            key
            for records in self.tables.values()
            for record in records
            for key in record.values()
            if key is not None
        }
        self.assertTrue(referenced)
        self.assertTrue(referenced.issubset(self.valid_keys))
        self.assertGreater(len(referenced), 1000)

    def test_ov02_only_registered_static_pointer_arrays_are_included(self):
        expected = {
            "moji00_0": 4,
            "moji01_1": 4,
            "mes_7": 3,
            "msg00_0_00A10618": 5,
            "text_3_00A10650": 2,
            "text2_4": 4,
            "msg00_0_00A10C40": 1,
            "ListText": 7,
            "msg00_0_00A10888": 1,
            "idx_7": 1,
            "idx_kana": 1,
            "msg00_1_00A10700": 3,
            "text_3_00A10720": 5,
            "text2_2": 3,
            "msg00_0_00A106F8": 1,
            "x1_mailInfoCaptionTexts": 6,
            "x1_mailMenuHelpTexts": 4,
            "x1_mailReplyCaptionTexts": 7,
        }
        self.assertEqual(
            {owner: len(entries) for owner, entries in self.ov02_pointer_tables.items()},
            expected,
        )
        self.assertEqual(sum(map(len, self.ov02_pointer_tables.values())), 62)
        self.assertTrue(all(
            key is not None and key in self.ov02_valid_keys
            for entries in self.ov02_pointer_tables.values()
            for key in entries
        ))
        # Writable byte buffers stay outside this pointer-only map; nested pointer
        # structs are included only through their proven one-field array layout.
        self.assertNotIn("sikaku_1", self.ov02_pointer_tables)
        self.assertNotIn("text_2", self.ov02_pointer_tables)
        self.assertEqual(
            self.ov02_pointer_tables["x1_mailInfoCaptionTexts"],
            ["mail_old_prefix_text", "mail_new_prefix_text", "mail_file_attached_text",
             "mail_no_attachments_text", "mail_from_text", "mail_reply_to_text"],
        )
        self.assertEqual(
            self.ov02_pointer_tables["x1_mailMenuHelpTexts"],
            ["mail_view_mail_help_text", "mail_view_history_help_text",
             "mail_download_attachment_help_text", "mail_cancel_help_text"],
        )
        self.assertEqual(
            self.ov02_pointer_tables["x1_mailReplyCaptionTexts"],
            ["mail_select_reply_prompt_text", "mail_reply_confirm_text",
             "mail_reply_sent_text", "mail_attachment_saved_text",
             "mail_investment_amount_text", "mail_amount_needed_text", "mail_money_unit_text"],
        )


    def test_ov02_single_key_direct_text_functions_are_mapped(self):
        expected = {
            "HddInstallSync": "title_hdd_install_install_screen_font_text",
            "x1_tskUmnMailExWin": "mail_number_tag_text",
            "x1_tskUmnPluginList": "plugin_list_title_text",
            "x1_tskUmnSimulationInfo": "simulation_period_text",
            "x1_tskUmnSimulationList": "simulation_info_title_text",
            "x1_tskUmnDataBaseName": "data_base_row_tag_text",
            "x1_tskUmnDataBaseMenu": "data_base_menu_tag_text",
            "x1_tskUmnDataBaseKeyWord": "umn_guno_data_base_get_data_base_number_tag_text",
        }
        self.assertEqual(self.ov02_function_tables, expected)
        self.assertFalse(set(expected) & set(self.ov02_pointer_tables))

    def test_ov02_single_key_function_row_maps_without_using_instruction_offset_as_array_index(self):
        row = {
            "id": "ovl:OV02.OVL:00a16100",
            "grp": "OV02 x1_tskUmnPluginList",
            "ord": 0x12345 * bridge.ORDER_STRIDE + 0x16100,
            "ctx": "x1_tskUmnPluginList",
            "src": "List",
            "font": "field",
        }
        report = bridge.build_report(
            [row], {}, self.ov02_valid_keys, self.ov02_pointer_tables,
            group_prefix="OV02 ", source_id_prefix="ovl:OV02.OVL:", family="ov02",
            function_text_tables=self.ov02_function_tables,
        )
        self.assertEqual(
            [item["zohar_key"] for item in report["mappings"]],
            ["plugin_list_title_text"],
        )
        self.assertEqual(report["counts"]["direct_function_rows"], 1)
        self.assertEqual(report["mappings"][0]["mapping_method"], "function-single-key")

    def test_ov02_function_owner_with_multiple_extracted_rows_is_refused(self):
        rows = []
        for address, source_text in (
            ("00a16100", "List"),
            ("00a16120", "Another string"),
        ):
            rows.append({
                "id": f"ovl:OV02.OVL:{address}",
                "grp": "OV02 x1_tskUmnPluginList",
                "ord": 0x12345 * bridge.ORDER_STRIDE + int(address, 16),
                "ctx": "x1_tskUmnPluginList",
                "src": source_text,
                "font": "field",
            })
        report = bridge.build_report(
            rows, {}, self.ov02_valid_keys, self.ov02_pointer_tables,
            group_prefix="OV02 ", source_id_prefix="ovl:OV02.OVL:", family="ov02",
            function_text_tables=self.ov02_function_tables,
        )
        self.assertEqual(report["counts"]["mapped"], 0)
        self.assertEqual(report["counts"]["direct_function_rows"], 0)
        self.assertEqual(report["counts"]["unmapped_or_ambiguous"], 2)
        self.assertTrue(all(item["status"] == "ambiguous" for item in report["unmapped"]))

    def test_ov02_registered_static_text_arrays_require_matching_initializer_and_registration(self):
        self.assertEqual(
            self.ov02_array_tables,
            {
                "sikaku_1": "tsk_umn_mail_pas_sikaku_1",
                "text_2": "tsk_umn_mail_pas_text_2",
                "x1_mailHistoryCaption": "mail_history_caption",
                "msg00_1_00A10C48": "tsk_umn_plugin_pas_msg00_1_00_a10_c48",
                "msg00_4": "umn_guno_data_base_get_msg00_4",
            },
        )
        self.assertTrue(all(key in self.ov02_valid_keys for key in self.ov02_array_tables.values()))
        # These two buffers have runtime writes at fixed byte offsets; never auto-import them.
        self.assertNotIn("x1_mailSetCancelCaption", self.ov02_array_tables)
        self.assertNotIn("x1_mailReplyBackCaption", self.ov02_array_tables)

    def test_ov02_registered_static_text_array_maps_by_unique_owner_without_offset_indexing(self):
        row = {
            "id": "ovl:OV02.OVL:00a16200",
            "grp": "OV02 sikaku.1",
            "ord": 0x54321 * bridge.ORDER_STRIDE + 0x16200,
            "ctx": "sikaku.1",
            "src": "Topic Search",
            "font": "field",
        }
        report = bridge.build_report(
            [row], {}, self.ov02_valid_keys, self.ov02_pointer_tables,
            group_prefix="OV02 ", source_id_prefix="ovl:OV02.OVL:", family="ov02",
            owner_aliases=bridge.OV02_OWNER_ALIASES,
            function_text_tables=self.ov02_function_tables,
            array_text_tables=self.ov02_array_tables,
        )
        self.assertEqual(
            [item["zohar_key"] for item in report["mappings"]],
            ["tsk_umn_mail_pas_sikaku_1"],
        )
        self.assertEqual(report["counts"]["array_cell_rows"], 1)
        self.assertEqual(report["mappings"][0]["mapping_method"], "array-cell-single-row")

    def test_ov02_registered_static_text_array_owner_with_multiple_rows_is_refused(self):
        rows = []
        for address, source_text in (("00a16200", "Topic Search"), ("00a16220", "Another row")):
            rows.append({
                "id": f"ovl:OV02.OVL:{address}",
                "grp": "OV02 sikaku.1",
                "ord": 0x54321 * bridge.ORDER_STRIDE + int(address, 16),
                "ctx": "sikaku.1",
                "src": source_text,
                "font": "field",
            })
        report = bridge.build_report(
            rows, {}, self.ov02_valid_keys, self.ov02_pointer_tables,
            group_prefix="OV02 ", source_id_prefix="ovl:OV02.OVL:", family="ov02",
            owner_aliases=bridge.OV02_OWNER_ALIASES,
            function_text_tables=self.ov02_function_tables,
            array_text_tables=self.ov02_array_tables,
        )
        self.assertEqual(report["counts"]["mapped"], 0)
        self.assertEqual(report["counts"]["array_cell_rows"], 0)
        self.assertEqual(report["counts"]["unmapped_or_ambiguous"], 2)
        self.assertTrue(all(item["status"] == "ambiguous" for item in report["unmapped"]))

    def test_ov02_static_text_array_initializer_registration_mismatch_is_refused(self):
        source = (ROOT / "games/x1/src/ov02/tsk_umn_mail_pas.c").read_text(encoding="utf-8")
        original = (
            "X1_TEXT_ARRAY_CELL(sikaku_1, X1_TEXT_OV02_TSK_UMN_MAIL_PAS_SIKAKU_1)"
        )
        changed = (
            "X1_TEXT_ARRAY_CELL(sikaku_1, X1_TEXT_OV02_TSK_UMN_MAIL_PAS_TEXT_2)"
        )
        self.assertIn(original, source)
        mutated = source.replace(original, changed)
        with self.assertRaisesRegex(ValueError, "initializer key .* disagrees"):
            bridge.parse_registered_static_text_arrays_from_source(
                mutated, "OV02"
            )

    def test_ov02_rows_map_by_owner_and_pointer_slot(self):
        rows = []
        for owner, index, key, address in (
            ("moji00_0", 0, "top_menu_mail_title", 0x00A14500),
            ("ListText", 6, "sim_song_of_nephilim_name", 0x00A14600),
            ("msg00_0_00A106F8", 0, "database_title_text", 0x00A14700),
            ("text_3_00A10720", 4, "data_base_analysis_info_hint_text", 0x00A14800),
        ):
            rows.append({
                "id": f"ovl:OV02.OVL:{address:x}",
                "grp": f"OV02 {owner}",
                "ord": index * bridge.ORDER_STRIDE + (address & 0xFFFFF),
                "ctx": owner,
                "src": "Texto PT-BR",
                "font": "field",
            })
        report = bridge.build_report(
            rows, {}, self.ov02_valid_keys, self.ov02_pointer_tables,
            group_prefix="OV02 ", source_id_prefix="ovl:OV02.OVL:", family="ov02",
        )
        self.assertEqual(
            [item["zohar_key"] for item in report["mappings"]],
            [
                "top_menu_mail_title",
                "sim_song_of_nephilim_name",
                "database_title_text",
                "data_base_analysis_info_hint_text",
            ],
        )
        self.assertEqual(report["counts"]["mapped"], 4)
        self.assertEqual(report["counts"]["pointer_array_rows"], 4)

    def test_ov02_nested_mail_caption_rows_map_by_member_pointer_slot(self):
        rows = []
        expected_keys = [
            "mail_old_prefix_text", "mail_new_prefix_text", "mail_file_attached_text",
            "mail_no_attachments_text", "mail_from_text", "mail_reply_to_text",
            "mail_view_mail_help_text", "mail_view_history_help_text",
            "mail_download_attachment_help_text", "mail_cancel_help_text",
            "mail_select_reply_prompt_text", "mail_reply_confirm_text",
            "mail_reply_sent_text", "mail_attachment_saved_text",
            "mail_investment_amount_text", "mail_amount_needed_text", "mail_money_unit_text",
        ]
        index = 0
        for owner in (
            "x1_mailInfoCaptionTexts", "x1_mailMenuHelpTexts", "x1_mailReplyCaptionTexts",
        ):
            for slot, key in enumerate(self.ov02_pointer_tables[owner]):
                address = 0x00A16000 + index * 0x10
                rows.append({
                    "id": f"ovl:OV02.OVL:{address:x}",
                    "grp": f"OV02 {owner}",
                    "ord": slot * bridge.ORDER_STRIDE + (address & 0xFFFFF),
                    "ctx": owner,
                    "src": "Texto PT-BR",
                    "font": "field",
                })
                index += 1
        report = bridge.build_report(
            rows, {}, self.ov02_valid_keys, self.ov02_pointer_tables,
            group_prefix="OV02 ", source_id_prefix="ovl:OV02.OVL:", family="ov02",
        )
        self.assertEqual([item["zohar_key"] for item in report["mappings"]], expected_keys)
        self.assertEqual(report["counts"]["mapped"], 17)
        self.assertEqual(report["counts"]["pointer_array_rows"], 17)

    def test_ov02_nested_mail_caption_layout_drift_is_refused(self):
        source = (ROOT / "games/x1/src/ov02/tsk_umn_mail_pas.c").read_text(encoding="utf-8")
        changed = source.replace("const char *text[6];", "const char *text[7];", 1)
        with self.assertRaisesRegex(ValueError, "declaration has 7 pointer slots but initializes 6"):
            bridge.parse_registered_struct_pointer_tables(changed, "OV02")

    def test_ov02_nested_mail_caption_registration_mismatch_is_refused(self):
        source = (ROOT / "games/x1/src/ov02/tsk_umn_mail_pas.c").read_text(encoding="utf-8")
        original = (
            "X1_TEXT_POINTER_CELL(x1_mailInfoCaptionTexts.text[3], "
            "X1_TEXT_OV02_MAIL_NO_ATTACHMENTS_TEXT)"
        )
        changed = (
            "X1_TEXT_POINTER_CELL(x1_mailInfoCaptionTexts.text[3], "
            "X1_TEXT_OV02_MAIL_FILE_ATTACHED_TEXT)"
        )
        self.assertIn(original, source)
        with self.assertRaisesRegex(ValueError, "pointer initializer keys disagree"):
            bridge.parse_registered_struct_pointer_tables(source.replace(original, changed), "OV02")

    def test_ov02_punctuation_aliases_map_only_registered_pointer_slots(self):
        rows = []
        for owner, index, key, address in (
            ("moji00.0", 2, "top_menu_simulator_title", 0x00A14510),
            ("moji01.1", 3, "top_menu_plugin_help", 0x00A14520),
            ("mes.7", 1, "install_unformatted_text", 0x00A14530),
            ("text2.2", 2, "database_cancel_label", 0x00A14540),
            ("text2.4", 3, "mail_cancel_label", 0x00A14550),
        ):
            rows.append({
                "id": f"ovl:OV02.OVL:{address:x}",
                "grp": f"OV02 {owner}",
                "ord": index * bridge.ORDER_STRIDE + (address & 0xFFFFF),
                "ctx": owner,
                "src": "Texto PT-BR",
                "font": "field",
            })
        report = bridge.build_report(
            rows, {}, self.ov02_valid_keys, self.ov02_pointer_tables,
            group_prefix="OV02 ", source_id_prefix="ovl:OV02.OVL:", family="ov02",
            owner_aliases=bridge.OV02_OWNER_ALIASES,
            function_text_tables=self.ov02_function_tables,
            array_text_tables=self.ov02_array_tables,
        )
        self.assertEqual(
            [item["zohar_key"] for item in report["mappings"]],
            [
                "top_menu_simulator_title",
                "top_menu_plugin_help",
                "install_unformatted_text",
                "database_cancel_label",
                "mail_cancel_label",
            ],
        )
        self.assertEqual(report["counts"]["mapped"], 5)
        self.assertEqual(report["counts"]["pointer_array_rows"], 5)
        self.assertTrue(all(
            item["owner_table"] != item["canonical_owner_table"]
            for item in report["mappings"]
        ))

    def test_ov12_picture_asset_ids_are_not_promoted_to_player_text(self):
        rows = []
        for word_index, address in ((8, 0x00A54AA0), (280, 0x00A54980)):
            rows.append({
                "id": f"ovl:OV12.OVL:{address:x}",
                "grp": "OV12 s_aWepPicTbl.0",
                "ord": word_index * bridge.ORDER_STRIDE + (address & 0xFFFFF),
                "ctx": "s_aWepPicTbl.0",
                "src": "Weapon picture lookup identifier",
                "font": "field",
            })
        report = bridge.build_report(
            rows, {}, self.ov12_valid_keys, self.ov12_pointer_tables,
            group_prefix="OV12 ", source_id_prefix="ovl:OV12.OVL:", family="ov12",
            owner_aliases=bridge.OV12_OWNER_ALIASES,
        )
        self.assertEqual(report["mappings"], [])
        self.assertEqual(report["unmapped"], [])
        self.assertEqual(report["counts"]["matched_rows"], 0)
        self.assertEqual(report["counts"]["ignored_non_table_rows"], 2)

    def test_ov12_aliased_weapon_table_requires_address_and_pointer_agreement(self):
        row = {
            "id": "ovl:OV12.OVL:00a59480",
            "grp": "OV12 s_aWepTbl.0",
            "ord": 2 * bridge.ORDER_STRIDE + 0x59480,
            "ctx": "s_aWepTbl.0",
            "src": "LG24VX PT",
            "font": "field",
        }
        report = bridge.build_report(
            [row], {}, self.ov12_valid_keys, self.ov12_pointer_tables,
            group_prefix="OV12 ", source_id_prefix="ovl:OV12.OVL:", family="ov12",
            address_map=self.ov12_address_map,
            owner_aliases=bridge.OV12_OWNER_ALIASES,
        )
        self.assertEqual(report["counts"]["mapped"], 1)
        self.assertEqual(report["mappings"][0]["zohar_key"], "event_weapon_lg24vx_name")
        self.assertEqual(report["mappings"][0]["mapping_method"], "elf-address+pointer-index")

    def test_ov12_weapon_pointer_arrays_preserve_the_original_word_stride(self):
        disp = self.ov12_pointer_tables["s_aWepPicTbl_0"]
        event = self.ov12_pointer_tables["s_aWepTbl_0"]
        self.assertEqual(len(disp), 36 * 8)
        self.assertEqual(len(event), 41 * 2)
        self.assertEqual(
            [index for index, key in enumerate(disp) if key is not None],
            list(range(0, 36 * 8, 8)),
        )
        self.assertEqual(
            [index for index, key in enumerate(event) if key is not None],
            list(range(0, 41 * 2, 2)),
        )
        self.assertEqual(disp[0], "rg_disp_s_a_wep_pic_tbl_0_swd21ag")
        self.assertEqual(disp[8], "rg_disp_s_a_wep_pic_tbl_0_lg24vx")
        self.assertEqual(disp[280], "rg_disp_s_a_wep_pic_tbl_0_lw_vx4")
        self.assertEqual(event[0], "event_weapon_swd21ag_name")
        self.assertEqual(event[2], "event_weapon_lg24vx_name")
        self.assertEqual(event[80], "event_weapon_def_vx_name")
        all_keys = {
            key
            for entries in self.ov12_pointer_tables.values()
            for key in entries
            if key is not None
        }
        self.assertEqual(len(all_keys), 77)
        self.assertTrue(all_keys.issubset(self.ov12_valid_keys))

    def test_ov12_refuses_struct_stride_or_member_layout_drift(self):
        changed_layout = self.ov12_rg_disp_source.replace(
            "unsigned char unmodeled_04[12];",
            "unsigned char unmodeled_04[8];",
            1,
        )
        with self.assertRaisesRegex(ValueError, "record layout changed"):
            bridge.parse_ov12_weapon_pointer_tables(changed_layout, self.ov12_xrg_event_source)

    def test_ov12_rows_map_by_pointer_word_offset_not_logical_record_index(self):
        rows = []
        for owner, word_index, source_text, address in (
            ("s_aWepPicTbl_0", 0, "Swd21AG PT", 0x00A26A20),
            ("s_aWepPicTbl_0", 280, "LW-VX4 PT", 0x00A26B20),
            ("s_aWepTbl_0", 2, "LG24VX PT", 0x00A4F2A0),
            ("s_aWepTbl_0", 80, "DEF-VX PT", 0x00A4F3A0),
        ):
            rows.append({
                "id": f"ovl:OV12.OVL:{address:x}",
                "grp": f"OV12 {owner}",
                "ord": word_index * bridge.ORDER_STRIDE + (address & 0xFFFFF),
                "ctx": owner,
                "src": source_text,
                "font": "field",
            })
        report = bridge.build_report(
            rows, {}, self.ov12_valid_keys, self.ov12_pointer_tables,
            group_prefix="OV12 ", source_id_prefix="ovl:OV12.OVL:", family="ov12",
        )
        self.assertEqual(
            [item["zohar_key"] for item in report["mappings"]],
            [
                "rg_disp_s_a_wep_pic_tbl_0_swd21ag",
                "rg_disp_s_a_wep_pic_tbl_0_lw_vx4",
                "event_weapon_lg24vx_name",
                "event_weapon_def_vx_name",
            ],
        )
        self.assertEqual(report["counts"]["mapped"], 4)
        self.assertEqual(report["counts"]["pointer_array_rows"], 4)

    def test_ov12_recovered_elf_address_map_is_exact_and_uses_existing_keys(self):
        self.assertEqual(
            self.ov12_address_data["schema"],
            "zohar-x1-ov12-elf-text-address-map-v1",
        )
        self.assertEqual(len(self.ov12_address_map), 87)
        self.assertEqual(len(set(self.ov12_address_map.values())), 87)
        self.assertTrue(set(self.ov12_address_map.values()).issubset(self.ov12_valid_keys))
        self.assertEqual(self.ov12_address_map["00a51650"], "main_pause_text")
        self.assertEqual(self.ov12_address_map["00a56808"], "agws_select_cannot_equip_for_battle_text")
        self.assertEqual(self.ov12_address_map["00a586d0"], "announce_damage_format")
        self.assertEqual(self.ov12_address_map["00a4f5e0"], "rg_robot_spec_unarmed")
        layout_source = self.ov12_address_data["additional_address_sources"][0]
        self.assertEqual(layout_source["path"], "config/objects/ov12.layout.json")
        self.assertEqual(layout_source["owner"], "ov12/rg_robot_spec")
        self.assertEqual(layout_source["section"], ".data")
        self.assertEqual(layout_source["section_bytes"], 8)

    def test_ov12_robot_spec_unarmed_maps_from_its_exact_eight_byte_data_extent(self):
        row = {
            "id": "ovl:OV12.OVL:00a4f5e0",
            "grp": "OV12 rg_robot_spec",
            "ord": 0,
            "ctx": "rg_robot_spec",
            "src": "UNARMED PT",
            "font": "field",
        }
        report = bridge.build_report(
            [row], {}, self.ov12_valid_keys, self.ov12_pointer_tables,
            group_prefix="OV12 ", source_id_prefix="ovl:OV12.OVL:", family="ov12",
            address_map=self.ov12_address_map,
        )
        self.assertEqual(report["counts"]["mapped"], 1)
        self.assertEqual(report["counts"]["address_map_rows"], 1)
        self.assertEqual(report["mappings"][0]["zohar_key"], "rg_robot_spec_unarmed")
        self.assertEqual(report["mappings"][0]["mapping_method"], "elf-address")

    def test_ov12_recovered_address_and_pointer_index_agree(self):
        row = {
            "id": "ovl:OV12.OVL:00a59488",
            "grp": "OV12 s_aWepTbl_0",
            "ord": 0,
            "ctx": "s_aWepTbl_0",
            "src": "SWD21AG PT",
            "font": "field",
        }
        report = bridge.build_report(
            [row], {}, self.ov12_valid_keys, self.ov12_pointer_tables,
            group_prefix="OV12 ", source_id_prefix="ovl:OV12.OVL:", family="ov12",
            address_map=self.ov12_address_map,
        )
        self.assertEqual(report["counts"]["mapped"], 1)
        self.assertEqual(report["counts"]["address_map_rows"], 1)
        self.assertEqual(report["mappings"][0]["zohar_key"], "event_weapon_swd21ag_name")
        self.assertEqual(report["mappings"][0]["mapping_method"], "elf-address+pointer-index")

    def test_ov12_unknown_owner_can_map_only_from_an_exact_recovered_address(self):
        row = {
            "id": "ovl:OV12.OVL:00a51650",
            "grp": "OV12 rg_main",
            "ord": 0,
            "ctx": "rg_main",
            "src": "Pause PT",
            "font": "field",
        }
        report = bridge.build_report(
            [row], {}, self.ov12_valid_keys, self.ov12_pointer_tables,
            group_prefix="OV12 ", source_id_prefix="ovl:OV12.OVL:", family="ov12",
            address_map=self.ov12_address_map,
        )
        self.assertEqual(report["counts"]["mapped"], 1)
        self.assertEqual(report["mappings"][0]["zohar_key"], "main_pause_text")
        self.assertEqual(report["mappings"][0]["mapping_method"], "elf-address")

    def test_ov12_recovered_address_disagreement_with_registered_pointer_is_ambiguous(self):
        row = {
            "id": "ovl:OV12.OVL:00a51650",
            "grp": "OV12 s_aWepTbl_0",
            "ord": 0,
            "ctx": "s_aWepTbl_0",
            "src": "wrong association",
            "font": "field",
        }
        report = bridge.build_report(
            [row], {}, self.ov12_valid_keys, self.ov12_pointer_tables,
            group_prefix="OV12 ", source_id_prefix="ovl:OV12.OVL:", family="ov12",
            address_map=self.ov12_address_map,
        )
        self.assertEqual(report["mappings"], [])
        self.assertEqual(report["unmapped"][0]["status"], "ambiguous")
        self.assertIn("disagree", report["unmapped"][0]["reason"])

    def test_ov10_recovered_address_map_is_exact_and_confined_to_rodata(self):
        self.assertEqual(self.ov10_address_data["schema"], "zohar-x1-elf-text-address-map-v2")
        self.assertEqual(self.ov10_address_data["counts"]["source_renames"], 208)
        self.assertEqual(len(self.ov10_rodata_address_map), 11)
        self.assertEqual(len(set(self.ov10_rodata_address_map.values())), 11)
        self.assertEqual(len(self.ov10_valid_keys), 416)
        self.assertTrue(set(self.ov10_rodata_address_map.values()).issubset(self.ov10_valid_keys))
        expected = {
            "00a4c790": "card_help_label",
            "00a4d180": "card_text_line_font_code",
            "00a4d508": "card_unowned_row_text",
            "00a4d710": "card_deck_caption",
            "00a4d720": "card_junk_caption",
            "00a4d7c8": "card_play_discard_prompt",
            "00a4f108": "cgp_discard_two_prompt",
            "00a4f128": "cgp_discard_one_prompt",
            "00a4f2f0": "cgp_block_event_prompt",
            "00a4f308": "cgp_block_further_prompt",
            "00a4f330": "cgp_block_select_card_hint",
        }
        self.assertEqual(self.ov10_rodata_address_map, expected)
        self.assertEqual(set(self.ov10_address_data["evidence"]), set(self.ov10_rodata_address_map))
        for address, evidence in self.ov10_address_data["evidence"].items():
            self.assertEqual(evidence["section"], ".rodata")
            self.assertLessEqual(int(evidence["section_start"], 16), int(address, 16))
            self.assertLess(int(address, 16), int(evidence["section_end"], 16))
        help_evidence = self.ov10_address_data["evidence"]["00a4c790"]
        self.assertEqual(help_evidence["owner"], "ov10/card_play_sound1")
        self.assertEqual(help_evidence["symbol"], "cardHelpLabel")
        self.assertIn("xglFontPrint", help_evidence["usage"])

    def test_ov10_static_data_map_is_exact_and_confined_to_registered_arrays(self):
        counts = self.ov10_address_data["counts"]
        self.assertEqual(len(self.ov10_data_address_map), 284)
        self.assertEqual(len(self.ov10_address_data["data_evidence"]), 284)
        self.assertEqual(
            set(self.ov10_data_address_map),
            set(self.ov10_address_data["data_evidence"]),
        )
        self.assertEqual(counts["rodata_addresses"], 11)
        self.assertEqual(counts["data_addresses"], 284)
        self.assertEqual(counts["total_addresses"], 295)
        self.assertEqual(counts["distinct_keys"], 295)
        self.assertEqual(counts["registered_card_game_cells"], 289)
        self.assertEqual(counts["unproven_card_game_cells"], 5)
        self.assertEqual(len(self.ov10_address_map), 295)
        self.assertEqual(len(set(self.ov10_address_map.values())), 295)
        self.assertEqual(
            set(self.ov10_address_map.values()),
            set(self.ov10_rodata_address_map.values()) |
            set(self.ov10_data_address_map.values()),
        )
        self.assertTrue(set(self.ov10_address_map.values()).issubset(self.ov10_valid_keys))
        self.assertEqual(set(self.ov10_address_sections), set(self.ov10_address_map))
        self.assertEqual(
            {section: list(self.ov10_address_sections.values()).count(section)
             for section in (".rodata", ".data")},
            {".rodata": 11, ".data": 284},
        )

    def test_ov10_static_data_rows_map_by_exact_recovered_elf_address(self):
        rows = []
        for index, (address, key) in enumerate(self.ov10_data_address_map.items()):
            evidence = self.ov10_address_data["data_evidence"][address]
            owner = evidence["owner"].split("/", 1)[1]
            rows.append({
                "id": f"ovl:OV10.OVL:{address}",
                "grp": f"OV10 {owner}",
                "ord": index,
                "ctx": owner,
                "src": f"card-game static data row {index}",
                "font": "field",
            })
        report = bridge.build_report(
            rows, {}, self.ov10_valid_keys, {},
            group_prefix="OV10 ", source_id_prefix="ovl:OV10.OVL:", family="ov10",
            address_map=self.ov10_address_map,
            address_map_sections=self.ov10_address_sections,
        )
        self.assertEqual(report["counts"]["mapped"], 284)
        self.assertEqual(report["counts"]["address_map_rows"], 284)
        self.assertEqual(
            {item["zohar_key"] for item in report["mappings"]},
            set(self.ov10_data_address_map.values()),
        )
        self.assertTrue(all(item["mapping_method"] == "elf-address" for item in report["mappings"]))
        self.assertTrue(all(item["address_section"] == ".data" for item in report["mappings"]))

    def test_ov10_static_data_map_rejects_changed_registration(self):
        import copy
        corrupted = copy.deepcopy(self.ov10_address_data)
        address = next(iter(corrupted["data_addresses"]))
        corrupted["data_evidence"][address]["cell_registration_line"] += 1
        with self.assertRaisesRegex(ValueError, "matches its exact X1_TEXT_ARRAY_CELL registration"):
            bridge.load_ov10_address_map(corrupted, self.ov10_valid_keys)

    def test_ov10_rows_map_by_recovered_elf_address(self):
        rows = []
        for index, address in enumerate(self.ov10_rodata_address_map):
            evidence = self.ov10_address_data["evidence"][address]
            owner = evidence["owner"].split("/", 1)[1]
            rows.append({
                "id": f"ovl:OV10.OVL:{address}",
                "grp": f"OV10 {owner}",
                "ord": index,
                "ctx": owner,
                "src": f"card-game source row {index}",
                "font": "field",
            })
        report = bridge.build_report(
            rows, {}, self.ov10_valid_keys, {},
            group_prefix="OV10 ", source_id_prefix="ovl:OV10.OVL:", family="ov10",
            address_map=self.ov10_rodata_address_map,
            address_map_sections={address: ".rodata" for address in self.ov10_rodata_address_map},
        )
        self.assertEqual(report["counts"]["mapped"], 11)
        self.assertEqual(report["counts"]["address_map_rows"], 11)
        self.assertEqual(report["counts"]["pointer_array_rows"], 0)
        self.assertEqual(
            {entry["zohar_key"] for entry in report["mappings"]},
            set(self.ov10_rodata_address_map.values()),
        )
        self.assertTrue(all(entry["mapping_method"] == "elf-address" for entry in report["mappings"]))
        self.assertTrue(all(entry["address_section"] == ".rodata" for entry in report["mappings"]))

    def test_ov11_gallery_registration_matches_the_exact_30_by_2_pointer_layout(self):
        entries = self.ov11_pointer_tables["x1_ViewerText"]
        self.assertEqual(len(entries), 60)
        self.assertTrue(all(key is not None for key in entries))
        self.assertEqual(entries[0], "viewer_text_shion_1")
        self.assertEqual(entries[1], "viewer_text_image_illustration_by_kunihiko_tanaka")
        self.assertEqual(entries[56], "viewer_text_shion_cg")
        self.assertEqual(entries[57], "viewer_text_cg_image_of_shion_a")
        self.assertEqual(entries[58], "viewer_text_kos_mos_cg")
        self.assertEqual(entries[59], "viewer_text_cg_image_of_kos_mos")
        self.assertTrue(set(entries).issubset(self.ov11_valid_keys))

    def test_ov11_recovered_address_map_covers_the_nine_remaining_casino_keys(self):
        self.assertEqual(
            self.ov11_address_data["schema"],
            "zohar-x1-ov11-elf-text-address-map-v1",
        )
        self.assertEqual(len(self.ov11_address_map), 9)
        self.assertEqual(len(set(self.ov11_address_map.values())), 9)
        self.assertTrue(set(self.ov11_address_map.values()).issubset(self.ov11_valid_keys))
        self.assertEqual(
            self.ov11_address_map["00a0c130"],
            "poker_play5_coins_text",
        )
        self.assertEqual(
            self.ov11_address_map["00a0c358"],
            "coin_exchange_buy_coins_text",
        )
        viewer_keys = {
            key
            for entries in self.ov11_pointer_tables.values()
            for key in entries
            if key is not None
        }
        self.assertEqual(len(viewer_keys), 60)
        self.assertEqual(len(self.ov11_valid_keys), 69)
        self.assertEqual(viewer_keys | set(self.ov11_address_map.values()), self.ov11_valid_keys)

    def test_ov11_minigame_text_rows_map_by_recovered_elf_address(self):
        rows = [
            {
                "id": f"ovl:OV11.OVL:{address}",
                "grp": "OV11 mini_g",
                "ord": index,
                "ctx": "mini_g",
                "src": f"mini-game source {index}",
                "font": "field",
            }
            for index, address in enumerate(self.ov11_address_map)
        ]
        report = bridge.build_report(
            rows, {}, self.ov11_valid_keys, self.ov11_pointer_tables,
            group_prefix="OV11 ", source_id_prefix="ovl:OV11.OVL:", family="ov11",
            address_map=self.ov11_address_map,
        )
        self.assertEqual(report["counts"]["mapped"], 9)
        self.assertEqual(report["counts"]["address_map_rows"], 9)
        self.assertEqual(report["counts"]["pointer_array_rows"], 0)
        self.assertEqual(
            {entry["zohar_key"] for entry in report["mappings"]},
            set(self.ov11_address_map.values()),
        )
        self.assertTrue(all(entry["mapping_method"] == "elf-address" for entry in report["mappings"]))

    def test_ov11_gallery_rows_map_by_flattened_record_and_field_position(self):
        rows = []
        for index, source_text in ((0, "Shion PT"), (1, "Descrição PT"),
                                   (56, "Shion CG PT"), (57, "Descrição Shion CG PT"),
                                   (58, "KOS-MOS CG PT"), (59, "Descrição KOS-MOS CG PT")):
            address = 0x00A0BA20 + index * 4
            rows.append({
                "id": f"ovl:OV11.OVL:{address:x}",
                "grp": "OV11 x1_ViewerText",
                "ord": index * bridge.ORDER_STRIDE + (address & 0xFFFFF),
                "ctx": "x1_ViewerText",
                "src": source_text,
                "font": "field",
            })
        report = bridge.build_report(
            rows, {}, self.ov11_valid_keys, self.ov11_pointer_tables,
            group_prefix="OV11 ", source_id_prefix="ovl:OV11.OVL:", family="ov11",
        )
        mapped = [item["zohar_key"] for item in report["mappings"]]
        self.assertEqual(mapped, [
            "viewer_text_shion_1", "viewer_text_image_illustration_by_kunihiko_tanaka",
            "viewer_text_shion_cg", "viewer_text_cg_image_of_shion_a",
            "viewer_text_kos_mos_cg", "viewer_text_cg_image_of_kos_mos",
        ])
        self.assertEqual(report["counts"]["mapped"], 6)
        self.assertEqual(report["counts"]["pointer_array_rows"], 6)

    def test_name_description_and_initial_map_by_index(self):
        rows = [{
            "id": "ovl:OV01.OVL:a3f7e8",
            "grp": "OV01 ethNameTbl",
            "ord": 0xF7E8,
            "ctx": "ethNameTbl; name",
            "src": "Medica PT",
            "font": "field",
        }, {
            "id": "ovl:OV01.OVL:a3f7ec",
            "grp": "OV01 ethNameTbl",
            "ord": 0xF7E8,
            "ctx": "ethNameTbl; description",
            "src": "Descrição PT",
            "font": "field",
        }, {
            "id": "ovl:OV01.OVL:a3f7f0",
            "grp": "OV01 ethNameTbl",
            "ord": 0xF7E8,
            "ctx": "ethNameTbl; initial",
            "src": "M",
            "font": "field",
        }]
        report = bridge.build_report(rows, self.tables, self.valid_keys)
        by_source = {item["source_id"]: item for item in report["mappings"]}
        self.assertEqual(by_source[rows[0]["id"]]["zohar_key"], "eth_name_medica_text")
        self.assertEqual(
            by_source[rows[1]["id"]]["zohar_key"],
            "eth_name_one_enemy_ally_hp_recovery_low_text",
        )
        self.assertEqual(by_source[rows[2]["id"]]["zohar_key"], "eth_name_m_text")
        self.assertEqual(report["counts"]["mapped"], 3)

    def test_main_address_map_covers_545_text_keys_at_547_addresses(self):
        self.assertEqual(self.main_address_data["counts"]["addresses"], 547)
        self.assertEqual(self.main_address_data["counts"]["distinct_keys"], 546)
        self.assertEqual(self.main_address_data["counts"]["keys_with_multiple_addresses"], 1)
        self.assertEqual(len(self.main_address_map), 547)
        self.assertEqual(
            set(self.main_address_map.values()) - self.main_valid_keys,
            set(),
        )
        self.assertEqual(self.main_address_map["004da988"], "condition_b_text")
        self.assertEqual(self.main_address_map["004da9d0"], "condition_cu_text")
        self.assertEqual(
            set(self.main_address_data["duplicate_keys"]),
            {"menu_shop_period_text"},
        )

    def test_main_shop_quit_addresses_use_the_exact_pointer_owner_keys(self):
        self.assertEqual(self.main_address_map["004db108"], "menu_shop_quit_text")
        self.assertEqual(self.main_address_map["004db158"], "menu_shop_quit_text_2")
        self.assertIn("menu_shop_quit_text_2", self.main_valid_keys)
        override = self.main_address_data["address_key_overrides"]["004db158"]
        self.assertEqual(override["evidence"]["pointer_array"], "msg00_1_0036DB30")
        self.assertEqual(override["evidence"]["pointer_slots"], [3, 7])
        self.assertEqual(
            self.main_pointer_arrays["msg00_1_0036DB30"][3:8:4],
            ["menu_shop_quit_text_2", "menu_shop_quit_text_2"],
        )
        rows = [
            {
                "id": "ovl:SLUS_204.69:004db108",
                "grp": "SLUS_204.69 (none)",
                "ord": int("004db108", 16) & 0xFFFFF,
                "ctx": "(none)",
                "src": "Quit.",
                "font": "field",
            },
            {
                "id": "ovl:SLUS_204.69:004db158",
                "grp": "SLUS_204.69 msg00.1",
                "ord": 3 * bridge.ORDER_STRIDE + (int("004db158", 16) & 0xFFFFF),
                "ctx": "msg00.1",
                "src": "Quit",
                "font": "field",
            },
        ]
        report = bridge.build_report(
            rows, {}, self.main_valid_keys, self.main_pointer_tables,
            group_prefix="SLUS_204.69 ", source_id_prefix="ovl:SLUS_204.69:",
            family="main", address_map=self.main_address_map,
            owner_aliases=bridge.MAIN_OWNER_ALIASES,
        )
        self.assertEqual(
            [(item["source_address"], item["zohar_key"]) for item in report["mappings"]],
            [("004db108", "menu_shop_quit_text"), ("004db158", "menu_shop_quit_text_2")],
        )
        self.assertEqual(report["counts"]["key_conflicts"], 0)
        self.assertEqual(report["counts"]["mapped"], 2)
        shop_mapping = report["mappings"][1]
        self.assertEqual(shop_mapping["mapping_method"], "elf-address+pointer-index")
        self.assertEqual(shop_mapping["record_index"], 3)

    def test_main_pointer_arrays_and_registered_cells_from_source_files_are_parsed(self):
        expected = {
            "msg00_1_0036D600": 3,
            "msg01_2_0036D610": 5,
            "msg_0_0036DC68": 3,
            "msg00_1_0036DC78": 1,
            "msg01_2_0036DC80": 2,
            "msg00_3_0036DC88": 1,
            "msg00_4_0036DC90": 3,
            "msg01_5": 2,
            "msg00_7": 3,
            "msg01_8_0036DCB8": 3,
            "msg03_10": 10,
            "msg02_9": 2,
            "msg_0_0036D8A8": 12,
            "msg01_1": 3,
            "msg00_2_0036D8E8": 3,
            "msg01_3": 2,
            "msg00_4_0036D900": 3,
            "msg_5": 8,
            "msg_6": 1,
            "msg_7_0036D938": 2,
            "msg_0_0036DD58": 3,
            "msg00_1_0036DD68": 1,
            "msg01_2_0036DD70": 2,
            "msg00_3_0036DD78": 3,
            "msg00_4_0036DD88": 1,
            "msg_0_0036DC00": 6,
            "msg00_1_0036DC18": 2,
            "msg01_2_0036DC20": 2,
            "msg01_4_0036DC30": 1,
            "tag_name_3": 9,
            "para_name_4": 8,
            "char_name_6": 30,
            "char_name2_7": 1,
        }
        for name, count in expected.items():
            self.assertEqual(len(self.main_pointer_arrays[name]), count, name)
        self.assertEqual(len(self.main_pointer_arrays), 66)
        referenced = {
            key for entries in self.main_pointer_tables.values() for key in entries if key is not None
        }
        self.assertTrue(referenced)
        self.assertTrue(referenced.issubset(self.main_valid_keys))
        pointer_only = referenced - set(self.main_address_map.values())
        self.assertEqual(pointer_only, {
            "menu_tec_speed_limited_value",
            "menu_tec_speed_unlimited_value",
            "menu_ether_msg_0_0036_dc00_ether",
            "menu_ether_msg_0_0036_dc00_use",
            "menu_ether_msg_0_0036_dc00_set",
            "menu_ether_msg_0_0036_dc00_use_e_pts",
            "menu_ether_msg_0_0036_dc00_evolve",
            "menu_ether_msg_0_0036_dc00_transfer",
            "menu_item_msg00_1_0036_d698",
            "game_disk_change_mes00_1",
            "game_disk_change_mes01_2",
            "game_disk_change_mes02_3",
            "game_pause_disp_pause_0",
            "game_pause_disp_msg1_1",
            "game_pause_disp_msg2_2",
            "menu_1_msg_12",
        })
        self.assertEqual(self.main_pointer_tables["msg00_1_0036D698"], ["menu_item_msg00_1_0036_d698"])
        self.assertEqual(self.main_pointer_tables["mes00_1"], ["game_disk_change_mes00_1"])
        self.assertEqual(self.main_pointer_tables["mes01_2"], ["game_disk_change_mes01_2"])
        self.assertEqual(self.main_pointer_tables["mes02_3"], ["game_disk_change_mes02_3"])
        self.assertEqual(self.main_pointer_tables["pause_0"], ["game_pause_disp_pause_0"])
        self.assertEqual(self.main_pointer_tables["msg1_1"], ["game_pause_disp_msg1_1"])
        self.assertEqual(self.main_pointer_tables["msg2_2"], ["game_pause_disp_msg2_2"])
        self.assertEqual(len(self.main_pointer_tables["msg00_1_0036DD00"]), 7)

    def test_main_battle_arrays_and_recovered_addresses_agree(self):
        specs = [
            ("msg00_1_0036D600", 0, "weakness_prefix_text"),
            ("msg00_1_0036D600", 1, "rare_item_prefix_text"),
            ("msg00_1_0036D600", 2, "item_prefix_text"),
            ("msg01_2_0036D610", 0, "t_pts_text"),
            ("msg01_2_0036D610", 1, "e_pts_text"),
            ("msg01_2_0036D610", 2, "s_pts_text"),
            ("msg01_2_0036D610", 3, "exp_text"),
            ("msg01_2_0036D610", 4, "money_text"),
        ]
        rows = []
        for owner, index, key in specs:
            address = self.main_address_by_key[key]
            low = int(address, 16) & 0xFFFFF
            rows.append({
                "id": f"ovl:SLUS_204.69:{address.lstrip('0') or '0'}",
                "grp": f"SLUS_204.69 {owner}",
                "ord": index * bridge.ORDER_STRIDE + low,
                "ctx": owner,
                "src": f"Main PT {index}",
                "font": "field",
            })
        report = bridge.build_report(
            rows, {}, self.main_valid_keys, self.main_pointer_tables,
            group_prefix="SLUS_204.69 ", source_id_prefix="ovl:SLUS_204.69:",
            family="main", address_map=self.main_address_map,
        )
        mapped = {entry["source_id"]: entry["zohar_key"] for entry in report["mappings"]}
        for row, (_, _, key) in zip(rows, specs):
            self.assertEqual(mapped[row["id"]], key)
        self.assertEqual(report["family"], "main")
        self.assertEqual(report["counts"]["mapped"], 8)
        self.assertEqual(report["counts"]["address_map_rows"], 8)
        self.assertEqual(report["counts"]["pointer_array_rows"], 8)

    def test_main_registered_array_cell_maps_by_symbol_owner(self):
        row = {
            "id": "ovl:SLUS_204.69:00f00300",
            "grp": "SLUS_204.69 msg00_1_0036D698",
            "ord": 0x00300,
            "ctx": "msg00_1_0036D698",
            "src": "Item screen PT",
            "font": "field",
        }
        report = bridge.build_report(
            [row], {}, self.main_valid_keys, self.main_pointer_tables,
            group_prefix="SLUS_204.69 ", source_id_prefix="ovl:SLUS_204.69:",
            family="main", address_map=self.main_address_map,
        )
        self.assertEqual(report["mappings"][0]["zohar_key"], "menu_item_msg00_1_0036_d698")
        self.assertEqual(report["mappings"][0]["mapping_method"], "pointer-index")

    def test_main_menu1_registered_text_array_maps_by_symbol_owner(self):
        self.assertEqual(self.main_pointer_tables["msg_12"], ["menu_1_msg_12"])
        row = {
            "id": "ovl:SLUS_204.69:00f00500",
            "grp": "SLUS_204.69 msg_12",
            "ord": 0x00500,
            "ctx": "msg_12",
            "src": "Menu one PT",
            "font": "field",
        }
        report = bridge.build_report(
            [row], {}, self.main_valid_keys, self.main_pointer_tables,
            group_prefix="SLUS_204.69 ", source_id_prefix="ovl:SLUS_204.69:",
            family="main", address_map=self.main_address_map,
        )
        self.assertEqual(report["mappings"][0]["zohar_key"], "menu_1_msg_12")
        self.assertEqual(report["mappings"][0]["mapping_method"], "pointer-index")

    def test_main_registered_disk_change_and_pause_cells_map_by_owner(self):
        specs = [
            ("mes00_1", "game_disk_change_mes00_1"),
            ("mes01_2", "game_disk_change_mes01_2"),
            ("mes02_3", "game_disk_change_mes02_3"),
            ("pause_0", "game_pause_disp_pause_0"),
            ("msg1_1", "game_pause_disp_msg1_1"),
            ("msg2_2", "game_pause_disp_msg2_2"),
        ]
        rows = [{
            "id": f"ovl:SLUS_204.69:{0x00F00400 + i * 4:08x}",
            "grp": f"SLUS_204.69 {owner}",
            "ord": 0x00400 + i * 4,
            "ctx": owner,
            "src": f"Registered array source {i}",
            "font": "field",
        } for i, (owner, _) in enumerate(specs)]
        report = bridge.build_report(
            rows, {}, self.main_valid_keys, self.main_pointer_tables,
            group_prefix="SLUS_204.69 ", source_id_prefix="ovl:SLUS_204.69:",
            family="main", address_map=self.main_address_map,
        )
        self.assertEqual(
            {entry["zohar_key"] for entry in report["mappings"]},
            {key for _, key in specs},
        )
        self.assertEqual(report["counts"]["mapped"], len(specs))

    def test_main_nested_struct_registration_paths_are_not_guessed(self):
        self.assertNotIn("x1_messageTexts.messages", self.main_pointer_tables)
        self.assertNotIn("x1_fileConfirmationTexts.text", self.main_pointer_tables)

    def test_main_pointer_only_tech_and_ether_cells_map_by_position(self):
        specs = [
            ("msg02_9", 0, "menu_tec_speed_limited_value"),
            ("msg02_9", 1, "menu_tec_speed_unlimited_value"),
            ("msg_0_0036DC00", 0, "menu_ether_msg_0_0036_dc00_ether"),
            ("msg_0_0036DC00", 1, "menu_ether_msg_0_0036_dc00_use"),
            ("msg_0_0036DC00", 2, "menu_ether_msg_0_0036_dc00_set"),
            ("msg_0_0036DC00", 3, "menu_ether_msg_0_0036_dc00_use_e_pts"),
            ("msg_0_0036DC00", 4, "menu_ether_msg_0_0036_dc00_evolve"),
            ("msg_0_0036DC00", 5, "menu_ether_msg_0_0036_dc00_transfer"),
        ]
        rows = []
        for n, (owner, index, key) in enumerate(specs):
            address = 0x00F00100 + n * 4
            address_key = f"{address:08x}"
            self.assertNotIn(address_key, self.main_address_map)
            rows.append({
                "id": f"ovl:SLUS_204.69:{address_key}",
                "grp": f"SLUS_204.69 {owner}",
                "ord": index * bridge.ORDER_STRIDE + (address & 0xFFFFF),
                "ctx": owner,
                "src": f"Pointer-only source {n}",
                "font": "field",
            })
        report = bridge.build_report(
            rows, {}, self.main_valid_keys, self.main_pointer_tables,
            group_prefix="SLUS_204.69 ", source_id_prefix="ovl:SLUS_204.69:",
            family="main", address_map=self.main_address_map,
        )
        self.assertEqual(
            {entry["zohar_key"] for entry in report["mappings"]},
            {key for _, _, key in specs},
        )
        self.assertEqual(report["counts"]["mapped"], 8)
        self.assertEqual(report["counts"]["pointer_array_rows"], 8)
        self.assertEqual(report["counts"]["address_map_rows"], 0)
        self.assertTrue(all(entry["mapping_method"] == "pointer-index" for entry in report["mappings"]))

    def test_main_pointer_array_non_text_slot_is_not_promoted(self):
        owner = "msg01_2_0036DC20"
        self.assertIsNone(self.main_pointer_tables[owner][0])
        address = 0x00F00200
        row = {
            "id": f"ovl:SLUS_204.69:{address:08x}",
            "grp": f"SLUS_204.69 {owner}",
            "ord": address & 0xFFFFF,
            "ctx": owner,
            "src": "unmapped source slot",
            "font": "field",
        }
        report = bridge.build_report(
            [row], {}, self.main_valid_keys, self.main_pointer_tables,
            group_prefix="SLUS_204.69 ", source_id_prefix="ovl:SLUS_204.69:",
            family="main", address_map=self.main_address_map,
        )
        self.assertEqual(report["mappings"], [])
        self.assertIn("not backed by an X1_TEXT_CELL", report["unmapped"][0]["reason"])

    def test_main_condition_label_texts_map_by_exact_elf_address(self):
        rows = []
        for key, address in (
            ("condition_b_text", "004da988"),
            ("condition_cu_text", "004da9d0"),
        ):
            rows.append({
                "id": f"ovl:SLUS_204.69:{address.lstrip('0')}",
                "grp": "SLUS_204.69 (none)",
                "ord": int(address, 16) & 0xFFFFF,
                "ctx": "(none)",
                "src": f"Condition {key}",
                "font": "field",
            })
        report = bridge.build_report(
            rows, {}, self.main_valid_keys, self.main_pointer_tables,
            group_prefix="SLUS_204.69 ", source_id_prefix="ovl:SLUS_204.69:",
            family="main", address_map=self.main_address_map,
        )
        self.assertEqual(
            {entry["zohar_key"] for entry in report["mappings"]},
            {"condition_b_text", "condition_cu_text"},
        )
        self.assertEqual(report["counts"]["address_map_rows"], 2)

    def test_main_recovered_address_and_pointer_index_disagreement_is_ambiguous(self):
        key = "weakness_prefix_text"
        address = self.main_address_by_key[key]
        low = int(address, 16) & 0xFFFFF
        row = {
            "id": f"ovl:SLUS_204.69:{address.lstrip('0')}",
            "grp": "SLUS_204.69 msg00_1_0036D600",
            "ord": bridge.ORDER_STRIDE + low,
            "ctx": "msg00_1_0036D600",
            "src": "conflicting synthetic row",
            "font": "field",
        }
        report = bridge.build_report(
            [row], {}, self.main_valid_keys, self.main_pointer_tables,
            group_prefix="SLUS_204.69 ", source_id_prefix="ovl:SLUS_204.69:",
            family="main", address_map=self.main_address_map,
        )
        self.assertEqual(report["mappings"], [])
        self.assertEqual(report["unmapped"][0]["status"], "ambiguous")
        self.assertIn("disagree", report["unmapped"][0]["reason"])

    def test_duplicate_main_address_key_conflict_is_not_silently_resolved(self):
        addresses = [
            address for address, key in self.main_address_map.items()
            if key == "menu_shop_period_text"
        ]
        self.assertEqual(len(addresses), 2)
        rows = [{
            "id": f"ovl:SLUS_204.69:{address.lstrip('0')}",
            "grp": "SLUS_204.69 (none)",
            "ord": int(address, 16) & 0xFFFFF,
            "ctx": "(none)",
            "src": source_text,
            "font": "field",
        } for address, source_text in zip(addresses, ("Quit A", "Quit B"))]
        report = bridge.build_report(
            rows, {}, self.main_valid_keys, {},
            group_prefix="SLUS_204.69 ", source_id_prefix="ovl:SLUS_204.69:",
            family="main", address_map=self.main_address_map,
        )
        self.assertEqual(report["mappings"], [])
        self.assertEqual({entry["status"] for entry in report["unmapped"]}, {"conflict"})
        self.assertEqual(report["counts"]["key_conflicts"], 1)

    def test_enemy_player_status_and_singleton_pointer_tables_are_parsed(self):
        expected = {
            "enemyNameTbl": 154,
            "playerNameTbl": 32,
            "ba": 14,
            "ma": 11,
            "bb": 12,
            "mb": 8,
            "aa1": 13,
            "aa2": 3,
            "ab": 4,
            "ziggyName": 1,
            "atr1Name": 3,
            "atr2Name": 4,
            "atr3Name": 6,
        }
        self.assertEqual(
            {name: len(entries) for name, entries in self.pointer_tables.items()}, expected
        )
        referenced = {
            key for entries in self.pointer_tables.values() for key in entries if key is not None
        }
        self.assertTrue(referenced)
        self.assertTrue(referenced.issubset(self.valid_keys))

    def test_enemy_player_and_ziggy_names_map_by_pointer_position(self):
        rows = [{
            "id": "ovl:OV01.OVL:110001",
            "grp": "OV01 enemyNameTbl",
            "ord": 0x00010001,
            "ctx": "enemyNameTbl",
            "src": "Enemy PT 0",
            "font": "battle",
        }, {
            "id": "ovl:OV01.OVL:110005",
            "grp": "OV01 enemyNameTbl",
            "ord": 0x00110005,
            "ctx": "enemyNameTbl",
            "src": "Enemy PT 1",
            "font": "battle",
        }, {
            "id": "ovl:OV01.OVL:220001",
            "grp": "OV01 playerNameTbl",
            "ord": 0x00020001,
            "ctx": "playerNameTbl",
            "src": "Player PT 0",
            "font": "battle",
        }, {
            "id": "ovl:OV01.OVL:220005",
            "grp": "OV01 playerNameTbl",
            "ord": 0x00420005,
            "ctx": "playerNameTbl",
            "src": "Player PT 4",
            "font": "battle",
        }, {
            "id": "ovl:OV01.OVL:330001",
            "grp": "OV01 ziggyName",
            "ord": 0x00030001,
            "ctx": "ziggyName",
            "src": "Ziggy PT",
            "font": "battle",
        }]
        report = bridge.build_report(rows, self.tables, self.valid_keys, self.pointer_tables)
        mapped = {entry["source_id"]: entry["zohar_key"] for entry in report["mappings"]}
        self.assertEqual(mapped, {
            rows[0]["id"]: "eth_name_debugster_text",
            rows[1]["id"]: "eth_name_goblin_text",
            rows[2]["id"]: "eth_name_chaos_text",
            rows[3]["id"]: "eth_name_ziggurat8_text",
            rows[4]["id"]: "eth_name_ziggy_text",
        })

    def test_player_placeholder_without_a_text_cell_is_not_guessed(self):
        row = {
            "id": "ovl:OV01.OVL:22000d",
            "grp": "OV01 playerNameTbl",
            "ord": 0x0032000d,
            "ctx": "playerNameTbl",
            "src": "placeholder",
            "font": "battle",
        }
        report = bridge.build_report([row], self.tables, self.valid_keys, self.pointer_tables)
        self.assertEqual(report["mappings"], [])
        self.assertEqual(report["unmapped"][0]["status"], "unmapped")
        self.assertIn("not backed by an X1_TEXT_CELL", report["unmapped"][0]["reason"])

    def test_battle_attribute_pointer_arrays_are_mapped_by_encoded_index(self):
        self.assertEqual(
            {
                name: len(self.pointer_tables[name])
                for name in ("atr1Name", "atr2Name", "atr3Name")
            },
            {"atr1Name": 3, "atr2Name": 4, "atr3Name": 6},
        )
        rows = [{
            "id": "ovl:OV01.OVL:abcde",
            "grp": "OV01 atr1Name",
            "ord": 0x000ABCDE,
            "ctx": "atr1Name",
            "src": "Near PT",
            "font": "battle",
        }, {
            "id": "ovl:OV01.OVL:abcdf",
            "grp": "OV01 atr1Name",
            "ord": 0x001ABCDF,
            "ctx": "atr1Name",
            "src": "Linha PT",
            "font": "battle",
        }, {
            "id": "ovl:OV01.OVL:abce0",
            "grp": "OV01 atr1Name",
            "ord": 0x002ABCE0,
            "ctx": "atr1Name",
            "src": "Ar PT",
            "font": "battle",
        }]
        report = bridge.build_report(rows, self.tables, self.valid_keys, self.pointer_tables)
        mapped = {entry["record_index"]: entry["zohar_key"] for entry in report["mappings"]}
        self.assertEqual(mapped, {
            0: "menu_near_text",
            1: "menu_line_text",
            2: "menu_air_text",
        })
        self.assertEqual(report["counts"]["pointer_array_rows"], 3)

    def test_pointer_array_out_of_range_index_is_not_mapped(self):
        row = {
            "id": "ovl:OV01.OVL:abcde",
            "grp": "OV01 atr3Name",
            "ord": 0x006ABCDE,
            "ctx": "atr3Name",
            "src": "invalid",
        }
        report = bridge.build_report([row], self.tables, self.valid_keys, self.pointer_tables)
        self.assertEqual(report["mappings"], [])
        self.assertEqual(report["unmapped"][0]["status"], "unmapped")
        self.assertIn("outside the pointer array", report["unmapped"][0]["reason"])

    def test_multiple_fields_with_different_keys_are_not_guessed(self):
        row = {
            "id": "ovl:OV01.OVL:a3f7e8",
            "grp": "OV01 ethNameTbl",
            "ord": 0xF7E8,
            "ctx": "ethNameTbl; name/description",
            "src": "texto que não deve ser associado por adivinhação",
        }
        report = bridge.build_report([row], self.tables, self.valid_keys)
        self.assertEqual(report["mappings"], [])
        self.assertEqual(report["unmapped"][0]["status"], "ambiguous")

    def test_shared_pointer_across_two_tables_is_not_guessed(self):
        row = {
            "id": "ovl:OV01.OVL:a3f7e8",
            "grp": "OV01 ethNameTbl",
            "ord": 0xF7E8,
            "ctx": "ethNameTbl; name; also itmNameTbl",
            "src": "Medica PT",
        }
        report = bridge.build_report([row], self.tables, self.valid_keys)
        self.assertEqual(report["mappings"], [])
        self.assertEqual(report["unmapped"][0]["status"], "ambiguous")
        self.assertIn("another record table", report["unmapped"][0]["reason"])

    def test_shared_key_with_conflicting_source_text_is_rejected(self):
        rows = [{
            "id": "ovl:OV01.OVL:a3f7e8",
            "grp": "OV01 ethNameTbl",
            "ord": 0xF7E8,
            "ctx": "ethNameTbl; name",
            "src": "Medica PT",
        }, {
            "id": "ovl:OV01.OVL:a3f7ec",
            "grp": "OV01 ethNameTbl",
            "ord": 0xF7E8,
            "ctx": "ethNameTbl; name",
            "src": "Outro texto",
        }]
        report = bridge.build_report(rows, self.tables, self.valid_keys)
        self.assertEqual(report["mappings"], [])
        self.assertEqual(report["counts"]["key_conflicts"], 1)
        self.assertEqual({item["status"] for item in report["unmapped"]}, {"conflict"})

    def test_non_target_rows_are_ignored_and_bad_indices_are_reported(self):
        rows = [{
            "id": "ovl:OV02.OVL:1234",
            "grp": "OV02 OV02.OVL",
            "ord": 0,
            "ctx": "someOwner; name",
            "src": "not an OV01 table row",
        }, {
            "id": "ovl:OV01.OVL:ffff",
            "grp": "OV01 ethNameTbl",
            "ord": 999 * bridge.ORDER_STRIDE,
            "ctx": "ethNameTbl; name",
            "src": "invalid index",
        }]
        report = bridge.build_report(rows, self.tables, self.valid_keys)
        self.assertEqual(report["counts"]["ignored_non_table_rows"], 1)
        self.assertEqual(report["counts"]["unmapped_or_ambiguous"], 1)
        self.assertIn("outside", report["unmapped"][0]["reason"])


    def test_unknown_owner_rows_are_explicitly_reported_instead_of_silently_discarded(self):
        row = {
            "id": "ovl:OV01.OVL:00abcdef",
            "grp": "OV01 unregisteredOwner",
            "ord": 0,
            "ctx": "unregisteredOwner",
            "src": "Unclassified player-facing candidate",
            "font": "field",
            "hide": None,
            "lock": None,
        }
        report = bridge.build_report([row], self.tables, self.valid_keys)
        self.assertEqual(report["mappings"], [])
        self.assertEqual(report["unmapped"], [])
        self.assertEqual(report["counts"]["family_rows"], 1)
        self.assertEqual(report["counts"]["ignored_owner_rows"], 1)
        self.assertEqual(report["ignored"][0]["source_id"], row["id"])
        self.assertEqual(report["ignored"][0]["source_text"], row["src"])
        self.assertIn("no recovered ELF address", report["ignored"][0]["reason"])

    def test_all_episode_i_program_text_table_key_counts(self):
        expected = {
            "main": 685,
            "ov01": 1254,
            "ov02": 104,
            "ov10": 416,
            "ov11": 69,
            "ov12": 123,
            "ssd": 2,
        }
        observed = {}
        for unit, row_count in expected.items():
            path = ROOT / "games" / "x1" / "text" / f"{unit}.en.txt"
            observed[unit] = len(bridge.parse_ov01_keys(path.read_text(encoding="utf-8")))
            self.assertEqual(observed[unit], row_count, unit)
        self.assertEqual(sum(observed.values()), 2653)


if __name__ == "__main__":
    unittest.main()
