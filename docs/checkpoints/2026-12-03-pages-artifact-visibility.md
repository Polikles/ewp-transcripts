# Pages artifact visibility failure: corrected job handoff — 2026-12-03

## Actual failure

[Owner run47187803543](https://github.com/Polikles/ewp-transcripts/actions/runs/47187803543)
on457af3698a7b7bbe0e4818b8c6192b8e5939d96c completed with a deployment failure. Job144544567261
successfully configured Pages, built both languages and uploaded artifact15765786585, named
github-pages, size23157 bytes. Upload finalized19:41:52.3479189Z; deployment lookup began
19:41:52.8001639Z and returned zero artifacts. The action failed before creating a Pages deployment.

GitHub REST independently lists that same artifact as present/unexpired, SHA256
6a3e7f4cea67750468a6193063e8c549d254c78ead70259306a30d1214489828.
Repository metadata now reports **has_pages=true**. Owner Settings activation is complete;
no change to that setting, PAT or extra administrative capability is needed.
[Machine evidence](2026-12-03-pages-artifact-visibility.evidence.json).

The pinned deploy action's getArtifactMetadata uses @actions/artifact.listArtifacts against
the Twirp results service; this is a different listing from REST. The sub-second timing and
empty deployment listing match the currently open upstream
[visibility-race report](https://github.com/actions/deploy-pages/issues/451), which covers the
same upload-pages5.0.0/deploy-pages5.0.1 combination and reports that separating jobs mitigates
it. This is a supported inference, not instrumentation proving GitHub's internal root cause.
No evidence supports changing repository permissions broadly or downgrading action versions.

## Correction and trade-offs

- Separate build/upload from deployment with **deploy needs build**. A new job starts after
  successful upload, allowing the service handoff instead of immediate same-job lookup.
- Build outputs the exact artifact name; the upload and downstream deployment use that value.
  Names include run ID and attempt. A full workflow rerun cannot add a second artifact under
  the same selected name; retrying only failed deploy reuses the successful build output.
- Build gets contents-read/pages-read only. Pages-write/OIDC-write belong only to deploy;
  both jobs retain public-repo/main/original-and-triggering-owner guards and SHA-pinned actions.
- Two standard Ubuntu jobs replace one: build timeout5min, deploy10min (15min combined cap
  instead of10). Normal compute/queue overhead increases; paid budgets stay unchanged. No
  fixed blind delay, deletion, custom deploy adapter or new dependency is introduced. Existing
  component pins/manifests were just reviewed; no package compatibility change is claimed.
- Separation reduces this observed race; it does not guarantee GitHub indexing latency. A live
  new run is still required. If it repeats, inspect the failed deployment job and the actual
  artifact/service state before retrying only deployment; a REST readiness poll alone does
  not prove Twirp visibility. Do not promise that local YAML tests prove remote deployment.

The old single-job run must NOT be rerun to exercise the correction: GitHub reruns its old
commit/workflow, and it may reupload an already existing github-pages artifact. The owner must
start a **NEW Run workflow on main** to use the pushed correction. There is no workflow-dispatch
tool in this connection; rerun APIs do not select corrected main code.

## Verification and next action

Regression checks cover the job dependency, separation of write credentials, unique attempt
name and exact output→upload→deploy binding; the deploy job has no upload step. Existing site
metadata/HTML/assets guards remain. Six focused Pages tests PASS. Full gate: Ruff/format/mypy clean, **1423 PASS /20 skipped /2 existing fork warnings**.
Two synthetic socket checks hit sandbox PermissionError initially; the same full gate passed
with socket permission. No product test failure was reclassified. Paired evidence records scope.
The published app0.27.0, tag, binaries, attestation, report/policy and approved public release
text are unchanged. No installer download, app test or publication approval is requested.

Owner: open Publish project website → Run workflow → main → Run workflow. Send the NEW run URL.
Pages is already enabled. After success verify hosted EN/PL/resources/downloads, then close WEB-01.

## Live follow-up

Corrected owner run47191576323 succeeded. The [live-site checkpoint](2026-12-03-pages-live.md)
records actual EN/PL/resources/download checks and the owner's deferred copy/design reservations.
No new dispatch or setting change is pending.
