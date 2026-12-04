# Saved pre-queue plans — 2026-12-04

Status: candidate0.27.2 built, Windows-qualified, independently verified and owner plan steps1–3 PASS. GUI-PROFILE-02/03 Windows1–6 PASS in0.27.1. Publication approval remains pending.
Owner variation: two tracks grouped as one episode, explicit Plan processing, import profile,
add another file, close/reopen. Preferences/media/work survived; pre-queue plan did not.
This is GUI-PLAN-01, separate from the accepted profile identity/merge corrections.

## Acceptance and boundaries

Persist read-only plan previews per episode alongside pending media. Appending an independent
recording preserves previous plans. Changed grouping/options/source bytes invalidate the affected
plan. Restart/profile import do not run dry-run, stage jobs or start processing automatically.
No confirmation or cloud consent is restored. Explicit Add to queue revalidates the saved plan
against current local sources/output/config before staging; changed plans require fresh review.
Pending state and plan previews survive profile transfer and automatic/backend checkpoints.
Old workspaces remain readable. Preserve0.27.1 candidate bytes and records; next candidate0.27.2
allows updating the owner's already installed0.27.1. Public release approval remains pending.

## Review and validation

Current-day full component/advisory inventory from the previous correction is reviewed again
for this bounded change; unchanged dependency/native/model pins. Validate locked Pydantic
serialization and existing transport/consent guards. No ML/paid calls or unrelated test campaign.
Tests and retained delivery evidence are recorded below. Disposable outputs used /tmp/ewp-plan-recovery.DliRRU.

## Implemented behavior and trade-offs

Workspace format4 adds bounded per-episode preview records: exact sparse request/settings,
source SHA256 map and minimal job/output decisions/warning codes. No media bytes, warning
payloads, credentials or confirmations are embedded. Empty preview lists remain legacy format3
and are omitted on serialization. Formats1–3 remain readable; old applications cannot read4,
so keep a separate backup before rollback. Canonical transcript formats are unchanged.

Adding an independent recording leaves matching earlier previews intact. Group/option changes
invalidate only affected matching requests; unmatched records are not serialized into the next
checkpoint. Preserved media paths are remapped only alongside hash-validated copies. Background
queue checkpointing/profile transfer retain previews. Normal directory planning is unchanged.

Load only renders metadata. Explicit Add after fresh review uses a CSRF-protected local
revalidation endpoint: current planning/availability/fingerprints/output decisions must match
before the existing staging checks run. A mismatch requires fresh reviewed planning. This costs
an additional local inspection on restored-plan staging; it avoids both automatic startup planning
and trusting an edited/stale file as authority. It does not send audio or start transcription.

## Validation

10 new unit cases cover bounded secret-free data, request/confirmation/CSRF gates, changed
sources/output/decisions, workspace restart/path remapping, profile transfer and backend checkpoint
retention. Real Chromium/full backend save→actual server restart→restore passes the reported two
tracks/one episode→profile import→independent file→close sequence. No automatic dry-run/staging,
fresh checkbox required, explicit revalidation and two-track staging without another Plan click PASS.
Selective language/group invalidation and profile roundtrip PASS. Earlier eight profile/save-close
browser cases also PASS; no owner repetition of profile1–6. Full gate1444PASS/20SKIP/2knownwarnings;
integration19PASS/4deselected. No ML/cloud calls or private recordings used.

