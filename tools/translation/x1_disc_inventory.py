#!/usr/bin/env python3
"""Metadata-only inventory of every Episode I ISO9660 and archive-TOC resource.

The scan reads ISO filesystem directories and archive TOCs, not resource payloads.
It writes a local JSON manifest and a count-only text summary. It never extracts,
prints, uploads, or stores game text, images, audio, video, or other resource bytes.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path, PurePosixPath
from typing import Any

SCHEMA = "x1-disc-inventory-v1"
SECTOR_SIZE = 2048
MPEG_PACK = b"\x00\x00\x01\xba"
MPEG_SYSTEM = b"\x00\x00\x01\xbb"

FORMAT_FAMILIES = {
    ".evt": "script_or_event_volume",
    ".a": "scene_or_asset_archive",
    ".uml": "terminal_page_container",
    ".txt": "text_or_guide_file",
    ".lst": "index_or_catalog_file",
    ".bin": "binary_data_or_container",
    ".dat": "binary_data_table_or_container",
    ".res": "fixed_resource_container",
    ".xtx": "texture_set",
    ".tex": "font_or_texture",
    ".lex": "model",
    ".esd": "effect",
    ".esp": "effect_container",
    ".bxx": "shooting_game_picture_or_model",
    ".npr": "shooting_game_picture_data",
    ".rbg": "shooting_game_background_container",
    ".jpg": "standalone_image",
    ".jpeg": "standalone_image",
    ".ipu": "video_stream",
    ".pss": "video_stream",
    ".cap": "optional_movie_caption_sidecar",
    ".vag": "audio_stream",
    ".vds": "voice_stream",
    ".vdm": "voice_bank",
    ".swd": "sound_bank",
    ".sbh": "sound_bank_header",
    ".sbd": "sound_bank_data",
    ".adx": "audio_stream",
    ".xa": "audio_stream",
    ".irx": "console_runtime_module",
    ".elf": "executable",
    ".cnf": "disc_boot_configuration",
}

def normalize_path(path: str) -> str:
    return str(path).replace("\\", "/").lstrip("/").casefold()

def path_extension(path: str) -> str:
    name = PurePosixPath(normalize_path(path)).name
    suffix = PurePosixPath(name).suffix
    return suffix if suffix else "[no extension]"

def format_family(path: str, is_directory: bool = False) -> str:
    if is_directory:
        return "directory"
    normalized = normalize_path(path)
    suffix = path_extension(normalized)
    if normalized in ("data/system.evt", "data/base.evt"):
        return "system_script_volume"
    if normalized.startswith("data/scene/") and suffix == ".evt":
        return "scene_script_volume"
    if normalized.startswith("data/umn/") and suffix == ".uml":
        return "terminal_page_container"
    return FORMAT_FAMILIES.get(suffix, "unclassified")

def audit_scopes(path: str) -> list[str]:
    # Reuse the exact, reviewed manifests already used by the source-identity audits.
    from x1_resource_identity_audit import (
        is_selected_media_resource,
        is_selected_resource,
        is_selected_visual_resource,
    )
    selected = []
    if is_selected_resource(path):
        selected.append("text_data_identity")
    if is_selected_visual_resource(path):
        selected.append("visual_identity")
    if is_selected_media_resource(path):
        selected.append("movie_media_identity")
    return selected

def filesystem_record(item: Any) -> dict[str, Any]:
    path = str(item.path).replace("\\", "/")
    is_dir = bool(getattr(item, "is_dir", False))
    size = int(getattr(item, "size", 0))
    return {
        "path": path,
        "is_directory": is_dir,
        "lba": int(getattr(item, "lba", 0)),
        "size_bytes": size,
        "extension": path_extension(path) if not is_dir else "[directory]",
        "format_family": format_family(path, is_dir),
    }

def archive_record(chain: int, entry: Any) -> dict[str, Any]:
    from x1_resource_identity_audit import iso_entry_game_path
    path = iso_entry_game_path(str(entry.path))
    packed_flag = bool(getattr(entry, "compressed", False))
    usize = getattr(entry, "usize", None)
    return {
        "path": path,
        "chain": int(chain),
        "chain_byte_offset": int(getattr(entry, "byte_offset", 0)),
        "stored_size_bytes": int(entry.size),
        # A TOC packed flag is only a hint; the retail runtime checks the ARX header.
        "toc_uncompressed_size_bytes": None if usize is None else int(usize),
        "toc_packed_flag": packed_flag,
        "extension": path_extension(path),
        "format_family": format_family(path),
        "audit_scopes": audit_scopes(path),
    }

def _group_counts(records: list[dict[str, Any]], key: str, size_key: str) -> list[dict[str, Any]]:
    counts: dict[str, dict[str, int]] = defaultdict(lambda: {"files": 0, "bytes": 0})
    for item in records:
        value = str(item.get(key, "[unknown]"))
        counts[value]["files"] += 1
        counts[value]["bytes"] += int(item.get(size_key, 0))
    return [
        {"name": name, **counts[name]}
        for name in sorted(counts, key=lambda name: (-counts[name]["files"], name))
    ]

def duplicate_paths(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    seen: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for item in records:
        seen[normalize_path(item["path"])].append(item)
    duplicates = []
    for normalized, items in sorted(seen.items()):
        if len(items) > 1:
            duplicates.append({
                "normalized_path": normalized,
                "occurrences": len(items),
                "chains": sorted(int(item.get("chain", -1)) for item in items),
            })
    return duplicates

def scan_layer1_movies(mm: Any, volume_end: int, image_size: int) -> dict[str, Any]:
    """Find sector-aligned layer-1 MPEG-2 starts; record metadata only, never stream bytes."""
    tail_bytes = max(0, image_size - volume_end)
    result = {
        "scan_performed": False,
        "tail_bytes": tail_bytes,
        "tail_sectors": tail_bytes // SECTOR_SIZE,
        "streams": [],
    }
    if tail_bytes <= 0:
        result["scan_performed"] = True
        result["scan_note"] = "No bytes follow the ISO9660 volume."
        return result

    result["scan_performed"] = True
    search_from = max(0, volume_end - 1024 * 1024)
    first = mm.find(MPEG_PACK, search_from)
    if first < 0:
        result["scan_note"] = "No MPEG-2 pack signature found near the layer boundary."
        return result

    starts: list[int] = []
    pos = (first // SECTOR_SIZE) * SECTOR_SIZE
    while pos + 18 <= image_size:
        if mm[pos:pos + 4] == MPEG_PACK and mm[pos + 14:pos + 18] == MPEG_SYSTEM:
            stamp = mm[pos + 4:pos + 10]
            if len(stamp) == 6:
                base = (
                    ((stamp[0] >> 3) & 7) << 30
                    | (stamp[0] & 3) << 28
                    | stamp[1] << 20
                    | (stamp[2] >> 3) << 15
                    | (stamp[2] & 3) << 13
                    | stamp[3] << 5
                    | stamp[4] >> 3
                )
                if base < 90000:
                    starts.append(pos)
        pos += SECTOR_SIZE

    streams = []
    for index, start in enumerate(starts, start=1):
        end = starts[index] if index < len(starts) else image_size
        streams.append({
            "index": index,
            "start_byte": start,
            "start_lba": start // SECTOR_SIZE,
            "size_bytes": end - start,
        })
    result["streams"] = streams
    result["stream_count"] = len(streams)
    result["scan_note"] = "Layer-1 MPEG-2 stream boundaries only; no stream data was extracted."
    return result

def build_inventory(iso: Any, chains_module: Any, toc_module: Any) -> dict[str, Any]:
    fs_files = getattr(iso, "files", None)
    if not isinstance(fs_files, dict):
        raise ValueError("iso9660.IsoImage.files is unavailable; incompatible extractor version.")

    filesystem = [filesystem_record(item) for item in fs_files.values()]
    filesystem.sort(key=lambda item: normalize_path(item["path"]))
    filesystem_files = [item for item in filesystem if not item["is_directory"]]
    filesystem_dirs = [item for item in filesystem if item["is_directory"]]

    archive_entries = []
    chain_counts: dict[int, int] = {}
    for chain in chains_module.available_chains(iso):
        reader = chains_module.ChainReader(iso, chain)
        entries = toc_module.parse_toc(
            reader.toc_bytes(),
            chains_module.CHAINS[chain][0],
        )
        chain_counts[int(chain)] = len(entries)
        for entry in entries:
            archive_entries.append(archive_record(chain, entry))
    archive_entries.sort(key=lambda item: (normalize_path(item["path"]), item["chain"]))

    archive_duplicates = duplicate_paths(archive_entries)
    extension_summary = _group_counts(archive_entries, "extension", "stored_size_bytes")
    family_summary = _group_counts(archive_entries, "format_family", "stored_size_bytes")
    directory_records = []
    for item in archive_entries:
        parts = normalize_path(item["path"]).split("/")
        directory = "/".join(parts[:2]) if len(parts) > 1 else "[root]"
        directory_records.append({
            "directory": directory,
            "stored_size_bytes": item["stored_size_bytes"],
        })
    directory_summary = _group_counts(directory_records, "directory", "stored_size_bytes")

    scope_counts = Counter()
    packed_count = 0
    total_stored = 0
    for item in archive_entries:
        total_stored += item["stored_size_bytes"]
        packed_count += bool(item["toc_packed_flag"])
        scope_counts.update(item["audit_scopes"])

    volume_end = int(getattr(iso, "volume_end", int(getattr(iso, "volume_sectors")) * SECTOR_SIZE))
    image_size = int(getattr(iso, "image_size", len(iso.mm)))
    if volume_end > image_size:
        raise ValueError("ISO9660 volume end is beyond the image size.")
    layer1 = scan_layer1_movies(iso.mm, volume_end, image_size)

    fs_extension_summary = _group_counts(
        [item for item in filesystem_files],
        "extension",
        "size_bytes",
    )

    return {
        "schema": SCHEMA,
        "scan_mode": "metadata_only_no_resource_payload_reads",
        "disc": {
            "image_size_bytes": image_size,
            "iso9660_volume_end_bytes": volume_end,
            "bytes_after_iso9660_volume": image_size - volume_end,
            "iso9660_volume_sectors": int(getattr(iso, "volume_sectors", volume_end // SECTOR_SIZE)),
        },
        "iso9660_filesystem": {
            "entries": filesystem,
            "entry_count": len(filesystem),
            "file_count": len(filesystem_files),
            "directory_count": len(filesystem_dirs),
            "total_file_bytes": sum(item["size_bytes"] for item in filesystem_files),
            "extensions": fs_extension_summary,
        },
        "archive_tocs": {
            "chain_count": len(chain_counts),
            "chain_file_counts": [
                {"chain": chain, "files": chain_counts[chain]}
                for chain in sorted(chain_counts)
            ],
            "entries": archive_entries,
            "entry_count": len(archive_entries),
            "duplicate_paths": archive_duplicates,
            "duplicate_path_count": len(archive_duplicates),
            "stored_bytes_total": total_stored,
            "toc_packed_flag_count": packed_count,
            "extensions": extension_summary,
            "format_families": family_summary,
            "top_data_directories": directory_summary[:40],
            "selected_identity_coverage": {
                "text_data_identity": scope_counts["text_data_identity"],
                "visual_identity": scope_counts["visual_identity"],
                "movie_media_identity": scope_counts["movie_media_identity"],
                "covered_by_at_least_one_existing_manifest": sum(
                    1 for item in archive_entries if item["audit_scopes"]
                ),
                "not_in_current_selective_manifests": sum(
                    1 for item in archive_entries if not item["audit_scopes"]
                ),
            },
        },
        "layer1_video_scan": layer1,
        "notes": [
            "This is a whole-disc metadata inventory, not a full extraction.",
            "ISO9660 directory entries and all archive-chain TOC entries are listed.",
            "Layer-1 MPEG-2 stream boundaries are scanned and counted; video payloads are not read or extracted.",
            "File extensions and existing audit-manifest matches are triage labels, not proof of a file's semantic contents or translation status.",
            "The TOC packed flag is recorded as-is; the game checks the ARX header before deciding whether to expand a payload.",
            "No text values, image/audio/video bytes, or other resource payloads are included.",
        ],
    }

def render_summary(inventory: dict[str, Any], manifest_path: Path) -> str:
    disc = inventory["disc"]
    fs = inventory["iso9660_filesystem"]
    arc = inventory["archive_tocs"]
    layer1 = inventory["layer1_video_scan"]
    coverage = arc["selected_identity_coverage"]

    lines = [
        "XENOSAGA EPISODE I — INVENTÁRIO GLOBAL DA ISO (METADADOS)",
        "Escopo: ISO9660 + todos os TOCs dos arquivos de dados + varredura de início de vídeos da camada 1.",
        "Nenhum conteúdo de arquivo foi extraído ou impresso.",
        "",
        f"Tamanho da imagem: {disc['image_size_bytes']:,} bytes",
        f"Volume ISO9660: {disc['iso9660_volume_sectors']:,} setores / {disc['iso9660_volume_end_bytes']:,} bytes",
        f"Dados fora do volume ISO9660: {disc['bytes_after_iso9660_volume']:,} bytes",
        "",
        "SISTEMA DE ARQUIVOS ISO9660",
        f"Entradas: {fs['entry_count']:,} | arquivos: {fs['file_count']:,} | diretórios: {fs['directory_count']:,}",
        f"Bytes dos arquivos ISO9660: {fs['total_file_bytes']:,}",
        "",
        "TOCs DOS ARQUIVOS DE DADOS DO JOGO",
        f"Chains: {arc['chain_count']} | entradas: {arc['entry_count']:,} | tamanho armazenado total: {arc['stored_bytes_total']:,} bytes",
        f"Entradas com flag packed no TOC: {arc['toc_packed_flag_count']:,}",
        f"Caminhos duplicados entre TOCs: {arc['duplicate_path_count']}",
        "Entradas por chain: " + ", ".join(
            f"chain {item['chain']}={item['files']:,}" for item in arc["chain_file_counts"]
        ),
        "",
        "COBERTURA DOS MANIFESTOS DE AUDITORIA EXISTENTES",
        f"Texto/dados: {coverage['text_data_identity']:,}",
        f"Visual: {coverage['visual_identity']:,}",
        f"Filmes/mídia: {coverage['movie_media_identity']:,}",
        f"Com ao menos uma cobertura: {coverage['covered_by_at_least_one_existing_manifest']:,}",
        f"Fora dos manifestos seletivos atuais: {coverage['not_in_current_selective_manifests']:,}",
        "",
        "FORMATOS MAIS NUMEROSOS (EXTENSÃO)",
    ]
    for item in arc["extensions"][:30]:
        lines.append(
            f"  {item['name']}: {item['files']:,} arquivos / {item['bytes']:,} bytes"
        )
    lines.extend(["", "FAMÍLIAS DE FORMATO (CLASSIFICAÇÃO PRELIMINAR)"])
    for item in arc["format_families"]:
        lines.append(f"  {item['name']}: {item['files']:,} arquivos")
    lines.extend(["", "DIRETÓRIOS DE DADOS MAIS POPULOSOS"])
    for item in arc["top_data_directories"][:20]:
        lines.append(f"  {item['name']}: {item['files']:,} arquivos / {item['bytes']:,} bytes")
    lines.extend([
        "",
        "VÍDEOS NA CAMADA 1 (FORA DO SISTEMA DE ARQUIVOS ISO9660)",
        f"Varredura executada: {'sim' if layer1['scan_performed'] else 'não'}",
        f"Streams MPEG-2 reconhecidos: {layer1.get('stream_count', 0):,}",
        f"Bytes da camada não indexada: {layer1['tail_bytes']:,}",
        "",
        "ARQUIVOS LOCAIS",
        f"Manifesto completo de metadados: {manifest_path}",
        "O manifesto contém caminhos e metadados numéricos. Mantenha-o no PC; não o publique.",
    ])
    return "\n".join(lines) + "\n"

def _within(path: Path, parent: Path) -> bool:
    try:
        path.resolve().relative_to(parent.resolve())
        return True
    except ValueError:
        return False

def run(iso_path: Path, extractor_root: Path, output_dir: Path) -> int:
    if not iso_path.is_file():
        raise FileNotFoundError(f"ISO not found: {iso_path}")
    if not extractor_root.is_dir():
        raise FileNotFoundError(f"Extractor root not found: {extractor_root}")
    for module in ("iso9660.py", "chains.py", "toc.py"):
        if not (extractor_root / module).is_file():
            raise FileNotFoundError(f"Required extractor module not found: {extractor_root / module}")

    output_dir = output_dir.expanduser().resolve()
    if output_dir.exists():
        raise FileExistsError(f"Output directory already exists; choose a new folder: {output_dir}")
    if _within(output_dir, extractor_root):
        raise ValueError("Output directory must be outside the extractor source folder.")
    if _within(output_dir, iso_path.parent) and output_dir == iso_path.parent.resolve():
        raise ValueError("Output directory cannot be the ISO's containing directory.")
    output_dir.mkdir(parents=True)

    sys.path.insert(0, str(extractor_root))
    from iso9660 import IsoImage
    from chains import CHAINS, ChainReader, available_chains
    import toc
    from x1_resource_identity_audit import install_local_filler_recognition

    install_local_filler_recognition(toc)
    iso = IsoImage(str(iso_path))
    try:
        inventory = build_inventory(
            iso,
            type("ChainsModule", (), {
                "CHAINS": CHAINS,
                "ChainReader": ChainReader,
                "available_chains": staticmethod(available_chains),
            }),
            toc,
        )
    finally:
        iso.close()

    manifest_path = output_dir / "disc-inventory.json"
    summary_path = output_dir / "disc-inventory-summary.txt"
    manifest_path.write_text(
        json.dumps(inventory, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    summary_path.write_text(
        render_summary(inventory, manifest_path),
        encoding="utf-8",
    )

    arc = inventory["archive_tocs"]
    fs = inventory["iso9660_filesystem"]
    layer1 = inventory["layer1_video_scan"]
    coverage = arc["selected_identity_coverage"]
    print(f"INVENTORY_SCHEMA={SCHEMA}")
    print(f"ISO9660 entries={fs['entry_count']} files={fs['file_count']} directories={fs['directory_count']}")
    print(f"ARCHIVE_TOC chains={arc['chain_count']} entries={arc['entry_count']} duplicate_paths={arc['duplicate_path_count']}")
    print(f"LAYER1_MPEG2 streams={layer1.get('stream_count', 0)} tail_bytes={layer1['tail_bytes']}")
    print(
        "AUDIT_MANIFEST_COVERAGE "
        f"text_data={coverage['text_data_identity']} "
        f"visual={coverage['visual_identity']} "
        f"media={coverage['movie_media_identity']} "
        f"covered={coverage['covered_by_at_least_one_existing_manifest']} "
        f"not_covered={coverage['not_in_current_selective_manifests']}"
    )
    print(f"MANIFEST_JSON={manifest_path}")
    print(f"SUMMARY_TXT={summary_path}")
    print("RESOURCE_PAYLOADS_READ=0")
    return 0

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--iso", required=True, type=Path, help="Local translated Episode I ISO")
    parser.add_argument("--extractor-root", required=True, type=Path, help="Folder containing iso9660.py, chains.py and toc.py")
    parser.add_argument("--output-dir", required=True, type=Path, help="New local folder for metadata-only reports")
    args = parser.parse_args(argv)
    try:
        return run(args.iso, args.extractor_root, args.output_dir)
    except Exception as exc:
        print(f"INVENTORY_ERROR: {exc}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
