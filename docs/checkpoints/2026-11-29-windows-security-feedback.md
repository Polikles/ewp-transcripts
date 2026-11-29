# Windows security feedback — 2026-11-29

Status: corrected local0.26.4 READY; report EN v4 archived draft. Candidate0.26.3 is NOT accepted.
Previous checkpoint: 2026-11-28-native-security-test-candidate.md.
Incoming raw reports remain private outside Git in incoming/windows-0.26.3.

Owner: installer host check/update/clean setup ran, but GUI stayed a long page with Loading footer,
no workflow/sidebar and failed close readiness; repeated updates used about64 GB and Apps estimated73 GB.
After uninstall/reinstall about16 GB. User media/state are not requested for investigation.

Returned evidence: installer self-test FAIL (host result permits next), actual PS5.1 parses pass.
Native probe PASS: exact Python/FFmpeg files, synthetic PCM and nested-HTTP refusal, RTX3090/CUDA,
synthetic ASR/PL+EN alignment/diarization; synthetic OS credential roundtrip PASS. ACL snapshot of
work-state/outputs has protected inheritance/no broad grants. ObserveSeconds=0, processesSeen=0:
NO network observation and no real-speech/offline workflow acceptance can be inferred.

Work: reproduce actual browser startup, fix initialization ordering/DOM assumptions; isolate
installer tests from existing user installs; bounded runtime retention and hard-link-aware size.
Prepare a new immutable candidate after tests. Preserve all prior binaries/reports/source evidence.

Required report tradeoff: explicit online preparation of language/tokenizer data and synthetic
model tests takes longer during installation, increasing offline readiness later; it cannot prove
all third-party paths or guarantee correct vendor behavior. Missing files must fail, not silently
download during normal local processing. ML residuals stay under third-party boundary.

Sequence remains fixes/retest and next EN report → owner acceptance → PL and EN/PL policy →
attestations/release preparation. NO PUSH/Actions/paid calls/private audio.

## Source checks before build

Full gate1324 passed/20 skipped/2 existing fork warnings, Ruff/format/mypy127 files PASS.
Integration19 PASS/4 deselected. Real served-JS Chromium10 cases PASS (zero page errors/external
browser requests; synthetic provider replies). Checks cover all EN/PL light/dark workflow
sections, correction/translation route binding and reset, saved route recovery, hostile basename
rendering, JS native save-close readiness and reload without queue start. Native Win32 remains
owner pending. Initial sandbox socket failures were rerun outside sandbox; stale editable-version
metadata was rebuilt to0.26.4 before the passing gate.

Disk diagnosis: seven historical versions in removal log; prior policy deliberately retained
one functioning environment per version. Windows registry estimate also summed each uv hardlink
pathname and was written before cleanup. These explain growth/overcount, not a measured64 GB
of unique allocated blocks; no owner-disk forensic scan is claimed. New retention is active+one
genuine older version; same-version repair keeps that pointer. Unknown user files remain; model
cache is not pruned. Unknown old-version residues and shared caches can remain legitimately.

Content-free evidence: 2026-11-29-windows-security-feedback-evidence.json. Raw inputs and curated
checks remain private outside Git. Previous reports/deliveries unchanged.

## Ready delivery

Code/source008abd0d537e22aba4296bf04a607d0984eee491; separate EN v4 report commit500ca2c.
Local self-contained Windows/Ubuntu cross-build completed without warnings. No Windows0.26.4
execution claimed. Exact final bundled app files also passed the10-group Chromium regression.
All ZIP member digests, clean source/version, AMD64 GUI PE headers and packet CRC/checksums PASS.

Download: /home/linuch/project-ewp/deliveries/ewp-0.26.4-windows-security-tests/EwP-Windows-security-tests-0.26.4.zip
Bytes136243132; SHA2565ef96639e9fc655e1587c203bf9257524b81a94c24b24f80c36f80bce66363ed.
EXE142221134 bytes; SHA256126b9a0cb1f6ad8552d2f4e5158027d645e4fd8ef9e9dad28424400a9b02a9d4.
Six standalone products in deliveries/ewp-0.26.4-installers. All6 prior0.26.2 and all6 prior0.26.3
product hashes, previous0.26.3 packet and V1–V3/native-note bytes verified unchanged.
Packet includes EXE, PL guide/readme, focused scripts/checklist, build identity, V1–V4/native
archives and reviewed checkpoint evidence. Raw owner reports are NOT distributed/committed.

Next owner steps: short self-test → update current0.26.3 without uninstall/model redownload →
native workflow/sidebar/version/telemetry/save-close → real speech/TCP sampling/disconnected
workflow if GUI works. No need to repeat already successful heavy synthetic model/store checks.
Return ZIP plus setup report to incoming/windows-0.26.4; no keys/media/dumps. Owner EN acceptance
is still pending, then PL/EN+PL policy; attestations/release stages later. NO PUSH/Actions.
