# Internal Windows update 0.31.0 — 2026-12-30

The workstation trial can proceed from the installed 0.30.0 using **Quick update**.
Back up work first. Older versions cannot open format 6 saves. This is a local unsigned
test package. Public baseline `v0.29.13` remains unchanged. Include both internal
versions when preparing a future public changelog.

## Implementation and scope

The [earlier checks](2026-12-30-windows-implementation.md) cover media intake, grouping,
editor focus, section joins, Windows file handles, saved keys and the project selector.
The [workstation plan](2026-12-29-windows-work-plan.md) records the trial scenarios.

- `95e8c32` routes new GUI saves to `workstate/` and processing files to
  `intermediate/` under the application state directory. New project results use
  `asr/`, `audio/` and `exports/` under the chosen destination. Older queues keep
  their paths. See [saved work](../gui/saved-work.md) and [backups](../gui/backups.md).
- `d863fbf` retains playback WAV files for videos by default. A project can opt out.
  Playback supports individual timed blocks and compatible original WAV files.
- `7af2680` and `380904c` record the exact path and digest of generated work, require
  explicit removal confirmation, preserve files referenced by other saves and report
  their names. Originals, exports and ASR outputs stay in place. Unknown or changed files,
  legacy locations and unregistered copies require separate care. If the catalog check
  is incomplete, including unavailable directories or a full 20-entry location history,
  the operation removes only the selected save. Copies outside known catalogs cannot
  be detected. Clearing the view and switching projects do not run cleanup.
- `98152b9` adds activity indicators during project operations and guards against
  stale list responses. `a3dfc53` sets the internal test version and records the changes.

## Checks

- WSL Ubuntu-ProjectB, Python 3.12.14. Ruff and formatting passed on 348 files.
  mypy passed on 142 source files. The default suite passed 1,671 tests with
  53 skips and two known warnings about fork in the concurrent revision test.
  A check against a reused environment initially found installed package metadata
  for 0.30.0. A fresh offline sync from the pinned lock in the build checkout
  confirmed that both the source version and installed package metadata are 0.31.0.
- Nine isolated loopback Chromium phases covered projects, tracks, drops, invalid IDs,
  save, restart, concurrent edits, variations and editors. The Polish dialog test
  cancelled deletion, removed one of two linked saves, checked the exact shared
  filename and remaining save name, then removed the last reference. It confirmed a
  blank queue after removing the active project and restarting. Separate unit tests
  covered custom catalogs, unavailable or malformed catalogs, links, edited files,
  retained WAV, shared files, unrelated data and exports.
- The layout checks covered 128 stage layouts across EN/PL, both themes, full and
  half windows and 100% and 200% zoom. Zoom control visibility, pointer reset and
  scroll restoration were checked separately.
- A five-second synthetic MP4 went through FFmpeg and a test ASR engine. After
  removing that test video, retained audio was readable at the beginning, middle
  and end after reopening. The block interval test used 500–1000 ms.
- The Windows wizard passed 52 self-test checks. The desktop and Python sources
  extracted from the Windows payload passed 82 checks at save and 80 after full
  shutdown and restart with the existing Windows dependencies in a temporary
  installation. The synthetic input kept its original path. No managed copy appeared.
  Removed the temporary installation and its separate WebView2 profile.

## Package identity

The WSL build used a clean Git checkout of
`a3dfc537f852b6e79b7d22512e2148e0fdd15776`, .NET SDK 10.0.405 and the pinned
toolchain. The build checksum list passed. Verified 286 Windows archive members,
CRC, manifest hashes, 277 Git files and 34 packaged guides. The embedded Windows ZIP
matched the verified Windows payload byte for byte. The delivery ZIP contains the EXE,
`TEST-PL.txt` and `SHA256SUMS.txt`. The copy in Downloads was read back on Windows.

| Item | Bytes | SHA-256 |
| --- | ---: | --- |
| `EwP-Transcripts-0.31.0-Windows-test.zip` | 136517210 | `701a4fe2c9004004f18ec699b87e4bf89d618e703f3f4831ceb181a12944feeb` |
| `EwP-Setup-0.31.0.exe` | 142586990 | `24d2906bdd198ba9c3c2e57c3571598a0e2c26dacb8c6aced765f8727bb53156` |
| Embedded Windows payload | 77101804 | `8a369fe82618c568ae3825d149e73f3f9f9ff99ba33ca5547c07c4536266f9eb` |

## Manual trial remaining

The installed 0.30.0 was left in place. Verify the actual update, file chooser
sharpness at the affected DPI, physical Explorer drop, long input names and progress,
save and close after a rejected plan, real GPU transcription and block playback.
Start with the two affected recordings before scaling up. Music-related ASR errors
remain a separate investigation. Keep restricted course material private. No paid
provider calls, private course media, remote CI, publication or website changes
were part of this test. No public release qualification or attestation was performed.
