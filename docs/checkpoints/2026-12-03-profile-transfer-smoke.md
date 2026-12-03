# Profile transfer smoke test and owner zoom feedback — 2026-12-03

## Scope and decisions

The owner freshly installed 0.27.0 after uninstalling 0.26.9 and confirms native-window
interface zoom works. The value is unknown because there is no percentage indicator.
This is a manual native zoom PASS at an unspecified scale, not a measured browser 200% PASS.
Add a bottom-of-screen percentage indicator with one-click 100% reset after the first release.

The owner requests a short profile test now: PASS closes the exercised requirement; FAIL
becomes a post-release correction. It is not a new automatic first-release blocker.
No installer rebuild, dependency change, Actions run, tag or public Release is authorized by
this task. Existing 0.27.0 source, bytes, hashes and attestations remain unchanged.

## Profile contract

Export saves a JSON snapshot of preferences, workflow settings, custom palettes, project
references and saved workspace manifests, with optional embedded dictionaries. Only the
selected workspace catalogs and selected/referenced dictionary library are captured.
Import merges those references and copies embedded dictionary bytes into content-addressed
local state; it preserves existing catalogs and remaps dictionary paths/palette collisions.
Media, transcripts/results, models, API keys, consent grants and timing calibration are not
transferred. Import does not load a saved workspace into the active editor or start its jobs.
Moved media/results require separate copies and path reconciliation; this is not full backup.

## Prepared owner test

[Polish instructions](../../tests/manual/profile-transfer-v1/INSTRUKCJA-PL.txt) and
[synthetic profile](../../tests/manual/profile-transfer-v1/ewp-profile-test-v1.json).
Five bounded GUI steps: export own-profile backup; import the synthetic VM fixture;
check settings/dictionary/unavailable workspace; repeat import and export; restart and
restore own preferences. No terminal, UAC, ASR, keys, WSL installation or network disconnection.
Import merges, so own-profile reimport restores preferences but does not delete test entries.
The owner returns five PASS/FAIL statements; no private exported profile is required.

Fixture: 1811 bytes; SHA256
`33b88a9be316bc2c972bad6666eaf3cfedffd436c0903790b0d748c681bc453f`.
Its one dictionary entry, one missing-media workspace and two-color custom palette are
synthetic. The foreign path `/ewp-profile-test-v1/missing.wav` must remain unavailable.
Windows GUI test is now **PARTIAL FAIL**: preferences pass; saved-work close/reimport conflicts
are recorded in the [follow-up](2026-12-03-profile-workspace-conflicts.md). This can qualify the VM-fixture-to-Windows scenario, not
Windows-to-WSL GUI operation, complete recording migration or all platform combinations.

## Local verification and known defect

[Local fixture checks](../../tests/manual/profile-transfer-v1/local-checks.json) pass in two
fresh temporary Linux state directories: validation, import, identical dictionary bytes,
custom palette, absent-media unavailability, inactive workspace, repeated import/reload and
actual controller export imported into the second state. Existing focused tests are recorded
in the paired evidence JSON: **23 PASS** (profile controller and documentation navigation).
No Windows GUI result is inferred from these checks. The two-file owner packet is
`deliveries/EwP-profile-transfer-0.27.0-v1.zip` outside Git, 3700 bytes, SHA256
`71dc2f3c73d02792b710e27e6e7f956f678307617176558a7f089f1a21cfffb3`.
Archive extraction was compared to both reviewed source files byte for byte.

A separate valid-input edge case FAILED locally: palette colors containing lowercase HEX
letters are accepted, but `GuiLibrary.save_profile` normalizes them to uppercase and
`GuiProfileController.restore` compares existing normalized colors to the original case.
Repeating that import creates a suffixed palette name and raises
`Imported workspace conflicts with an existing saved record` when the saved workspace
references that palette. A first import may already have written the extra palette before
that error; profile restore is not a transaction. The canonical exporter uses normalized
colors, so this is not a demonstrated failure of the normal exporter-to-importer path.

Reproduction: change only `#CC5500` to `#cc5500` in the fixture, preserving workspace/palette
references, and import that document twice into a fresh state. Do this only in isolated test
state, not the owner's working installation. Fix after release: compare normalized colors
before collision selection; verify repeat import and no spurious palette/workspace conflict.
Do not silently remove this finding when the canonical Windows smoke test passes.

## Resume

Owner feedback received: preferences PASS; saved-work close/reimport FAIL. Follow-up fixes
GUI-PROFILE-02/03 are deferred after release per owner decision; no more owner testing now. Keep broader cross-platform/media-migration scope
explicitly untested. Publication/tag still needs the owner's separate approval; do not
substitute the unspecified native zoom result for a 200% browser measurement.
