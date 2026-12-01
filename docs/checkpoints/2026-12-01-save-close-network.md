# Deleted workspace / observed browser traffic — 2026-12-01

Active checkpoint; previous2026-12-01-windows-workflow-confirmation.md.0.26.5 source prepared for
local build, not yet Windows-qualified. All older reports and deliveries remain immutable.
No push/Actions/attestations/public release or policy/final report acceptance.

## Returned traffic evidence

Owner's0.26.4 native probe PASS. Wrapper COMPLETED, not a blanket privacy PASS. Sampler requested
180 seconds, attributed15 processes, recorded140 connection rows:53 loopback (Python/native host),
87 public HTTPS rows (WebView2) representing TWO persistent endpoints, not87 distinct transfers.
The original304 combined no-match/error counter cannot distinguish ordinary socketless processes
from actual read failures. Exact process ancestry/browser PID was not exported by the old sampler.
Public registry lookup confirms MSFT registration for both destinations. This establishes address
ownership, not hostname/service/purpose/payload or exact app instance. No audio/transcript-transfer
claim in either direction is possible from these TCP metadata. Owner cannot confirm whether
Outlook/Teams/external links were in use; do not blame another app or assume required telemetry.

Primary sources: ARIN RDAP registrations (private curated responses); Microsoft WebView2
[BrowserProcessId](https://learn.microsoft.com/en-us/dotnet/api/microsoft.web.webview2.core.corewebview2.browserprocessid)
and [privacy controls](https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/data-privacy).
Known configuration opt-outs are not a universal OS/network firewall. Physical/third-party vendor
boundary retained. Full offline application workflow remains explicitly NOT PERFORMED/deferred.

## Save-close defect and actual reproduction

Owner deleted contents of outputs, processed a short recording normally, then native close
reported inability to save; explicit Save current work state unblocked it. On a synthetic
loopback server, delete saved JSON then reload: recoveryReady=false, autosaveDisabled=true,
status last work state unavailable. The GUI remained usable, but native prepare-close waits for
recovery readiness and could not reach forced save. Manual Save activates readiness, explaining
the workaround. Autosave also omitted backend-normalized stale-file fields in its UI state.

Source fix: explicit recovery reference_file_exists flag through validated catalog paths; missing
checkpoint recreated in its catalog, existing unavailable/damaged/omitted records preserved while
current work gets a separate identity. Never infer deletion only from absent list options.
Autosave clears only stale fields unchanged since the submitted request. Actual unsafe/link/write
failures still refuse close. Millisecond task datecodes distinguish rapid recovery restarts.
Backend still validates writes; this cannot recover recordings/results physically deleted by user.

## Diagnostics and tests

New private native status records host PID and BrowserProcessId. Sampler exports only owned
process PIDs/parent IDs/birth times and inside-install-root booleans, not command lines/full paths.
Reports add sample rounds/query totals, split no-match from read failures and actual elapsed time.
Native probe includes the2 new PID fields; runtime settings behavior is unchanged.

Seven Chromium regressions PASS: deleted JSON live; empty outputs live; empty outputs/restart;
deleted separate save folder/restart; existing unavailable record; damaged record (bytes kept);
real save failure still blocks close. No manual Save required. General served-JS10 groups PASS,
zero page errors/external browser requests, synthetic metadata only. Python recovery tests include
presence distinctions and link rejection; PowerShell7.6.10 parser reports no syntax errors for
wrapper/sampler.19 integration tests pass. No actual Windows/WPF0.26.5 execution on this VM.

Next: final local gate, clean committed source, local immutable0.26.5 build/packet; owner update
without reinstall/model redownload, save-close retest in isolated test outputs and a repeat TCP
sample with process attribution. Do not ask for raw recordings/transcripts/credentials/profiles.
Windows evidence then feeds next EN review; owner approval precedes PL/policy/attestations.

Final prebuild gate1328 PASS/20 skipped/2 existing fork warnings; Ruff/format/mypy127 files PASS.
New optional browser tool lint/format PASS. Exact compiled native build and packet verification
remain next; actual Windows execution remains owner pending.
