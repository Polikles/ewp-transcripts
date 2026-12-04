# Profile and saved-work corrections — 2026-12-04

Status: implemented and locally verified; 0.27.1 candidate preparation, native/owner checks pending.
Requirements GUI-PROFILE-01/02/03. Baseline fbc4edd.

## Findings and correction

Palette collision comparison used case-sensitive input even though the library stores uppercase
HEX. Import also derived new workspace IDs from full serialized content, including timestamp;
an ordinary save caused a conflict and re-export changed identity again. The frontend reused
its selection/name controls as the active autosave identity and reset selection on import.

Valid HEX is normalized before comparison. New imports keep their source UUID. Legacy
content-derived identities are recognized and a local UUID-only alias map records that match.
Repeated import preserves locally edited records byte for byte; it does not restore an older
snapshot over them. Different identities with the same normalized name get a stable suffix.
No automatic cleanup of previously existing duplicates or changes to media/path validation.

Import plans all writes and checks destinations before publication, stages files privately,
and holds workspace/library/project locks. IO failure rolls back committed files; tests cover
both first import and merge into existing state. Each replacement is atomic; the entire multi-file
operation is NOT power-loss atomic. If rollback itself fails, private .profile- backups are retained
and a fixed error requests preservation before retry. Symlinked destinations are rejected.

Selection and the active autosave record now have separate names/identities/catalogs. Selecting
a different or unavailable record, or Save as new, does not redirect close/autosave. Explicit Save
and Load deliberately change the active record. A name change takes effect on explicit Save.
Refresh preserves newer selection, including during an in-flight save. Profile actions wait for
writes; native close waits for profile and explicit-save operations. No queue starts on import.

## Validation

[Aggregate evidence](2026-12-04-profile-saved-work.evidence.json) records the before/after scope.
Five initial regression cases failed on baseline; a further full-export regression caught a duplicate generated settings snapshot and was corrected before candidate delivery; 31 profile unit cases now pass, including
concurrent imports, ambiguous snapshots, symlink rejection and rollback. Disposable Chromium
passes eight cases: repeated import; selected-unavailable/Save-as-new close; explicit save/restart/
reimport; unplanned selected media; default catalog; custom catalog; in-flight selection changes; full GUI export/current-fields snapshot followed by repeated import.
All use full frontend, actual local backend, synthetic data and native lifecycle-message adapter.
Seven earlier deleted/missing/damaged-record save-close checks pass; integration19PASS/4deselected.
Full quality gate1434PASS/20SKIP/2known fork warnings; lint/format/mypy clean.
Windows candidate qualification is recorded separately when completed.
No actual Windows/ML/whole-migration claim follows from Chromium/synthetic tests.

## Component/security review

[Dated inventory and exact-lock OSV results](2026-12-04-profile-components.evidence.json).
154 exact PyPI entries queried; matches are the already assessed torch/transformers IDs, all
present in the approved ENv20 report. New support/ML releases were compared; pins remain unchanged
for this application-logic correction. Pydantic2.13.4/core2.46.4 do not require a library change to
fix these defects. Major ML/HF/Transformers updates need coordinated adapter/privacy/GPU checks,
so they are deferred to a dependency batch, not silently installed in this patch.

Official sources checked2026-12-04: [Pydantic releases](https://github.com/pydantic/pydantic/releases/tag/v2.14.4),
[Python3.12.16](https://www.python.org/downloads/release/python-31216/),
[.NET10 metadata](https://builds.dotnet.microsoft.com/dotnet/release-metadata/10.0/releases.json),
[WebView2 SDK](https://api.nuget.org/v3-flatcontainer/microsoft.web.webview2/index.json),
[FFmpeg branches](https://ffmpeg.org/download.html), [uv0.13.12](https://github.com/astral-sh/uv/releases/tag/0.13.12).
Shipped Python3.12.16, .NET10.0.15/SDK10.0.404, WebView2SDK1.0.4370.26, FFmpeg7.1.5, uv0.13.10,
AMD packages/model/asset pins reconciled. Evergreen actual version awaits Windows evidence;
no app-managed runtime. Native/ML risk applicability remains the approved review, not a fresh
universal native advisory scan or guarantee about third-party behavior.

## Release and next action

0.27.1 contains this correction plus the completed documentation/README revisions. GitHub Release
body is concise English, mainly changes and the instructions link. Package README/manuals remain
EN then PL. Previous0.27.0 assets, report/policy and attestations are immutable. Work notes formerly
in Unreleased are retained in the [dated checkpoint](2026-12-04-pre-patch-changelog-notes.md).
Candidate build/native/attestation checks and a focused Windows profile trial precede publication;
no new public release/tag/Pages action here. No repeat ASR/filter/repair campaign is required.

## Native regression harness correction

Run47326817448/source3c239d4 passed installer and18 filesystem checks, but the desktop
save phase timed out before producing its report. The previews end at the closing screen.
The old test injected an overlong *unsubmitted form name* and expected CloseApplication to
fail. With selection separated from active save identity, that draft correctly no longer
invalidates close, so the test closed its own application before writing its report.

The native self-test now asserts successful prepare-close with the invalid draft name, then
injects the same invalid name into the tracked active identity to retain the real save-failure/
keep-window-alive check. It restores the original active name before recovery/close tests.
This changes the isolated self-test only; its existing owned-test-installation guard remains.
The failed artifact is not a deliverable and has no attestations. A corrected native run is required.
