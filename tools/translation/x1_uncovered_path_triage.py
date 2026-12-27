#!/usr/bin/env python3
"""Classify uncovered Episode I ISO-pair deltas by metadata-only directory groups.

This helper reads only iso-pair-report.json (paths, statuses and metadata).
It never opens either ISO or reads resource payload bytes.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path, PurePosixPath
from typing import Any


SCHEMA = "zohar-x1-iso-pair-audit-v1"
MANIFEST_REV = "4106ac8312c5fa28d230c3bddf0922fdba171c9d"
MANIFEST_BLOB_SHA1 = "77b02979906c70f76adffd5987faf3fcbc7b9318"
MANIFEST_URL = (
    "https://raw.githubusercontent.com/mYagoSec/project-zohar-ptbr/"
    + MANIFEST_REV
    + "/tools/translation/x1_resource_identity_audit.py"
)
DEFERRED_AUDIO_EXTENSIONS = {".vds", ".vdm", ".swd", ".sed"}


def normalize(path: str) -> str:
    return str(path).replace("\\", "/").strip("/").casefold()


def extension(path: str) -> str:
    return PurePosixPath(normalize(path)).suffix.casefold()


def _normalise_counts(counts: dict[str, int]) -> dict[str, int]:
    return {str(k): int(v) for k, v in counts.items()}


def validate_report(report: dict[str, Any]) -> list[dict[str, Any]]:
    if report.get("schema") != SCHEMA:
        raise ValueError("unexpected ISO-pair report schema")
    rows = report.get("resources")
    summary = report.get("summary")
    if not isinstance(rows, list) or not isinstance(summary, dict):
        raise ValueError("report is missing resources or summary")

    statuses = Counter(str(row.get("status")) for row in rows)
    declared = summary.get("counts")
    if not isinstance(declared, dict):
        raise ValueError("report summary has no status counts")
    normalized_declared = _normalise_counts(declared)
    if dict(statuses) != normalized_declared:
        raise ValueError("summary status counts do not match resource rows")
    if int(summary.get("total_logical_paths", -1)) != len(rows):
        raise ValueError("summary total does not match resource rows")
    if int(summary.get("read_errors", -1)) != statuses.get("read_error", 0):
        raise ValueError("read error count does not match resource rows")
    if int(summary.get("original_duplicate_paths", -1)) != len(report.get("original_duplicate_paths", [])):
        raise ValueError("original duplicate count does not match report")
    if int(summary.get("translated_duplicate_paths", -1)) != len(report.get("translated_duplicate_paths", [])):
        raise ValueError("translated duplicate count does not match report")
    if summary.get("read_errors", 0) or summary.get("original_duplicate_paths", 0) or summary.get("translated_duplicate_paths", 0):
        raise ValueError("source report contains read errors or duplicate paths")

    seen: set[str] = set()
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("path"), str):
            raise ValueError("resource row is malformed")
        key = normalize(row["path"])
        if not key or key in seen:
            raise ValueError("resource paths are empty or duplicated")
        seen.add(key)
    return rows


def classify_rows(report: dict[str, Any], matcher: Any) -> dict[str, Any]:
    rows = validate_report(report)
    outside_archive: list[dict[str, Any]] = []
    outside_iso: list[dict[str, Any]] = []
    for row in rows:
        if row.get("status") != "logical_different":
            continue
        kind = row.get("kind")
        path = normalize(str(row.get("path", "")))
        if kind == "iso9660_file":
            outside_iso.append(row)
            continue
        if kind != "archive_resource":
            continue
        if (
            matcher.is_selected_resource(path)
            or matcher.is_selected_visual_resource(path)
            or matcher.is_selected_media_resource(path)
        ):
            continue
        outside_archive.append(row)

    audio_ext_counts = Counter(
        extension(str(row["path"]))
        for row in outside_archive
        if extension(str(row["path"])) in DEFERRED_AUDIO_EXTENSIONS
    )

    yamamoto_bin_groups: dict[tuple[str, str], int] = defaultdict(int)
    yamamoto_bin_total = 0
    for row in outside_archive:
        path = normalize(str(row["path"]))
        if not path.startswith("data/yamamoto/") or extension(path) != ".bin":
            continue
        yamamoto_bin_total += 1
        parent = PurePosixPath(path).parent.as_posix()
        if path.startswith("data/yamamoto/snd/sed/"):
            category = "known_battle_sound_container_deferred"
        elif path.startswith("data/yamamoto/think/"):
            category = "known_battle_think_program_data_requires_message_inventory"
        elif path == "data/yamamoto/wpn/mmo_rd15.bin":
            category = "known_weapon_model_container"
        else:
            category = "unclassified_yamamoto_bin"
        yamamoto_bin_groups[(parent, category)] += 1

    iso_extension_counts = Counter(extension(str(row["path"])) for row in outside_iso)
    non_yamamoto_extensions = Counter(
        extension(str(row["path"]))
        for row in outside_archive
        if not normalize(str(row["path"])).startswith("data/yamamoto/")
    )

    return {
        "logical_paths": len(rows),
        "logical_different": sum(row.get("status") == "logical_different" for row in rows),
        "outside_archive_resources": len(outside_archive),
        "outside_iso9660_files": len(outside_iso),
        "outside_all_manifests": len(outside_archive) + len(outside_iso),
        "deferred_audio_extensions": dict(sorted(audio_ext_counts.items())),
        "yamamoto_bin_total": yamamoto_bin_total,
        "yamamoto_bin_groups": [
            {"directory": directory + "/", "category": category, "count": count}
            for (directory, category), count in sorted(yamamoto_bin_groups.items())
        ],
        "iso9660_extensions": dict(sorted(iso_extension_counts.items())),
        "other_archive_extensions": dict(sorted(non_yamamoto_extensions.items())),
    }


def load_pinned_manifest() -> Any:
    request = urllib.request.Request(
        MANIFEST_URL,
        headers={"User-Agent": "Project-Zohar-PTBR-metadata-triage"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        source = response.read()
    blob_header = b"blob " + str(len(source)).encode("ascii") + b"\0"
    actual = hashlib.sha1(blob_header + source).hexdigest()
    if actual != MANIFEST_BLOB_SHA1:
        raise ValueError("pinned resource manifest Git blob SHA-1 mismatch")
    namespace: dict[str, Any] = {"__name__": "x1_resource_identity_audit_pinned"}
    exec(compile(source, MANIFEST_URL, "exec"), namespace)
    return type(
        "PinnedManifest",
        (),
        {
            "is_selected_resource": staticmethod(namespace["is_selected_resource"]),
            "is_selected_visual_resource": staticmethod(namespace["is_selected_visual_resource"]),
            "is_selected_media_resource": staticmethod(namespace["is_selected_media_resource"]),
        },
    )


def discover_report(root: Path) -> Path:
    if not root.is_dir():
        raise FileNotFoundError("audit root does not exist")
    candidates: list[tuple[float, Path]] = []
    for candidate in root.rglob("iso-pair-report.json"):
        try:
            data = json.loads(candidate.read_text(encoding="utf-8-sig"))
            if data.get("schema") != SCHEMA:
                continue
            summary = data.get("summary", {})
            if int(summary.get("total_logical_paths", -1)) != 9208:
                continue
            if int(summary.get("counts", {}).get("logical_different", -1)) != 1438:
                continue
            validate_report(data)
            candidates.append((candidate.stat().st_mtime, candidate))
        except (OSError, ValueError, TypeError, json.JSONDecodeError):
            continue
    if not candidates:
        raise FileNotFoundError("no valid 9,208-path ISO-pair report found under audit root")
    candidates.sort(key=lambda item: item[0], reverse=True)
    return candidates[0][1]


def print_summary(result: dict[str, Any]) -> None:
    print("=== XENOSAGA I: REFINAMENTO DOS DELTAS YAMAMOTO (SOMENTE METADADOS) ===")
    print("Fonte: somente iso-pair-report.json e o manifesto pinado; nenhuma ISO foi reaberta.")
    print("Os caminhos são usados apenas para classificar diretórios; nenhum caminho individual, hash, string de jogo ou byte de payload é exibido ou extraído.")
    print()
    print("=== VALIDACAO ===")
    print(f"LogicalPaths={result['logical_paths']}")
    print(f"LogicalDifferent={result['logical_different']}")
    print(f"OutsideArchiveResources={result['outside_archive_resources']}")
    print(f"OutsideISO9660Files={result['outside_iso9660_files']}")
    print(f"OutsideAllExistingManifests={result['outside_all_manifests']}")
    print(f"YamamotoBinDifferent={result['yamamoto_bin_total']}")
    print(f"PinnedManifestGitBlobSHA1={MANIFEST_BLOB_SHA1}")
    print("SourceReportConsistency=PASS")
    print()
    print("=== .BIN EM DATA/YAMAMOTO POR DIRETORIO REAL ===")
    print("Directory Category Different")
    for item in result["yamamoto_bin_groups"]:
        print(f"{item['directory']} {item['category']} {item['count']}")
    print()
    print("=== FAMILIAS DE AUDIO ESTACIONADAS (CONTAGEM) ===")
    for suffix in sorted(DEFERRED_AUDIO_EXTENSIONS):
        print(f"{suffix} {result['deferred_audio_extensions'].get(suffix, 0)}")
    print()
    print("=== ARQUIVOS ISO9660 FORA DOS MANIFESTOS (CONTAGEM) ===")
    for suffix, count in result["iso9660_extensions"].items():
        print(f"{suffix or '[sem extensão]'} {count}")
    print()
    print("=== OUTROS RECURSOS DE ARCHIVE FORA DOS MANIFESTOS (CONTAGEM) ===")
    for suffix, count in result["other_archive_extensions"].items():
        print(f"{suffix or '[sem extensão]'} {count}")
    print()
    print("Interpretação:")
    print("- snd/sed .bin são containers de som de batalha conhecidos e continuam estacionados; nenhum payload foi lido.")
    print("- think .bin são dados do interpretador de scripts de batalha; o código possui instrução MSG, mas cada arquivo ainda precisa de inventário de mensagens.")
    print("- wpn/mmo_rd15.bin é o container de modelo/arma reconhecido pelo conversor; isso não prova que a diferença seja tradução.")
    print("- outros diretórios Yamamoto permanecem não classificados até revisão técnica específica.")
    print("- O resultado anterior de 253 .bin não deve ser tratado como 253 recursos não-áudio.")
    print("UncoveredPathTriageGate=PASS")
    print("RESOURCE_PAYLOADS_READ=0")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, help="existing iso-pair-report.json")
    parser.add_argument("--audit-root", type=Path, default=Path(r"D:\Zohar-MediaAudit"))
    args = parser.parse_args()
    try:
        report_path = args.report if args.report else discover_report(args.audit_root)
        report = json.loads(report_path.read_text(encoding="utf-8-sig"))
        matcher = load_pinned_manifest()
        result = classify_rows(report, matcher)
        print_summary(result)
        return 0
    except Exception as exc:
        print(f"UncoveredPathTriageGate=REVIEW_REQUIRED ({type(exc).__name__})", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
