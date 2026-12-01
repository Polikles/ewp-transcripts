# Windows0.26.4 workflow confirmation — 2026-12-01

Active follow-up to 2026-12-01-installer-selftest-model-cache.md. Owner continued the specifically
reviewed HF-gate exception and updated successfully. Raw reports remain private outside Git in
incoming/windows-0.26.4. No owner media/real keys/profile/dumps requested or collected.

## New evidence and scope

Latest installer report20261201-100536 confirms managed preparation and successful completion:
- existing pinned local models preserved, no download/HF token required;
- language/tokenizer preparation10:03:34.608–10:03:49.922;
- sequential offline synthetic stages: ASR, alignment_pl, alignment_en, diarization;
- automatic diagnostics completed10:05:09.989; installation ready10:05:24.157.
The report does not independently qualify visual progress layout. Setup's FFmpeg reuse checks
all pinned hashes first; the previous0.26.3 native probe also matched all11 files at7.1.5.
No need to delete native/model files or force downloading again to satisfy a checklist.

Owner reports Settings telemetry/configuration results as disabled, including WebView2 flags;
real local large-v2 transcription works; close/reopen behaves correctly. Preserve these as owner
observations. Exact speech alignment/embedding/export detail was not separately supplied; no
recording/results payload is needed to invent or extend that qualification.

Full disconnected application workflow NOT PERFORMED: owner needs internet for current work.
Deferred, not PASS/FAIL, not cancelled or risk-accepted. Python-worker synthetic offline checks
are narrower than full OS/native application operation with external connectivity unavailable.
Traffic observation still PENDING: earlier report had0 seconds/0 processes. Do not treat the
Settings result or successful online local transcription as evidence of no outbound traffic.

## User-requested change and simpler test ownership

Remove the redundant final sentence/clause about inability to disable all required diagnostic
information from EN/PL Settings UI, retaining the concise Windows-controls-diagnostics statement.
Technical boundaries and immutable archived reports remain unchanged. Source-only Unreleased
copy change: current installed0.26.4 retains its existing wording until a future app build.

Checklist2 and3 are AUTOMATIC and interpreted on the VM from reports; no manual flag transcription
or repeated heavy test required. The installer self-test failure concerns synthetic wizard
fixtures, not completed real runtime/model diagnostics. Do not repeat the entire installation,
SetupOnly or TestLocalWorkflow merely to clear that failure for this workstation evidence.

Checklist7: existing packet wrapper with InstallRoot and ObserveSeconds180, without SetupOnly or
TestLocalWorkflow. Owner opens EwP, prepares a short local-only job, runs wrapper, then starts the
queue when prompted. Internet stays connected; script changes no firewall/network policy and
collects only named private reports. Agent interprets processes/addresses; owner only confirms
that transcription occurred during the sample. Zero attributed processes is not an egress pass;
short TCP/UDP/detached service limits remain. Send result ZIP to incoming/windows-0.26.4.

Updated guide/checklist separates automatic checks, script-plus-start observation and actual
manual offline scenario. Existing packets stay byte-immutable; user must not replace template/
scripts in the downloaded packet because its checksum manifest would reject changes.

## Checks and next

Full standard local gate1324 PASS/20 skipped/2 existing fork warnings; Ruff/format/mypy127 files
PASS. UI change only shortens two string literals; no new tests mirror that reversible copy edit.
No WPF/candidate rebuild or new native/model/paid/provider operation performed in this work.
Record returned traffic evidence, then prepare the next EN comparison as warranted; offline full
workflow remains explicitly deferred. No final report/policy approval inferred, no PL/policy
finalization or attestations/release/publication started. No push/Actions. All V1–V4 preserved.
