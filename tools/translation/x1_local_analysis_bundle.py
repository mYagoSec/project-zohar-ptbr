#!/usr/bin/env python3
"""Build local-only analysis ZIPs from every logically changed Xenosaga Episode I resource.

The ISO files and extracted payloads never leave the user's computer.  Only
logical differences from an existing x1_iso_pair_audit report are exported.
Known audio-only containers are deferred; video, text, executable, visual and
other changed resources are retained.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import shutil
import zipfile
from pathlib import Path
from typing import Any

AUDIT_SCHEMA = "zohar-x1-iso-pair-audit-v1"
BUNDLE_SCHEMA = "zohar-x1-local-analysis-bundle-v1"
CHANGED_STATUSES = {"logical_different", "only_original", "only_translated"}
AUDIO_ONLY_EXTENSIONS = {
    ".swd", ".vds", ".vdm", ".sed", ".adx", ".aix", ".hca",
    ".at3", ".vag", ".wav", ".ogg", ".mp3",
}
AUDIO_ONLY_PREFIXES = ("data/yamamoto/snd/sed/",)
DEFAULT_PART_BYTES = 350 * 1024 * 1024


def normalize_path(value: str) -> str:
    return value.replace("\\", "/").strip("/").casefold()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def side_metadata(row: dict[str, Any], side: str) -> tuple[int, str] | None:
    size = row.get(f"{side}_logical_size")
    digest = row.get(f"{side}_logical_sha256")
    if size is None and digest is None:
        return None
    if not isinstance(size, int) or size < 0 or not isinstance(digest, str) or len(digest) != 64:
        raise ValueError(f"Metadados incompletos/inválidos para {side}: {row.get('path')}")
    return size, digest


def is_audio_only(path: str) -> bool:
    normalized = normalize_path(path)
    if any(normalized.startswith(prefix) for prefix in AUDIO_ONLY_PREFIXES):
        return True
    return Path(normalized).suffix.casefold() in AUDIO_ONLY_EXTENSIONS


def select_changed_rows(report: dict[str, Any]) -> tuple[list[dict[str, Any]], list[dict[str, str]]]:
    if report.get("schema") != AUDIT_SCHEMA:
        raise ValueError("O JSON informado não é um relatório x1_iso_pair_audit compatível.")
    resources = report.get("resources")
    if not isinstance(resources, list):
        raise ValueError("O relatório não contém a lista 'resources'.")

    selected: list[dict[str, Any]] = []
    deferred_audio: list[dict[str, str]] = []
    seen: set[str] = set()
    for row in resources:
        if not isinstance(row, dict):
            raise ValueError("Linha inválida na lista de recursos.")
        path = row.get("path")
        status = row.get("status")
        if not isinstance(path, str) or not path:
            raise ValueError("Recurso sem caminho válido.")
        key = normalize_path(path)
        if key in seen:
            raise ValueError(f"Caminho lógico duplicado no relatório: {path}")
        seen.add(key)

        if status == "read_error":
            raise ValueError(f"O relatório contém erro de leitura em {path}; não vou exportar dados incompletos.")
        if status == "logical_identical":
            continue
        if status not in CHANGED_STATUSES:
            raise ValueError(f"Status inesperado no relatório para {path}: {status!r}")
        if row.get("kind") not in {"archive_resource", "iso9660_file"}:
            raise ValueError(f"Tipo de recurso inesperado em {path}: {row.get('kind')!r}")

        original = side_metadata(row, "original")
        translated = side_metadata(row, "translated")
        if original is None and translated is None:
            raise ValueError(f"Recurso alterado sem payload em nenhum dos lados: {path}")
        if is_audio_only(path):
            deferred_audio.append({"path": path, "reason": "formato/contêiner de áudio puro"})
            continue
        selected.append(row)

    return selected, deferred_audio


def plan_volumes(rows: list[dict[str, Any]], max_part_bytes: int = DEFAULT_PART_BYTES) -> list[list[dict[str, Any]]]:
    if max_part_bytes < 1024 * 1024:
        raise ValueError("O limite por parte precisa ser de pelo menos 1 MiB.")
    volumes: list[list[dict[str, Any]]] = []
    current: list[dict[str, Any]] = []
    current_bytes = 0
    for row in rows:
        size = sum((side_metadata(row, side) or (0, ""))[0] for side in ("original", "translated"))
        if current and current_bytes + size > max_part_bytes:
            volumes.append(current)
            current = []
            current_bytes = 0
        current.append(row)
        current_bytes += size
    if current:
        volumes.append(current)
    return volumes


def verify_payload(data: bytes, row: dict[str, Any], side: str) -> None:
    expected = side_metadata(row, side)
    if expected is None:
        raise ValueError(f"O relatório não espera payload {side} para {row.get('path')}.")
    expected_size, expected_sha = expected
    actual_size = len(data)
    actual_sha = sha256_bytes(data)
    if actual_size != expected_size or actual_sha != expected_sha:
        raise ValueError(
            f"Integridade divergente em {side}/{row.get('path')}: "
            f"esperado {expected_size} bytes/{expected_sha}, "
            f"obtido {actual_size} bytes/{actual_sha}"
        )


def _load_extractor_modules(extractor_root: Path):
    if not extractor_root.is_dir():
        raise FileNotFoundError(f"Extractor não encontrado: {extractor_root}")
    script_dir = Path(__file__).resolve().parent
    sys.path.insert(0, str(script_dir))
    sys.path.insert(0, str(extractor_root.resolve()))
    try:
        from iso9660 import IsoImage
        import chains
        import toc
        import arx
        import x1_resource_identity_audit as identity_audit
    except Exception as exc:
        raise RuntimeError(f"Não foi possível carregar o extractor e os helpers: {exc}") from exc
    identity_audit.install_local_filler_recognition(toc)
    return IsoImage, chains, toc, arx, identity_audit


def _build_side_indexes(iso: Any, chains_module: Any, toc_module: Any):
    archive: dict[str, tuple[Any, Any]] = {}
    readers: dict[int, Any] = {}
    chain_names = {name for group in chains_module.CHAINS.values() for name in group}

    for chain in chains_module.available_chains(iso):
        reader = chains_module.ChainReader(iso, chain)
        readers[chain] = reader
        entries = toc_module.parse_toc(reader.toc_bytes(), chains_module.CHAINS[chain][0])
        for entry in entries:
            key = normalize_path("data/" + entry.path)
            if key in archive:
                raise ValueError(f"Caminho duplicado na TOC: {key}")
            archive[key] = (reader, entry)

    iso9660: dict[str, str] = {}
    for name, item in iso.files.items():
        if item.is_dir or name in chain_names:
            continue
        key = "iso9660/" + normalize_path(name)
        if key in iso9660:
            raise ValueError(f"Caminho ISO9660 duplicado: {key}")
        iso9660[key] = name
    return archive, iso9660


def _read_resource(
    row: dict[str, Any],
    side: str,
    iso: Any,
    archive_index: dict[str, tuple[Any, Any]],
    iso9660_index: dict[str, str],
    arx_module: Any,
    identity_audit: Any,
) -> bytes:
    path = normalize_path(row["path"])
    if row["kind"] == "archive_resource":
        pair = archive_index.get(path)
        if pair is None:
            raise KeyError(f"Recurso ausente na TOC {side}: {path}")
        reader, entry = pair
        payload = identity_audit._read_source_entry(reader, entry, arx_module)
    elif row["kind"] == "iso9660_file":
        name = iso9660_index.get(path)
        if name is None:
            raise KeyError(f"Arquivo ausente no ISO9660 {side}: {path}")
        payload = iso.read_file(name)
    else:
        raise ValueError(f"Tipo não suportado: {row['kind']}")
    verify_payload(payload, row, side)
    return payload


def _safe_archive_name(path: str) -> str:
    normalized = normalize_path(path)
    parts = normalized.split("/")
    if not normalized or any(part in {"", ".", ".."} for part in parts) or ":" in normalized:
        raise ValueError(f"Caminho inseguro para ZIP: {path!r}")
    return normalized


def _write_volume(
    out_path: Path,
    rows: list[dict[str, Any]],
    volume_index: int,
    volume_count: int,
    source_info: dict[str, str],
    original_iso: Any,
    translated_iso: Any,
    original_indexes: tuple[dict, dict],
    translated_indexes: tuple[dict, dict],
    arx_module: Any,
    identity_audit: Any,
) -> dict[str, Any]:
    included: list[dict[str, Any]] = []
    counts: dict[str, int] = {}
    original_archive, original_iso9660 = original_indexes
    translated_archive, translated_iso9660 = translated_indexes

    with zipfile.ZipFile(
        out_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=1, allowZip64=True
    ) as archive:
        for row in rows:
            path = _safe_archive_name(row["path"])
            record: dict[str, Any] = {
                "path": path,
                "kind": row["kind"],
                "status": row["status"],
                "sides": {},
            }
            for side, iso, indexes in (
                ("original", original_iso, original_indexes),
                ("translated", translated_iso, translated_indexes),
            ):
                expected = side_metadata(row, side)
                if expected is None:
                    continue
                archive_index, iso9660_index = indexes
                payload = _read_resource(
                    row, side, iso, archive_index, iso9660_index, arx_module, identity_audit
                )
                archive.writestr(f"{side}/{path}", payload)
                record["sides"][side] = {
                    "size": len(payload),
                    "sha256": sha256_bytes(payload),
                }
            included.append(record)
            counts[row["status"]] = counts.get(row["status"], 0) + 1

        manifest = {
            "schema": BUNDLE_SCHEMA,
            "volume": volume_index,
            "volume_count": volume_count,
            "original_iso": source_info["original_iso"],
            "translated_iso": source_info["translated_iso"],
            "resources_in_this_volume": len(included),
            "resources_by_status": counts,
            "deferred_audio_resources_are_not_included": True,
            "files": included,
            "notes": [
                "Conteúdo extraído localmente de ISOs fornecidas pelo usuário.",
                "Somente recursos com diferença lógica foram incluídos.",
                "Bytes de cada lado foram conferidos contra os SHA-256 e tamanhos do relatório da auditoria.",
                "Original e traduzido são separados em pastas próprias.",
                "Vídeo e recursos visuais foram mantidos; somente formatos/contêineres reconhecidos como áudio puro foram adiados.",
                "Este pacote é material de análise local, não é um mod instalável e não deve ser publicado.",
            ],
        }
        archive.writestr(
            "LOCAL_EXPORT_MANIFEST.json",
            json.dumps(manifest, ensure_ascii=False, indent=2).encode("utf-8"),
        )
        archive.writestr(
            "LEIA-ME.txt",
            (
                "EXPORTACAO LOCAL DE ANALISE - XENOSAGA EPISODE I\n\n"
                "Pastas original/ e translated/ contêm os recursos alterados de cada ISO.\n"
                "LOCAL_EXPORT_MANIFEST.json registra caminhos, tamanhos e SHA-256.\n"
                "Os recursos foram extraídos e verificados localmente; os arquivos ISO não foram modificados.\n"
                "Este ZIP não é um mod Zohar e não deve ser redistribuído.\n"
            ).encode("utf-8"),
        )

    return {
        "file": str(out_path),
        "size_bytes": out_path.stat().st_size,
        "resources": len(included),
        "statuses": counts,
    }


def build_bundle(
    report_path: Path,
    original_iso_path: Path,
    translated_iso_path: Path,
    extractor_root: Path,
    out_dir: Path,
    max_part_bytes: int = DEFAULT_PART_BYTES,
    force: bool = False,
) -> list[dict[str, Any]]:
    report_path = report_path.expanduser().resolve()
    original_iso_path = original_iso_path.expanduser().resolve()
    translated_iso_path = translated_iso_path.expanduser().resolve()
    extractor_root = extractor_root.expanduser().resolve()
    out_dir = out_dir.expanduser().resolve()

    for source in (report_path, original_iso_path, translated_iso_path):
        if not source.is_file():
            raise FileNotFoundError(f"Arquivo não encontrado: {source}")
    if original_iso_path == translated_iso_path:
        raise ValueError("As duas ISOs precisam ser arquivos separados.")
    if out_dir == original_iso_path.parent or out_dir == translated_iso_path.parent:
        raise ValueError("A pasta de saída não pode ser a pasta que contém uma ISO.")
    report = json.loads(report_path.read_text(encoding="utf-8-sig"))

    for key, actual in (("original_iso", original_iso_path), ("translated_iso", translated_iso_path)):
        recorded = report.get(key)
        if not isinstance(recorded, str) or Path(recorded).expanduser().resolve() != actual:
            raise ValueError(f"O relatório não corresponde à ISO {key}: esperado {actual}, relatório={recorded!r}")
    if report.get("original_boot") != report.get("translated_boot"):
        raise ValueError("O relatório registra edições/boot incompatíveis.")

    rows, deferred_audio = select_changed_rows(report)
    if not rows:
        raise ValueError("Nenhum recurso alterado elegível foi encontrado no relatório.")

    out_dir.mkdir(parents=True, exist_ok=True)
    existing = list(out_dir.glob("x1-local-analysis-part-*.zip"))
    if existing and not force:
        raise FileExistsError(
            f"Já existem pacotes na pasta {out_dir}. Use outra pasta ou --force para substituir somente os ZIPs do coletor."
        )
    if force:
        for existing_file in existing:
            existing_file.unlink()

    volumes = plan_volumes(rows, max_part_bytes)
    required_payload_bytes = sum(
        (side_metadata(row, side) or (0, ""))[0]
        for row in rows
        for side in ("original", "translated")
    )
    reserve_bytes = 1024 * 1024 * 1024
    free_bytes = shutil.disk_usage(out_dir).free
    minimum_required = required_payload_bytes + reserve_bytes
    print(
        f"Espaço livre no destino: {free_bytes / (1024 ** 3):.2f} GiB; "
        f"reserva estimada: {required_payload_bytes / (1024 ** 3):.2f} GiB "
        f"+ 1.00 GiB de margem.",
        flush=True,
    )
    if free_bytes < minimum_required:
        raise OSError(
            "Espaço insuficiente no volume de destino. A exportação foi interrompida antes "
            "de criar qualquer ZIP. Libere espaço no destino ou escolha D:/E: com espaço "
            "suficiente; o coletor nunca usará C: automaticamente."
        )
    IsoImage, chains_module, toc_module, arx_module, identity_audit = _load_extractor_modules(extractor_root)

    print("[1/4] Abrindo as ISOs em modo somente leitura...")
    original_iso = IsoImage(str(original_iso_path))
    translated_iso = IsoImage(str(translated_iso_path))
    results: list[dict[str, Any]] = []
    try:
        print("[2/4] Indexando as TOCs e os arquivos ISO9660...")
        original_indexes = _build_side_indexes(original_iso, chains_module, toc_module)
        translated_indexes = _build_side_indexes(translated_iso, chains_module, toc_module)
        source_info = {
            "original_iso": original_iso_path.name,
            "translated_iso": translated_iso_path.name,
        }

        print(
            f"[3/4] Extraindo {len(rows):,} recursos alterados "
            f"em {len(volumes)} pacote(s); {len(deferred_audio):,} recursos de áudio puro ficam adiados..."
        )
        for index, volume_rows in enumerate(volumes, 1):
            out_path = out_dir / f"x1-local-analysis-part-{index:02d}-of-{len(volumes):02d}.zip"
            print(f"  Pacote {index}/{len(volumes)}: {len(volume_rows):,} recursos...", flush=True)
            result = _write_volume(
                out_path, volume_rows, index, len(volumes), source_info,
                original_iso, translated_iso, original_indexes, translated_indexes,
                arx_module, identity_audit,
            )
            results.append(result)
            print(
                f"    OK — {result['size_bytes'] / (1024 * 1024):.1f} MiB compactados.",
                flush=True,
            )
    finally:
        original_iso.close()
        translated_iso.close()

    summary = {
        "schema": BUNDLE_SCHEMA,
        "original_iso": original_iso_path.name,
        "translated_iso": translated_iso_path.name,
        "report": report_path.name,
        "changed_resources_selected": len(rows),
        "audio_only_resources_deferred": len(deferred_audio),
        "volumes": results,
    }
    summary_path = out_dir / "RESUMO-DA-EXPORTACAO.json"
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("[4/4] Exportação concluída.")
    print(f"Recursos extraídos: {len(rows):,}")
    print(f"Recursos de áudio puro adiados: {len(deferred_audio):,}")
    print(f"Pacotes: {len(results)}")
    print(f"Resumo: {summary_path}")
    return results


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", required=True, type=Path)
    parser.add_argument("--original-iso", required=True, type=Path)
    parser.add_argument("--translated-iso", required=True, type=Path)
    parser.add_argument("--extractor-root", required=True, type=Path)
    parser.add_argument("--out-dir", required=True, type=Path)
    parser.add_argument("--max-part-mib", type=int, default=350)
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args(argv)

    try:
        results = build_bundle(
            args.report, args.original_iso, args.translated_iso,
            args.extractor_root, args.out_dir,
            max_part_bytes=args.max_part_mib * 1024 * 1024,
            force=args.force,
        )
    except (OSError, UnicodeError, ValueError, KeyError, RuntimeError, zipfile.BadZipFile) as exc:
        print(f"ERRO: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2

    for result in results:
        print(
            f"ZIP: {result['file']} | {result['size_bytes']:,} bytes | "
            f"{result['resources']:,} recursos"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
