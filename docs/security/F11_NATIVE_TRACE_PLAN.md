# F11 remaining native connection: bounded measurement scenario

Research/design, 2026-12-01; no collector built or executed, no guarantee of Windows coverage.
The existing raw NetLog already identifies a runtime component-update check but has no textual
record of the second HTTPS destination owned by EwP's main WebView2 process. Another identical
NetLog is not the next useful test. W02/W04 already pass; models and transcription need no repeat.

## Question to resolve

Identify the API/provider and HTTP service behind the main-browser connection, correlate it
with actual owned process instances and determine what safe metadata can be observed. Do not
try to prove absence of all outbound traffic, inspect unrelated applications, disable vendor
security updates or start a general packet-capture/security-tool project.

## Proposed first native measurement

1. Discover the installed Windows WinHTTP/WinINet ETW provider GUIDs and event schemas locally;
   do not assume event layouts or that every provider is available. Query whether the controller
   has the needed trace permissions. Keep EwP itself running with its ordinary user/profile.
2. Use a uniquely named, private, time/size-bounded ETW session, roughly90–120s/max64MiB.
   Scope providers to the actual live EwP WebView browser PID using supported EnableTraceEx2
   PID filters; follow instance creation/birth metadata and reject ambiguous/reused IDs.
   Optionally add existing known children only if required and within the supported PID limit.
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
This scenario is a concrete next step, not an implemented test or an added release gate.

## Primary references

- [Microsoft WinHTTP tracing](https://learn.microsoft.com/en-us/windows/win32/winhttp/collect-traces).
- [Microsoft EVENT_FILTER_DESCRIPTOR](https://learn.microsoft.com/en-us/windows/win32/api/evntprov/ns-evntprov-event_filter_descriptor): PID scope/current-instance behavior and supported limits.
- [Microsoft logman trace options](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/logman-create-trace): named/time/size-bounded traces; these CLI options alone do not establish the proposed PID filtering.
- [Chromium update client](https://chromium.googlesource.com/chromium/src/+/HEAD/components/update_client/net/network_impl.cc).
- [Chromium NetLog capture modes](https://chromium.googlesource.com/chromium/src/+/main/net/log/net_log_capture_mode.h).
