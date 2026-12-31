# Internal Windows update 0.31.3 — 2026-12-31

The owner installed [0.31.2](2026-12-31-windows-followup.md). Export with missing
speaker attribution succeeded. A different recording with one speaker selected reached
a single-channel pipeline with mixed stereo. The exception occurred before ASR.
The installed program, original media, existing projects and saved jobs remain unchanged.

## Changes

- `58d9b47` uses the existing FFmpeg channel measurements before dispatch. Confirmed
  dual mono uses channel 0. For one local recording set to one speaker, mixed or
  ambiguous stereo uses both channels and automatic diarization. Separated channels
  retain independent streams. The decision stays local to the job and is recorded as
  `STEREO_SPEAKERS_AUTO`. Cloud pricing, consent and provider selection are unchanged.
- `60cb57f` separates holding a waiting job from cancelling running work. A late hold
  request cannot cancel an already running job. Editing language and speaker count
  checks paths and destination without another full media dry run. The worker locks
  and verifies the source against its original digest at dispatch. Completed recording
  selection moved to the Status column. `99ef988` verifies placement while polling.
- `e67ffbf` exposes removal directly in the project picker, including unavailable
  entries. Confirmation covers the save, verified intermediate files, retained audio
  and unshared, hash-matched media copies in the managed project folder. Originals,
  ASR results, exports and changed or shared files stay in place. Unknown catalogs
  outside the app's recorded locations cannot be checked.
- `97602e4` and `0d4f809` reserve space for roles, versions and temporary files.
  Output name budgets include the Windows directory prefix and UTF-16 code units.
  A short digest separates truncated titles. The long-title browser test caught
  unnecessary shortening in the first version. Names that fit now remain intact.
- `4f77fce` separates TXT paragraphs at pauses of at least 2.5 seconds, after five
  sentences or at a 120-word limit. Speaker changes still start their own blocks.
- `136ee61` narrowly excludes the reported Polish caption credit from newly written
  raw derivatives only when the entire final segment and its words match, no speaker
  or overlap is present, and the gap is at least five seconds. The queue reports
  the start time. Canonical and review text are preserved. Verified exports respect
  the revision. The heuristic cannot establish what was actually said and does not
  resolve the broader music and speech issue. `af822aa` updates EN/PL offline help.

## Verification

- All compilation ran in WSL. The first suite identified one missing warning catalogue
  entry. Added it to the technical catalogue outside the payload and repeated the
  tests with the build's unchanged application code. Ruff and formatting passed on
  352 files and mypy on 144 source files. The final suite passed 1,694 tests with
  53 skips and two known fork warnings in the concurrent revision test.
- Actual FFmpeg tests with generated dual mono, mixed and right-only WAVs and a
  long-name mixed stereo MP4 checked working audio, selected channels, speaker dispatch
  and default outputs. Speech, alignment and diarization engines were doubles.
  Six exports and review passed on a 16,380-word synthetic fixture.
- Eleven browser scenarios covered selection, grouping, rejection, concurrent edits,
  review, drop, project removal and job options including restart. An additional live
  polling test checked waiting versus running actions, column placement, keyboard focus
  and eight localized dialog entries. Layout checks covered 128 stage combinations.
- Windows passed 52 wizard checks, 82 desktop save checks and 80 after restart with
  existing dependencies and synthetic input in a temporary profile. Confirmed no
  managed copy of the native file. Removed the test installation and profile.
- Pending manual checks include the affected GPU recording, retained audio and
  review of actual long lecture exports. No training media, cloud inference, public
  release, tag, publication or website update was used for this trial.

## Package identity

Clean source `cc2c95cbd4a89b0e48b3be3f5a6f7dc3d9c8c411`. Verified the build hashes,
288 Windows archive members and CRC, 279 Git files, 34 guide copies and the embedded
Windows ZIP. The local update ZIP contains an unsigned installer, `TEST-PL.txt` and
`SHA256SUMS.txt`. Windows readback verified the kit and all three members.
Public baseline `v0.29.13` remains unchanged.

| Item | Bytes | SHA-256 |
| --- | ---: | --- |
| EwP-0.31.3-windows-x64.zip | 77113951 | `2fcbc539713a89b42e1a2bed7b89c7bc355757138201ab7781125c492f43b545` |
| EwP-Setup-0.31.3.exe | 142598766 | `489929282ec0878d89557db18a3620b81c0a23f1b257b4488de3ee0b6127fbff` |
| EwP-Transcripts-0.31.3-Windows-test.zip | 136528299 | `b9693abc35afc382ee0ad909d1225ad0a3f418ed3cbd10da27245f5f7c38589c` |
