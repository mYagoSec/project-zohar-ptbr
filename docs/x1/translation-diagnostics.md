# Local diagnosis of the PT-BR translation

This report uses the packs already converted by Project Zohar. It is intended for a modified Episode I disc that starts and displays part of the translation, but still shows English text, fonts or images in some places.

The tool is tools/translation/x1_ptbr_diagnostic.ps1 and runs in Windows PowerShell 5.1. It calls the zmod.exe included in a normal Zohar distribution.

## Running it

Open PowerShell at the repository root and run:

    powershell.exe -NoProfile -ExecutionPolicy Bypass -File ".\tools\translation\x1_ptbr_diagnostic.ps1" -ZmodExe "C:\Path\to\Zohar\zmod.exe"

The -ZmodExe argument is required. By default, zmod searches for data in the directory configured by Zohar itself. When the data is in a different root, add:

    -DataRoot "C:\Users\YourUser\AppData\Roaming\zohar"

The report can also inspect a texture dump collected during a game session:

    -RuntimeTextureDump "C:\Path\to\dump"

The report is saved by default to %TEMP%\zohar-x1-ptbr-diagnostic.txt. To preserve the temporary CSVs exported by zmod, use -KeepExtractedFiles; this is not needed for normal analysis.

## What it collects

- Text tables: scene dialogue volumes, system scripts, menus, battles, title/terminal, minigames and sound driver.
- Binary data tables: battle, weapons/items, shops, skills, techniques, save points, boxes, event items, terminal pages/lists/plugins and guide text.
- Selected image twins: data\font0.tex, data\font1.tex, data\endou\cfwin.xtx and data\yajima\title_obj.xtx.
- Presence of the main font and text-table files in the game's resource map.
- PNG/index counts in an optional runtime dump folder.

The extraction does not use --raw and does not copy raw game files. Selected CSV and PNG files are created in a temporary folder and removed when the script finishes, unless -KeepExtractedFiles is specified.

## How to interpret it

The report counts rows/records and looks for a number of common Portuguese terms and accented characters. This is intentionally heuristic: it will miss Portuguese sentences without those signals, may classify isolated names/words incorrectly, and does not calculate a reliable translation percentage.

**Important distinction for the program's text tables:** `menus.csv`, `battle.csv`, `title-and-terminal.csv` and the other program tables are read from the mounted Zohar file system. The native port keeps their English base in `games/x1/text/*.en.txt`, packed into `x1.project.zpk`; it does not automatically take these strings from the original PS2 executable on the user's disc. Thus, zero Portuguese signals in these tables means that the current Zohar table layer is English. It does **not** prove that the original PO.B.R.E./TransXeno patch omitted those translations. The patch may have changed strings embedded in the original PS2 program, while the native port uses its own C implementation and stable table IDs. Porting those translations requires extracting/mapping the patch's PT-BR values into a Zohar text-table mod. Scene tables are different: their strings come from script volumes on the converted disc, so their samples reflect the localized disc resources.

The presence of a font file or twin only means Zohar knows it and could export its pictures. It does not guarantee every screen uses that font or that every image changed by the translation is mapped. An image shown only after opening a menu, entering a battle or watching a scene may require a runtime dump. Images decoded directly by the game without going through the twin system need a separate investigation.

This report is an initial triage that does not require uploading an ISO, patch, executable or game asset. It does not inspect the original PS2 executable's embedded interface strings and does not inspect image pixels; the texture section reports only available twin exports and counts. Follow-up investigation can use the counts, resource names and small text examples it prints.
