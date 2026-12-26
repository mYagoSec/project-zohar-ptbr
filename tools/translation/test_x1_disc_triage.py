#!/usr/bin/env python3
"""Synthetic tests for aggregate X1 inventory triage."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import x1_disc_triage as triage

def check(condition, message):
    if not condition:
        raise AssertionError(message)

def main():
    source = {
        "schema": "x1-disc-inventory-v1",
        "archive_tocs": {
            "entries": [
                {"path": "data/scene/cf0001.txt", "format_family": "unclassified", "audit_scopes": []},
                {"path": "data/umn/event01.txt", "format_family": "text_or_guide_file",
                 "audit_scopes": ["text_data_identity"]},
                {"path": "data/umn/0001.uml", "format_family": "terminal_page_container",
                 "audit_scopes": ["text_data_identity", "visual_identity"]},
                {"path": "data/char/hero.jnt", "format_family": "unclassified", "audit_scopes": []},
                {"path": "data/motion/hero.fpk", "format_family": "unclassified", "audit_scopes": []},
                {"path": "data/sound/field.sed", "format_family": "unclassified", "audit_scopes": []},
                {"path": "data/sound/field.smd", "format_family": "unclassified", "audit_scopes": []},
                {"path": "data/yamamoto/snd/sed/001.bin", "format_family": "binary_data_or_container",
                 "audit_scopes": []},
                {"path": "data/carddata/001.bin", "format_family": "binary_data_or_container",
                 "audit_scopes": ["visual_identity"]},
                {"path": "data/unknown/opaque.id", "format_family": "unclassified", "audit_scopes": []},
            ]
        },
    }
    summary = triage.build_summary(source)
    check(summary["total_entries"] == 10, "all archive TOC entries are counted")
    check(summary["covered_entries"] == 3 and summary["uncovered_entries"] == 7,
          "coverage is the union, not the sum of overlapping scopes")
    check(summary["scope_counts"] == {
        "text_data_identity": 2,
        "visual_identity": 2,
    }, "overlapping scopes are counted independently")
    check(summary["by_extension"][".txt"]["total"] == 2,
          "extension counts combine text-like files")
    check(summary["by_directory"]["data/scene"]["uncovered"] == 1,
          "directory grouping uses the first two path components")
    check(summary["by_hint"]["scene_resource_script"]["total"] == 1,
          "scene txt files are distinguished from guide text")
    check(summary["by_hint"]["skeleton_joint_hierarchy"]["total"] == 1,
          "JNT is classified as skeleton data")
    check(summary["by_hint"]["character_motion_animation_pack"]["total"] == 1,
          "FPK is classified as motion data")
    check(summary["by_hint"]["sound_effect_sequence"]["total"] == 1 and
          summary["by_hint"]["music_sequence"]["total"] == 1,
          "SED and SMD are classified as sound sequences")
    check(summary["by_hint"]["battle_sound_container"]["total"] == 1 and
          summary["by_hint"]["card_visual_container"]["total"] == 1,
          "BIN categories use path context")

    rendered = triage.render_report(summary)
    check("data/scene" in rendered and "scene_resource_script" in rendered,
          "report explains the scene resource-script group")
    check("hero.jnt" not in rendered and "opaque.id" not in rendered,
          "report never prints individual resource paths")
    check("RESOURCE_PAYLOADS_READ=0" not in rendered,
          "the renderer does not misrepresent the CLI payload-read counter")

    invalid = {"schema": "other", "archive_tocs": {"entries": []}}
    try:
        triage.build_summary(invalid)
    except ValueError:
        pass
    else:
        raise AssertionError("unsupported source schemas must be rejected")

    print("X1 disc triage tests passed.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
