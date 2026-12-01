# F11: staged investigation of embedded-browser traffic

Technical measurement procedure, 2026-12-01; not a new audit/report or owner risk acceptance.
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
Do not send it, browser profiles, dump files, private recordings or credentials. Nothing is
automatically uploaded. The raw log stays locally for possible later owner-assisted inspection;
its location is printed. Delete it manually after the investigation when no longer needed.

## Stage2 decision, after actual stage1 results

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
The first real Windows run remains pending. No new installer build or repeated ML qualification.

Next formal EN revision will retain V1–V7 findings, add the owner's W04 confirmation and actual
F11 evidence/actions/coverage limits; preserve every historical report in archive unchanged.
EN acceptance precedes PL and updated EN/PL policy, followed by attestations/release.

## Primary references

- [Microsoft: diagnostic WebView2 flags and child environment](https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/webview-features-flags). Diagnostic use is distinct from shipping production flags.
- [Chromium: startup NetLog, duration/size and capture levels](https://www.chromium.org/for-testers/providing-network-details/).
- [Chromium: exact Default/IncludeSensitive/Everything semantics](https://chromium.googlesource.com/chromium/src/+/main/net/log/net_log_capture_mode.h). Default uses best-effort redaction; full raw bytes are a different level.
- [Chromium: NetLog event fields](https://chromium.googlesource.com/chromium/src/+/main/net/log/net_log_event_type_list.h).
- [Microsoft: target-scoped CDP calls](https://learn.microsoft.com/en-us/dotnet/api/microsoft.web.webview2.core.corewebview2.calldevtoolsprotocolmethodasync).
- [Wireshark: TLS decryption prerequisites](https://wiki.wireshark.org/TLS).
