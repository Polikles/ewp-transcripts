# F11 main-filter v2: unknown failed condition; v3 source tracing and visibility — 2026-12-02

Owner v2 Windows SelfTest passes actual create/update/failed-write cleanup and locked-target
preservation, plus installed schema and synthetic controls. Writer correction is qualified
for that temporary-file scenario on owner Windows. Live filter preparation still fails before
EwP launch. This is not a measured filter effect or evidence that a different runtime is needed.

## Evidence and what is not known

ZIP930bytes SHA256 `f1f4ecfa0e2cc739c3b870c82a81ae796c110cd55f5e2c5346ab55b775b8a4dc`;
CRC/exact trial-result.json/cleanup.json/filter-cleanup.json PASS. RuntimeException/-2146233087,
phase activate-owned-main-filter, location other/0. Dynamic source was loaded from verified
text; the old error projection discarded its specific guard/location. roles=[], no ready
signal, marker measurement, HTTP/ETW or GUI compatibility observation. NetworkRulesChanged=null.

Private journal now contains committed firewall intent and fresh absence proof. CIP matches
ledger hash. End-of-run reports own rule absent from PersistentStore/ActiveStore and own tag
policy absent. These are normal absence checks, not proof whether a disabled rule was created,
enabled, or removed during this failed attempt. No raw fields or paths exported. No new raw
file request, repeat writer-only test, model/reinstall/offline test or global-rule manipulation.

The exact failing condition is UNKNOWN. Do not assign the generic RuntimeException to any
specific field, address normalization or OS capability without further evidence.

## Documented API correction and diagnostic gap

Microsoft [Get-NetFirewallRule](https://learn.microsoft.com/en-us/powershell/module/netsecurity/get-netfirewallrule?view=windowsserver2025-ps)
describes origin fields for ActiveStore retrieval with source tracing. V2 demanded Local
source but did not request TracePolicyStore. V3 includes it ONLY for ActiveStore and retains
explicit PersistentStore queries. This fixes a documented query-contract gap; it is NOT
proof that missing tracing caused this owner's v2 result. Local ownership remains required;
None/unknown/GPO/dynamic/system sources are not accepted as a workaround.

Add fixed sub-stages from preflight through disabled creation/read/validation, enable attempt,
persistent validation and active validation. Record up to3 guard snapshots containing ONLY
fixed field-name booleans, requested enabled state and an allowlisted source category
(Local/None/GroupPolicy/Dynamic/Generated/Hardcoded/missing/other). No arbitrary source text,
key, rule name, IP/address range, file path, PID/SID, credentials or raw exception message.
Partial snapshots survive a failed guard. Capture a deep copy BEFORE cleanup so cleanup
cannot overwrite the actual preparation failure. Console prints only allowlisted stage/code/
failed field names, making a pasted terminal result useful without more private data.

Exact outbound block/tag/profile/program/ports/remote ranges and native loopback exclusions
stay fail-closed. No relaxed string/address/source acceptance or path-only/shared-runtime
fallback. Disabled rule is still verified before enable; both stores before launching EwP.
Normal own rule-before-policy cleanup, protected journal/CIP binding, watchdog/undo and
crash/reboot limitations remain. All five measured helper processes remain outside scope.

## Tests and next step

Synthetic query tests execute the ACTUAL query function body with its OS cmdlet replaced:
ActiveStore requires tracing, PersistentStore omits it, exact identity preserved, notfound
is distinct from errors, ambiguity rejected. Real shape guard refuses None source, records
that failure, maps private strings to other and exports no canary; snapshots capped at3.
Existing real journal IO tests, scope/loopback/lifecycle/partial-failure/metadata/native filter
mocks remain. New actual Windows query/guard outcomes, firewall matching, trace orchestration
and GUI compatibility are pending. Delivery receipt records final gates/package verification.

Same-day component review in previous checkpoints applies; no app/library/SDK/runtime/model
upgrade or download. New API use checked against primary NetSecurity docs above. Mandatory
per-feature update/advisory/compatibility review and explicit servicing costs stay in force.
No fixed runtime deployment, updater freeze or production/installer/default change.

Owner: NEW v3 SelfTest -MainFilter then existing-install -MainFilter trial, ordinary launcher /
same-account UAC. Desktop EwP ONLY when prompted. GUI/player only/no queue/keys/cloud. Return
ONLY metadataZIP to incoming/f11-main-filter-v3 plus terminal stage/code and UI/player outcome
if reached. Keep files until cleanup confirmed. No new private-file request. F11 OPEN, no
isolation PASS or residual acceptance. ENv13/a60eb1a stays DRAFT; prior reports/145advisory rows/
deliveries frozen. Carry all failures, gaps and fixes into next formal comparison. Final EN
acceptance -> PL+EN/PL policy -> attestations/release. NO PUSH/Actions/paid calls.

## Delivery verified

[Receipt](2026-12-02-f11-main-filter-v3-delivery.json), source `e9bcd87d2820a38ff67fe1b8e6655962377a5c90`;
ZIP376936bytes SHA256 `4690d7e5e453a2213c61229bf44c326ccf5add8b33716e1817621f1051e23532`. All18 members/CRC/manifest/source match,
extracted MainFilter SelfTest UTC/Warsaw and legacy SelfTest, six fail-closed cases/private
original-identity exclusion PASS. Full gate1344passed/20skipped/2existing warnings. Prior unchanged
application integration area19passed/4deselected, not rerun for this diagnostic query/projection.
Actual new Windows query/guard/enforcement/ETW/UI outcomes still pending; exact v2 cause unknown.
