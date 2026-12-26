#!/usr/bin/env python3
"""Synthetic tests for the metadata-only Episode I disc inventory."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import x1_disc_inventory as inventory

class File:
    def __init__(self, path, lba, size, is_dir=False):
        self.path = path
        self.lba = lba
        self.size = size
        self.is_dir = is_dir

class Entry:
    def __init__(self, path, size, compressed=False, usize=None, byte_offset=0):
        self.path = path
        self.size = size
        self.compressed = compressed
        self.usize = usize
        self.byte_offset = byte_offset

def check(condition, message):
    if not condition:
        raise AssertionError(message)

def main():
    check(inventory.normalize_path(r"DATA\Scene\SCE01001.EVT") ==
          "data/scene/sce01001.evt", "paths normalize slash and case")
    check(inventory.path_extension(r"data\scene\SCE01001.EVT") == ".evt",
          "extension parsing is case-insensitive")
    check(inventory.format_family("data/scene/SCE01001.evt") == "scene_script_volume",
          "scene EVT files are identified as script volumes")
    check(inventory.format_family("data/umn/0001.uml") == "terminal_page_container",
          "terminal UML pages have a dedicated family")
    check(inventory.format_family("data/char/pc/kosmos.xtx") == "texture_set",
          "texture sets are identified by format")
    check(inventory.format_family("data/unknown/custom.zzz") == "unclassified",
          "unknown file types remain explicitly unclassified")

    fs = [
        File("SYSTEM.CNF", 20, 64),
        File("IOP", 24, 2048, True),
        File(r"IOP\PADMAN.IRX", 25, 8192),
    ]
    fs_rows = [inventory.filesystem_record(item) for item in fs]
    check(len(fs_rows) == 3, "ISO filesystem files and directories are all inventoried")
    check(sum(row["is_directory"] for row in fs_rows) == 1,
          "ISO directories are distinguished from files")
    check(next(row for row in fs_rows if row["path"] == "SYSTEM.CNF")["format_family"] ==
          "disc_boot_configuration", "boot config is classified without reading its contents")

    paths = [
        r"scene\SCE01001.evt",
        r"umn\0001.uml",
        r"namco.ipu",
        r"char\pc\kosmos.xtx",
        r"misc\custom.zzz",
    ]
    entries = [
        Entry(path, 100 + index, compressed=(index == 0), usize=500 if index == 0 else None,
              byte_offset=index * 4096)
        for index, path in enumerate(paths)
    ]
    rows = [inventory.archive_record(0, item) for item in entries]
    check(rows[0]["path"] == "data/scene/sce01001.evt",
          "archive TOC names receive the game's data root")
    check(rows[0]["toc_uncompressed_size_bytes"] == 500 and rows[0]["toc_packed_flag"],
          "stored and TOC-uncompressed sizes remain distinct")
    check("text_data_identity" in rows[0]["audit_scopes"],
          "scene volumes are linked to the existing text/data identity audit")
    check("visual_identity" in rows[1]["audit_scopes"],
          "UML pages are linked to the existing visual identity audit")
    check("movie_media_identity" in rows[2]["audit_scopes"],
          "IPU streams are linked to the existing movie identity audit")
    check(rows[3]["format_family"] == "texture_set",
          "unselected resources are still classified by their format")
    check(rows[4]["format_family"] == "unclassified",
          "unrecognized resource types are not silently grouped as known")

    duplicates = inventory.duplicate_paths(rows + [inventory.archive_record(1, entries[0])])
    check(len(duplicates) == 1 and duplicates[0]["occurrences"] == 2,
          "duplicate virtual paths across chains are detected")

    # Two sector-aligned MPEG-2 pack starts in a synthetic layer-1 tail.
    image = bytearray(6 * inventory.SECTOR_SIZE)
    for sector in (2, 4):
        start = sector * inventory.SECTOR_SIZE
        image[start:start + 4] = inventory.MPEG_PACK
        image[start + 14:start + 18] = inventory.MPEG_SYSTEM
    streams = inventory.scan_layer1_movies(image, inventory.SECTOR_SIZE, len(image))
    check(streams["scan_performed"], "layer-1 scan is reported as executed")
    check(streams["stream_count"] == 2, "sector-aligned MPEG-2 streams are detected")
    check(streams["streams"][0]["start_lba"] == 2 and
          streams["streams"][0]["size_bytes"] == 2 * inventory.SECTOR_SIZE,
          "layer-1 stream boundaries and sizes are calculated")
    check(streams["streams"][1]["start_lba"] == 4 and
          streams["streams"][1]["size_bytes"] == 2 * inventory.SECTOR_SIZE,
          "the last layer-1 stream ends at image boundary")

    print("X1 disc inventory tests passed.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
