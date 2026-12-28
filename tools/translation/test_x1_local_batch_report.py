#!/usr/bin/env python3
"""Synthetic tests for one-pass inspection of all 44 X1 bundle volumes."""
from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from x1_local_batch_report import BUNDLE_SCHEMA, inspect_all_bundles
from x1_local_chat_summary import build_summary


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def build_volume(path: Path, volume: int, *, manifest_volume: int | None = None) -> None:
    resource_path = f"data/scene/ST{volume:04d}.evt"
    original = f"\x00SCENE ORIGINAL {volume:02d}\x00".encode("ascii")
    translated = f"\x00CENA TRADUZIDA {volume:02d}\x00".encode("ascii")
    sides = {
        "original": {"size": len(original), "sha256": sha(original)},
        "translated": {"size": len(translated), "sha256": sha(translated)},
    }
    manifest = {
        "schema": BUNDLE_SCHEMA,
        "volume": volume if manifest_volume is None else manifest_volume,
        "volume_count": 44,
        "files": [{
            "path": resource_path,
            "kind": "archive_resource",
            "status": "logical_different",
            "sides": sides,
        }],
    }
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(f"original/{resource_path}", original)
        archive.writestr(f"translated/{resource_path}", translated)
        archive.writestr("LOCAL_EXPORT_MANIFEST.json", json.dumps(manifest))
        archive.writestr("LEIA-ME.txt", "synthetic test fixture")


class LocalBatchReportTests(unittest.TestCase):
    def test_inspects_all_44_volumes_and_creates_one_combined_summary(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            zip_dir = root / "zips"
            out_dir = root / "reports"
            zip_dir.mkdir()
            for volume in range(1, 45):
                zip_path = zip_dir / f"x1-local-analysis-part-{volume}-of-44.zip"
                build_volume(zip_path, volume)

            result = inspect_all_bundles(zip_dir, out_dir)
            inventory = json.loads(
                (out_dir / "part44-inventory.json").read_text(encoding="utf-8")
            )
            index_rows = [
                json.loads(line)
                for line in (out_dir / "all-resource-index.jsonl").read_text(
                    encoding="utf-8"
                ).splitlines()
            ]
            string_files = sorted(out_dir.glob("part44-strings-*.jsonl"))
            string_rows = [
                json.loads(line)
                for path in string_files
                for line in path.read_text(encoding="utf-8").splitlines()
                if line.strip()
            ]

            self.assertEqual(result["volumes_inspected"], 44)
            self.assertEqual(result["resources"], 44)
            self.assertEqual(result["sides_verified"], 88)
            self.assertEqual(inventory["bundle_volume_count"], 44)
            self.assertEqual(inventory["resources_index_records"], 44)
            self.assertEqual(len(index_rows), 44)
            self.assertEqual({row["bundle_volume"] for row in index_rows}, set(range(1, 45)))
            self.assertEqual(
                {row["source_zip"] for row in string_rows},
                {f"x1-local-analysis-part-{i}-of-44.zip" for i in range(1, 45)},
            )
            self.assertTrue(all(row["bundle_volume"] in range(1, 45) for row in string_rows))

            summary = build_summary(out_dir, max_samples=44)
            self.assertIn("Pacotes analisados: 44 volumes", summary)
            self.assertIn("Recursos no conjunto: 44", summary)
            self.assertIn("x1-local-analysis-part-44-of-44.zip", summary)
            self.assertIn("[text_or_script_resource]", summary)
            self.assertIn("conteúdo omitido", summary)
            self.assertNotIn("SCENE ORIGINAL", summary)
            self.assertNotIn("CENA TRADUZIDA", summary)

    def test_rejects_incomplete_set_before_creating_reports(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            zip_dir = root / "zips"
            out_dir = root / "reports"
            zip_dir.mkdir()
            for volume in range(1, 44):
                build_volume(
                    zip_dir / f"x1-local-analysis-part-{volume}-of-44.zip",
                    volume,
                )
            with self.assertRaisesRegex(ValueError, "Lotes incompletos"):
                inspect_all_bundles(zip_dir, out_dir)
            self.assertFalse(out_dir.exists())

    def test_rejects_filename_manifest_volume_mismatch(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            zip_dir = root / "zips"
            zip_dir.mkdir()
            for volume in range(1, 45):
                build_volume(
                    zip_dir / f"x1-local-analysis-part-{volume}-of-44.zip",
                    volume,
                    manifest_volume=43 if volume == 44 else volume,
                )
            with self.assertRaisesRegex(ValueError, "não corresponde"):
                inspect_all_bundles(zip_dir, root / "reports")


    def test_resume_reuses_completed_reports_and_ignores_oversized_legacy_strings(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            zip_dir = root / "zips"
            out_dir = root / "reports"
            zip_dir.mkdir()
            for volume in range(1, 45):
                build_volume(zip_dir / f"x1-local-analysis-part-{volume}-of-44.zip", volume)

            inspect_all_bundles(zip_dir, out_dir)
            legacy_summary_path = out_dir / "volume-42" / "RESUMO-PART44.json"
            legacy_summary = json.loads(legacy_summary_path.read_text(encoding="utf-8"))
            legacy_summary["string_candidates"] = 17_037_815
            legacy_summary_path.write_text(json.dumps(legacy_summary), encoding="utf-8")

            incomplete_dir = out_dir / "volume-44"
            (incomplete_dir / "part44-inventory.json").unlink()
            (incomplete_dir / "RESUMO-PART44.json").unlink()

            resumed = inspect_all_bundles(zip_dir, out_dir, resume=True)
            self.assertEqual(len(resumed["volumes_reused"]), 43)
            self.assertEqual(resumed["volumes_reprocessed"], [44])
            self.assertEqual(resumed["legacy_candidate_rows_ignored"], 17_037_815)
            self.assertEqual(resumed["volumes_inspected"], 44)

if __name__ == "__main__":
    unittest.main()
