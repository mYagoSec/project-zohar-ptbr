#!/usr/bin/env python3
"""Offline tests for the local-only Episode I resource identity audit."""
from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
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
    check(audit.is_selected_resource(r"data\system.evt"),
          "the system library text volume is selected for byte identity")
    for path, label in (
        (r"data\matumoto\probe.dat", "field map parameter data"),
        (r"data\mtnpack\probe.arc", "cutscene motion archives"),
        (r"data\nisimori\probe.info", "AGWS configuration records"),
        (r"data\carddata\card.dat", "card definitions and their text offsets"),
        (r"data\carddata\deckdata\probe.dat", "nested card-game data tables"),
        (r"data\carddata.new", "the separate carddata.new resource"),
    ):
        check(audit.is_selected_resource(path),
              f"the standard text/data manifest selects {label}")
    check(not audit.is_selected_resource(r"data\other\probe.dat"),
          "the additional data patterns remain scoped to their documented directories")
    check(audit.is_selected_resource(r"data\base.evt"),
          "the base library volume is included when present")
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
        r"data\carddata\effect\atac_a.bin",
        r"data\carddata\deckmake\chain.bin",
        r"data\nisimori\map.rbg",
        r"data\umn\0001.uml",
        r"data\char\pc\portrait.jpg",
        r"data\nisimori\preview.jpeg",
        r"data\title.jpg",
    ):
        check(audit.is_selected_visual_resource(path),
              f"visual source manifest selects {path}")
    check(not audit.is_selected_visual_resource(r"data\scene\ST0210.evt"),
          "scene event scripts remain in the text/data audit, not visual assets")
    check(not audit.is_selected_visual_resource(r"data\movie\mpeg2\movie.pss"),
          "full-motion movies are kept out of the static visual audit")
    check("data/carddata/**.bin" in audit.VISUAL_RESOURCE_PATTERNS,
          "all card-game XTX chains are selected recursively, including nested effect/deck folders")
    check("**.jpeg" in audit.OPTIONAL_VISUAL_RESOURCE_PATTERNS,
          "the alternate JPEG extension is explicitly optional")
    check(audit.is_selected_media_resource(r"data\movie\small\mvs0001.ipu"),
          "retail picture-stream clips under movie/small are selected")
    check(audit.is_selected_media_resource(r"data\namco.ipu"),
          "root-level retail boot-logo picture streams are selected")
    check(audit.is_selected_media_resource(r"data\movie\full\mv0001.ipu"),
          "runtime virtual full-movie paths remain covered when present")
    check(audit.is_selected_media_resource(r"data\movie\mpeg2\cutscene.pss"),
          "the game's MPEG-2 cutscenes are selected")
    check(audit.is_selected_media_resource(r"data\yamamoto\mv\battle_clip.pss"),
          "battle-side MPEG-2 program streams are selected regardless of directory")
    check(audit.matches_any_path_pattern(r"data\carddata\effect\atac_a.bin",
                                         ("data/carddata/**.bin",)),
          "targeted custom identity patterns support nested card-game containers")
    check(audit.matches_any_path_pattern(r"data\yamamoto\mv\battle_clip.pss",
                                         ("data/yamamoto/mv/*.pss",)),
          "targeted custom identity patterns can isolate the five nonstandard PSS resources")
    check(audit.is_selected_media_resource(r"data\movie\mpeg2\cutscene.cap"),
          "optional cutscene caption sidecars are selected when present")
    check(not audit.is_selected_visual_resource(r"data\movie\mpeg2\cutscene.pss"),
          "movie streams stay separate from the static visual asset audit")
    check("**.pss" in audit.MEDIA_RESOURCE_PATTERNS,
          "every MPEG-2 program stream is selected regardless of its directory")
    check("data/movie/mpeg2/*.cap" in audit.OPTIONAL_MEDIA_RESOURCE_PATTERNS,
          "retail discs may omit caption sidecars without failing the media audit")
    missing_media = audit.unmatched_required_patterns(
        [
            "data/movie/small/mvs0001.ipu",
            "data/namco.ipu",
            "data/movie/mpeg2/cutscene.pss",
            "data/yamamoto/mv/battle_clip.pss",
        ],
        audit.MEDIA_RESOURCE_PATTERNS,
        audit.OPTIONAL_MEDIA_RESOURCE_PATTERNS,
    )
    check(not missing_media,
          "retail small/root IPU streams and all field/battle PSS streams are required; captions remain optional")
    missing_without_ipu = audit.unmatched_required_patterns(
        ["data/movie/mpeg2/cutscene.pss"],
        audit.MEDIA_RESOURCE_PATTERNS,
        audit.OPTIONAL_MEDIA_RESOURCE_PATTERNS,
    )
    check("**.ipu" in missing_without_ipu,
          "a disc with no picture-stream IPUs still requires review")
    volume_patterns = ("data/system.evt", "data/base.evt")
    missing_volume_patterns = audit.unmatched_required_patterns(
        ["data/system.evt"], volume_patterns, audit.OPTIONAL_RESOURCE_PATTERNS
    )
    check("data/system.evt" not in missing_volume_patterns,
          "the required system text volume is accepted when present")
    check("data/base.evt" not in missing_volume_patterns,
          "the documented empty base volume is optional when absent")
    missing_without_system = audit.unmatched_required_patterns(
        [], volume_patterns, audit.OPTIONAL_RESOURCE_PATTERNS
    )
    check("data/system.evt" in missing_without_system,
          "the system text volume is required when absent")
    empty_visual_patterns = audit.unmatched_required_patterns(
        ["data/title.jpg", "data/umn/0001.uml"],
        audit.VISUAL_RESOURCE_PATTERNS,
        audit.OPTIONAL_VISUAL_RESOURCE_PATTERNS,
    )
    check("**.jpeg" not in empty_visual_patterns,
          "an ISO with no .jpeg files is not rejected for the optional extension")
    check("**.xtx" in empty_visual_patterns,
          "missing required texture-set coverage remains a review condition")
    check(audit.is_selected_visual_resource(r"data\optional\picture.jpeg"),
          "optional JPEG files remain selected and compared when present")
    # A report path must never overwrite an input or be mixed into raw files.
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        iso_path = root / "translated.iso"
        iso_path.write_bytes(b"iso")
        extract_root = root / "extract"
        extract_root.mkdir()
        report_path = root / "report.json"
        check(audit.validate_report_path(report_path, iso_path, extract_root).resolve() == report_path.resolve(),
              "metadata report can be saved outside all inputs")
        for unsafe_path in (iso_path, extract_root / "report.json"):
            try:
                audit.validate_report_path(unsafe_path, iso_path, extract_root)
            except ValueError:
                pass
            else:
                raise AssertionError("unsafe report path was accepted")
        report_path.write_text("already here", encoding="utf-8")
        try:
            audit.validate_report_path(report_path, iso_path, extract_root)
        except FileExistsError:
            pass
        else:
            raise AssertionError("existing report was accepted without an overwrite option")

    manifest_output = io.StringIO()
    with contextlib.redirect_stdout(manifest_output):
        check(audit.main(["--list-visual-patterns"]) == 0,
              "the visual manifest can be requested without ISO arguments")
    check(json.loads(manifest_output.getvalue()) == list(audit.VISUAL_RESOURCE_PATTERNS),
          "the JSON manifest output exactly matches the audited visual patterns")
    media_manifest_output = io.StringIO()
    with contextlib.redirect_stdout(media_manifest_output):
        check(audit.main(["--list-media-patterns"]) == 0,
              "the movie/caption manifest can be requested without ISO arguments")
    check(json.loads(media_manifest_output.getvalue()) == list(audit.MEDIA_RESOURCE_PATTERNS),
          "the JSON media manifest output exactly matches the audited movie/caption patterns")

    # The all-resources mode must select the complete three-chain archive view,
    # without requiring a human-maintained glob manifest.
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        iso_path = root / "translated.iso"
        iso_path.write_bytes(b"test")
        extractor_root = root / "extractor"
        extractor_root.mkdir()
        extract_root = root / "raw"
        extract_root.mkdir()
        captured = {}
        original_run_audit = audit.run_audit
        def capture_all_scope(iso, extractor, extracted, scope="data", custom_patterns=(), report_out=None):
            captured.update(scope=scope, custom_patterns=custom_patterns, report_out=report_out)
            return 0
        audit.run_audit = capture_all_scope
        try:
            check(audit.main([
                "--all", "--iso", str(iso_path),
                "--extractor-root", str(extractor_root),
                "--extract-root", str(extract_root),
            ]) == 0, "the complete archive audit CLI exits successfully")
        finally:
            audit.run_audit = original_run_audit
        check(captured == {"scope": "all", "custom_patterns": (), "report_out": None},
              "--all selects every logical archive resource without selective patterns")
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
    # The game's archive flag can be set even when the payload is not ARX.
    # Episode I copies such data as-is; bar_m.xtx is a real-world example.
    check(not audit._game_arx_header_matches(b"XTX\x00" + bytes(32)),
          "a raw XTX payload does not pass the game's ARX header test")
    check(not audit._game_arx_header_matches(b"ARX\x00" + bytes(8) + b"\x01\x00\x00\x00"),
          "ARX magic with nonzero flags does not pass the game's header test")
    valid_arx_header = b"ARX\x00" + bytes(8) + bytes(4)
    check(audit._game_arx_header_matches(valid_arx_header),
          "ARX magic with zero flags passes the game's header test")

    class FakeReader:
        def __init__(self, payload: bytes):
            self.payload = payload

        def read(self, offset: int, size: int) -> bytes:
            check(offset == 123 and size == len(self.payload),
                  "source reader uses the TOC entry's byte range")
            return self.payload

    class FakeArx:
        called = False

        def decompress(self, payload: bytes) -> bytes:
            self.called = True
            return b"decoded"

    raw_marked_packed = b"XTX\x00" + bytes(64)
    raw_entry = type("Entry", (), {
        "byte_offset": 123, "size": len(raw_marked_packed),
        "compressed": True, "usize": 999,
    })()
    fake_arx = FakeArx()
    check(audit._read_source_entry(FakeReader(raw_marked_packed), raw_entry, fake_arx)
          == raw_marked_packed,
          "a TOC-packed non-ARX payload is preserved exactly like the runtime")
    check(not fake_arx.called,
          "the ARX decoder is not called for a raw payload with a packed TOC bit")

    decoded_entry = type("Entry", (), {
        "byte_offset": 123, "size": len(valid_arx_header),
        "compressed": True, "usize": len(b"decoded"),
    })()
    fake_arx = FakeArx()
    check(audit._read_source_entry(FakeReader(valid_arx_header), decoded_entry, fake_arx)
          == b"decoded",
          "a valid ARX payload is expanded for identity comparison")
    check(fake_arx.called,
          "the ARX decoder is called for a valid game ARX header")

    print("X1 resource identity audit tests passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