Current-day full inventory is reconciled with unchanged lock/toolchain/model resources. Pydantic
2.13.4 serialization/exclude_if is exercised; [upstream API guidance](https://pydantic.dev/docs/validation/latest/concepts/serialization/)
and [release metadata](https://pypi.org/pypi/pydantic/json) checked2026-12-04 (latest2.14.4).
Retain locked2.13.4/core2.46.4; no upgrade needed for this correction. Earlier same-day OSV154
inventory and approved third-party/ML/native applicability remain the baseline, not a fresh
universal vulnerability guarantee. No runtime/model/hardware support change.

## Native trial follow-up

Run47342794624/source1b31146 passed build/installer/filesystem and the first desktop save phase.
The restore phase failed the synthetic Wait assertion while the backend/UI stayed responsive.
The self-test stops/drains active polling before injecting artificial busy state; a DispatcherTimer
callback may already be queued while the in-flight flag is still false. That path can observe the
real idle backend and cancel the synthetic waiting state. The earlier guard did not drain queued ticks.

The isolated harness now drains the dispatcher at ApplicationIdle priority before checking its
in-flight flag and injecting busy state. Assertions and production Poll/close behavior are unchanged.
Fixed-state diagnostics are extended for any repeat failure. This addresses the identified queue
race; actual corrected Windows results remain required before delivery, not inferred from VM tests.
Failed artifact SHA2564615ad461043250d9ff45b48633f8195cf26209035d2e7df3538058aae45eb57;
no attestations/delivery/publication from that failed run. Focused source tests103PASS/1WindowsSKIP.

## Expanded diagnostics and asynchronous save regression

Run47344172341/source4bea7cf repeats the restore Wait failure. Expanded state conclusively shows
filterBusy's close guard: waitingfalse/closingfalse/tickingfalse/closedfalse/testBusytrue, native
notice “Wait for the privacy-filter operation to finish before closing.” Startup's read-only
filter-status operation was still active after page recovery; the synthetic work-choice test
was premature. The earlier queued-tick hypothesis did NOT explain this observed failure.
The isolated harness now awaits the real filter operation before stopping/draining polling and
injecting work state. Production privacy/close guards and all assertions remain unchanged.
Second failed evidence SHA256d642e4587c2b8cdcd5306c7fa9170504689740005575d4d9e9223533aa0f16e2.

An additional controlled-browser race holds an old autosave reply until a new explicit plan
finishes. Adoption now compares the captured plan signature as well as pending media; stale
replies cannot clear a newer plan. Follow-up durable save/reload PASS. Failed plan validation
removes only the affected cached preview; unrelated previews remain. Invalidated preview details
are cleared. Full corrected native qualification/delivery remains pending.

## Qualified candidate and next owner action

Final source9bd5e093aaaf38d1102e65fef2143eb9a0dc1b16/run47345372154 completes build,
Windows-startup and attestation jobs successfully. Actual Windows installer50 checks, filesystem18
cases and six desktop phases (72/75/73/73/73/76 checks) PASS. AMD library import PASS is not
physical-GPU inference qualification. The isolated test startup ordering correction above passes;
production close/privacy guards remain intact.

All nine final-byte provenance subjects independently verify on the VM using official gh2.106.1,
isolated configuration and no PAT. CI and local verification agree on source, workflow, ref,
hosted runner and subject hashes. Payload comparison covers498 source/control Git blobs and
eight unchanged upstream license files; README is complete EN followed by PL. CRC and exact
six-member owner ZIP checks PASS. See [delivery receipt](2026-12-04-plan-delivery.evidence.json)
for exact archive/EXE hashes, native phase evidence and qualification limits.

Durable candidate/provenance/evidence are outside Git under
`deliveries/ewp-release-candidate-0.27.2-9bd5e09`; focused owner kit under
`deliveries/ewp-0.27.2-plan-recovery/EwP-test-planu-0.27.2.zip` (paths relative to parent workspace).
Only [plan trial steps1–2, optional3](../../tests/manual/plan-recovery-v1/INSTRUKCJA-PL.txt)
remain. Profile1–6 are accepted; no repeated ASR/filter/repair/uninstall campaign. No public
tag/Release, latest/site update or publication approval. Public0.27.0 remains unchanged.

Final metadata checks: release-artifact/publication/Pages unit suites76PASS; all30 source/offline
help pairs byte-identical; exact CI index/local verification/durable kit comparisons and diff checks PASS.
Only release/status documentation changed after attested source9bd5e09; no redundant build required.

## Owner acceptance — 2026-12-04

Installed0.27.2: focused plan trial steps1–3 PASS. Owner additionally repeated closing/opening
and adding files while one or two episodes already had plans. GUI-PLAN-01 is complete;
profile1–6 acceptance remains in force. No further manual regression trial requested.

During that extended sequence one GUI_API_UNAVAILABLE notice appeared and cleared when the
next file was added. This is an owner-reported observation, not a diagnosed root cause or proof
that restart frequency caused it. Owner explicitly provides it as a comment and requests no
further diagnosis. It is not treated as a failed plan trial or a new release blocker.

The immutable delivery receipt describes the state at delivery; subsequent acceptance is
recorded separately in [owner acceptance evidence](2026-12-04-plan-owner-acceptance.evidence.json).
No app/binary/dependency change, new build, network campaign or new test kit. Next obtain the
explicit publication decision for exact reviewed0.27.2/source9bd5e09 and the short English
[Release body](../../releases/0.27.2/RELEASE_BODY.md), then follow the existing owner-controlled
publisher and independent public-download/Pages sequence. No tag or Release is created by
recording the test acceptance.
