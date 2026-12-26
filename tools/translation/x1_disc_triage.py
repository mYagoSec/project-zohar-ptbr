#!/usr/bin/env python3
"""Aggregate the local Episode I metadata inventory by extension and directory.

Reads only disc-inventory.json metadata. It never opens the ISO or resource
payloads and prints no individual game-resource paths or contents.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path, PurePosixPath
from typing import Any

SCHEMA = "x1-disc-triage-v1"
SOURCE_SCHEMA = "x1-disc-inventory-v1"

PRIORITY_EXTENSIONS = {
    ".txt", ".evt", ".uml", ".bin", ".dat", ".id", ".info", ".arc",
    ".res", ".lst", ".jnt", ".fpk", ".sed", ".smd", ".pss", ".swd",
    ".vds", ".vdm", ".new", ".rpl", "[no extension]",
}

def normalize_path(path: str) -> str:
    return str(path).replace("\\", "/").lstrip("/").casefold()

def path_extension(path: str) -> str:
    suffix = PurePosixPath(normalize_path(path)).suffix
    return suffix if suffix else "[no extension]"

def directory_group(path: str) -> str:
    parts = normalize_path(path).split("/")
    return "/".join(parts[:2]) if len(parts) > 1 else "[root]"

def semantic_hint(path: str, extension: str) -> str:
    normalized = normalize_path(path)
    if extension == ".txt" and normalized.startswith("data/scene/"):
        return "scene_resource_script"
    if extension == ".txt" and normalized.startswith("data/umn/event"):
        return "terminal_guide_text"
    if extension == ".uml":
        return "terminal_page_text_and_embedded_images"
    if extension == ".evt":
        return "event_or_system_script_volume"
    if extension == ".jnt":
        return "skeleton_joint_hierarchy"
    if extension == ".fpk":
        return "character_motion_animation_pack"
    if extension == ".sed":
        return "sound_effect_sequence"
    if extension == ".smd":
        return "music_sequence"
    if extension == ".id" and normalized.startswith("data/map/"):
        return "map_collision_and_layout"
    if extension == ".pss":
        return "mpeg2_program_stream"
    if extension == ".bin":
        if normalized.startswith("data/yamamoto/snd/sed/"):
            return "battle_sound_container"
        if normalized.startswith("data/yamamoto/map/"):
            return "battle_map_visual_container"
        if normalized.startswith("data/carddata/"):
            return "card_visual_container"
        return "binary_data_or_container_requires_path_review"
    if extension == ".arc":
        if normalized.startswith("data/mtnpack/"):
            return "motion_resource_archive"
        return "script_or_resource_file_archive"
    if extension in (".id", ".info", ".r2d"):
        return "unidentified_format_requires_signature_review"
    return "other_or_already_known_resource_family"

def _bucket() -> dict[str, Any]:
    return {
        "total": 0,
        "covered": 0,
        "uncovered": 0,
        "families": Counter(),
    }

def _ranked(mapping: dict[str, Any]) -> list[tuple[str, dict[str, Any]]]:
    return sorted(
        mapping.items(),
        key=lambda item: (-item[1]["uncovered"], -item[1]["total"], item[0]),
    )

def build_summary(inventory: dict[str, Any]) -> dict[str, Any]:
    if inventory.get("schema") != SOURCE_SCHEMA:
        raise ValueError("Unsupported source inventory schema.")
    archive = inventory.get("archive_tocs")
    if not isinstance(archive, dict) or not isinstance(archive.get("entries"), list):
        raise ValueError("The source inventory has no archive TOC entry list.")

    entries = archive["entries"]
    by_extension: dict[str, dict[str, Any]] = defaultdict(_bucket)
    by_directory: dict[str, dict[str, Any]] = defaultdict(_bucket)
    by_family: dict[str, dict[str, Any]] = defaultdict(_bucket)
    by_hint: dict[str, dict[str, Any]] = defaultdict(_bucket)
    by_directory_extension: dict[tuple[str, str], dict[str, Any]] = defaultdict(_bucket)
    by_parent_extension: dict[tuple[str, str], dict[str, Any]] = defaultdict(_bucket)
    scope_counts: Counter[str] = Counter()
    covered_total = 0

    for index, item in enumerate(entries):
        if not isinstance(item, dict) or not isinstance(item.get("path"), str):
            raise ValueError("Invalid archive entry at index " + str(index))
        path = normalize_path(item["path"])
        extension = path_extension(path)
        directory = directory_group(path)
        parent_directory = str(PurePosixPath(path).parent)
        family = str(item.get("format_family", "unclassified"))
        scopes_value = item.get("audit_scopes", [])
        if not isinstance(scopes_value, list):
            raise ValueError("Invalid audit_scopes at archive entry " + str(index))
        scopes = sorted({str(scope) for scope in scopes_value})
        covered = bool(scopes)
        hint = semantic_hint(path, extension)

        if covered:
            covered_total += 1
        for scope in scopes:
            scope_counts[scope] += 1

        for mapping, key in (
            (by_extension, extension),
            (by_directory, directory),
            (by_family, family),
            (by_hint, hint),
            (by_directory_extension, (directory, extension)),
            (by_parent_extension, (parent_directory, extension)),
        ):
            bucket = mapping[key]
            bucket["total"] += 1
            bucket["covered" if covered else "uncovered"] += 1
            bucket["families"][family] += 1

    return {
        "schema": SCHEMA,
        "total_entries": len(entries),
        "covered_entries": covered_total,
        "uncovered_entries": len(entries) - covered_total,
        "scope_counts": dict(scope_counts),
        "by_extension": dict(by_extension),
        "by_directory": dict(by_directory),
        "by_family": dict(by_family),
        "by_hint": dict(by_hint),
        "by_directory_extension": dict(by_directory_extension),
        "by_parent_extension": dict(by_parent_extension),
    }

def _format_bucket(name: str, bucket: dict[str, Any]) -> str:
    families = bucket["families"]
    family_text = ",".join(
        f"{key}:{value}" for key, value in sorted(
            families.items(), key=lambda item: (-item[1], item[0])
        )[:4]
    )
    return (
        f"{name}: total={bucket['total']} covered={bucket['covered']} "
        f"uncovered={bucket['uncovered']} families={family_text or '-'}"
    )

def render_report(summary: dict[str, Any]) -> str:
    lines = [
        "XENOSAGA EPISODE I — TRIAGEM AGREGADA DO INVENTÁRIO",
        "Fonte: somente metadados de disc-inventory.json; nenhum payload foi aberto.",
        "Nenhum caminho individual ou conteúdo dos recursos é impresso.",
        f"TRIAGE_SCHEMA={SCHEMA}",
        f"ARCHIVE_ENTRIES total={summary['total_entries']} covered={summary['covered_entries']} "
        f"uncovered={summary['uncovered_entries']}",
        "COVERAGE_SCOPES " + " ".join(
            f"{key}={value}" for key, value in sorted(summary["scope_counts"].items())
        ),
        "",
        "BY_EXTENSION (mais recursos fora dos manifestos primeiro)",
    ]
    for name, bucket in _ranked(summary["by_extension"]):
        lines.append("  " + _format_bucket(name, bucket))

    lines.extend(["", "UNCLASSIFIED_BY_EXTENSION"])
    for name, bucket in _ranked(summary["by_extension"]):
        families = bucket["families"]
        if "unclassified" in families:
            lines.append(
                "  " + _format_bucket(name, {
                    "total": families["unclassified"],
                    "covered": 0,
                    "uncovered": families["unclassified"],
                    "families": {"unclassified": families["unclassified"]},
                })
            )

    lines.extend(["", "BY_DIRECTORY (primeiros dois componentes do caminho)"])
    for name, bucket in _ranked(summary["by_directory"])[:40]:
        lines.append("  " + _format_bucket(name, bucket))

    lines.extend(["", "PRIORITY_DIRECTORY_EXTENSION (texto/dados, containers e formatos antes sem classe)"])
    pairs = []
    for (directory, extension), bucket in summary["by_directory_extension"].items():
        if extension in PRIORITY_EXTENSIONS:
            pairs.append((directory + " " + extension, bucket))
    for name, bucket in sorted(
        pairs, key=lambda item: (-item[1]["uncovered"], -item[1]["total"], item[0])
    )[:120]:
        lines.append("  " + _format_bucket(name, bucket))

    lines.extend(["", "BY_PARENT_DIRECTORY_AND_EXTENSION (pasta-pai completa; mostra subpastas sem nomes de arquivos)"])
    parent_pairs = [
        (directory + " " + extension, bucket)
        for (directory, extension), bucket in summary["by_parent_extension"].items()
        if extension in PRIORITY_EXTENSIONS
    ]
    for name, bucket in sorted(
        parent_pairs, key=lambda item: (-item[1]["uncovered"], -item[1]["total"], item[0])
    )[:200]:
        lines.append("  " + _format_bucket(name, bucket))

    lines.extend(["", "SEMANTIC_HINTS (heurísticas baseadas em caminhos e leitores já documentados)"])
    for name, bucket in _ranked(summary["by_hint"]):
        lines.append("  " + _format_bucket(name, bucket))

    lines.extend([
        "",
        "INTERPRETATION",
        "- Covered means matched by at least one current selective manifest, not proof of in-game correctness.",
        "- Uncovered means outside those selective manifests, not evidence of missing localization.",
        "- An unclassified family label is an extension-catalog gap; a path-aware hint may still identify the resource role.",
        "- .bin is path-dependent: scene/game data, battle sound containers, battle-map visuals and card visuals differ.",
        "- .jnt/.fpk are model skeleton/motion assets; .sed/.smd are sound/music sequences, not dialogue tables.",
        "- Scene .txt files are resource-loading scripts; data/umn/event*.txt are terminal guide text.",
    ])
    return "\n".join(lines) + "\n"

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True, type=Path, help="Local disc-inventory.json")
    parser.add_argument("--output", type=Path, help="New local TXT report path")
    args = parser.parse_args(argv)

    try:
        if not args.manifest.is_file():
            raise FileNotFoundError("Metadata inventory JSON not found.")
        inventory = json.loads(args.manifest.read_text(encoding="utf-8"))
        summary = build_summary(inventory)
        report = render_report(summary)
        if args.output is not None:
            output = args.output.expanduser().resolve()
            if output.exists():
                raise FileExistsError("Output report already exists; choose a new path.")
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_text(report, encoding="utf-8")
        print(report, end="")
        print("RESOURCE_PAYLOADS_READ=0")
        return 0
    except Exception as exc:
        print("TRIAGE_ERROR: " + str(exc), file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
