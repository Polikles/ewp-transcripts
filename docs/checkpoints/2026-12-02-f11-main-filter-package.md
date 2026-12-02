# F11 main-filter v3 package-only guard failure; v4 normalization — 2026-12-02

Owner v3 SelfTest passes actual journal/locked-target/schema and synthetic tests. Live trial
now identifies one precise failure: packageAny during verify-disabled-rule. A fresh disabled
rule was created and read; enableAttempted=false/enabledVerified=false. This trial did not
activate the block, request EwP launch, observe markers/HTTP or test GUI compatibility.

## Evidence and retained uncertainty

ZIP1258bytes SHA256 `e89f9ee64110aaf2f7660e514fabe36723a2accea733ed62e6a777dbc504224e`;
CRC/exact trial-result.json/cleanup.json/filter-cleanup.json PASS. One guard snapshot, all18
checks present:17 true, packageAny false. Tag/name/group/Local source, disabled state, outbound
block/all profiles, one filter of each type, program/protocol/ports/local address Any and
exact three remote ranges all pass. Own rule and policy absent at end, no reboot requested.
Private journal contains fresh-absence/firewall intent; compiled policy hash matches ledger.
No raw identity/path/package fields exported. Ordinary disabled-create/read/final absence
are measured; enabled lifecycle, forced cleanup/watchdogs/reboot and actual matching are not.

The raw Package representation was NOT captured in v3. A null/empty value is a plausible
explanation, not an observed fact. Do not retroactively label the generic v2 failure as the
same cause. ActiveStore source tracing remains required, but that non-empty enabled-store
origin check was not reached in v3. Earlier failures and report versions remain unchanged.

## Semantic correction, boundaries and tradeoff

Microsoft's [CIM application-filter schema](https://learn.microsoft.com/en-us/windows/win32/fwp/wmi/wfascimprov/msft-netapplicationfilter)
describes Package as an application SID. The [Get filter contract](https://learn.microsoft.com/en-us/powershell/module/netsecurity/get-netfirewallapplicationfilter?view=windowsserver2025-ps)
separates it from Program. Native [MS-FASP FW_RULE](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-fasp/8c008258-166d-46d4-9090-f2ffaa01be4b)
explicitly defines a null package-ID selector as no package restriction. Thus requiring only
literal text Any was too narrow for the intended unassigned package condition. Package is
independent of the mandatory fresh PolicyAppId selector; unassigned Package does not remove
that tag condition or select every WebView2 process.

V4 accepts ONLY a PRESENT property with null, an EXACT empty string, or literal Any. Null is
the documented native unset state; exact empty CIM text is treated as an unset presentation,
not as a valid assigned SID. This normalization is a deliberate API-presentation inference;
Windows v4 reports its category for verification. The exact v3 representation remains unknown.
Missing property, assigned SID, whitespace, wildcard, NotConfigured, arbitrary text, arrays
(including single Any) and objects remain rejected. No generic missing-field-as-Any behavior.
No new Package argument, package reassignment, rule mutation, range/source/tag relaxation or
shared-runtime/path fallback. Rule construction stays byte-identical to v3's command.

Tradeoff: recognize explicit unset package presentations instead of stopping on a literal
mismatch; continue to fail closed on unknown schema/data. This does not qualify packet matching
from CIM output. Mandatory tag and all17 other checks stay required. Native loopback exclusion,
disabled verification before enable, effective-store checks, own rule-before-policy cleanup,
protected journal/CIP binding and watchdog/undo/crash limits stay unchanged. Five measured
children and OS brokers remain outside main-only scope. No production application/default change.

Snapshots/console add ONLY a fixed package category (not-read/unavailable/missing/null/empty/
any/other), never raw package SID/text. This closes the v3 presentation-observability gap.
New tests execute the real guard: supported unset forms accepted; assigned/unknown/missing/
whitespace/array/object forms refused; unset cannot bypass wrong tag; no canary in export.
Immutable v3 guard reproduces package-only failure on a documented null fixture, v4 accepts
that fixture. It is not a reconstruction of the unrecorded actual v3 value. Actual console
category allowlist tested, including rejection of arbitrary canary category text.

Same-day component/update/advisory/compatibility review remains applicable: no library/SDK/
runtime/model change/download. New package semantics reviewed against primary Microsoft docs
above. Mandatory per-feature review and servicing-cost policy remains, including own runtime
if later selected. Existing C#5/native descriptor/lifecycle/real-IO/query/privacy regressions
retained. Full gate/extracted/source checks recorded in delivery receipt; Windows outcome pending.

Owner: NEW v4 SelfTest then existing-install -MainFilter trial, ordinary launcher/same-account
UAC. Desktop EwP ONLY when prompted. GUI/player only/no queue/keys/cloud. ONLY metadataZIP to
incoming/f11-main-filter-v4 plus terminal category/stage/code and UI/player outcome if reached.
Keep files until cleanup confirmed. No new raw/private-file request or reinstall/model/offline/
tag-only repeats. F11 OPEN; no risk acceptance or isolation PASS. ENv13/a60eb1a stays DRAFT,
prior reports/145advisory rows/deliveries frozen. Carry all failures, gaps and fixes into next
formal comparison. EN acceptance -> PL+EN/PL policy -> attestations/release. NO PUSH/Actions/paid calls.

## Delivery verified

[Receipt](2026-12-02-f11-main-filter-v4-delivery.json), source `b28b51ce25e2ec894dfa544ba530a22bbb0a53d7`;
ZIP377900bytes SHA256 `d837e02a6ba1ce464ae5259b469c3e38bd2a4f2e4b52684e392f3a25967151e2`. All18 members/CRC/manifest/source match,
extracted MainFilter SelfTest UTC/Warsaw and legacy SelfTest, six fail-closed cases/private
original-identity exclusion PASS. Full gate1344passed/20skipped/2existing warnings. Prior unchanged
application integration area19passed/4deselected, not rerun for this normalization/projection.
Actual v4 Windows category/enabled-store/matching/ETW/UI still pending. No new app installer.
