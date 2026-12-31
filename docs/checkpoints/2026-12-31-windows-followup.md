# Internal Windows update 0.31.2 — 2026-12-31

The owner installed [0.31.0](2026-12-30-windows-update.md) and confirmed picker clarity,
a physical drop on the button, the grouping prompt, pending files after restart and
additions during processing. The next local trial goes directly from 0.31.0 to 0.31.2.
The 0.31.1 build from `ce9a57d` was superseded before delivery. The public baseline
remains `v0.29.13`. Retain all intermediate entries for a future cumulative changelog.

## Export and queue

An ASR result was marked completed, but the queue reported `INVALID_CANONICAL_RESULT`.
The original speaker resolver rejected words when neither word nor segment had a speaker
and no single active speaker was available. This stopped automatic export. The metadata
supports that diagnosis without attributing the missing assignment to music or duration.
The existing result, queue and installation were left in place. No recovery was attempted.

- `cb0c465` prefers the word, then the segment, then a sole active speaker. Otherwise it
  uses a separate editable speaker in derived outputs and review. It reports the word
  count in the queue, preserving source words, timing and original JSON.
- `cb06161` makes the recording queue a drop area, gives each planned job its own row,
  separates queue actions and adjusts wrapping, descriptions and project type weight.
- `246def9` and `a4fd038` support changes to language and speaker count for waiting
  local jobs or after cancellation, with source and destination checks. Retry can
  rejoin a live local queue. A paused queue needs a resume, and cloud work needs explicit
  consent. The EN/PL [transcription guide](../gui/transcribe.md) covers synchronized
  mono tracks, speaker suffixes, grouping, separate recordings and job settings.
- A separate long-form test in 0.31.1 stalled for over seven minutes in the optional
  subtitle partitioner. `b282be7` stops extending candidates past the hard line limit
  and records a single next boundary per suffix. Overlapping end times alone do not
  end the search. All 1,200 seeded comparisons matched the earlier partitioner.

## Checks and limitations

- WSL, clean 0.31.2 checkout, pinned tools and Python 3.12.14. Ruff and formatting
  passed on 349 files and mypy on 143. The default suite passed 1,679 tests with
  53 skips and two known warnings from the concurrent revision test.
- A synthetic 795-segment fixture had 16,380 words and seven missing word speakers.
  Two resolved at segment level and five retained the separate label. All six formats
  exported in 2.15 seconds in the final run. Token order, IDs, timings, last word,
  review preparation and application and unchanged base bytes passed. This measures
  export on a generated fixture and excludes model inference.
- Eleven local browser scenarios and 128 layout combinations covered the UI changes
  before the subtitle optimization. Checks included drop, grouping, independent plan
  rows, cancel/edit/retry, settings after restart and editor position. No subsequent
  change to the GUI or packaged guides.
- The final Windows wizard passed 52 checks. The first desktop run on each build
  encountered a WebView2 process failure during the local provider availability test.
  The 0.31.2 test crash dump placed the fault in the RivaTuner overlay module
  `RTSSHooks64.dll`. The external overlay configuration was left unchanged.
  Fresh isolated profiles passed 82 checks at save and 80 after restart on both builds.
  The temporary desktop used the existing Windows dependencies, synthetic WAV and
  original file path. Temporary installations and their WebView2 profiles were removed.
- Manual update, actual display review, physical drop on the expanded target and a
  fresh GPU run remain open. Use a new project with an empty results directory to
  avoid skipping a completed result. Start with automatic speakers, then check the
  single-speaker setting on another waiting lecture. Check the default outputs,
  playback, review and optional subtitles. No cloud requests or private media replay.

## Package identity

The only distributed local test ZIP contains the unsigned installer, `TEST-PL.txt`
and `SHA256SUMS.txt`. Source `fc40b06d9e63ab91c09281d10921ffb7189d645f` was built only
in WSL. Verified the build checksum list, 287 Windows archive members and CRC,
278 source/control files against Git, 34 guide copies, byte-identical embedded Windows
payload and readback of the delivered ZIP and its members on Windows.

| Item | Bytes | SHA-256 |
| --- | ---: | --- |
| EwP-0.31.2-windows-x64.zip | 77107392 | `27d09ad9c787b409f5535d75f0f5c5b18d4124e60c4d603d33c13c63db2aff23` |
| EwP-Setup-0.31.2.exe | 142592110 | `42f11a296d1c2773ac501eb873892b7597adec4ea415487d1d6ecbb284cc38b0` |
| EwP-Transcripts-0.31.2-Windows-test.zip | 136521708 | `7b195492f14041444016c117223c0962f7cf9d383ee2d52183c782ed9ed99a45` |
