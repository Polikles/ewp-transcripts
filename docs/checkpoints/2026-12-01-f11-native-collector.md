# F11 native HTTP collector candidate — 2026-12-01

Active checkpoint; supersedes the pending-implementation step in
[raw review](2026-12-01-f11-raw-review.md), whose forensic evidence remains unchanged.
Owner authorized continuing the review and preparing needed Windows scripts/instructions.
No additional risk decision is required to prepare this bounded candidate; actual Windows
execution and final report/privacy acceptance still belong to the owner.

## Implemented

Standalone `Trace-EwPNativeHttp.ps1` plus C# controller, pure allowlist reducer and synthetic
tests. [Technical contract](../security/F11_NATIVE_TRACE_PLAN.md),
[Polish owner instructions](../../tools/security/CZYTAJ-F11-NATIVE.txt).
One live main-browser PID, registered WinHTTP/WinINet providers discovered on Windows,
EnableTraceEx2 PID scope from first enable with no broader retry. Fresh managed-root/native
metadata plus SID/token/parent/birth checks; same-account admin collector does not launch
or elevate EwP. Poll identity before/after enabling/sampling. App remains open.

Unique OS-managed circular64MiB session; private owner/SYSTEM directory; independent watchdog
wait90s + observation120s +30s, finally STOP exact owned session; explicit manual own-name
fallback if cleanup fails. No app/model/library/installer changes, API calls or costs, downloads
on owner workstation, global policy/firewall/proxy/TLS/CA/debugging or update-service changes.

Raw ETL stays local. Exactly three JSON files enter the results ZIP: fixed session metadata,
allowlisted HTTP fields and public IPv4 TCP samples with actual owner PID. No headers/body/
paths/query values/userinfo/command lines/raw buffers exported. Registered OS manifest field
names/types for observed IDs help later schema review without exporting EventData values.
XML DTD/resolvers blocked; bounded XML/event counts; errors/loss/possible circular overwrite
are explicit. No-matching or no-socket is inconclusive, never privacy PASS. Startup gap,
missing child/broker/UDP/other API coverage and unknown payload/vendor retention remain.

## Validation

- Official PowerShell7.6.10 Linux runtime downloaded temporarily and SHA256 verified against
  its official manifest: tar e261cabc91c78a9afe8d1e5f24731ab0d38204735ab2ec94b0af55102652e10d.
  Scoped XDG directories and telemetry opt-out, no profile/home modification.
- Three script ASTs and substituted watchdog AST PASS. C# compile with `/langversion:5` PASS;
  actual interop structure sizes120/16/48B. Fake API verifies real unmanaged PID descriptor,
  unsupported enable/no unfiltered retry, collision/foreign-session safety, stop failure,
  invalid PID, repeat-stop and disposal behavior. This is not a real Windows API test.
- Actual kit `-SelfTest` PASS: XML credentials/header/query/path/body/UserData/local/reserved
  address canaries excluded; wrong PID/provider/time rejected; DTD blocked; OS manifest schema
  reducer minimizes fields; actual Compress-Archive excludes raw canary and has three members.
  Self-test passes in UTC and Europe/Warsaw. Source review corrected UTC/local comparisons
  before handoff; decoder normalizes supplied time bounds, freshness compares UTC objects.
- Repository gate PASS: Ruff/format/mypy,1344 tests,20 skipped,2 existing fork warnings.
- Dedicated integration initially18PASS/1FAIL because sandbox disallowed creating127.0.0.1
  test socket. Rerun with approved unrestricted execution:19PASS,4deselected. No product fix
  inferred from that sandbox restriction.
- Final delivered archive integrity/source-match/tamper rejection checked at packaging; see
  paired evidence JSON/delivery receipt. No real credentials/media/third-party payload opened.

Actual Windows5.1 compiler/runtime, ETW/provider scope/availability, process tokens/CIM/ACL,
watchdog cleanup and useful startup coverage are NOT QUALIFIED here. The owner measurement
is needed; any unsupported branch returns a fixed stage/type/API code, never whole-machine
fallback. Candidate self-test PASS is not installer self-test qualification or F11 closure.

## Handoff / next

Download `deliveries/ewp-f11-native-tests-v1/EwP-F11-native-tests-v1.zip`. First ordinary
PowerShell `-SelfTest`, then same-account administrator `-InstallRoot 'D:\tranzkribtz'` with
EwP closed. After prompt start ordinary EwP from desktop, leave idle120s; send ONLY the
metadata ZIP to private `incoming/f11-native-v1`. Failure: fixed-stage output + sessionJSON,
not raw ETL. No app reinstall/update/model tests/W02/W04 repeats or offline disconnection.

Review whether the previously unexplained main-browser endpoint was reproduced and correlate
provider/HTTP/TCP times. Metadata may still be insufficient; do not invent caller/payload.
Then next archived EN draft in its own local commit, retaining original findings and all
before/after/limitations and145 frozen advisory rows. EN v9/local72b133d and all prior reports/
installers/old diagnostic ZIPs remain immutable. No new formal report before Windows returns.
Final owner EN approval → PL + EN/PL policy → attestations/release. NO PUSH/Actions now.

## Delivery receipt

F11 native-v1 delivery READY: deliveries/ewp-f11-native-tests-v1/EwP-F11-native-tests-v1.zip,
30977B SHA256aab3036a5f1f808153162c91c873648ec82b9ad70a65325d9d3155ad488f484e.
Clean source9ecf06b10345a6086b6a53c92e57a171fbe3b2da,9 exact members/CRC/manifest verified;
actual extracted kit SelfTest PASS in Europe/Warsaw; tamper/missing/duplicate/link/unsupportedOS
rejection PASS. docs/checkpoints/2026-12-01-f11-native-delivery.json records receipt.
Ordinary SelfTest then same-account admin collector/ordinary desktop EwP startup+idle120s,
metadataZIP only to incoming/f11-native-v1; PRIVATE-native.etl stays local. No app update.
Windows ETW actual execution/coverage still PENDING; F11 OPEN, no new formal report/approval.
No W02/W04/model repeats, no push/Actions/policy/attestations. Prior stage1 ZIP digest unchanged.
