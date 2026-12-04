# F11 remaining native connection: bounded measurement scenario

Implemented diagnostic, 2026-12-01; portable checks PASS and owner Windows capture returned/reviewed.
The success path now works on the reported workstation; failure/timeout/all-OS coverage remains unqualified.
The existing raw NetLog already identifies a runtime component-update check but has no textual
record of the second HTTPS destination owned by EwP's main WebView2 process. Another identical
NetLog is not the next useful test. W02/W04 already pass; models and transcription need no repeat.
The design and pre-delivery validation below remain as methodology; the returned outcome near
the end supersedes statements that actual capture is pending. No repeat owner capture is needed.
Latest: [private ETL review](../checkpoints/2026-12-01-f11-etl-review.md) now identifies four
OneAuth-labelled profile/image GETs with populated Bearer/CID headers and401 responses.
The pending-private-file statements below are historical. No raw/secret values are published.

## Question to resolve

Identify the API/provider and HTTP service behind the main-browser connection, correlate it
with actual owned process instances and determine what safe metadata can be observed. Do not
try to prove absence of all outbound traffic, inspect unrelated applications, disable vendor
security updates or start a general packet-capture/security-tool project.

## First native measurement

1. Discover the installed Windows WinHTTP/WinINet ETW provider GUIDs and event schemas locally;
   do not assume event layouts or that every provider is available. Query whether the controller
   has the needed trace permissions. Keep EwP itself running with its ordinary user/profile.
2. Use a uniquely named, private, time/size-bounded ETW session, roughly90–120s/max64MiB.
   Scope providers to the actual live EwP WebView browser PID using supported EnableTraceEx2
   PID filters; follow instance creation/birth metadata and reject ambiguous/reused IDs.
   This candidate includes ONE existing main-browser process, no children or brokers.
   Never silently substitute every msedgewebview2.exe on the machine.
3. Poll actual socket ownership concurrently so a negative ETW result is not called PASS unless
   the unresolved connection was reproduced and tracing coverage was demonstrated. If capture
   starts after browser creation, explicitly record the pre-enable startup gap; PID filters do
   not automatically cover processes created later. No claim that first native API calls were seen.
4. Allowlist output: process IDs/birth relationships, provider/event/API labels, non-local HTTP
   origin/known public route categories, method/status/type/size metadata where present.
   Exclude cookies/authentication/query values/loopback work paths/command lines/bodies.
   Keep raw ETL only in an owner-restricted local directory; no automatic raw transfer.
5. Always stop/delete only this tool's own session in finally, with an independent duration
   bound where supported. Do not change global logging, certificates, proxies, firewall rules,
   update services, security tools or another trace session. Do not kill EwP to end recording.

If OS privileges require an elevated collector, keep its code/output boundary explicit and do
not elevate the application under observation. A process-filtered trace can miss calls already
made before the filter is enabled or calls performed by a separate broker/service; document
that limit. If proper process scoping cannot be enabled, stop and decide the next scope rather
than falling back to whole-machine provider or packet capture. A wider trace would be a new
privacy tradeoff, because Office/Slack and other user work could be recorded.

## Payload and attribution limits

The existing file contains no application body bytes for the5592-byte updater JSON. Protocol
source describes expected metadata, not observed field values. Native ETW may likewise omit
bodies or even the relevant API. If precise contents remain necessary after identifying the
service, define a separate controlled synthetic pre-encryption/session-secret experiment.
No TLS decryption, debugging port, interception CA, IncludeSensitive/Everything or global
policy change is part of this proposal. Nothing here proves actual vendor retention/use.

## Validation needed before handing out a collector

Implement the smallest collector only after checking the relevant API/provider schema and
permissions, then test source-side filtering, private output, PID reuse/timeout/cleanup and
canary exclusion on available platforms. A Linux parser or compile does not qualify ETW on
Windows; owner execution remains necessary. Record failure/unsupported branches honestly.
The candidate below implements this measurement; actual Windows support/coverage is unqualified.
It is a targeted F11 follow-up, not a new independent release gate or an assurance of zero egress.

## Candidate implementation and owner handoff

Source: [entry point](../../tools/security/Trace-EwPNativeHttp.ps1),
[interop controller](../../tools/security/EwP.NativeEtw.cs),
[allowlist reducer](../../tools/security/native_http_metadata.ps1),
[Polish instructions](../../tools/security/CZYTAJ-F11-NATIVE.txt).
The standalone native-v1 ZIP works with the existing installed native app, without an installer,
model preparation, API keys, app/library changes or third-party collector dependencies. Windows
PowerShell5.1 x64 compiles the bundled C#5-compatible source using Add-Type. Manifest checks
detect incomplete/modified kit members; these checksums are not a digital signature.

The user first runs `-SelfTest` ordinarily. Actual capture uses `-InstallRoot` in same-account
administrator PowerShell. The collector DOES NOT launch the app: after its prompt, the owner
opens EwP normally from Explorer. Fresh native-privacy PID metadata is checked against managed
root/active executable paths, live browser parent/birth, current owner SID and non-elevated
process tokens. Polling before/after enabling and sampling rejects process exit/reuse. A fresh
PID filter is passed on EVERY provider enable; errors stop the attempt with no filterless retry.
Provider names/GUIDs are discovered from registered Microsoft-Windows-WinHttp/WinINet metadata;
no WinINet-Capture, kernel packet provider or broad InternetClient scenario is used.

