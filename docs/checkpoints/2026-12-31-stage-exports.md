# Internal Windows update 0.31.4 — 2026-12-31

The workstation has [0.31.3](2026-12-31-stereo-queue.md) installed. The owner will install
the test update. The public baseline remains `v0.29.13`. No release, tag, push or site change.

## Project removal

The open project was deleted, but the explicit-save flag still blocked navigation when
the user closed the report. Separately, five of seven remembered catalog directories
were unavailable at inspection. Missing catalogs prevent the shared-file check from
completing. Deleting the save in this case deliberately retains working files and media
copies. Do not infer the contents of unavailable catalogs or prune that history automatically.

`999cc29` identifies the open project before confirmation, releases the busy flag on
completion and opens a blank project on dismissal. The report distinguishes the deleted
save from protected files and gives the number of unavailable folders when known. The
test created a synthetic offline folder reference, watched for browser prompts and
verified that the old project stayed deleted. The unsaved-change guard remains enabled.

## Recording selection and exports

- `77c134f` puts selection to the left of the clickable completed status. Tests cover
  geometry and label clicks in Polish and English.
- `f7ac470` and `c9cc6b3` keep model actions on the correction screen and offer two
  batch exports in review. Without manual edits, use each recording's latest LLM
  correction if available, otherwise ASR. A present but invalid revision fails validation.
  Manual export uses the latest saved and verified revision, never an editable draft.
  Both paths check lineage and revision type. Audit JSON files cannot count as revisions.
  A partial selection shows the eligible count before export and preserves all checkmarks.
- `c5d00d9` updates EN/PL guides and bundled copies. The [export guide](../gui/outputs.md)
  lists source selection and destinations.

## Speech presence assessment only

The local WhisperX path uses pyannote voice activity detection before recognition.
WhisperX merges intervals for decoding. A word timestamp within such a chunk does not
prove that speech occurred there. The inspected installation also has the Silero v6
ONNX asset bundled with faster-whisper and its CPU runtime. A second local pass could
compare speech windows on the working audio against aligned text intervals, with
context across boundaries and bounded audio blocks for long recordings. A negative
detection can miss quiet speech. A positive detection cannot verify the actual words.
Compare silence, music, quiet speech, overlapping speech and speech over music before
deciding any future handling. No additional detector was run or enabled. The narrow
0.31.3 rule stays unchanged.

A mono WAV with speaker count 2 reached diarization with 2 requested speakers.
The local pyannote adapter passes this as `num_speakers`. A one-channel mix can
contain both voices. Simultaneous speech and short interjections still need review.

## Verification

- Built only in WSL from clean source `8be91652fb152728416464b415e4ba80911786b5`.
  An older scratch environment reported 0.31.0 in installed package metadata.
  Recreated the environment from the build source and confirmed 0.31.4 in both places.
  Ruff and formatting passed on 352 files, mypy on 144 source files. Full offline suite
  passed 1,694 tests with 53 skips and two known warnings about fork in a concurrent test.
- Synthetic audio with FFmpeg covered mono with two speakers requested, dual mono,
  mixed stereo, a silent left channel and a long-name stereo video. Used doubles for
  recognition, alignment and diarization. Verified six exports and review on 16,380 words.
- Eleven browser scenarios passed, plus 128 stage layouts, live queue polling, localized
  controls and TXT/SRT exports from ASR, verified edits and a synthetic LLM candidate.
  A separate three-recording browser run exported 1, 2 and 3 saved revisions in sequence.
  Unverified recordings stayed selected. No live model or paid provider calls.
- Windows passed 52 installer checks, 82 desktop save checks and 80 after restart with
  existing dependencies. Removed the isolated test installation and its WebView2 profile.
  No owner media was processed. GPU recognition and visual acceptance on the owner's
  display remain manual.

## Local delivery

Verified 288 Windows archive members, CRC and hashes, 279 Git files, 34 guide copies
and the Windows archive embedded in the EXE. Read back the three delivery members on
Windows. The update contains the unsigned installer, `TEST-PL.txt` and `SHA256SUMS.txt`.

| Item | Bytes | SHA-256 |
| --- | ---: | --- |
| EwP-0.31.4-windows-x64.zip | 77116569 | `41a2c4f54a41b172c2b81aa1116c8fba5d825396fe2eb140f780e5fd909bb1d8` |
| EwP-Setup-0.31.4.exe | 142601326 | `934fa64f5c8e0e50f0d4519c653deaf6f0e8cf454d96ab2553e65cb8aa080614` |
| EwP-Transcripts-0.31.4-Windows-test.zip | 136531475 | `2722e2b3e4bd8a802ee2d3b616deb2a5bd4c21b21759a51c239639442cfab918` |
