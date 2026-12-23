#!/usr/bin/env python3
"""Offline tests for the local-only Episode I resource identity audit."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import x1_resource_identity_audit as audit


def check(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def main() -> int:
    check(len(audit.EXACT_RESOURCES) == 17, "all 17 fixed Episode I data resources stay listed")
    check(len(set(audit.EXACT_RESOURCES)) == len(audit.EXACT_RESOURCES),
          "fixed resource manifest has no duplicate paths")
    check(audit.normalize_game_path(r"DATA\Tanaka\CASINO.RES") ==
          "data/tanaka/casino.res", "game paths normalize slash and case")
    check(audit.is_selected_resource(r"DATA\Tanaka\CASINO.RES"),
          "fixed resources match case-insensitively")
    check(audit.is_selected_resource(r"data\umn\0001.uml"),
          "terminal UML pages are selected")
    check(audit.is_selected_resource(r"data\umn\event01.txt"),
          "terminal guide text files are selected")
    check(audit.is_selected_resource(r"data\scene\ST0210.evt"),
          "scene event containers are selected")
    check(audit.matches_path_pattern(r"data\umn\0001.uml", "data/umn/*.uml"),
          "single-segment UML paths match")
    check(not audit.matches_path_pattern(r"data\umn\nested\0001.uml", "data/umn/*.uml"),
          "wildcards do not cross directory boundaries")
    check(not audit.is_selected_resource(r"data\umn\nested\0001.uml"),
          "nested UML resources are excluded")
    check(not audit.is_selected_resource(r"data\scene\readme.txt"),
          "scene pattern excludes non-EVT files")
    check(not audit.is_selected_resource("text/menus.csv"),
          "generated CSVs are not treated as raw ISO resources")
    check(audit.matches_path_pattern(r"data\char\pc\kosmos.xtx", "**.xtx"),
          "globstar matches visual files in nested folders")
    check(not audit.matches_path_pattern(r"data\char\pc\kosmos.xtx", "*.xtx"),
          "single star does not cross directory boundaries")
    for path in (
        r"data\char\pc\kosmos.xtx",
        r"data\font0.tex",
        r"data\char\pc\kosmos.lex",
        r"data\simajiri\esp\default.esp",
        r"data\simajiri\esp\effect.esd",
        r"data\nisimori\title.bxx",
        r"data\nisimori\title.npr",
        r"data\scene\cf2030.a",
        r"data\yamamoto\map\map01.bin",
        r"data\carddata\cards.bin",
        r"data\nisimori\map.rbg",
        r"data\title.jpg",
    ):
        check(audit.is_selected_visual_resource(path),
              f"visual source manifest selects {path}")
    check(not audit.is_selected_visual_resource(r"data\scene\ST0210.evt"),
          "scene event scripts remain in the text/data audit, not visual assets")
    check(not audit.is_selected_visual_resource(r"data\movie\mpeg2\movie.pss"),
          "full-motion movies are kept out of the static visual audit")
    check(audit.iso_entry_game_path(r"tanaka\CASINO.res") == "data/tanaka/casino.res",
          "chain TOC paths receive the game data prefix")
    check(audit.iso_entry_game_path(r"data\umn\header.lst") == "data/umn/header.lst",
          "paths already rooted at data are not prefixed twice")
    local_filler = audit.LOCAL_ISO_FILLER
    toc_tail = b"xxxx" + local_filler * 3
    check(audit.is_repeated_filler_tail(toc_tail, 4, local_filler),
          "local filler run is recognized at an unaligned TOC offset")
    check(not audit.is_repeated_filler_tail(toc_tail, 5, local_filler),
          "a position inside a filler marker is not treated as its start")
    print("X1 resource identity audit tests passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