The controller starts a unique `EwP-F11-Native-<random GUID>` OS-managed ETW session, circular
64MiB, 64KiB buffers, bounded buffer pool. It is not a private user-mode logger (which would
not provide the required PID scope). No provider is enabled before attribution and watchdog.
Raw ETL is under LOCALAPPDATA in a fresh local fixed-disk owner/SYSTEM-only protected directory.
Level5/all-keyword events from the two scoped providers can contain sensitive data; this is
why the raw file remains local. The owner uses idle EwP without files/cloud/keys, minimizing
the observation's content. No CA/TLS keys, decrypted packets or raw upload are involved.

Startup wait90s, observation120s default (configurable60–180), independent watchdog timeout
wait+observation+30s. A separate hidden built-in PowerShell waits on a unique named cancellation
event and otherwise invokes built-in logman to stop ONLY that exact session. Normal/failure
finally uses ControlTrace STOP on the owned handle/name; cancel the watchdog only after confirmed
stop. If both processes are killed, cleanup cannot be guaranteed; the exact session stop command
is printed on cleanup failure and the session name is in failure metadata. No scheduled tasks,
registry/environment changes or app killing. Require320MiB free (includes ETW system-drive reserve).

The built-in Get-WinEvent decoder reads the stopped ETL only. Process/time/provider checks
precede EventData reduction, XML prohibits DTD/resolvers, each XML event is bounded, no
EventRecord.Message rendering. Only fixed numeric system fields, public-looking HTTP origin
(scheme/host/port, no path/query/userinfo), hostname/IP, known HTTP method and allowlisted numeric
status/error/size fields are exported. UserData, arbitrary strings, headers, body/buffer values,
credentials, stack/memory addresses and command lines are omitted. Hostnames/IPs remain identifying
metadata; syntactic hostname classification does not establish public DNS reachability.
Registered OS manifest field names/types for observed event IDs are separately reduced to help
interpret unsupported schemas; captured arbitrary EventData field names/values are not dumped.
IPv6/local-looking addresses are conservatively omitted. No exact native caller or payload is
inferred from a provider label alone. Provider schemas may differ and omit all useful fields.

Only THREE fixed JSON member names enter the ZIP: F11-native-session, F11-native-http and
F11-native-sockets. Never recurse over raw storage. Event export is bounded to5000 retained/
100000 inspected events; the64MiB ETL also bounds input size. Loss counters, buffer count,
possible circular overwrite, read/socket errors and limit flags are recorded. Possible loss
or errors mark INCOMPLETE; no events or no sampled public socket mark inconclusive. COLLECTED
means collected for interpretation, never privacy PASS. TCP sampling covers main-browser public
IPv4 only, queries only that one PID, checks actual socket ownership and records empty/error
rounds. It does not establish that the specific old second destination recurred; review addresses
and times after return. Startup gap is explicit, and no child/broker/UDP/all-API claim is made.

## Source-side validation, not Windows qualification

PowerShell7.6.10 Linux AST parser and real Add-Type compile; actual unmanaged layouts120/16/48B;
fake API examines PID descriptor pointer/type/size/array; unsupported enable has no unfiltered
retry; collision never stops foreign session; stop failure does not mark success. Synthetic XML
canaries exclude credentials/query/path/header/body/UserData/local origins, reject DTD and
foreign provider/PID/time. Real Compress-Archive produces exactly three metadata members with
raw-canary exclusion. These portable checks do not qualify Windows5.1 compiler/ETW providers,
real token/CIM/ACL/enable/cleanup/watchdog behavior or startup-gap coverage. Owner test remains
needed; if unsupported, retain fixed failure stage/API code and decide the next bounded approach.
No report v10 is written before actual evidence. V1–V9 archived drafts remain unchanged.

## Returned Windows outcome — 2026-12-01

See [native review](../checkpoints/2026-12-01-f11-native-review.md) and its paired aggregate JSON.
Three metadata files/CRC pass; actual121.89s,267 retained owned events, normal stop confirmed,
no loss/read/schema/socket errors or cap. Startupgap2.098s remains explicit.243 WinINet events
identify https://substrate.office.com:443;24 WinHTTP records are queue/notification events,
not additional attributed HTTP requests. All exported event/socket PIDs match the native browser;
the one sampled public address matches the earlier unexplained main-browser endpoint. This
qualifies the reported success path on this workstation, not every raw event, all source-scope/
timeout/PID-reuse/ACL-failure branches or no egress. Separate SelfTest output was not supplied.

The v1 reducer intentionally drops URL paths/query/userinfo, headers and response fields named
ResponseCode/Status. Four Event104 GET records and four Event203 ContentLength0 responses do not
prove no disclosure; header lengths are not upload lengths. Registered schemas include the missing
URL/ObjectName, UserAgent, header and status fields. Ask only for existing PRIVATE-native.etl
from this same run, privately, for filtered route/status/header-name/correlation review. Raw may
contain account/authentication data; it stays outside Git and public services. No new capture,
broader trace, decryption, app rebuild or implied risk acceptance. F11 remains OPEN.

## Primary references

- [Microsoft WinHTTP tracing](https://learn.microsoft.com/en-us/windows/win32/winhttp/collect-traces).
- [Microsoft EVENT_FILTER_DESCRIPTOR](https://learn.microsoft.com/en-us/windows/win32/api/evntprov/ns-evntprov-event_filter_descriptor): PID scope/current-instance behavior and supported limits.
- [Microsoft logman trace options](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/logman-create-trace): named/time/size-bounded traces; these CLI options alone do not establish the proposed PID filtering.
- [Chromium update client](https://chromium.googlesource.com/chromium/src/+/HEAD/components/update_client/net/network_impl.cc).
- [Chromium NetLog capture modes](https://chromium.googlesource.com/chromium/src/+/main/net/log/net_log_capture_mode.h).
