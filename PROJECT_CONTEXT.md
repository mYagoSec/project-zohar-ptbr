# Project Zohar PT-BR — Project Context

## Purpose

This fork is a personal-use development fork of [OpokXeno/project-zohar](https://github.com/OpokXeno/project-zohar). Its goals are to improve compatibility with Brazilian Portuguese Xenosaga disc translations and modified discs, make translation packs usable where the Project Zohar mod system supports them, and preserve the upstream Project Zohar features and fixes.

Do not include, upload, or distribute game ISOs, copyrighted game data, extracted game assets, or BIOS/firmware files. Test with copies supplied by the user.

## Upstream and branch policy

- Upstream: `OpokXeno/project-zohar`.
- Fork: `mYagoSec/project-zohar-ptbr`.
- Upstream baseline: release `0.4.1`, commit `edad942ec37448c0740d9e282a8aaea24f88583e` (20 December 2026).
- `main` remains aligned with the upstream baseline unless the user explicitly asks otherwise.
- Work happens on `work/ptbr-compat`.
- At the start of each future work session, check the upstream releases, tags, and commits. Port relevant upstream changes into the work branch before continuing.

## RecompLauncher: personal use only

The user wants to run their own local build from RecompLauncher. They do **not** want this fork submitted to or listed in the public RecompLauncher catalog.

Use RecompLauncher's local-build workflow (Settings → Developers → Developer tools → Add a build). A local build is added from a folder containing the executable and `recomplauncher.json`; it appears in the user's local Library and is not downloaded, updated, moved, or deleted by the launcher. Do not submit this fork to the catalog or create public catalog metadata.

The fork now has an optional `recomplauncher.json` that starts `zohar.exe` on Windows or `zohar` on other desktop systems. `cmake/Package.cmake` installs it beside the program in release packages. Zohar's own launcher remains responsible for choosing/converting the user's disc; RecompLauncher simply starts Zohar. This packaging integration has not yet been tested in a real RecompLauncher session.

## Confirmed Episode I conversion issue

The user encountered this conversion error:

```text
The conversion failed.
(packed file does not expand to its directory size: data\char\citi\bar_m.xtx)
```

The same failure was reproduced with:
1. An already translated Brazilian Portuguese Episode I ISO.
2. A North American original ISO patched with the PO.B.R.E./TransXeno xdelta patch.

This means the failure is not limited to one unknown pre-translated ISO image. It does **not** yet identify the precise cause.

In `games/x1/convert/x1_convert.cpp`, the old condition combined two distinct cases:
- `zgc::arx_expand()` fails to decode the ARX stream.
- ARX expansion succeeds, but its output size differs from the size stored in the archive directory.

The current generic error did not show which case happened.

### Diagnostic work already committed

On `work/ptbr-compat`:

- Commit `35aab4233ff1afc841f1070b27b39ad0e93a0ca7`: expanded the error details for packed-file conversion failures. It now reports whether expansion failed or the sizes disagree, along with stored size, ARX header size (when the header is valid), directory-declared size, expanded size (when available), and zero words read past end.
- Commit `3d9b3850e7ef5a14076ff2f1249be7504295f304`: added a synthetic conversion test that changes only the archive directory's declared unpacked size and checks that the diagnostic reports the mismatch.
- Commit `88da17e9a9e324cc32b15b30fa6b0b63e5d97229`: added a second synthetic conversion test that corrupts the ARX stream with a reserved invalid code and checks that the decode-failure diagnostic is distinct from the size-mismatch diagnostic.

The converter still rejects the failing file. No validation has been removed and no damaged data is silently accepted. The test has been added but still needs to be run in a build/CI environment.

## Episode II converter note

`games/x2/convert/x2_convert.cpp` also uses the shared ARX decoder. Its behavior is not identical to Episode I: the Episode II converter attempts expansion only when `zgc::arx_is_packed()` recognizes the payload, otherwise it stores the data as-is. Commit `8c49fab1b340530bcdce0f3160421299e457712b` adds the same detailed failure diagnostics to Episode II while preserving that distinction. There is not yet a dedicated synthetic Episode II regression test for this error path.

## Investigation plan

1. Run the test suite and build the Windows version from `work/ptbr-compat`.
2. Re-test the user's Episode I disc and capture the new detailed `bar_m.xtx` diagnostic.
3. Establish whether the issue is an invalid/unsupported ARX stream, a truncated stream, or a disagreement between the ARX header and archive directory.
4. Implement only the compatibility rule supported by that evidence, with tests. Do not bypass ARX validation globally.
5. After the main pack converts, check the render-pack path for compatibility with translated/modified XTX textures.
6. Inspect Episode II's independent converter and the available PT-BR patch data.
7. Test the Episode III `xs3-ptbr.zpk` mod with the current upstream version, separately from the Episode I/II disc-patch work.

## Current status

- Fork created; `main` is at the upstream `0.4.1` commit.
- `work/ptbr-compat` created from that same upstream commit.
- Episode I detailed ARX diagnostics and two synthetic regression tests (directory/header size mismatch, invalid ARX stream) are committed.
- Episode II now reports the same diagnostic details when it chooses to expand an ARX payload; its existing packed-header detection behavior is unchanged.
- Optional local RecompLauncher manifest and package installation rule are committed. It is not a catalog submission and is not listed publicly.
- Root cause of `bar_m.xtx` remains unknown until the new diagnostic is run against the user's disc.
- The diagnostic test and RecompLauncher local-build registration still need to be run/verified.
