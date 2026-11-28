# Workstation privacy validation — draft scenarios

Run against an internal candidate containing the security fixes, not the unchanged 0.26.2 EXE.
Record the candidate source/version and the report time. These checks are prepared for the owner's
Windows workstation; they have **not** been executed on this Linux development VM.

Use a disposable synthetic recording or an already authorized short test clip, separate output/work
directories and an unsynced report location. Never send raw audio/transcript, keys, clipboard contents,
full paths or command lines as ordinary public test evidence. Keep detailed reports local first.

## 1. Settings and processing controls

1. Start the candidate with the existing installer/launcher. Open Settings & About and use
   **Check telemetry settings**. Expect known dependency controls disabled, without a model download.
2. Repeat after restart, in PL and EN. The privacy panel and key controls must remain usable.
3. Run `transcriber telemetry --json-output` from the candidate's CLI environment. Expect
   `policy=disabled`, all listed controls disabled and `network_verified=false`. The last field is
   deliberate: an environment check is not packet capture.
4. To exercise startup correction in a temporary terminal, set `PYANNOTE_METRICS_ENABLED=1` in that
   terminal only, then invoke the candidate CLI on a test recording. The app must restore the policy
   before backend loading. Expect a content-free `TELEMETRY_REACTIVATED_DISABLED` warning and the
   corresponding canonical result warning. Close the temporary terminal afterward; do not change
   system-wide environment variables. The installer launcher already supplies disabled controls,
   so its early override may prevent a reactivation warning: that is expected.
5. Missing language-data behavior is covered by a synthetic automated test. Do not remove the
   workstation's real tokenizer/model files to repeat it; use an isolated candidate environment if
   an actual missing-resource test is needed. It must fail with explicit repair, not auto-download.

## 2. Filesystem and OS credentials

From PowerShell, for example (adapt the installation and local report paths):

```powershell
.\tools\security\Measure-EwPPrivacy.ps1 -InstallRoot 'D:\EwP-test' -ReportDirectory 'D:\EwP-private-checks' -TestCredentialStore
```

Before execution, the workstation can parse the script without running it:

```powershell
$ewpTokens=$null; $ewpErrors=$null
[System.Management.Automation.Language.Parser]::ParseFile((Join-Path $PWD 'tools\security\Measure-EwPPrivacy.ps1'),[ref]$ewpTokens,[ref]$ewpErrors) | Out-Null
$ewpErrors
```

Expect no parse errors. The development VM has no PowerShell runtime; its parsing/execution remains a workstation check.

The script reads ACL summaries for work-state/outputs and optionally creates/reads/deletes a
random **synthetic** Credential Manager entry. It never reads the application's actual key.
Inspect broad-account ACL grants. Their presence is a review item, not automatic proof of a leak:
the chosen drive/ancestor ACL and physical single-user deployment matter. Do not blindly replace
ACLs on user-selected output directories. No ACL or real credential changes are made by the script.
Protected installations may use per-user state instead of work-state at the install root; check
the corresponding LocalAppData location manually and record that branch as a separate scenario.

Also verify in the app: save a deliberately low-budget test key only if desired, restart, use the
saved key and remove it. Existing real-key tests remain optional and separate from the synthetic
store test. A key check sends no audio. Report only pass/fail; never export the credential payload.

## 3. Observe outbound connections during fully local processing

Start a local ASR/alignment/diarization test; no cloud mode or cloud correction/translation selected.
In another terminal run:

```powershell
.\tools\security\Measure-EwPPrivacy.ps1 -InstallRoot 'D:\EwP-test' -ReportDirectory 'D:\EwP-private-checks' -ObserveSeconds 180
```

It samples TCP connections for executable paths beneath the installation. It records timestamps,
process names/PIDs and remote addresses/ports. These reports remain private. Connections to
loopback serve the UI. Unexpected external destinations during local processing require review.
Sampling misses short connections, UDP, a backend outside that path and already-finished processes;
zero observations is **not** proof of no egress. Pair this with a controlled offline run below.

## 4. Stronger offline boundary check

First install/repair a candidate containing the new offline readiness stage. Expect model/language
preparation followed by a separate **Testing local models offline** stage and per-model item count.
On a clean environment the preliminary Windows checks must not fail merely because Punkt data has
not yet been prepared. Repeat update/model maintenance with preserved snapshots: no HF token or
unnecessary model redownload should be required. Cloud-only installation must skip model execution.

From the candidate's active application environment, run
`python -m ewp_transcripts doctor --test-local-workflow --json-output` and retain the result privately.
The test uses synthetic silence/fixed text, not the user's recordings. Confirm present selected
models pass and absent unselected models are explicitly untested; a failed executed stage must stop
local setup with repair guidance. Record durations and any 600-second worker limit on this hardware.
Details/limitations: [local offline readiness](LOCAL_OFFLINE_READINESS.md).

Use an isolated VM/checkpoint or temporarily disconnect the workstation's external network after
models/data are prepared, retaining local loopback. Do not change project-wide firewall rules or
disconnect a machine needed for remote access. Run the complete local test, including diarization,
then restore connectivity. Record successful output and any missing-resource failures. Network
failure alone does not prove the app never attempted a connection: compare with observation/logs.
OS-level packet/firewall tracing can be added for a narrowly defined gap if sampling is insufficient;
captures may contain unrelated personal traffic and must not be committed or shared wholesale.

This validates the selected run/environment. Third-party code, native drivers and future dependency
versions remain a boundary; the application cannot establish their universal safety from this test.

## 5. Workflow and display regressions

- Verify Settings, queue start, local/cloud mixed-job handling, reports and shutdown. Confirm the
  telemetry button did not break page initialization or accessibility in either native/browser UI.
- Verify canonical/review/export references remain intact and saved work reloads paused.
- Confirm OpenRouter's deny-only policy and variable ASR-provider warning appear before consent.
  No ZDR guarantee or fixed-ASR-provider claim should appear. There is no automatic weaker-policy retry.
- For correction/translation, load providers explicitly, select one and confirm disclosure. Change model: the selected route must clear. Restore saved work: a matching route may restore, but consent must not. A missing route must block before text transfer. Verify the selected route in provenance.
- A malicious candidate filename DOM test needs a POSIX-compatible/imported fixture; do not create
  illegal Windows filenames or alter real work to test it. Dynamic candidate labels must render as
  literal text. CSP still applies; a parser-only check does not count as a browser execution test.
- Uninstall retention remains deliberate: user outputs/work-state persist; OS key/model removal is
  separately selected. Do not use the real installation as a destructive security-test fixture.

Return a short scenario/result table, source/version and sanitized script reports privately.
Actual manual results will be incorporated into the next versioned internal review before finalization.
