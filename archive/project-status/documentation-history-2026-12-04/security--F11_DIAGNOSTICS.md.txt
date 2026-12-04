# F11: staged investigation of embedded-browser traffic

Technical measurement procedure, 2026-12-01; not a new audit/report or owner risk acceptance.
Latest outcome: [private native ETL reviewed](../checkpoints/2026-12-01-f11-etl-review.md).
Four OneAuth-labelled WinINet profile/image requests contain Bearer/CID headers and receive401.
Values/raw stay private; older pending-upload/capture instructions below are historical.
No further unchanged trace is requested; F11 residual/mitigation decision is still open.
The owner now confirms W04: automatic save-close after clearing the output folder works following
the update. W02 Windows installer self-test0.26.6 is also PASS. Neither requires another run.
F11 stays OPEN:0.26.5 process/birth/native-browser metadata attribute public HTTPS to EwP's
WebView2, but the service/purpose/payload are unknown. No explanation involving Office/Slack
is inferred. Current final report/policy approval and no-push/Actions restrictions remain.

## What can be established

| Technique | Useful evidence | Limits / tradeoff |
| --- | --- | --- |
| Existing PID/TCP sampling | Browser ownership, remote IP/port, timing, socket states | No HTTP URL, body or complete short/UDP connection coverage. Repeated rows are not uploads. |
| Diagnostic NetLog Default + local reducer | Non-local-looking origins, DNS names, known methods, response status/MIME/declared lengths where emitted | Default is not a secrets-free log; URL/custom-header/identifier details can remain. No full-body guarantee, and native/OS calls outside NetLog can be absent. |
| Target-scoped DevTools/CDP | Requests/responses visible to an attached page/worker, possibly bodies | Page hooks do not establish coverage of browser-wide background services. Enabling remote debug ports broadens access; not used in this kit. |
| Controlled TLS/byte-level investigation | Potentially actual HTTP payload after supported pre-encryption instrumentation or session-secret-assisted decryption | Needs an isolated synthetic run, narrowly scoped capture, validated runtime support and sensitive-data handling. Encrypted packet capture alone cannot reveal HTTPS content. Opaque/application-encrypted payloads can remain uninterpretable. Not implemented here. |

A domain/path may suggest a service, but does not prove its business purpose or the vendor's
retention/use. Next classify actual observed endpoints against vendor primary documentation,
retaining an inference/unknown label where proof is unavailable. Do not equate any POST to
audio upload, Content-Length to uploaded bytes, Microsoft registration to harmless traffic,
or no matching NetLog event to no network activity.

## Stage1: bounded startup / idle / normal-close capture

The small diagnostic kit works with installed0.26.5/0.26.6; no app update/model download required.
`Trace-EwPWebView.ps1` verifies kit hashes and managed installation identity, refuses linked
executable/interpreter components, an elevated shell, conflicting diagnostic arguments or a
running EwP/occupied loopback port. It never kills an existing process.

It launches the installed native host with diagnostic arguments in that child's environment
only: Default NetLog, requested16MiB cap and timed stop. No persistent environment/registry,
proxy, firewall, TLS trust, security-update or production application setting is changed.
The capture uses the existing EwP profile to reproduce its actual behavior, not a clean profile
that could hide the issue. Normal startup may restore private saved-work references. The script
does not supply recordings/keys or initiate transcription/cloud operations; keep the window idle.

Raw output is below a new owner/SYSTEM-only directory under LOCALAPPDATA, not Desktop/OneDrive.
Treat it as sensitive regardless of Default mode. Native attribution checks require the actual
launched host PID to match its private status and record its BrowserProcessId. Concurrent existing
TCP sampling retains owned PID/parent/birth/query coverage so sockets absent from NetLog stay
visible as a coverage limitation. Also export the actual socket OwningProcess field and whether
it matches the queried PID, rather than relying solely on the query filter. At the end, request
ordinary save-and-close; no forced kill.
If normal close fails, leave the application intact and report the fixed failed stage.

The reducer runs with the managed Python `-I -S`, using only the standard library. It reads at
most32MiB, rejects linked/incomplete/unsupported input and existing output, and constructs a new
allowlisted summary. Export omits paths, URL query/fragment/userinfo, raw parameter dictionaries,
arbitrary headers, body/socket bytes, command lines and client metadata. Hostnames/IPs remain
identifying metadata; hostname classification does not resolve or prove a public IP address.
Source groups can contain redirects/retries; it does not guess cross-source request/socket joins.

Only THREE explicitly listed files enter the results ZIP: reduced NetLog summary, fixed session
metadata and the content-free existing socket sampler report. The raw file is NEVER included.
For stage1 send only the metadata ZIP, not the raw file, browser profiles, dump files, recordings
or credentials. Nothing is automatically uploaded. Stage2 below now records the owner's offer
and concrete need for a private review of the existing raw log; it is still never auto-packaged.
The raw log stays locally until deliberately supplied for that review;
its location is printed. Delete it manually after the investigation when no longer needed.

## Actual stage1 outcome and next private raw review

The owner's returned kit-v1 ZIP has3 intended metadata members, valid CRC and normal native
exit0 on installed0.26.5/runtime158.0.4370.45. NetLog has10403 event records, one exported
origin-bearing source group: edge.microsoft.com POST/response200/declaredJSON435-byte response.
That response length is not request/upload length. TCP covers135.28s/8rounds/13processes,
26rows (13loopback,13publicWebView2),2endpoints; every actual socket owner agrees with queriedPID.
Only browser-child endpoint address appears in reducedNetLog; browser-main socket remains
unexplained by the summary. Do not call it absent from raw yet or guess a vendor purpose.

