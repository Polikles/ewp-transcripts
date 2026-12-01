# Actual F11 metadata review — 2026-12-01

Active checkpoint; previous2026-12-01-f11-trace.md. Owner supplied metadataZIP and offers
existing raw NetLog if needed. No raw file is currently uploaded/read. Returned ZIP CRC PASS;
three intended metadata members, no raw/profile/payload. Native0.26.5/runtime158.0.4370.45
start-idle-normal-close completes/exit0. This now qualifies that new launcher path on owner
Windows, not every failure/ACL/UAC/hardware path and not a blanket privacy PASS.

NetLog10403 event records; reduced summary has ONE origin-bearing source group:
edge.microsoft.com, POST, response200/application-json/declared435bytes.435 is RESPONSE length,
not measured outbound payload. Full URI path/query/request content not exported. A shared
Edge service hostname does not identify a service/purpose; official Microsoft endpoint docs
list multiple uses. Do not assign updater/configuration/sync/diagnostics without path evidence.

TCP requested120s/actual135.28s,8rounds,13processes,92queries,70no-socket/0read-errors.26rows:
13local Python/native;13publicWebView2, two endpoints (10browser-main,3child rows). Every
actual socketOwnerPid agrees with queriedPID; parent/native browserIDs/birth consistent.
Only child endpoint address appears in reducedNetLog; browser-main socket UNEXPLAINED by
summary. Do not claim absent from raw yet or guess native API cause. ExactIPs/PIDs stay private.
Coarse17s-per-round sampling can miss short/UDP/etc. Repeated rows are not13 uploads.

W02 self-test PASS and W04 owner save-close confirmation retained/closed; no repeat needed.
F11 OPEN. Need only the EXISTING PRIVATE-raw-netlog.json from this same capture (can be ZIP),
private incoming/f11-v1, no new capture/transcription/install. Offer is owner-supplied; explain
need: endpoint path/HTTP metadata/event-source associations and second destination presence.
On arrival filter in code before printing: omit credentials/cookies/query values/loopback
URLs/recording paths/command lines/body bytes. Default can retain sensitive fields despite idle.
Do not require IncludeSensitive/Everything, rootCA, TLS-key capture or global settings now.

Archived EN v8 comparison in its own local commit; previous V1–V7 immutable. No risk/final
report/policy approval inferred. Full offline still deferred; no new tests/build/model/provider
calls. Next raw analysis → updated EN/owner acceptance → PL+EN/PL policy → attestations/release.
No push/Actions/publication. No new hardware/benchmark campaign.

EN v8 archived alone in local commit365f39e. No actual raw log read or new trace requested.
