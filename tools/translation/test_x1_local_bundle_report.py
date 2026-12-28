#!/usr/bin/env python3
"""Synthetic tests for the local X1 bundle text/report inspector."""
from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from x1_local_bundle_report import (
    BUNDLE_SCHEMA,
    REPORT_SCHEMA,
    classify_path,
    extract_strings,
    inspect_bundle,
)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def build_zip(path: Path, resources: list[tuple[str, bytes, bytes | None]]) -> None:
    files = []
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for resource_path, original, translated in resources:
            sides = {}
            archive.writestr(f"original/{resource_path}", original)
            sides["original"] = {"size": len(original), "sha256": sha(original)}
            if translated is not None:
                archive.writestr(f"translated/{resource_path}", translated)
                sides["translated"] = {"size": len(translated), "sha256": sha(translated)}
            files.append({
                "path": resource_path,
                "kind": "archive_resource",
                "status": "logical_different",
                "sides": sides,
            })
        archive.writestr("LOCAL_EXPORT_MANIFEST.json", json.dumps({
            "schema": BUNDLE_SCHEMA,
            "volume": 44,
            "volume_count": 44,
            "files": files,
        }))
        archive.writestr("LEIA-ME.txt", "fixture")


class LocalBundleReportTests(unittest.TestCase):
    def test_classifies_relevant_x1_resource_families(self) -> None:
        self.assertEqual(classify_path("data/yamamoto/think/think001.bin"), "battle_think_program")
        self.assertEqual(classify_path("iso9660/ov01.ovl"), "executable_or_overlay")
        self.assertEqual(classify_path("data/scene/ST0100.evt"), "text_or_script_resource")
        self.assertEqual(classify_path("data/char/font.xtx"), "visual_resource")
        self.assertEqual(classify_path("data/movie/scene.pss"), "video_or_caption")

    def test_extracts_single_byte_and_utf16_candidate_strings(self) -> None:
        data = b"\x00\x00HELLO GAME TEXT\x00\x00" + "Mensagem PT-BR".encode("utf-16le")
        items = extract_strings(data)
        values = {(item["encoding"], item["text"]) for item in items}
        self.assertTrue(any(value == "HELLO GAME TEXT" for _, value in values))
        self.assertTrue(any(value == "Mensagem PT-BR" for _, value in values))

    def test_inspects_zip_verifies_both_sides_and_writes_small_reports(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            zip_path = root / "part44.zip"
            out_dir = root / "reports"
            original = b"\x00TITLE ORIGINAL\x00"
            translated = b"\x00TITULO TRADUZIDO\x00"
            build_zip(zip_path, [
                ("data/scene/ST0001.evt", original, translated),
                ("data/yamamoto/think/think001.bin", b"\x00BATTLE MESSAGE OLD\x00", b"\x00BATTLE MESSAGE NEW\x00"),
                ("data/movie/scene.pss", b"PSS" + b"\x00" * 30, b"PSS" + b"\x01" * 30),
            ])
            summary = inspect_bundle(zip_path, out_dir)
            report = json.loads((out_dir / "part44-inventory.json").read_text(encoding="utf-8"))
            self.assertEqual(report["schema"], REPORT_SCHEMA)
            self.assertEqual(report["resources"], 3)
            self.assertEqual(report["sides_verified"], 6)
            self.assertGreater(summary["string_candidates"], 0)
            self.assertTrue((out_dir / "RESUMO-PART44.json").is_file())
            for entry in summary["reports"]:
                self.assertLessEqual(entry["size_bytes"], 3 * 1024 * 1024)

    def test_rejects_hash_mismatch(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            zip_path = root / "bad.zip"
            build_zip(zip_path, [("data/test.evt", b"CORRECT ORIGINAL", b"TRANSLATED")])
            temp = root / "rewritten.zip"
            with zipfile.ZipFile(zip_path, "r") as source, zipfile.ZipFile(temp, "w") as target:
                for name in source.namelist():
                    value = source.read(name)
                    if name == "original/data/test.evt":
                        value = b"WRONG ORIGINAL"
                    target.writestr(name, value)
            with self.assertRaises(ValueError):
                inspect_bundle(temp, root / "bad-reports")

    def test_rejects_path_traversal_in_manifest(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            zip_path = root / "traversal.zip"
            build_zip(zip_path, [("data/../escape.evt", b"a", b"b")])
            with self.assertRaises(ValueError):
                inspect_bundle(zip_path, root / "reports")


    def test_extract_strings_respects_candidate_sample_limit(self) -> None:
        data = b"\\x00".join([b"REPEATED TEXT CANDIDATE"] * 200)
        sample = extract_strings(data, max_candidates=3)
        self.assertLessEqual(len(sample), 3)

    def test_skips_generic_bin_resources_by_default(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            zip_path = root / "generic-bin.zip"
            build_zip(zip_path, [
                ("data/other/unknown.bin", b"GENERIC BINARY TEXT ORIGINAL", b"GENERIC BINARY TEXT PTBR"),
            ])
            result = inspect_bundle(zip_path, root / "reports")
            inventory = json.loads(
                (root / "reports" / "part44-inventory.json").read_text(encoding="utf-8")
            )
            self.assertEqual(result["string_candidates"], 0)
            self.assertEqual(inventory["string_sides_skipped_policy"], 2)
            side = inventory["resources_index"][0]["sides"]["original"]
            self.assertEqual(side["string_scan"], "skipped-generic-bin-by-policy")

if __name__ == "__main__":
    unittest.main()