The owner offered the existing raw NetLog. It is now specifically needed to inspect the public
endpoint path, safe request type/length metadata and full source/dependency graph, checking
whether the second destination exists anywhere in raw events. Request only the existing file
from this same run, optional ZIP, private incoming/f11-v1; no new capture/transcription. This
opt-in transfers more sensitive fields to the owner's project VM than stage1 metadata did;
keep raw outside Git and filter programmatically before printing any derived output. Omit
credentials/cookies/query values/loopback media/work URLs/command lines/body bytes. Default may
not include bodies or the second connection; raw sharing does not guarantee their recovery.
The owner subsequently supplied that raw log; the completed filtered review below replaces
this pending state. W02 and owner-confirmed W04 need no repeats.

## Actual existing-raw outcome

Private raw1669141B, actualDefault10403events, recreates the earlier summary exactly.
The full public endpoint is /componentupdater/api/v1/update with cup2key/cup2hreq query names
(values withheld), POST/application-json/ContentLength5592. Upload-stream and linked HTTP2
DATA frame each confirm5592 body bytes. Response200/application-json/ContentLength435;
HTTP2recv435 and filtered/decoded-byte count1460.11source/203event graph correlates this flow.
Endpoint/protocol strongly attribute the component updater; actual JSON fields and exact
check/status operation remain unknown. Generic Chromium update protocol is supporting context,
not exact vendor-binary evidence. Application body byte buffers are absent; only TLS handshake
bytes are present. No audio-upload or no-sensitive-data guarantee follows.

The browser-main destination occurs zero times as a textual address anywhere in the parsed
file. That goes beyond the reduced summary but still does not identify a native caller/API.
No further file from this same capture is needed. See EN v9 and
[F11 native metadata scenario](F11_NATIVE_TRACE_PLAN.md); a standalone PID-scoped ETW candidate
is now implemented and portable-tested, with [owner instructions](../../tools/security/CZYTAJ-F11-NATIVE.txt).
Actual Windows execution/coverage remains pending. Do not blindly disable runtime component updates.
Raw stays private; no raw parameter/header/query/loopback work/body values enter the report.

Update2026-12-01: the native candidate has now completed on owner Windows.267 owned events,
121.89s, normal stop/no loss or read errors; WinINet identifies substrate.office.com and the
earlier main-browser address recurs. See [native metadata review](../checkpoints/2026-12-01-f11-native-review.md).
Exact route/status/header content is omitted from v1 export; request only existing PRIVATE-native.etl
from that same run for private filtered review, not another capture. The pending-execution wording
above describes the earlier handoff; current success-path evidence does not qualify every branch.

## Stage2 decision, after raw-record coverage review

First check capture validity, native/browser attribution, domains, HTTP clues and whether sampled
public sockets have corresponding NetLog events. If useful URLs remain private, a subsequent
local classifier can report fixed endpoint categories without exporting the original paths.
If idle capture has no useful event, consider a second run with a generated synthetic recording,
no real keys/cloud operation and explicit phase markers. These are follow-ups, not a new broad
benchmark campaign. No test may silently turn an unobserved event into a privacy PASS.

Only if metadata is insufficient should we define a deeper controlled payload capture. Evaluate
a pre-encryption hook or scoped session-key capture on the actual WebView runtime before claiming
coverage. Do not default to installing a machine-wide interception CA or disabling TLS validation.
No IncludeSensitive/Everything, key export, remote debugging or TLS interception is in this kit.
The owner requested investigating contents, but cannot obtain a promise that every vendor/OS
connection can be decoded or that decoded data proves actual vendor use/retention.

## Verification and next review

Python privacy/failure tests use synthetic NetLogs containing canary credentials, recording paths,
local URLs, unknown fields, redirects, malformed/oversized/link input and preexisting output.
Actual PowerShell7.6.10 parser checks both scripts; executing the actual ZIP creation block on
Linux with a private raw canary confirms it packages only the three allowlisted files. This is
not actual Windows execution of CIM, ACLs, native startup, normal close or WebView flag support.
The first real Windows run now completed on the owner's workstation, as scoped above. That
confirms the successful launcher/capture/normal-close/export path, not every failure/ACL/UAC
branch or comprehensive network coverage. No new installer build or repeated ML qualification.

EN v9 retains the first findings and records both the reduced metadata and private raw review.
The updater flow is partly attributed, exact contents and second connection unresolved.
Prior archived reports remain unchanged; no final report/risk acceptance inferred.
EN acceptance precedes PL and updated EN/PL policy, followed by attestations/release.

## Primary references

- [Microsoft: diagnostic WebView2 flags and child environment](https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/webview-features-flags). Diagnostic use is distinct from shipping production flags.
- [Chromium: startup NetLog, duration/size and capture levels](https://www.chromium.org/for-testers/providing-network-details/).
- [Chromium: exact Default/IncludeSensitive/Everything semantics](https://chromium.googlesource.com/chromium/src/+/main/net/log/net_log_capture_mode.h). Default uses best-effort redaction; full raw bytes are a different level.
- [Chromium: NetLog event fields](https://chromium.googlesource.com/chromium/src/+/main/net/log/net_log_event_type_list.h).
- [Microsoft: target-scoped CDP calls](https://learn.microsoft.com/en-us/dotnet/api/microsoft.web.webview2.core.corewebview2.calldevtoolsprotocolmethodasync).
- [Wireshark: TLS decryption prerequisites](https://wiki.wireshark.org/TLS).
