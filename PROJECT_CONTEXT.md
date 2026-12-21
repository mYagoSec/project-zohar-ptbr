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
- Commits `3004549dbbfeded2131b5a4268f93b8cfc88cfe5` and `c7574a758cb47e6d9c9bd5d73340cfec5e0d272c`: extended the shared synthetic disc fixture to encode packed entries and added an Episode II conversion test for a valid ARX stream whose directory size is wrong.
- Commits `6cb3350c23b49b1d23a98ef0c681458f48bed269`, `096f1b345ac5154348b24921760c12a77184f179`, `061b0bb7ce90e4476261362592707a45bea19731`, `17dd0ba3809a44c993bf62bd3347d0749ac5338b` and `518c78b01457890ba6796c14716e714a42bf8755`: introduced a shared `ArxError` classification and propagated it to both converters. The decoder now distinguishes invalid headers, output sizes above 64 MiB, invalid prefix codes and streams truncated beyond allowed padding. Tests cover these cases; Episode I's integration test now expects the specific invalid-prefix-code reason.
- Commits `36ff0c3cd8e5e99f2b1c27152c01711644a3b97c`, `71211a7abb54c78aac4d03a707c874973a61a25e`, `f303cecd256cbbe32d324d8c3d1bbf42a48467d1`, `1f7180d1bc948fc2313409bff4510e3b9e53c38d`, `9c2d50a5c7204e599911efea4c554f7dce6cad4f` and `1320fe1f11fac56b4b3c1f228d128547896ea6e1`: expose and report the ARX header's declared packed size alongside the archive directory's stored size, and test the value in both Episode I and Episode II conversion fixtures.

The converter still rejects the failing file. No validation has been removed and no damaged data is silently accepted. The test has been added but still needs to be run in a build/CI environment.

## Episode II converter note

`games/x2/convert/x2_convert.cpp` also uses the shared ARX decoder. Its behavior is not identical to Episode I: the Episode II converter attempts expansion only when `zgc::arx_is_packed()` recognizes the payload, otherwise it stores the data as-is. Commit `8c49fab1b340530bcdce0f3160421299e457712b` adds the same detailed failure diagnostics to Episode II while preserving that distinction. There is not yet a dedicated synthetic Episode II regression test for this error path.

## XTX/render-pack audit

After the main pack converts, Episode I builds `render.zpk` by parsing XTX texture sets and decoding their uploads into texture twins. The parser is shared code:
- `engine/include/engine/zgc_xtx.h` and `engine/convert/zgc_xtx.cpp`
- `games/x1/convert/x1_xtx.h` is Episode I's include of the shared parser.
- `tests/test_x1_gsmem.cpp` already covers valid XTX round-trip/load behavior and rejects bad magic, header/file-size disagreement, truncated files, out-of-range tables/rectangles, overflowing packet lengths, insufficient pixel payloads, zero dimensions, misaligned VRAM offsets and invalid transfer headers.
- `tests/test_x1_texture_twin.cpp` covers conversion of synthetic texture sets to render twins.

No XTX validation has been relaxed. The current confirmed failure happens earlier in the main-pack ARX expansion. If that is resolved and the render-pack builder then reports a problem for `data\\char\\citi\\bar_m.xtx`, capture that separate error before changing the XTX parser.

## Investigation plan

1. Run the test suite and build the Windows version from `work/ptbr-compat`.
2. Re-test the user's Episode I disc and capture the new detailed `bar_m.xtx` diagnostic.
3. Establish whether the issue is an invalid/unsupported ARX stream, a truncated stream, or a disagreement between the ARX header and archive directory.
4. Implement only the compatibility rule supported by that evidence, with tests. Do not bypass ARX validation globally.
5. After the main pack converts, check the render-pack path for compatibility with translated/modified XTX textures.
6. Inspect Episode II's independent converter and the available PT-BR patch data.
7. Test the Episode III `xs3-ptbr.zpk` mod with the current upstream version, separately from the Episode I/II disc-patch work.

## CI and local package workflow

The upstream `.github/workflows/ci.yml` originally skipped configure/build/artifact steps on a manual run when the optional `tag` field was empty; it only prepared the FFmpeg cache. That made the earlier manual-build instructions incorrect.

The work branch now changes manual workflow dispatch behavior:
- Manual dispatch always configures, builds, packages and uploads a GitHub Actions artifact, even with an empty tag.
- Manual dispatch enables `ZOHAR_BUILD_TESTS` and runs `test_x1_convert`, `test_game_convert` and `legal_scan_archive`.
- A new `publish` input defaults to `false`. A manually dispatched build is not published as a GitHub release unless the user deliberately enables publishing and supplies a tag.
- The Release tag workflow remains as upstream for deliberate tagged releases.
- The release legal-scan allowlist now accepts the root-level `recomplauncher.json`.
- The package comments, build guide and bundled README explain the optional local RecompLauncher use.

No workflow run has been dispatched from this conversation, so these steps and the new tests remain unexecuted.

## Current status

- Fork created; `main` is at the upstream `0.4.1` commit.
- `work/ptbr-compat` created from that same upstream commit.
- Episode I detailed ARX diagnostics and synthetic regression tests (directory/header size mismatch, invalid prefix code, truncated stream, invalid header and excessive output size) are committed.
- Episode II now reports detailed ARX diagnostics and has a synthetic end-to-end size-mismatch test; its existing packed-header detection behavior is unchanged. The shared decoder identifies its exact failure class.
- ARX diagnostics also report the packed size declared by the ARX header, allowing comparison with the archive directory's stored size.
- The XTX parser and render-twin tests were audited; no XTX validation has been weakened.
- Optional local RecompLauncher manifest and package installation rule are committed. It is not a catalog submission and is not listed publicly.
- Manual Actions builds now have a safe build-only default, run converter and package-audit tests, and retain a downloadable build artifact.
- Root cause of `bar_m.xtx` remains unknown until the new diagnostic is run against the user's disc.
