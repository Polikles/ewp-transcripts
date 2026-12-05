# E05 diagnostic Windows inventory correction — 2026-12-05

## Confirmed cause

Owner diagnostic v1 SelfTest passed, but the normal invocation stopped at
INVALID_INSTALLATION_INVENTORY before any model request. The delivered regex `[\/]` had one
literal backslash and therefore matched only `/`; the managed Windows installer serializes
`str(release.relative_to(root))` with `\`. The Linux fixture used `/`, and v1 SelfTest omitted
inventory validation. The new regression executes v1 against a valid synthetic backslash
inventory and reproduces the failure, then successfully runs v2 against that same inventory.
No owner inventory/private file is needed to reproduce this implementation defect.

## Change

Preserve the old v1 source/archive. Version 2 normalizes only separators before matching one
`versions/<release>` pair, with an alphanumeric first character and absolute anchors. Parent
traversal, extra/repeated separators, absolute paths and trailing newlines are rejected. Kind
and case-insensitive/trailing-separator root identity checks remain; malformed/missing fields
yield distinct fixed diagnostic codes instead of an opaque combined failure. No inventory edit.

The normal path and SelfTest use the same validator. SelfTest covers both separators and unsafe
paths. An optional ResultsDirectory supports temporary test output; normal Desktop export is
unchanged. The Python helper differs from v1 only in probe_version=2, verified byte-for-byte;
its six synthetic requests, privacy projection, model checks and installed 0.29.2 requirement
remain unchanged. This fix does not address or claim to resolve real unchanged model output.

## Validation and delivery

- Local full gate: **1562 PASS /29 SKIP /2 known fork warnings**, Ruff/format/mypy clean.
- Integration: **20 PASS /4 deselected**.
- New actual PowerShell suite: **18 PASS** on verified Linux PowerShell7.6.10. SelfTest,
  four accepted inventories, twelve rejected inventories and unchanged helper comparison.
  Positive cases really launch isolated UTF-8 Python and export exactly one metadata JSON;
  original inventory bytes stay unchanged. Negative cases stop before helper/output creation.
  Linux uses an explicitly documented executable shim; actual Windows uses a standard empty
  Python virtual environment and Windows PowerShell5.1. No model/application is installed.
- Added a standalone five-minute standard public Windows runner with contents-read only,
  pinned checkout/pytest, no persisted credentials or artifacts/cache/model/EXE/publication.
  Production build workflow is unchanged and is not triggered by these script-only paths.
  Scope/cost/permissions are in docs/GITHUB_ACTIONS.md. Windows qualification completed in run47543950377/sourcec25f63d: **18 PASS** in8.77s,
  Windows PowerShell5.1.26100.33822/Python3.12.10, job145748225326. Exact source, main/push,
  standard windows-latest and all steps/run SUCCESS independently checked.

No app version/build, vendor API/prompt changes, website, report/policy or old delivery changes.
The previous Unreleased list/batch fixes remain waiting for model evidence. Do not repeat owner
installation/model download/ASR/translation/privacy/filter/uninstall campaigns. NEXT OWNER: use the
qualified v2 ZIP and run the same SelfTest/InstallRoot commands on installed 0.29.2. Return only
its one-JSON metadata ZIP; the real model diagnosis is still pending.

## Component/servicing delta

No new application dependency, runtime or model. All four hashes match the same-day
[component baseline](2026-12-05-ollama-components.md); previous OSV applicability remains.
Fresh public GitHub query still reports Ollama v0.40.21, published2026-12-04. The CI test tool
pytest9.1.1 and checkout commit are reused from the qualified distribution workflow. Windows
and Python runner versions will be recorded from the actual job; these are test tools, not
shipped software. No paid budget/service or custom runtime adoption.

## Qualified owner package

- Source: `c25f63d76d469c0393c39be8306452bc590eb3cd`.
- [Windows script run](https://github.com/Polikles/ewp-transcripts/actions/runs/47543950377): SUCCESS.
- Delivery outside Git: `deliveries/ewp-ollama-correction-diagnostic-v2/EwP-Ollama-correction-diagnostic-v2.zip`.
- Size9636B; SHA256`a184b5c4fdd46fdbafd4da9e7d24552453b5030d6824cf42d5701a348720afe2`.
- Five source/manifest/checksum members; CRC, source Git blobs, checksum/readback PASS. Receipt,
  CI summary and assembly method retained next to the ZIP. v1 original hash unchanged.
- Owner Windows v2 model execution remains PENDING. No new public Release/tag/Pages or EXE build.
