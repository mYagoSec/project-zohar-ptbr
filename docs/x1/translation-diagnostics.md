# Local diagnosis of the PT-BR translation

This report uses the packs already converted by Project Zohar. It is intended for a modified Episode I disc that starts and displays part of the translation, but still shows English text, fonts or images in some places.

The tool is tools/translation/x1_ptbr_diagnostic.ps1 and runs in Windows PowerShell 5.1. It calls the zmod.exe included in a normal Zohar distribution.

## User's local Episode I ISO

The user's existing ISO is stored at this exact Windows path:

```text
C:\Users\Yago\Desktop\Demais pastas\xdelta\Xenosaga Episode I - Der Wille zur Macht (USA).iso
```

Reuse this path in future PowerShell instructions; do not ask the user to provide it again. Check it with `Test-Path -LiteralPath $iso` before running a command. The ISO stays on the user's computer and must never be uploaded or committed. The extractor and bridge outputs contain extracted source strings; keep them under `$env:TEMP` and do not upload or commit them.

The executable overlay extractor is maintained separately at [JessiGodsibb/Xenosaga1PythonExtractor](https://github.com/JessiGodsibb/Xenosaga1PythonExtractor). The default-branch source ZIP can be downloaded with `Invoke-WebRequest` and unpacked with `Expand-Archive`; Git is optional. It requires Python 3.9 or newer. For the read-only `cli.py region` preflight and `txfam_ovl.py dump` used here, the involved modules use Python's standard library; do not install the optional/full-app requirements just for these steps. Both commands read the ISO without patching or rewriting it.

### Prepare and run the local extractor (Windows PowerShell)

If the extractor folder is missing, the script downloads the official GitHub ZIP and expands it locally; Git is not required. Then it checks Python and runs the read-only preflight. Do not generate the rows report until the preflight output has been reviewed:

```powershell
$iso = 'C:\Users\Yago\Desktop\Demais pastas\xdelta\Xenosaga Episode I - Der Wille zur Macht (USA).iso'
$extractor = Join-Path $env:USERPROFILE 'Xenosaga1PythonExtractor'

if (-not (Test-Path -LiteralPath $iso -PathType Leaf)) {
    throw "ISO not found: $iso"
}

if (-not (Test-Path -LiteralPath $extractor -PathType Container)) {
    # Git is not required: download the official GitHub source ZIP with PowerShell.
    $work = Join-Path $env:TEMP ("x1-extractor-" + [guid]::NewGuid().ToString('N'))
    $zip = Join-Path $work 'extractor.zip'
    $source = Join-Path $work 'Xenosaga1PythonExtractor-main'
    New-Item -ItemType Directory -Path $work -Force | Out-Null

    try {
        [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
        Invoke-WebRequest -Uri 'https://github.com/JessiGodsibb/Xenosaga1PythonExtractor/archive/refs/heads/main.zip' -OutFile $zip -UseBasicParsing
        Expand-Archive -Path $zip -DestinationPath $work -Force

        if (-not (Test-Path -LiteralPath (Join-Path $source 'cli.py') -PathType Leaf) -or
            -not (Test-Path -LiteralPath (Join-Path $source 'txfam_ovl.py') -PathType Leaf)) {
            throw 'The downloaded ZIP does not contain the expected extractor files.'
        }

        New-Item -ItemType Directory -Path $extractor -Force | Out-Null
        Get-ChildItem -LiteralPath $source -Force | ForEach-Object {
            Copy-Item -LiteralPath $_.FullName -Destination $extractor -Recurse -Force
        }
    }
    catch {
        throw "Could not download/extract the Xenosaga I extractor: $($_.Exception.Message)"
    }
    finally {
        if (Test-Path -LiteralPath $work) {
            Remove-Item -LiteralPath $work -Recurse -Force
        }
    }
}
elseif (-not (Test-Path -LiteralPath (Join-Path $extractor 'txfam_ovl.py') -PathType Leaf)) {
    throw "The folder exists but is not the expected extractor checkout: $extractor"
}

python --version
if ($LASTEXITCODE -ne 0) { throw 'Python was not found.' }
python -c "import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)"
if ($LASTEXITCODE -ne 0) { throw 'Python 3.9 or newer is required.' }

# Read-only preflight: identify the disc build and inspect its boot ELF/overlays.
python (Join-Path $extractor 'cli.py') region --iso $iso
if ($LASTEXITCODE -ne 0) {
    Write-Warning 'The TOC preflight did not complete. Check the fallback section below before deciding whether executable rows can be inspected.'
}

# Review the region report (or the fallback metadata when region cannot parse a TOC)
# before generating bridge rows.
```

Python must be version 3.9 or newer. The region preflight is read-only. Its `USA retail` label is based on the boot executable name and expected Episode I files; it is not proof that every overlay is byte-for-byte retail or that a translation patch was not applied. Review the boot SHA-256, symbol-table count and overlay inventory before relying on static address maps. The later dump is also read-only; its output contains extracted game strings and must remain local.

### If `region` fails while parsing `XENOSAGA.00`

A `TocError: XENOSAGA.00: bad file name at ...` means the extractor could not validate the TOC with its current parser. It does **not**, by itself, prove that the entire ISO is corrupt. `region.info()` reads the boot executable and overlay inventory first, but only prints its report after parsing the available bigfile TOCs, so a TOC exception hides that otherwise useful metadata.

The executable-string dump is a separate read-only path: `txfam_ovl.py dump` reads the boot ELF and root `.OVL` files through the ISO9660 directory and does not parse `XENOSAGA.00` / `XENOSAGA.10`. Before using the static retail-address bridge, run this metadata-only probe and confirm the USA executable, its symbol table, and the required overlays:

```powershell
$metadataJson = python -c "import sys,json,hashlib; sys.path.insert(0, r'$extractor'); from iso9660 import IsoImage; from region import elf_symbol_count; from txsource import identify_disc; p=sys.argv[1]; iso=IsoImage(p); boot=iso.boot_elf_name(); exe=bytes(iso.read_file(boot)) if boot and boot in iso.files else b''; overlays=sorted(n for n in iso.files if not iso.files[n].is_dir and n.count(chr(92)) == 0 and n.upper().endswith('.OVL')); print(json.dumps({'build':identify_disc(p),'boot':boot,'boot_bytes':len(exe),'boot_sha256':hashlib.sha256(exe).hexdigest() if exe else None,'symbols':elf_symbol_count(exe) if exe else None,'overlays':overlays})); iso.close()" "$iso"
if ($LASTEXITCODE -ne 0 -or -not $metadataJson) { throw 'The metadata-only ISO probe failed.' }
$metadata = $metadataJson | ConvertFrom-Json
$metadata | Format-List

$requiredOverlays = 'OV01.OVL','OV02.OVL','OV10.OVL','OV11.OVL','OV12.OVL'
$missingOverlays = @($requiredOverlays | Where-Object { @($metadata.overlays) -notcontains $_ })
if ($metadata.build -ne 'usa' -or $metadata.boot -ne 'SLUS_204.69' -or
    [int]$metadata.symbols -le 0 -or $missingOverlays.Count -gt 0) {
    throw "Do not use the static bridge yet. Missing overlays: $($missingOverlays -join ', ')"
}
```

Only after that probe passes may `txfam_ovl.py dump` be run. A passing metadata probe validates the executable source needed by this bridge; it does **not** validate the bigfile TOC or the scene/data chains. If the probe fails, stop and send the metadata/error text rather than trying the bridge.

The user's first local run passed this metadata gate and completed the read-only dump: USA boot `SLUS_204.69`, 3,441,932 bytes, SHA-256 `68ac83ce8deff9b6a1c36fe5d188a6603041379c1518523a705b7328a9ace6df`, 9,924 `.symtab` entries, all five required overlays present, and 8,660 extracted rows (main 4,000; OV01 2,218; OV02 132; OV10 564; OV11 71; OV12 1,675). The original `region` TOC exception therefore did not block this executable-only dump. This is a local test result, not proof of TOC validity or successful text mapping.

## Running it

Open PowerShell at the repository root and run:

    powershell.exe -NoProfile -ExecutionPolicy Bypass -File ".\tools\translation\x1_ptbr_diagnostic.ps1" -ZmodExe "C:\Path\to\Zohar\zmod.exe"

The -ZmodExe argument is required. By default, zmod searches for data in the directory configured by Zohar itself. When the data is in a different root, add:

    -DataRoot "C:\Users\YourUser\AppData\Roaming\zohar"

The report can also inspect a texture dump collected during a game session:

    -RuntimeTextureDump "C:\Path\to\dump"

The report is saved by default to %TEMP%\zohar-x1-ptbr-diagnostic.txt. To preserve the temporary CSVs exported by zmod, use -KeepExtractedFiles; this is not needed for normal analysis.

The diagnostic also calls `tools/translation/x1_scene_data_audit.py` with Python 3.9+ (standard library only). It receives the exact Portuguese-signal regex from the PowerShell script, cross-checks its scene totals against the PowerShell counters, ranks scene CSVs by absolute signal count, and lists only numeric references from `field/item-boxes.csv` where `kind=event_item` and `item > 72`. The helper builds an ID-only index of every row in the scene dialogue files, all eight checked-in program text catalogs (system, menus, battle, title/terminal, card game, casino, A.G.W.S. game and sound), and all ten known editable player-facing fields in the binary data tables (terminal pages/mails/keywords/plugins/guide, save-place labels, segment descriptions, event-item descriptions, and Network Casino prizes/offers). Every table entry records its complete `row_ids` list and a separate `signal_ids` subset selected by the Portuguese heuristic. The ledger records only paths, IDs and counts; it never copies a source text, name or description into that JSON file.

## What it collects

- Text tables: scene dialogue volumes, system scripts, menus, battles, title/terminal, minigames and sound driver.
- Binary data tables: battle, weapons/items, shops, skills, techniques, save points, boxes, event items, Network Casino prize/coin-offer strings (`data\tanaka\CASINO.res`), terminal pages/lists/plugins and guide text.
- Selected image twins: data\font0.tex, data\font1.tex, data\endou\cfwin.xtx and data\yajima\title_obj.xtx.
- Presence of the main font and text-table files in the game's resource map.
- PNG/index counts in an optional runtime dump folder.

The extraction does not use --raw and does not copy raw game files. Selected CSV and PNG files are created in a temporary folder and removed when the script finishes, unless -KeepExtractedFiles is specified.

## Visual translation inventory

The PowerShell diagnostic also exports the UI texture families that Episode I's converter knows how to draw through twins: the field windows and menus, terminal sheet, title objects and radar, battle status/menu/cursor, Network Casino sheets and the monitor sheets, plus the two font files. This is a targeted UI audit, not an export of every world texture.

Terminal page backgrounds are a separate format: the eight JPEG references are embedded inside each `.uml` page and do not appear as ordinary texture-twin files. The diagnostic therefore runs a second `zmod extract --raw` restricted to `data/umn/*.uml` and all standalone `data/**.jpg` / `data/**.jpeg` files, then calls `tools/translation/x1_uml_image_audit.py`. The helper validates the UML header and image offsets and reads the JPEG dimensions and byte length, and also inventories standalone `.jpg` and `.jpeg` files below `data/`. It writes a local JSON ledger containing only relative paths, slot/place IDs, offsets, dimensions, sizes and SHA-256 hashes. It never writes or prints image pixels or page text. The ledger is written outside the temporary extraction folder and remains available even when the diagnostic removes its temporary files.

Upload only the file named `x1-uml-image-ledger-*.json` when sharing this part of the audit. Do not upload the extracted `files/` directory or the report's local text examples. The page-image ledger lets us identify image duplicates and compare the visual resources without sharing the protected game content.

This does not by itself prove that a particular image is localized, nor that every runtime image has been enumerated. The in-game texture dump option remains necessary for content drawn from other containers or generated at runtime.

## Movie streams and cutscene captions

The isolated preservation runner has a `-MediaOnly` mode for a targeted follow-up that skips the already completed static-visual/UML extraction. With `-ExistingMainPack`, it reuses the previous isolated `main.zpk` and its sibling `render.zpk` read-only, avoiding another conversion and multi-gigabyte write; without that parameter it creates fresh isolated packs. It then compares every `data/movie/full/*.ipu` picture stream and `data/movie/mpeg2/*.pss` cutscene against the source ISO byte for byte. It also compares `data/movie/mpeg2/*.cap` caption scripts when they exist; this pattern is optional because neither retail disc ships `.cap` files. On success, only the small logs and isolated converted packs are retained; the raw movie extraction is removed. The normal mode still audits static visuals, UML/JPEG structure and movie media together. The ledger is the report's paths, sizes and hashes only: movie data and caption text are never uploaded or committed.

This boundary matters for localization: North American PSS cutscenes already have English subtitles burned into the video, while PT-BR subtitles can be supplied as separate `.cap` sidecars without re-encoding the video. The media audit therefore confirms that original video streams are preserved and that any caption files physically present in the input ISO were not lost; it does not by itself prove that localized `.cap` files are installed in the final Zohar mod layer.

## How to interpret it

The report counts rows/records and looks for a number of common Portuguese terms and accented characters. This is intentionally heuristic: it will miss Portuguese sentences without those signals, may classify isolated names/words incorrectly, and does not calculate a reliable translation percentage.

The Network Casino's `CASINO.res` resource strings are a separate data-table source: 51 prize records (`name` and `description`) and four coin-offer descriptions are exposed by `minigames/casino-prizes.csv` and `minigames/casino-offers.csv`. They do not add keys to the OV11 program table or its `casino.csv` bridge. These two tables are now part of the ID-only coverage ledger. The ledger also records the guide's speaker field, in addition to its dialogue. The presence of these tables confirms a safe editing path, not that the local PT-BR ISO contains translated values; that still requires a local source comparison.

**Important distinction for the program's text tables:** `menus.csv`, `battle.csv`, `title-and-terminal.csv` and the other program tables are read from the mounted Zohar file system. The native port keeps their English base in `games/x1/text/*.en.txt`, packed into `x1.project.zpk`; it does not automatically take these strings from the original PS2 executable on the user's disc. Thus, zero Portuguese signals in these tables means that the current Zohar table layer is English. It does **not** prove that the original PO.B.R.E./TransXeno patch omitted those translations. The patch may have changed strings embedded in the original PS2 program, while the native port uses its own C implementation and stable table IDs. Porting those translations requires extracting/mapping the patch's PT-BR values into a Zohar text-table mod. Scene tables are different: their strings come from script volumes on the converted disc, so their samples reflect the localized disc resources.

The presence of a font file or twin only means Zohar knows it and could export its pictures. It does not guarantee every screen uses that font or that every image changed by the translation is mapped. An image shown only after opening a menu, entering a battle or watching a scene may require a runtime dump. Images decoded directly by the game without going through the twin system need a separate investigation.

This report is an initial triage that does not require uploading an ISO, patch, executable or game asset. It does not inspect the original PS2 executable's embedded interface strings and does not inspect image pixels; the texture section reports only available twin exports and counts. Follow-up investigation can use the counts, resource names and small text examples it prints.

The added scene ranking sorts by the number of rows that match the heuristic, not by a translation-coverage percentage. A file with more rows can rank higher simply because it contains more text. The item-box audit reports zero-based row IDs from `field/item-boxes.csv`, the actual event-item ID in the `item` column, `count`, and `money`. The game ignores the item fields when `money` is nonzero; rows with `money=0` and `count>0` are counted separately as effective high-ID rewards. These row IDs are table indexes, not proof that a box is placed in a map. Compare them with independently verified map-unit `itemNo` references before drawing a reachability conclusion.


## Importing the executable's translated strings

The local bridge and font-aware adapter provide a controlled route for MAIN, OV01, a verified subset of OV02 pointer arrays, 295 exact OV10 card-game text addresses (11 in .rodata and 284 registered static arrays in .data), all 69 OV11 text keys, and the OV12 executable text subset. They do not edit the disc or create a pack.

1. In a local checkout of the external Xenosaga I extractor, run its read-only build inspection first. The user's saved ISO path is already supplied below; do not ask for it again:

   ```powershell
   $iso = 'C:\Users\Yago\Desktop\Demais pastas\xdelta\Xenosaga Episode I - Der Wille zur Macht (USA).iso'
   if (-not (Test-Path -LiteralPath $iso -PathType Leaf)) { throw "ISO not found: $iso" }
   python .\cli.py region --iso $iso
   if ($LASTEXITCODE -ne 0) { throw 'Disc inspection failed; stop here.' }
   ```

   Send the complete `region` report for review before generating bridge rows. Its `USA retail` label is based on the boot executable name and expected Episode I files; it is **not** proof that all overlays are byte-for-byte retail or that a translation patch has not been applied. The boot hash, symbol-table count and overlay inventory are the evidence needed to decide whether the static retail-address maps can safely be used. If `region` fails with a `TocError` on `XENOSAGA.00`, use the metadata-only fallback in the section above; do not assume the ISO is corrupt, and do not skip the boot/symbol/overlay checks.

   Important correction: `txfam_ovl.py dump --iso ... --out ...` is still a valid command in the current extractor. It produces the overlay/executable rows consumed by our bridge. This dump reads the boot ELF and root overlays via ISO9660 and is independent of the bigfile TOC parser. The extractor also has a newer full translation catalog/editor, but that is a separate workflow and is not a replacement for this bridge input.

2. After the `region` report or fallback metadata confirms the USA executable, a non-empty symbol table, and the required overlays, dump its rows locally:

   ```powershell
   python .\txfam_ovl.py dump --iso "$iso" --out "$env:TEMP\x1-rows.json"
   if ($LASTEXITCODE -ne 0) { throw 'The Xenosaga I overlay dump failed; send the error text, not the JSON file.' }
   ```

3. Download the fork's development branch without Git (or reuse your existing local checkout), then open PowerShell at its root. The ZIP URL below points specifically to `work/ptbr-compat`; the fork contains the bridge and its pinned text tables:

   ```powershell
   $fork = Join-Path $env:USERPROFILE 'project-zohar-ptbr'
   if (-not (Test-Path -LiteralPath $fork -PathType Container)) {
       # Git is optional: download the exact development-branch ZIP with PowerShell.
       $forkWork = Join-Path $env:TEMP ("zohar-fork-" + [guid]::NewGuid().ToString('N'))
       $forkZip = Join-Path $forkWork 'fork.zip'
       New-Item -ItemType Directory -Path $forkWork -Force | Out-Null

       try {
           [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
           Invoke-WebRequest -Uri 'https://github.com/mYagoSec/project-zohar-ptbr/archive/refs/heads/work/ptbr-compat.zip' -OutFile $forkZip -UseBasicParsing
           Expand-Archive -Path $forkZip -DestinationPath $forkWork -Force
           $forkSource = Get-ChildItem -LiteralPath $forkWork -Directory | Select-Object -First 1
           if ($null -eq $forkSource -or
               -not (Test-Path -LiteralPath (Join-Path $forkSource.FullName 'tools\translation\x1_ovl_table_bridge.py') -PathType Leaf)) {
               throw 'The downloaded archive does not contain the expected development-branch bridge.'
           }
           New-Item -ItemType Directory -Path $fork -Force | Out-Null
           Get-ChildItem -LiteralPath $forkSource.FullName -Force | ForEach-Object {
               Copy-Item -LiteralPath $_.FullName -Destination $fork -Recurse -Force
           }
       }
       catch {
           throw "Could not download/extract the Project Zohar PT-BR fork: $($_.Exception.Message)"
       }
       finally {
           if (Test-Path -LiteralPath $forkWork) {
               Remove-Item -LiteralPath $forkWork -Recurse -Force
           }
       }
   }
   elseif (-not (Test-Path -LiteralPath (Join-Path $fork 'tools\translation\x1_ovl_table_bridge.py') -PathType Leaf)) {
       throw "The folder exists but is not the expected Project Zohar checkout: $fork"
   }
   Set-Location -LiteralPath $fork
   ```

   Then make one mapping report per family. The reports contain the extracted source strings and must stay local. OV02 currently includes only 45 static pointer cells whose X1_TEXT_POINTER_CELL registrations agree with their source initializers; nested structs and writable byte buffers are excluded. OV10 adds 11 exact `.rodata` addresses plus 284 fixed-size initialized `.data` arrays. Each `.data` entry must match its pinned ELF extent, current fork declaration, exact `X1_TEXT_ARRAY_CELL` key registration and non-overlapping size; five registered cells without complete address proof and all writable/`.bss` buffers remain excluded. OV11 adds 60 gallery captions with explicit x1_ViewerText[record].text[field] registrations and an exact 30-by-2 pointer layout, plus nine exact ELF address/name mappings for the remaining poker and coin-exchange text symbols from `mini_g.c`. OV12 adds 36 RgWpnPicEntry name pointers at an eight-word record stride and 41 XrgEventWeaponEntry name pointers at a two-word stride; it also validates 87 exact address/name mappings against the existing OV12 text table. Eighty-six addresses come from recovered ELF symbol names; the last, `rg_robot_spec_unarmed`, is recovered from the exact eight-byte `.data` extent of `ov12/rg_robot_spec` (`0x00a4f5e0..0x00a4f5e8`), matching the source literal `UNARMED` plus NUL. The 41 event-weapon addresses must agree with the pointer-array map; the 36 picture-name labels remain structural-only because they are not recoverable as matching OV12 text keys in the decomp symbol file. The parser keeps empty word slots between pointer records and refuses source-layout drift:

   ```powershell
   python .\tools\translation\x1_ovl_table_bridge.py --family main --rows-json "$env:TEMP\x1-rows.json" --out "$env:TEMP\x1-main-map.json"
   python .\tools\translation\x1_ovl_table_bridge.py --family ov01 --rows-json "$env:TEMP\x1-rows.json" --out "$env:TEMP\x1-ov01-map.json"
   python .\tools\translation\x1_ovl_table_bridge.py --family ov02 --rows-json "$env:TEMP\x1-rows.json" --out "$env:TEMP\x1-ov02-map.json"
   python .\tools\translation\x1_ovl_table_bridge.py --family ov10 --rows-json "$env:TEMP\x1-rows.json" --out "$env:TEMP\x1-ov10-map.json"
   python .\tools\translation\x1_ovl_table_bridge.py --family ov11 --rows-json "$env:TEMP\x1-rows.json" --out "$env:TEMP\x1-ov11-map.json"
   python .\tools\translation\x1_ovl_table_bridge.py --family ov12 --rows-json "$env:TEMP\x1-rows.json" --out "$env:TEMP\x1-ov12-map.json"
   ```

   After all six reports are generated, print only aggregate counts (not the extracted strings) with:

   ```powershell
   $families = @('main', 'ov01', 'ov02', 'ov10', 'ov11', 'ov12')
   $summary = foreach ($family in $families) {
       $path = Join-Path $env:TEMP "x1-$family-map.json"
       $report = Get-Content -LiteralPath $path -Raw | ConvertFrom-Json
       [pscustomobject]@{
           Family = $family
           InputRows = $report.counts.input_rows
           MatchedRows = $report.counts.matched_rows
           Mapped = $report.counts.mapped
           UnmappedOrAmbiguous = $report.counts.unmapped_or_ambiguous
           Unmapped = @($report.unmapped | Where-Object status -eq 'unmapped').Count
           Ambiguous = @($report.unmapped | Where-Object status -eq 'ambiguous').Count
           Conflicts = $report.counts.key_conflicts
           Ignored = $report.counts.ignored_non_table_rows
       }
   }
   $summary | Format-Table -AutoSize
   ```

   Send back only this table and any error text. Do not send `x1-rows.json` or the mapping JSON files: they contain source strings extracted from the game disc.

4. Extract a clean base text tree with the same Zohar build/data set that will be used for the mod. For the mapped executable program tables, MAIN uses `text/menus.csv`, OV01 uses `text/battle.csv`, OV02 uses `text/title-and-terminal.csv`, OV10 uses `text/card-game.csv`, the OV11 gallery captions and poker/coin-exchange text use `text/casino.csv`, and the OV12 weapon-name, pause, AGWS selection, and related subset uses `text/agws-game.csv` (see [the table list](translations.md#the-text-tables-of-episode-i)). For example:

   ```powershell
   zmod extract --game x1 "C:\Work\x1-base" text/**
   ```

5. Generate the complete edited CSVs into a separate mod tree. The output path must end in the table's real name:

   ```powershell
   python .\tools\translation\x1_text_import_adapter.py --report "$env:TEMP\x1-main-map.json" --base-csv "C:\Work\x1-base\text\menus.csv" --out-csv "C:\Work\PTBR-Mod\text\menus.csv" --txcodec "C:\Work\Xenosaga1PythonExtractor\txcodec.py"
   python .\tools\translation\x1_text_import_adapter.py --report "$env:TEMP\x1-ov01-map.json" --base-csv "C:\Work\x1-base\text\battle.csv" --out-csv "C:\Work\PTBR-Mod\text\battle.csv" --txcodec "C:\Work\Xenosaga1PythonExtractor\txcodec.py"
   python .\tools\translation\x1_text_import_adapter.py --report "$env:TEMP\x1-ov02-map.json" --base-csv "C:\Work\x1-base\text\title-and-terminal.csv" --out-csv "C:\Work\PTBR-Mod\text\title-and-terminal.csv" --txcodec "C:\Work\Xenosaga1PythonExtractor\txcodec.py"
   python .\tools\translation\x1_text_import_adapter.py --report "$env:TEMP\x1-ov10-map.json" --base-csv "C:\Work\x1-base\text\card-game.csv" --out-csv "C:\Work\PTBR-Mod\text\card-game.csv" --txcodec "C:\Work\Xenosaga1PythonExtractor\txcodec.py"
   python .\tools\translation\x1_text_import_adapter.py --report "$env:TEMP\x1-ov11-map.json" --base-csv "C:\Work\x1-base\text\casino.csv" --out-csv "C:\Work\PTBR-Mod\text\casino.csv" --txcodec "C:\Work\Xenosaga1PythonExtractor\txcodec.py"
   python .\tools\translation\x1_text_import_adapter.py --report "$env:TEMP\x1-ov12-map.json" --base-csv "C:\Work\x1-base\text\agws-game.csv" --out-csv "C:\Work\PTBR-Mod\text\agws-game.csv" --txcodec "C:\Work\Xenosaga1PythonExtractor\txcodec.py"
   ```

   The mapping is deliberate: MAIN feeds `menus.csv`; OV01 feeds `battle.csv`; OV02 feeds `title-and-terminal.csv` for the 45 static pointer cells described above; OV10 feeds `card-game.csv` for 295 exact addresses: 11 `.rodata` entries and 284 proven static `.data` arrays described below; OV11 feeds `casino.csv` for the 60 registered gallery caption cells and nine recovered-address poker/coin-exchange messages; OV12 feeds `agws-game.csv`, combining 77 layout-checked weapon-name pointer cells with 87 exact address entries (41 event names are cross-checked against the structure, while the remaining addresses cover other OV12 text, including `rg_robot_spec_unarmed`). The executable's program tables use field face `font1`; OV01 rows may additionally use the dedicated `battle` grid or the ASCII tag font. The extractor decodes these rows with control mode `c0`, which the adapter also uses. `font0` is the scene/event-dialogue face and is not a valid choice for these program tables.

The adapter preserves the base CSV's IDs, contexts and original texts, and replaces only mapped `text` cells. It writes its refusal/warning report outside the mod tree (by default, one directory above it), including when zero rows can be encoded. Keep that report and the extractor dump out of the mod and out of Git: they contain source text and mapping metadata from the user's own disc. Do not move the report into `PTBR-Mod\text`.

Review every unresolved mapping and refusal. Locked rows are always refused because the extractor marks them as structural/reference-only. Hide-only rows are refused by default; `--include-hidden` exists only for individual rows proven to appear in the game. Codec warnings have a separate `--allow-warnings` opt-in. Never use either opt-in in bulk. Then run `zmod diff` and `zmod check` on the edited tree, and fix every rejected row before using the mod. `zmod check` remains the authority for Zohar IDs, placeholders/conversions, glyph support and fixed-size cells.

Coverage is intentionally limited at this stage to MAIN, 45 verified static pointer cells in OV02, 295 address-mapped OV10 entries out of 416 card-game keys, OV01, all 69 OV11 text keys (60 explicitly registered gallery caption cells plus nine address-mapped mini-game/coin-exchange strings), and 77 layout-checked weapon-name pointer cells plus 87 recovered-address entries in OV12 (123 distinct OV12 keys across the combined maps). The remaining 121 OV10 keys, including five registered cells whose address proof is incomplete, writable character buffers, other executable overlays, event-scene text, other binary data tables, fonts/glyphs and translated images/textures require separate verified mapping/asset work. The Casino's 51 prize rows and four coin-offer strings now have data-table export/import support, but are separate from the six executable-family maps and still need direct comparison against the user's PT-BR disc. The current automated tests use synthetic bridge/codec fixtures and a C++ raw-byte-tag round trip; they do not prove that a real dump from the user's patched disc has been imported or displayed in-game. The OV11 source map uses the extractor's pointer-reference order: x1_ViewerText has 30 records with two 32-bit pointer slots each, and the extractor numbers those slots at four-byte stride.


### OV10 recovered-address and static-array map

The bridge now combines 11 exact `.rodata` entries and 284 proven static `.data` arrays. The older local dump counts in the historical sections below predate this extension and must not be treated as the result of a refreshed report.

The OV10 bridge maps 295 exact text keys from the card-game overlay using the pinned
`ov10.renames.json` symbols and the exact `snake()` normalization in
`tools/port/text_pass.py`. The 11 original literal addresses are checked against their corresponding `.rodata` intervals. The additional 284 `.data` addresses are accepted only when their full fixed-size array extent fits the pinned `.data` section, does not overlap another mapped array, and matches the fork's exact `X1_TEXT_ARRAY_CELL(variable, X1_TEXT_OV10_KEY)` registration and initialized array declaration. The mapped
keys are `card_help_label`, `card_text_line_font_code`, `card_unowned_row_text`,
`card_deck_caption`, `card_junk_caption`, `card_play_discard_prompt`,
`cgp_discard_two_prompt`, `cgp_discard_one_prompt`, `cgp_block_event_prompt`,
`cgp_block_further_prompt` and `cgp_block_select_card_hint`.

The unusual `cardHelpLabel` declaration is a non-const C array, but its recovered
ELF address lies inside the `.rodata` interval for `ov10/card_play_sound1`; the
source references it only as an argument to `xglFontPrint`, with no write found
in the OV10 source scan. It is retained on that evidence, not because its type is
assumed immutable. The other ten entries are also inside their recorded `.rodata`
ranges. The bridge rejects a malformed evidence record or an address outside its
read-only interval.

These 295 addresses cover 295 of the 416 existing `ov10.en.txt` keys and feed
`text/card-game.csv`. The remaining 121 keys stay outside this map. Five registered cells are explicitly unproven and excluded; writable buffers and `.bss` storage also remain outside it. This static mapping
does not prove that a local ISO dump contains every row or that a PT-BR mod has
already been imported into the game.

### OV11 gallery-pointer boundary

The OV11 pointer bridge maps the 60 gallery caption cells explicitly registered through `X1_TEXT_POINTER_CELL(x1_ViewerText[record].text[field], key)`. The header declares 30 records, each containing two four-byte pointers (60 slots total); the extractor derives slot order from the pointer location at four-byte stride. The parser rejects duplicate or out-of-range registrations, and tests verify that all 60 slots are populated and their keys exist in `ov11.en.txt`. The nine poker/coin-exchange entries from `mini_g.c` are covered separately by the recovered-address map described below.


### OV12 weapon-name pointer boundary

The OV12 source bridge currently maps only `s_aWepPicTbl_0[*].name` in `rg_disp.c` and
`s_aWepTbl_0[*].weapon_name` in `xrg_event.c`. The first record type is verified as
32 bytes (8 four-byte words) with the pointer at offset 0; the second is 8 bytes (2
four-byte words), also with the pointer at offset 0. The mapper therefore places keys
at word slots 0, 8, 16, ... for the 36 picture records and 0, 2, 4, ... for the 41 event
records, preserving all intervening non-pointer slots as empty. It checks the C type
layout, array count, every initializer key, every explicit pointer registration and
the existence of all 77 keys in `ov12.en.txt`. Other OV12 text remains unmapped.


### OV11 recovered-address coverage

The nine remaining `ov11.en.txt` keys are all named symbols in the pinned `ov11.renames.json`: four poker stake prompts, the no-more-coins warning, continue prompt, double-or-nothing prompt, coin-exchange buy label and exit label. Their recovered addresses normalize through the exact `snake()` implementation used by `tools/port/text_pass.py` to the existing nine keys. `x1_ovl_table_bridge.py --family ov11` validates the address map and uses it alongside the existing 60-slot viewer registration. Together, the structural cells and recovered addresses cover all 69 OV11 text keys in the source table. This is a static key map, not proof that a particular local ISO dump exposes all 69 rows.


### OV12 recovered-address coverage

The OV12 bridge now combines the two validated structural pointer tables with a separate address map derived from the pinned public decompilation metadata. The map contains 87 exact address-to-key entries for existing `ov12.en.txt` keys: 86 are derived from recovered ELF symbol names and one is derived from the exact eight-byte `.data` extent assigned to `ov12/rg_robot_spec` in the pinned object layout. That extent (`0x00a4f5e0..0x00a4f5e8`) is exactly the seven-byte `UNARMED` literal plus its NUL terminator. It adds coverage for weapon-name references, the pause/hard-mode labels, AGWS selection messages and other visible OV12 strings. The 41 `event_weapon_*_name` entries overlap the structural event-weapon pointer table and are cross-checked. The 36 `rg_disp_s_a_wep_pic_tbl_*` labels remain structural-only, because no exact key for them is recovered from the decomp symbol map. The key `rg_robot_spec_unarmed` now maps to `0x00a4f5e0` by the object-layout evidence above. The address map contains only recovered addresses and Zohar keys, never extracted game text.

### First local bridge results (22 December 2026)

The user's USA disc produced 1,282 mapped source-string rows across the six reports: MAIN 382, OV01 799, OV02 5, OV10 2, OV11 8, and OV12 86. The six reports considered 1,308 rows in total. The remaining 26 report entries consist of 18 OV01 ambiguities and eight conflict rows (two MAIN, six OV01), representing four conflicting Zohar keys. There were no entries with status `unmapped` in this run. Note that `key_conflicts` counts conflicting keys, not rows; summaries must report `conflict` separately from `unmapped` and `ambiguous`.

The low local counts for OV02, OV10 and OV11 are not to be interpreted as complete coverage simply because static source maps contain more candidate cells/addresses. Audit owner, mapping method, font and hidden/locked flags before importing. The 1,282 are accepted bridge associations, not confirmed encodable CSV edits. The real codec, base CSV IDs, adapter refusals/warnings, `zmod diff` and `zmod check` are still pending. Do not upload or commit the local JSON reports.

### Second local bridge audit (22 December 2026)

The user's audit found no duplicate Zohar keys within any single family. Flag counts (hide/lock) were MAIN 85/50, OV01 37/16, OV02 0/0, OV10 1/0, OV11 0/0 and OV12 74/66; flags can overlap. The current mappings remain MAIN 382, OV01 799, OV02 5, OV10 2, OV11 8 and OV12 86. MAIN has two conflict rows; OV01 has 18 ambiguous rows and six conflict rows. The adapter now refuses every locked row unconditionally and accepts hide-only rows only with the separate `--include-hidden` opt-in after confirming they appear in game. Never enable the hidden or codec-warning opt-in in bulk.

The small OV02/OV10/OV11 totals and the OV12 owner `s_aWepTbl.0` (41 address-only mappings) require an audit of raw row owners and exact static-address presence. The source bridge expects structural owners `x1_ViewerText`, `s_aWepPicTbl_0` and `s_aWepTbl_0`; the period/underscore difference seen in the local OV12 output is only a hypothesis for a symbol alias until the raw owner histogram confirms it. OV10 currently exposes only two of its 11 candidate addresses. Do not change the bridge or infer additional matches from text similarity.

### Executable owner probe and clean base CSVs (22 December 2026)

The local owner probe found likely punctuation-only symbol aliases in OV02 (`moji00_0` vs `moji00.0`, `moji01_1` vs `moji01.1`, `mes_7` vs `mes.7`, `text_3` vs `text.3`, `text2_4` vs `text2.4`) and OV12 (`s_aWepPicTbl_0` vs `s_aWepPicTbl.0`, `s_aWepTbl_0` vs `s_aWepTbl.0`). These are candidates for a one-to-one normalized alias, not yet applied. OV02 `msg00_...` variables need address/record evidence; do not map them by name alone. The OV11 probe displayed only the 25 most common of 35 owners, so it did not establish whether an alternate viewer symbol is present.

Static-address presence: MAIN 384/547, OV10 2/11, OV11 8/9, OV12 86/87. An absent reference is not proof of a missing translation; it may simply not be exposed as a referenced string in this extractor output.

Using the same default Zohar data root as the earlier diagnostic, `zmod extract --game x1 --quiet ... text/**` successfully generated the clean base CSVs: menus 685 rows, battle 1,254, title-and-terminal 104, card-game 416, casino 69, agws-game 123. These counts match the earlier diagnostic snapshot. Base output is local under `%TEMP%\x1-zohar-base-babb94a78ded4fa59b5e089b6f9768c2\text\`.

Next, run the real `txcodec.py` adapter on all six reports without opt-in flags. The output CSVs remain draft/local until `zmod diff` and `zmod check` pass.

### Real txcodec adapter results (22 December 2026)

The six local adapter runs used the extractor's actual `txcodec.py`, the clean CSV bases exported by the user's installed Zohar 0.4.1 package, and default-safe flags (no `--include-hidden`, no `--allow-warnings`). Results: MAIN 297/382 encoded (85 hidden/locked refused); OV01 761/799 encoded (37 hidden/locked plus one codec-warning refusal); OV02 5/5; OV10 1/2 (one hidden/locked refused); OV11 8/8; OV12 12/86 (74 hidden/locked refused). Total 1,084 unique keys were encoded and 198 rows refused; no warnings were accepted. These are generated local draft CSVs, not yet accepted by Zohar. Do not promote flagged or warning rows automatically.

Next validate the generated edited tree with `zmod diff --game x1 <draft-root> <mod-folder>`, then `zmod check --game x1 <mod-folder>`. Do not pack or install until check has no unresolved errors and the rows/placeholder/cell-size output has been reviewed.


### First successful real Zohar table validation (22 December 2026)

The user corrected one real OV01 placeholder collision: the Portuguese string “Aumenta em 10% a chance de obter itens raros” contained `%a`, which the Zohar checker treated as a formatting conversion even though that cell has no arguments. It was changed to “Aumenta em 10 por cento a chance de obter itens raros”. The adapter regenerated `battle.csv`; a full CSV comparison confirmed that only this one ID changed and that the existing 38 refusals remained (37 hidden/locked, one codec warning), with zero accepted warnings.

The temporary backup copies were moved outside the mod's `text/` directory. A fresh `zmod diff` then compared exactly six intended CSVs and copied six text tables: `menus.csv` 297 rows, `battle.csv` 761, `title-and-terminal.csv` 5, `card-game.csv` 1, `casino.csv` 8 and `agws-game.csv` 12. `zmod check` completed with **0 errors and 0 conflicts**. This confirms the IDs, placeholders/conversions and cell constraints for these encoded rows in the six imported program tables; it does not prove complete Episode I translation coverage or in-game behavior.

Across all six adapter runs, 1,084 unique keys were encoded and 198 rows refused (197 hidden/locked and one codec warning); no opt-in flags were used and no warnings were accepted. Keep those rows excluded until individually audited. No ZPK was packed or installed; all generated mod trees, reports and backups remain local.

### Upstream 0.4.2 review (22 December 2026)

Upstream 0.4.2 was published at commit `b9614546a4ea3404fe13d57d6652da23225e16a6`. Its Episode I-specific fix changes HD font shadow/outline ordering under destination-alpha blending for field dialogue windows. The development branch already contains the exact upstream `games/x1/src/main/xgl_font.c` implementation and the identical `tests/test_x1_font_hd_shadow.c` test, registered in `tests/CMakeLists.txt`; no duplicate port was needed. Other 0.4.2 changes were not copied indiscriminately because the active task remains the Episode I translation. No upstream or fork `main` branch was modified.

Next: inspect the single OV01 codec-warning refusal and classify hidden/locked rows without bulk opt-ins, then continue the remaining executable, scene, data-table, font and asset coverage work.


### Second real codec and Zohar validation (22 December 2026)

The only OV01 codec refusal was `eth_name_domo_text` (source `ovl:OV01.OVL:a4d5e0`, font `battle`). Its text was `DOMO-β`, and the actual codec warned that beta draws nothing in the battle font. Replacing only that glyph with ASCII spelling produced `DOMO-Beta`. The adapter encoded 762 OV01 rows, refused 37 remaining hidden/locked rows and accepted zero warnings. A complete CSV comparison confirmed that this was the only changed ID.

The new six-table mod passed `zmod diff` and `zmod check`: exactly six text tables, **0 errors and 0 conflicts**. Updated family totals are **1,085 encoded keys and 197 hidden/locked refusals**, with no codec warnings accepted and no opt-in flags used. The 197 flagged rows remain excluded pending an individual safety/structure audit. No ZPK was packed or installed.

This validates the current encoded subset of the six mapped program tables only. It does not complete Episode I: scene and system script text (9,615 scene rows across 483 scene tables, plus system), binary data tables, the remaining executable text coverage, font/glyph patches, translated images/textures, and in-game verification remain outstanding.


### Meaning of the 197 flagged rows (22 December 2026)

The local adapter report contains 197 flag refusals: 65 rows with `hide` only and 132 with `hide+lock`; no row has `lock` alone. The public extractor implementation was inspected at `JessiGodsibb/Xenosaga1PythonExtractor`, commit `6ca3cfb008745a43b29f96dc8a7a4dceaa21d5e5` (`txfam_ovl.py`):

- `hide` is a classification that keeps non-player-facing rows out of the translation editor. It is not itself the extractor's structural write lock.
- `lock` is enforced by the extractor's validator: a row with a lock reason cannot be changed through its writer.
- The fork's bridge adapter deliberately refuses both flags. No flags were changed and `--include-hidden` was not used.

The 65 hide-only rows classify as 18 debug/format strings, 24 Japanese developer-tool labels and 23 fragments marked not word-like. The 132 hide+lock rows classify as 54 file paths/names loaded by the game, 77 internal identifiers and one pointer word that only resembles text. None of these rows was admitted to the PT-BR draft. Therefore the 197 refusals are not 197 missing player-facing translation lines; they are presently classified as developer/internal/fragment data. Keep them excluded.

Next work should move to visible-text coverage and remaining mapping gaps, rather than unlocking these rows in bulk.


### Explicit executable-owner aliases (22 December 2026; CI validation pending)

The real dump showed a small, structurally provable set of punctuation-only owner mismatches:
- OV02: `moji00.0` → `moji00_0` (3 present slots in a 4-pointer array), `moji01.1` → `moji01_1` (3/4), `mes.7` → `mes_7` (2/3), `text2.2` → `text2_2` (3/3), and `text2.4` → `text2_4` (3/4). These are backed by the fork's explicit X1_TEXT_POINTER_CELL registrations and index ordering.
- OV12: only `s_aWepTbl.0` → `s_aWepTbl_0` is in the alias allow-list (41 pointers at word offsets 0, 2, …, 80 within 41 8-byte records). Its structural pointer-index result must agree with the independent recovered ELF address map. `s_aWepPicTbl.0` also has 36 registered pointers at offsets 0, 8, …, 280, but `rg_disp.c` uses these values as image lookup identifiers via `strcasecmp`; they are not player-facing text and are deliberately not promoted to translation mappings.
- `msg00.0`, `msg00.1`, and `text.3` are deliberately not aliased: multiple candidate C variables/structures or duplicate row indexes prevent an unambiguous owner-to-cell association.

The bridge now has an explicit per-family alias allow-list, preserves each raw executable owner in `owner_table`, adds `canonical_owner_table`, and checks ELF-address and pointer-index candidates together. Regression tests cover the new aliases and the OV12 independent-evidence agreement. CI is pending; local reports and adapter imports must be regenerated and reviewed before changing the validated draft.


### OV12 image lookup identifiers are not translation text (22 December 2026)

Although the 36 `s_aWepPicTbl.0` pointers have a proven 32-byte record stride, `rg_disp.c` uses their strings only as image lookup identifiers in a `strcasecmp` comparison. The bridge intentionally does not alias this group into player-facing text mappings. A regression test covers that exclusion. Only `s_aWepTbl.0` remains aliased to cross-check the already recovered address map with registered pointer indexes; hide/lock flags remain enforced by the adapter.


### CI result for explicit owner aliases (22 December 2026)

Workflow `ci`, run [51048506269](https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/51048506269): the X1 overlay-to-table bridge tests, font-aware adapter tests, PowerShell 5.1 syntax check, and Windows tool installation all completed successfully. The overall `windows-x86_64` job was still running later build/test steps at the time of this entry; do not report the entire workflow as passed until its final conclusion is success.

### Current handoff checkpoint (22 December 2026)

Current tested code commit: 18ff0215c9126b2da7b1eb22a906986e0de75ea8; active branch latest at checkpoint is documentation-only commit 3a739a37b3bc063c489e2cb7cde743c98f958f30. Full continuation instructions and local paths are in the current checkpoint section of PROJECT_HANDOFF.md.

The new explicit alias bridge and regression tests passed CI's X1 mapping tests, adapter tests, PowerShell 5.1 syntax check and Windows tool installation. Workflow run 51048506269 remained in progress at the Build step; no failures were observed, but the overall CI result was not final.

The user has not run the newly provided PowerShell script that downloads the exact tested bridge commit, backs up the local bridge and regenerates OV02/OV12 local reports. Wait for its output. Expected counts: OV02 19 mapped, OV12 86 mapped; the 41 event-weapon entries must show elf-address+pointer-index; the 36 image lookup identifiers must remain excluded. Do not run import/promotion or alter the draft until those report checks pass.

After report success, run the real font-aware adapter into separate candidate outputs, verify new keys and flags, compare against the existing draft, then perform clean zmod diff/check. No ZPK has been created or installed.
### Updated real bridge reports (22 December 2026)

The user ran the local bridge refresh from tested code commit `18ff0215c9126b2da7b1eb22a906986e0de75ea8` successfully. New local report directory: `%TEMP%\x1-bridge-alias-review-09507bd959b843c4a5f0fa879c97e3f7\`.

- OV02: 19 mapped, 0 unresolved, 0 conflicts (14 additional mappings over the previous report).
- OV12: 86 mapped, 0 unresolved, 0 conflicts; all 41 `s_aWepTbl.0` entries are checked by `elf-address+pointer-index`.
- `s_aWepPicTbl.0` image lookup identifiers remain excluded.
- The prior local bridge was backed up to `%TEMP%\x1-ptbr-preserved-backups\x1-ovl-table-bridge-before-alias-20261222-084901.py`.
- No CSV was changed and no ZPK was packed or installed.

Next: run the real adapter on the regenerated OV02/OV12 reports into separate candidate outputs, no `--include-hidden` or `--allow-warnings`; verify flags, codec warnings, duplicate keys and CSV deltas against the original base and existing draft before promotion.

### Checkpoint correction — bridge reports are now generated (22 December 2026)

This supersedes the earlier note that the report-refresh script was still pending. The user's local script completed successfully: OV02 19 mapped / 0 unresolved / 0 conflicts; OV12 86 mapped / 0 unresolved / 0 conflicts. All 41 `s_aWepTbl.0` rows are checked by `elf-address+pointer-index`; image lookup identifiers remain excluded. No CSV was changed. Next: adapter audit into separate candidates, no opt-ins, then review and compare before draft promotion.

### Adapter outcomes and CI final status (22 December 2026)

Fresh reports were imported with the real txcodec into separate candidates, without `--include-hidden` or `--allow-warnings`:
- OV02: 17 encoded / 2 hidden-or-locked refusals / 0 other refusals / 0 codec warnings. Twelve rows are new versus the existing draft; five were already present.
- OV12: 12 encoded / 74 hidden-or-locked refusals / 0 other refusals / 0 codec warnings. All 12 encoded translations were already present in the draft.
- No new unflagged failures or codec warnings. Candidate merge was generated separately; original draft untouched.

The PowerShell script stopped while invoking `zmod diff` with `NativeCommandError` under `$ErrorActionPreference = 'Stop'`; it did not capture a process exit code, and `zmod check` was not executed. This is inconclusive for zmod itself; rerun diff/check with stdout/stderr redirected independently and capture exit status.

CI run [51048506269](https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/51048506269) completed successfully, including X1 bridge and adapter tests, PowerShell syntax check, Windows tools, Build, synthetic disc converter tests, and release archive. CI success is not in-game runtime verification.


### ZMOD validation for the alias batch passed (22 December 2026)

The separate merged candidate generated by the adapter passed:
- `zmod diff`: exit 0; six expected text tables were produced: agws-game (12), battle (762), card-game (1), casino (8), menus (297), title-and-terminal (17).
- `zmod check`: exit 0; zero errors and zero conflicts, six text files, no unexpected whole-file/member/picture/other/data-table forms.
- PowerShell displayed a `RemoteException` line while capturing native stderr, but zmod returned code 0; the diff and check both succeeded.
- No ZPK was packed or installed; the original draft remains untouched. The candidate/validation are in local temp path `x1-adapter-alias-review-4bbbb9acb46f4d809d185ff0d60a42e1`.

The bridge alias import milestone is closed. This is structural validation only, not an assertion that all X1 text/assets are translated or that the game has been runtime-verified.


### Latest continuation state after successful OV02/OV12 ZMOD validation (22 December 2026)

The executable-table alias batch is closed: OV02 19 mappings and OV12 86 mappings generated adapter candidates, with no unflagged refusals or codec warnings. OV02 added 12 new rows; OV12's 12 encoded rows were already in the previous draft. The consolidated candidate passed `zmod diff` and `zmod check` (both exit 0; 0 errors/conflicts).

Next work is not another repeat of the bridge tests. It is retaining the local diagnostic export and auditing the 483 scene CSVs / 9,610 rows and 36 data-table CSVs / 4,898 records that the earlier report found, including the unresolved `field/event-items.csv` 72-versus-255 discrepancy. Earlier counts of 2,796 scene rows and 375 data records with Portuguese heuristics are leads only, not coverage percentages. Keep all extracted strings local; share only aggregate counts and error messages.


### Refreshed local scene/data baseline (22 December 2026)

The user completed the diagnostic with retained local exports (`DIAGNOSTIC_EXIT=0`). Local root: `%TEMP%\\zohar-x1-audit-f8cafe0510ff4373b446650d3ef4014f\\`.

- 483 scene CSVs / 9,610 rows / 2,796 Portuguese-heuristic signals.
- Native program text: 2,654 rows / zero Portuguese-heuristic signals (expected English source layer; executable translation overrides are handled separately).
- 36 data-table CSVs / 4,898 rows / 375 signals.
- Only data-table row-count discrepancy against the published inventory is `field/event-items.csv`: 72 local records versus 255 documented. `zmod info` reports `evtitem.dat` as 9,216 bytes in `main.zpk`, exactly 72 × 128 bytes. The expected count is 255 × 128 according to the fork docs and independent extractor code/docs. Investigate original ISO source before classifying this as a converter truncation.
- Event item rows: 36/72 heuristic signals. Terminal pages 248/326; guide 59/135; keywords 6/245; mails 3/81; mail-tree 5/128; plugins 5/6; segment texts 11/64; item boxes 2/601.
- Selected assets only: 15 PNGs and four indexes; this is not a complete text-bearing texture inventory.

Executable candidate counts after OV02 aliases supersede pre-alias totals: 1,097 encoded and 199 hidden/locked refusals (1,296 mappings represented in aggregate). No flag opt-ins; no ZPK.


### Event-item mismatch — stronger code evidence (22 December 2026)

The current converted `main.zpk` contains exactly 9,216 bytes / 72 records in `data/karakama/evtitem.dat`. The user's separate raw zmod extraction confirms this exact length. Independent matching decompilation at `OpokXeno/xsg-i-decomp@5c0dc1cc877a11e797464171b2ce85fbcf2f174d` confirms 255 × 0x80 = 32,640 bytes are allocated and copied into the game, and records 39 item-box references above ID 72. This could cause missing event-item names if the current pack is consumed as-is. Do not pad or synthesize rows. Next compare original ISO entry bytes using tolerant read-only parsing of XENOSAGA.00, then trace conversion only if ISO and main.zpk sizes differ.

### 22/12/2026 — corrected scene ranking and provisional ISO EVTITEM comparison

Exact-filter scene audit (filter read directly from x1_ptbr_diagnostic.ps1):
- 483 scene files / 9,610 rows / 2,796 heuristic Portuguese signals.
- 281 files with signals; 202 without.
- ST: 312 files / 6,821 rows / 2,167 signals. SCE: 170 files / 2,787 rows / 629 signals. Other: one file / two rows / zero signals.
- Top files by absolute signals: ST2110 132/473; ST0060 81/228; ST1210 66/135; ST0160 63/183; ST0010 47/139; ST1211 44/93; ST2160 39/77; ST0140 39/88; ST1742 39/109; ST0511 37/67; ST1800 36/88; ST1802 36/90; ST1220 35/116; ST1080 32/71; ST0100 32/78. Heuristic signals are not a coverage percentage.

Provisional read-only ISO check found karakama/evtitem.dat once in chain 0 at sector 3537, uncompressed, 9,216 bytes / 72 records, SHA-256 ef8ae744e3e40a021b754609cf1b5386c3e4b7cb4f898c951321d3d3161433bd. The raw file extracted from main.zpk was byte-identical (same size and hash).

Parser caveat: the tolerant TOC scan parsed 8,613 records / 34 non-ASCII names, then stopped at truncated entry 0x0297ca. The decomp/extractor reference documents 8,573 chain-0 entries. The exact target was found before the stop, but the scan is not yet a completed TOC parse; repeat with full filler recognition for both Episode.1 and Episode.2 before closing this check.

Decomp source review shows 255 table slots × 128 bytes and a fixed 32,640-byte copy, while the actual file entry measured above is 9,216 bytes. xglCdReadFilePart rounds an uncompressed 9,216-byte read to 10,240 bytes; InitUwamonoSys then copies 32,640 bytes from WorkEnd. This appears to read beyond the bytes supplied by that file read, but the initialization/content of the rest of shared work memory is not yet proven. Keep this as a potential runtime concern, not a confirmed bug. dataEvtItmNameGet has no visible bounds check; upstream docs say IDs 73–255 have no names and 39 item-box rows reference IDs above 72. This is not proof those rows are reachable or displays are corrupted.

The matching ISO-entry/main.zpk bytes show no evidence of truncation along that recovered path; however, the incomplete TOC scan means the source measurement remains provisional. Do not pad/synthesize rows or modify the converter. Next: re-run a complete tolerant TOC parse with both filler patterns, then audit event-item IDs above 72 and their actual map-unit references. No local strings/assets were committed; no ZPK was created or installed.
### 22/12/2026 — complete TOC validation and item-box reference tracing

Full XENOSAGA.00 TOC parsing passed. TOC size is 169,984 bytes / 83 sectors; file entries stop at byte offset 168,196, immediately before the exact repeated `Hacked by BahaBulle (c)2016` filler. Parser counted 8,573 files and 74 directories, matching the reference. `karakama\evtitem.dat` appears exactly once at sector 3537, uncompressed, with 9,216 bytes / 72 complete 128-byte records. SHA-256 is `ef8ae744e3e40a021b754609cf1b5386c3e4b7cb4f898c951321d3d3161433bd`; local `main.zpk` raw extraction is byte-identical. This closes the ISO-versus-pack measurement; no conversion truncation evidence.

Item box source tracing:
- `field/item-boxes.csv` is exported with zero-based `id` and columns `kind`, `item`, `count`, `chance`, `money`.
- `kind=event_item` chooses event-item IDs in `item`; the 39 rows above 72 in upstream docs are table rows, not proof of 39 live map placements.
- `ItemUnitInfo.itemNo` is the 16-bit field at Uwamono args offset 2. `Unit.setArgs` writes the unit's argument bytes; offset 0 holds `mapType`, and `InitUwamono` dispatches type 4 to `InitItemBox`.
- `InitItemBox` treats `itemNo` as an index into the 601-row `ItemBoxTbl`; when opened, the code reads that row's kind/item and for category 10 calls `GetItemName` with the referenced event-item ID.
- Therefore the 39 high-ID table rows need a separate reachability test: identify the `itemNo` values actually supplied to item-box/item-symbol Uwamono units in scene/map data. Text translation CSVs are dialogue/text only and must not be treated as code-placement indexes.
- The code's fixed 32,640-byte copy vs the measured 9,216-byte file remains a potential read-past-file-buffer concern, but the rest of WorkEnd contents are not known; not a confirmed runtime bug.

Next: inspect the local item-box CSV without displaying text fields, report only zero-based row IDs and event-item IDs above 72, then trace those itemNo references in actual map-unit setup data. No ISO, local assets or ZPK changed; no ZPK was created/installed.

## ID-only text coverage ledger

For a more precise follow-up than the per-file heuristic counts, the scene audit can write a local
JSON ledger containing only scene/table paths, row IDs, field names and counts:

```powershell
$repo = Join-Path $env:USERPROFILE 'project-zohar-ptbr'
$root = Join-Path $env:TEMP 'zohar-x1-audit-f8cafe0510ff4373b446650d3ef4014f'
$diagnostic = Join-Path $repo 'tools\translation\x1_ptbr_diagnostic.ps1'
$helper = Join-Path $repo 'tools\translation\x1_scene_data_audit.py'

$patternLine = Get-Content -LiteralPath $diagnostic |
    Where-Object { $_.TrimStart().StartsWith('$ptPattern = [regex]') } |
    Select-Object -First 1
if (-not $patternLine) { throw 'Canonical PT-BR pattern not found.' }

$firstQuote = $patternLine.IndexOf([char]39)
$lastQuote = $patternLine.LastIndexOf([char]39)
if ($firstQuote -lt 0 -or $lastQuote -le $firstQuote) {
    throw 'Could not extract the canonical PT-BR pattern.'
}
$pattern = $patternLine.Substring($firstQuote + 1, $lastQuote - $firstQuote - 1)

$ledger = Join-Path $env:TEMP 'x1-ptbr-text-coverage-ledger.json'
python $helper --root $root --pattern $pattern --top 20 --ledger-out $ledger
if ($LASTEXITCODE -ne 0) { throw 'Coverage ledger generation failed.' }
Write-Host "ID-only ledger: $ledger"
```

The ledger lists only IDs whose text cells match the diagnostic's Portuguese heuristics. It covers
all 483 scene tables plus the player-visible text columns of terminal pages, mail subjects/senders,
keywords, plug-ins, guide lines, save-place names, segment labels, event-item names/descriptions,
and the system script. It does not include the text itself, the scene's speaker/context, or
reference-only columns such as the mail tree and item-box references. Missing optional tables are
reported separately.

A signal is not proof that an entire row is translated, and a row without a signal is not proof
that it is English. This is an ID-level triage ledger for comparing known translated portions with
the remaining candidate rows; review the actual text locally before editing it. The destination
must be outside the extraction root so the diagnostic cannot overwrite the user's extracted files.

## Network Casino fixed-resource text

The local Episode I diagnostic also extracts `data/tanaka/CASINO.res`. The fixed-resource adapter exposes its player-facing text as `tables/minigames/casino-prizes.csv` (51 prize rows) and `tables/minigames/casino-offers.csv` (four coin-offer rows). The PowerShell report prints the extracted row counts and warns when either expected count is missing; it does not classify the strings as translated merely because the tables exist. The diagnostic reads the resource through `zmod` and keeps extracted CSVs and any text samples local. Do not upload or commit the ISO, resource bytes, CSVs or report samples.


## ISO-to-Zohar raw resource identity audit

The helper `tools/translation/x1_resource_identity_audit.py` compares selected resources directly between the user's translated Episode I ISO and the raw files exposed by the current Zohar data root. It covers the 17 fixed files behind Episode I's data tables (battle, shops, menus, field, Network Casino and terminal metadata), all terminal UML pages, the guide's `event*.txt` files, and all scene `.evt` containers.

Run `zmod extract --game x1 --raw` with the same patterns listed in `EXACT_RESOURCES` and `RESOURCE_PATTERNS` inside the helper. Then run the helper with:
- `--iso`: the original translated ISO;
- `--extractor-root`: the local Xenosaga1PythonExtractor folder (for the ISO TOC and ARX reader);
- `--extract-root`: the folder passed to `zmod extract`, containing `files/data/...`.

The audit handles Episode I's local TOC filler marker, reads the relevant chain entries, expands ARX-compressed source entries with the extractor's decoder, and compares each resulting byte sequence with the matching `--raw` file. It prints only resource paths, byte counts, SHA-256 hashes for differences, and aggregate totals. It never prints dialogue, names, descriptions, CSV cell contents, or other resource payloads.

Interpretation:
- `ALL_SELECTED_RESOURCES_BYTE_IDENTICAL` means every selected resource was found once in the ISO and in the Zohar raw extraction, and their bytes match exactly.
- `REVIEW_REQUIRED` identifies missing files, duplicates, decode errors or byte differences. A difference is not automatically a translation defect: some resources may be intentionally transformed by conversion and must be reviewed individually.
- This is a preservation audit, not a language detector. It proves that bytes survived from the ISO into the current Zohar data layer; it does not by itself prove that every string is displayed correctly in-game.

All extraction and comparison outputs remain local. Do not upload or commit the ISO, raw resource files, extracted CSVs or report contents. The helper and its synthetic manifest tests contain no game data and are safe to keep in the repository.


The local PT-BR ISO may use the marker `Hacked by BahaBulle (c)2016` repeated from the marker's first occurrence, which can begin at any byte offset in a TOC. The upstream extractor's stock filler check assumes a global phase based on the file offset; the audit wraps that check locally to recognize a complete repeated tail beginning at the current parser position. It does not ignore malformed entries or relax filename validation. A synthetic regression test covers a marker beginning at a non-aligned offset.


### Verified local result — 929 selected resources

The user ran the corrected audit against their original PT-BR ISO and the existing Zohar 0.4.2 `--raw` extraction. Result: `AUDIT_COMPLETE: YES` and `ALL_SELECTED_RESOURCES_BYTE_IDENTICAL`.

- Selected ISO resources: 929; selected Zohar raw files: 929.
- Per-chain counts: chain 0 = 748, chain 1 = 92, chain 2 = 89.
- Byte-identical: 929; differences: 0; missing from Zohar: 0; raw-only: 0.
- ARX read/decompression errors: 0; duplicate ISO paths: 0; duplicate raw paths: 0; exact manifest entries missing from ISO: 0; empty wildcard groups: 0.

This verifies exact preservation for the manifest described above: the 17 fixed data-table resources, terminal UML pages, guide `event*.txt` resources, and scene `.evt` containers. It is not a full-disc audit and does not include image/texture/audio/video resources. Do not infer that all visual assets are preserved from this result. The selected 929 files need no reimport or new translation based on byte identity alone.


## Visual source and standalone JPEG preservation audit

The visual source manifest used by `x1_resource_identity_audit.py --visual` includes the original X1 texture sets, font sheets, model/effect resources and containers, plus:
- `data/umn/*.uml`: complete terminal pages, including their embedded picture payloads;
- `**.jpg` and `**.jpeg`: standalone JPEG artwork anywhere under the game's data tree, including `data/title.jpg`.

The UML pages are compared as complete source files in the byte-identity audit. The companion `x1_uml_image_audit.py` separately checks their embedded JPEG references and standalone JPEG structure, recording only paths, offsets, dimensions, byte counts and hashes. Full-motion `.pss` and `.ipu` files remain outside this static visual audit and require a separate movie-specific comparison.

### Fresh, isolated local run

Use the new `tools/translation/x1_visual_preservation_audit.ps1` from the fork. It first converts the user's ISO with `zconv convert` into a newly created folder, verifies that `main.zpk` and `render.zpk` exist, extracts only the visual manifest from that new main pack using `zmod --raw --keep-going`, and runs both local audits. It refuses to reuse an existing work folder and checks for 16 GB of free space by default. Set `-WorkRoot` to a drive with sufficient space; only lower `-MinimumFreeSpaceGB` after checking the real space required.

Example from Windows PowerShell 5.1 (replace only the local executable/extractor paths as needed):

```powershell
$repo = Join-Path $env:USERPROFILE 'project-zohar-ptbr'
$iso = 'C:\path\to\your-translated-xenosaga-episode-i.iso'
$zconv = 'C:\path\to\verified-fork-build\zconv.exe'
$zmod = 'C:\path\to\verified-fork-build\zmod.exe'
$extractor = 'C:\path\to\Xenosaga1PythonExtractor'
$work = Join-Path $env:TEMP ('zohar-x1-visual-' + [guid]::NewGuid().ToString('N'))

& (Join-Path $repo 'tools\translation\x1_visual_preservation_audit.ps1') -IsoPath $iso -ZconvExe $zconv -ZmodExe $zmod -ExtractorRoot $extractor -WorkRoot $work
if ($LASTEXITCODE -ne 0) {
    throw 'A auditoria visual não fechou sem erros; consulte os relatórios locais na pasta de trabalho.'
}
```

The runner does not use `%APPDATA%\\zohar\\data\\x1`, does not alter the source ISO, and does not create or install a mod pack. It keeps its conversion, raw extraction and logs under the new work folder, including after an incomplete run. `--keep-going` lets the audit collect independent results after an individual output failure, but any extraction failure still prevents a clean final status.

A byte-identical source result confirms preservation in the newly converted `main.zpk`; it does not compare decoded PNGs or the derived `render.zpk` twins byte-for-byte, because those are transformed representations. Their runtime appearance still needs visual/in-game validation. Do not share the ISO, packs, raw files, JPEGs, UML pages or extracted game data. Keep all results local and report only summary counts, paths of discrepancies and hashes.


The alternate `**.jpeg` filename pattern is informational/optional: the audit compares those files when the ISO contains them, but does not reject an ISO that stores its standalone JPEGs only as `.jpg`. All texture/model/effect/container patterns and the `.jpg` coverage remain required; a missing required pattern still produces `REVIEW_REQUIRED`.


## Whole-disc metadata inventory (local only)

Use `tools/translation/x1_disc_inventory.py` to inventory the translated Episode I disc without extracting resource payloads. It walks the ISO9660 directory tree, parses every available X1 archive-chain TOC, and scans the non-ISO9660 tail for sector-aligned layer-1 MPEG-2 stream boundaries. The JSON contains only paths and numeric metadata (chain, offsets, sizes, extension/family labels and membership in the existing selective audit manifests); the companion summary contains counts only.

Run from PowerShell 5.1 or a terminal with Python 3.9+:

```powershell
python tools/translation/x1_disc_inventory.py --iso "C:\path\to\translated-xenosaga-episode-i.iso" --extractor-root "C:\Users\Yago\Xenosaga1PythonExtractor" --output-dir "D:\Zohar-MediaAudit\disc-inventory"
```

The output directory must be new and must remain local. The scan does not call entry payload readers, decode ARX resources, export CSV/text values, create images, or write to the ISO or Zohar packs. It does not claim that file extensions prove semantic content or translation state. Existing data/visual/media audit matches are shown as coverage of their current selective manifests, not as a complete translation-coverage claim. Layer-1 video output contains stream boundaries and sizes only.

Keep `disc-inventory.json` and all reports on the user's PC; do not attach, upload, or commit them. Share only the aggregate console lines when requested.

## Aggregate metadata triage (local only)

After the whole-disc metadata inventory, use tools/translation/x1_disc_triage.py to cross-tab archive TOC entries by extension, first two path components, existing audit-manifest coverage and documented resource role. The script reads only the local disc-inventory.json; it does not open the ISO, resource files or any payload. The TXT report contains aggregate counts and directory groups, never individual resource paths or contents.

```powershell
python tools/translation/x1_disc_triage.py --manifest "D:\Zohar-MediaAudit\disc-inventory\disc-inventory.json" --output "D:\Zohar-MediaAudit\disc-inventory\disc-inventory-triage.txt"
```

Use a new output filename. The summary separates:
- coverage by extension and directory, including covered/uncovered totals and overlapping manifest scopes;
- still-unclassified extensions and the directory/extension combinations that need review;
- path-aware hints for mixed .bin containers and source-backed semantic groups.

The hints are triage aids, not a language detector or proof of in-game display. In particular .jnt/.fpk are skeleton/motion resources, .sed/.smd are sound/music sequences, .uml pages combine text and embedded pictures, and the .bin role depends on its directory. Scene .txt files are resource-loading scripts; data/umn/event*.txt files are terminal guide text.

Keep the JSON and TXT reports local. Do not attach, upload or commit them. Only aggregate console output should be shared for review.

## Follow-up after the first aggregate triage (26/12/2026)

The count-only triage clarified which uncovered extensions are not localization text:
- The 568 files under data/scene with .txt are scene resource-loading command scripts, not dialogue. The 20 data/umn .txt files are terminal guide text and were covered by the current text/data manifest.
- Scene dialogue and event messages live in the .evt Java-class script volumes. The port has a parser/exporter/importer for shown string literals; the .evt files are covered by the selected text/data identity scope. The previous 929-resource identity run confirmed all selected resources byte-identical.
- The 209 .id files under data/map are collision/layout geometry and locator groups, not language data.
- .jnt/.fpk are skeleton/motion assets; .sed/.smd are sound/music sequences. They are outside the current text, visual and movie manifests but are not unclassified dialogue.

The triage also exposed two path-coverage questions that must be separated from localization:
- 108 .pss files exist, but only 103 matched the current media manifest; 5 are outside data/movie/mpeg2/*.pss.
- 24 .bin files are under data/carddata; 6 matched the current visual manifest and 18 did not. The visual selector currently contains only the direct-child pattern data/carddata/*.bin, so nested paths need to be inspected before widening the manifest.

New triage code commit: 5556c6bcf43685ab7f59524da9cc6696b5d41ab4. The report now groups priority formats by their full parent directory as well as the first two path components, while still printing counts only and no filenames. It includes source-backed hints for map .id and MPEG-2 .pss. The local inventory JSON is reused; no second ISO scan is needed.

Run the updated tool against the existing local JSON, using the new commit-pinned script:

```powershell
$ErrorActionPreference = 'Stop'
$root = 'D:\Zohar-MediaAudit\disc-inventory-d5b11a7debd74a49a4d62d2ef14867af'
$tool = Join-Path $root 'x1_disc_triage.py'
Invoke-WebRequest -UseBasicParsing -Uri 'https://raw.githubusercontent.com/mYagoSec/project-zohar-ptbr/5556c6bcf43685ab7f59524da9cc6696b5d41ab4/tools/translation/x1_disc_triage.py' -OutFile $tool
python $tool --manifest (Join-Path $root 'output\disc-inventory.json') --output (Join-Path $root 'disc-inventory-triage-parent-groups.txt')
```

Share only the count report. Keep the JSON and full report local. Do not widen any identity-audit selector until the exact parent-directory groups are reviewed.
## Targeted follow-up for nested card chains and battle PSS (26/12/2026)

The path-aware triage found 18 nested card-game `.bin` chains outside the previous direct-child selector, plus five MPEG-2 program streams under `data/yamamoto/mv` outside the earlier `data/movie/mpeg2/*.pss` selector. Prior successful visual/media identity results remain valid for their original selected sets; they do not include these additional resources.

Code commit `ecee02f69e28e33201ce21e0551e98d5bd686cad` updates the identity helper: visual selection now includes `data/carddata/**.bin`; media selection includes `**.pss` in every game directory; and repeatable `--pattern GLOB` arguments support narrow, explicit supplemental identity comparisons. The custom result label is `ALL_SELECTED_CUSTOM_SOURCES_BYTE_IDENTICAL`.

After CI #152 succeeds, use the existing `main.zpk` in read-only mode and extract only `data/carddata/**.bin` and `data/yamamoto/mv/*.pss` into a new local raw folder. Run the helper with those same two `--pattern` arguments. The metadata inventory expects 24 card bins (six already included in the older visual audit and 18 additional nested bins) plus five PSS. This targeted pass should be reported separately until its actual local counts are known; do not repeat the 20,778-file visual extraction or reconvert the ISO.

Further source-backed classification from `games/x1/src/ov12`: `.r2d` names four AGWS/weapon-selection picture lists; the reader decodes records into named BXX pictures with position, alpha and display fields (`rg_select_agws.c`, `rg_piclist.c`). `.rpl` identifies `particle_effect.rpl`, read as named particle-effect essence records (`rg_effect_env.c`). Six `.info` names are identified: robot specification, shot, weapon, motion, background and camera configs. They are structured minigame data, not established dialogue. The seventh `.info` remains without an identified consumer.

Source review classifies the 84 `data/matumoto/*.dat` resources as field-map parameters and the 77 `data/mtnpack/*.arc` resources as cutscene motion packages. The seven `data/nisimori/*.info` records are structured minigame configuration; six consumers are identified and one remains without a located consumer. `data/carddata/card.dat` is different: its 148 card definitions contain player-facing name/caption offsets (and the currently documented descriptions are null). The nested `data/carddata/deckdata/*.dat` resource remains without a confirmed parser. The separate `data/carddata.new` path still has no identified source consumer.


## Supplemental source-identity coverage (26/12/2026)

A local, read-only comparison selected 171 additional resources from the translated Episode I ISO and the raw extraction of the existing Zohar `main.zpk`: 84 field-map `.dat` files, 77 cutscene motion `.arc` packages, seven `.info` records, two card-game `.dat` files, and the standalone `data/carddata.new`. All 171 matched byte-for-byte; there were no missing, different, decode-error or duplicate paths. The report and extracted files stayed on the user's PC.

The standard text/data identity manifest now includes these same directory-scoped patterns so later preservation audits cover them by default. In particular, byte identity for `data/carddata/card.dat` proves that the port's raw card-name/caption table is preserved from the ISO; it does **not** by itself prove that those strings are Portuguese. `card.dat` is a separate player-facing data table, not the `card-game.csv` overlay text catalog. Do not translate or rewrite it unless the ISO itself contains a PT-BR variant that requires a demonstrated runtime integration fix.
