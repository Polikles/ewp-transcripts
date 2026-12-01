# F11 native metadata returned — 2026-12-01

Active checkpoint; supersedes the pending-Windows step in
[collector handoff](2026-12-01-f11-native-collector.md). Owner returned the requested ZIP and
offers the private file if useful. This review reads the three metadata JSON files only;
PRIVATE-native.etl has not been supplied/read. No new test, build or application change.

## Evidence and result

Input `EwP-F11-native-metadata-20261201-204703-513.zip`,7908B,
SHA256`b281ecc9b2221f9aad6a591270d33312568a6653818622d9dd0f508092e0dc01`.
CRC PASS, exactly3 intended JSON members, no raw file. App0.26.5/runtime158.0.4370.45.
Requested120s, actual121.89s; PID-filtered providers enabled, normal STOP confirmed.
Zero events/buffers lost,10 buffers written, no circular overwrite, read/schema/socket
errors or export cap. Startup gap2.098s; first retained API event3.006954s after enable/
5.104844s after browser birth. The observed startup burst was inside the recording window.

268 ETL records seen,1 excluded,267 retained for the identified EwP browser PID:
243 Microsoft-Windows-WinINet,24 Microsoft-Windows-WinHttp. The latter are queue/notification
IDs, not evidence of additional HTTP requests. All exported event PIDs and actual socket
owner/query PIDs agree with the reported browser.67 TCP rounds,7 empty,0 errors,120 repeated
Established rows,one public IPv4 endpoint443. Its address matches the earlier unexplained
main-browser address from the preceding NetLog/TCP run (compared privately; no PID/IP values
published here). Socket/HTTP timestamps overlap, but exported metadata omits request handles/
DNS result lists; no exact per-request-to-socket join is claimed.

Public origin now identified: **https://substrate.office.com:443**, in WinINet URL/host events.
There are4 Event104 records labelledGET,4 Event203 response records and4 Event1057 summary
records;20 GET-labelled records across phases are NOT20 independent requests/uploads.
Four response ContentLength fields are0; those are not uploaded bytes. Request-header lengths
1737/1651 each twice and response-header lengths1393/1429 each twice are header lengths, not
audio/body sizes.14 HRESULT0 values refer to their individual events, not HTTP response status.
The reducer omitted ResponseCode/Status and all header/path/query/body values, so actual HTTP
status and request contents remain UNKNOWN.71 observed event/version variants versus73 returned
registered schema variants; two additional manifest versions are schema possibilities, not
evidence they were captured.149 reduced events contain no allowlisted payload fields.

This qualifies the reported native capture/compile/enable/attribution/normal-stop/decode/export
success path on this Windows workstation. It does not independently verify every raw record,
all source-filter behavior, ACL failure, PID reuse or forced-timeout/watchdog cleanup branch.
No result for every Windows version, other machines or zero egress. Only existing main browser;
no children/brokers/other native APIs/UDP/IPv6 completeness. SelfTest console result was not
separately supplied, so do not invent its output from the successful capture.

## Scope of further review

Primary-reference context is recorded with explicit inference labels in EN v10: Microsoft Edge
endpoint documentation, default-off SSO API documentation and WebView2Feedback5760. No specific
runtime component/caller or token transmission is established by the hostname alone. This is
traffic of EwP's embedded browser; do not blame an independently running Office/Slack process.
No undocumented feature switch/global policy/firewall/update change is adopted.

The observed IDs' registered schemas include ObjectName/URL, UserAgent, Headers,
RequestHeaders/ResponseHeaders and ResponseCode/Status. Existing ETL is therefore useful for
the missing route/status and header-name/correlation facts, although populated values or
body bytes are not guaranteed. Ask for **only PRIVATE-native.etl from this same
20261201-204703-513 run**, optional ZIP, private incoming/f11-native-v1. No fresh capture,
installer/model/queue test, disconnection or browser profile dump. The owner has offered it;
state the concrete need and that authentication headers/account identifiers may be present.

On receipt use bounded local parsing; inspect/filter before printing or persisting any derived
fact. Public endpoint category/path only after checking it contains no user/account/media ID;
no query VALUES, credentials, cookies, authorization values, arbitrary headers, body/buffers,
loopback work paths or command lines. Header NAMES/presence and safe status/size fields only.
Correlate raw PID/birth/time/provider/version/opaque handles locally and compare with returned
metadata. No raw submission to public tools/services. Dissect's OS-independent ETL library is
a possible isolated local reader, not yet installed/qualified for this trace; registered schema
versions must match actual records. If decoding is unsupported, report that rather than guessing.

## Reporting / sequence

Curated aggregates: paired evidence JSON; private copy under private-reviews/2026-12-01-f11-native-review.
Review-only verification: ZIP CRC/member/schema/time/count/PID consistency, prior-address match,
source guard/reducer inspection, primary references and documentation/archived-report preservation.
No broad regression rerun is warranted for a documentation-only evidence update.

Archive EN v10 in its OWN local commit, retaining all original findings, failed/fixed Windows
history and byte-identical frozen145-row appendix. Prior V1–V9 remain unchanged. F11 is now
partly attributed to native WinINet/Substrate, still OPEN for exact purpose/contents/caller.
W02/W04 remain COMPLETE; full disconnected app remains deferred. No acceptance, PL/policy,
attestations, push/Actions, paid provider calls or publication. After raw review update EN,
then owner acceptance → PL + EN/PL policy → attestations/release. Spend unchanged.

EN v10 DRAFT archived alone in local commitf42bb75; V1–V9 and frozen145 advisory rows unchanged.
Native success path reviewed, WinINet/Substrate host identified; F11 OPEN for exact route/status/
header content/caller. Await ONLY existing PRIVATE-native.etl from SAME20261201-204703-513 run,
private incoming/f11-native-v1; not yet received/read. No new test/build/push/Actions/PL/policy.
