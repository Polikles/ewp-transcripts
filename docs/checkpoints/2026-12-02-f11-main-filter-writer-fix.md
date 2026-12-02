# F11 main-filter v1 journal failure; corrected v2 — 2026-12-02

Owner Windows SelfTest and installed SiPolicy schema PASS. Live v1 stops before requesting
EwP launch, while updating its own ledger before rule creation. This is a diagnostic IO bug,
not evidence that AppId filtering is ineffective or that the installed app needs reinstalling.

## Returned evidence and exact limits

ZIP777bytes, SHA256 `f5e92c7629a6b607027d791c6323016207871482d61fdf09054ee7a725c338da`;
CRC/exact trial-result.json + cleanup.json PASS. Phase activate-owned-main-filter,
MethodInvocationException/HResult -2146233087, F11.TagTrial.Common.ps1 line33 in immutable v1.
Schema/compile succeed; source ordering establishes own-policy update/list passed before
entering rule preparation. roles=[], no launch request or HTTP/marker/ETW observation.
Normal removal confirms own policy absent; no reboot requested. No filter-cleanup.json:
this is not a measured rule-removal exercise.

The committed private journal lacks firewallIntent/firewallPreexistingAbsent. One uncommitted
sibling contains those flags and exactly preserves all original fields; CIP matches journal
hash. No private identity/path/config fields are exported. Source writes this ledger BEFORE
New-NetFirewallRule. The failed update therefore prevents rule creation. This conclusion is
based on source order and actual artifacts, not independent post-run Windows rule inventory.
NetworkRulesChanged=null conservatively records uncertainty in partial activation; it is not
a claim of an active block. Neither the old policy success nor this failed trial proves denial.

## Cause, correction and test gap

The old writer calls File.Replace(temp,destination,$null). PowerShell binds this string
argument as empty text, not a null reference. Microsoft's [NullString contract](https://learn.microsoft.com/en-us/dotnet/api/system.management.automation.language.nullstring)
and [Value compatibility](https://learn.microsoft.com/en-us/dotnet/api/system.management.automation.language.nullstring.value?view=powershellsdk-7.6.0)
explicitly support passing a true null string, including Windows PowerShell5.1.
[File.Replace](https://learn.microsoft.com/en-us/dotnet/api/system.io.file.replace?view=netframework-4.8)
accepts null for no backup; an invalid backup path fails. Actual portable PS7.6.10 reproduces
the same outer exception/HResult, inner ArgumentException/-2147024809. A tiny CLR string
argument probe returns false for literal-null IsNull and true for NullString.Value IsNull.

Use System.Management.Automation.Language.NullString.Value; preserve same-directory atomic
replacement. No delete-before-move, direct truncation, backup-copy race, broader permissions
or workflow change. Finally removes only this writer's own uncommitted GUID-suffixed temp.
An original committed journal remains intact if replacement fails. Same duplicate bug fixed
in legacy F11.Probe.Common SOURCE; old delivered probes/embedded Control.zip remain immutable.
Only the corrected tag writer is used by this new filter helper/recovery path.

The previous lifecycle test replaced Write-ProbeJson with a recorder, so it checked ordering
but missed actual overwrite IO. V2 SelfTest now runs REAL file create, updates1->2->3/readback,
absence of leftover temps, failed destination-directory commit cleanup/preservation, plus a
Windows-only file-lock test that preserves the existing journal. No policy/firewall changes
occur in SelfTest. New test rejects the immutable v1 writer and passes both fixed source
writers. Linux does not qualify Windows lock/ACL/store behavior; owner SelfTest covers the
new Windows-only branch before another bounded activation.

## Scope and next step

No selector/filter/range/privilege change: same fresh dot-key AppId, disabled-first rule,
127/8 and::1 exclusion, exact effective-store guards, ordinary EwP/unrelated control,
protected ownership ledger/CIP hash, own rule removed before policy, independent watchdogs.
All five measured WebView2 children remain outside scope. Native metadata capture and
60-second GUI/player trial stay unchanged; no isolation PASS or F11 residual acceptance.

Same-day component review in the [previous scope checkpoint](2026-12-02-f11-appid-tags-review.md)
remains applicable; no dependency/SDK/runtime/model change or new download. New use of the
PowerShell5.1-supported NullString is documented above. Mandatory per-feature update/advisory/
compatibility review and servicing-cost policy remain, including owned runtime if later chosen.
Full repository gate1344passed/20skipped/2existing warnings; Ruff/format/mypy clean. Portable
actual-writer regression PASS; prior marker/policy/launch/lifecycle/privacy tests retained.
Final delivery receipt records extracted/negative/integration/source checks and Windows gaps.

Owner: NEW v2 SelfTest -MainFilter, then same short existing-install MainFilter trial; desktop
EwP ONLY when prompted. GUI/player only/no queue/keys/cloud. Return ONLY metadataZIP to
incoming/f11-main-filter-v2 + UI/player outcome. No reinstall/model/offline/tag-only repeats.
Keep files until cleanup confirmed. No new private/raw file request. ENv13/a60eb1a remains the
latest archived DRAFT; preserve this v1 failure/test gap/fix in the next formal comparison.
V1–V13/145advisory rows/prior deliveries unchanged. F11 OPEN; Windows enforcement still PENDING.
Final EN acceptance -> PL+EN/PL policy -> attestations/release. NO PUSH/Actions/paid calls.

## Delivery verified

[Receipt](2026-12-02-f11-main-filter-v2-delivery.json), source `1c3abbfc7c8eae39b3b72c974de76adc2f9369e4`;
ZIP374630bytes SHA256 `8f1037e8c4ea4829e64be736dd0178f4f3681b9a799b73326cadc74f06e69d13`. All18 members/CRC/manifest/source match,
extracted MainFilter SelfTest UTC/Warsaw and legacy SelfTest, six fail-closed cases, private
original-identity/path exclusion PASS. Integration19passed/4deselected. Actual new Windows
SelfTest/activation/firewall matching and UI remain PENDING. New kit only; installed app unchanged.
