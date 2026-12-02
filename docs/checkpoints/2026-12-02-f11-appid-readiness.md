# F11 AppId-first readiness kit — 2026-12-02

Owner selects finer filtering/AppId FIRST, separate runtime fallback. Requires explicit costs
if successful and component-update checks during further feature development, including any
owned runtime. Supersedes the previous [isolation ranking](2026-12-02-f11-isolation-options.md).
No F11 acceptance, production change or new release gate. ENv12/local51f8a21 stays immutable.

## Work prepared

[Stage plan](../security/F11_APPID_PLAN.md): public issue369 has a concrete per-app WebView2
rule lead, AppID parent binding, initial failures and a later completed policy/restart example.
Fetched read-only via GitHub connector, no message sent. Technical lead, not a guarantee or
new Microsoft support assurance. Official ConfigCI docs describe per-app module rules; actual
parent/child exclusivity must be measured, including unsigned host/current runtime descendants.

Standalone draft-only kit: Test-EwPAppIdReadiness.ps1 + bounded pure projection/self-tests,
PL instructions. Verify managed installation/active host, choose standard-location existing
Evergreen candidate, inspect built-in modules/parameters and CIM PolicyAppId property. Full
System module paths, no writable-module fallback. Generate local XML only when supported,
FilePublisher runtime + host AppID, tag-only creation and conditional identity finalization.
No policy compilation/deployment/CiTool/refresh/Set-RuleOption/firewall mutation/app launch/
process-token dump/new runtime/OS restart. Candidate selection isn't effective runtime proof.

Protected SID+SYSTEM local directory. Only metadata.json and optional policy-structure.json
in ZIP; private full draft XML stays local. Internal references aliased; paths/categories and
known names only, arbitrary values/unknown names omitted. DTD/oversize rejects and actual ZIP
canary tests pass. Generated draft always requires review; it is not effective tag/filter PASS.
Failure-stage/type/code metadata retained. No raw CI policies/accounts/credential stores read.
Windows modules may perform their own certificate validation; no network-silence claim here.

Next owner action: new synthetic SelfTest, then same-account admin draft-only check with actual
InstallRoot, metadataZIP ONLY to incoming/f11-appid-v1. [PL instructions](../../tools/security/CZYTAJ-F11-APPID.txt).
No app/model/reinstall/old trace/offline repeats. Later actual exclusive-tag proof/owned rollback
must precede any network enforcement. Dedicated runtime remains fallback, not downloaded now.

## Maintenance authority

[Component policy](../COMPONENT_MAINTENANCE.md), release policy/checklist and active work policy
now require dated release/advisory/compatibility review EACH functional work batch/delivery.
Scope includes Python/ML/native/SDK/bundled tools and any owned runtime. No blind latest upgrade
or installed-app background query. If retained, document measured disk/download/deployment and
ongoing maintenance/security-update cost. Fixed runtime servicing cannot be left to Evergreen;
urgent patch review cannot wait indefinitely for new features. No paid service or Actions change.

## Validation / limits

Three actual PowerShell ASTs and forbidden-mutation-command check PASS. Synthetic projection,
reference preservation/base-unbound handling, DTD/schema/oversize/privacy canaries and REAL
fixed-member archive tests PASS on official PowerShell7.6.10/Linux. This does not qualify
Windows5.1/ConfigCI/parameter availability/XML output/admin/filesystem behavior or tagging.
Official tooling fetched after approved DNS-restriction retry; SHA256 verified; scratch-only.
No private data sent. Full normal gate rerun recorded in paired evidence and delivery receipt;
first run had one documentation-link failure because this new checkpoint had not yet been
written (1343PASS/1FAIL/20skips/2warnings), corrected by adding this file before final gate.
No product source/ML/dependency changes; no new model/native/integration campaign inferred.

Small packet: deliveries/ewp-f11-appid-readiness-v1/EwP-F11-AppId-readiness-v1.zip;
source/digest/final extracted-kit tests in delivery receipt. Formal reports V1–V12 and145 frozen
rows unchanged. W02/W04 complete; disconnected workflow deferred. Final EN approval→PL/policy→
attestations/release. NO PUSH/Actions/external message/paid calls; spendUSD0.0291461230985028369.

Final full gate PASS:1344 tests/20skips/2existing warnings; Ruff/format/mypy127files PASS.
After fixing the unfinished-checkpoint link, a restricted retry had two socket-denial fixture
failures (1342PASS); approved unrestricted localhost rerun passed all1344. No product fix or
external provider call. Affected local links/evidence JSON and all prior formal-report bytes
checked. Source/extracted packet and negative-case checks recorded in delivery receipt.

AppId readiness-v1 delivery READY2026-12-02. Source085ffb7959c0d880852a15674d682d80349bf785,
ZIP22315B SHA256fbddbae3ab0549ecd2e9539d020b3ac89a3f67ba87c5d419ce1337e8d4fd04d6.
Seven exact members/manifest/source/CRC PASS. Extracted SelfTest UTC/Warsaw PASS; tamper,
missing/duplicate/link/oversize/unsupportedOS fail-closed checks PASS. Receipt
 docs/checkpoints/2026-12-02-f11-appid-delivery.json. Ordinary SelfTest then same-account ADMIN
DRAFT-ONLY check with actual InstallRoot. No policy/firewall activation, app launch, reboot,
process-token dump or runtime download. ONLY metadataZIP to incoming/f11-appid-v1. Windows
ConfigCI/type/binding behavior PENDING; no isolation PASS. Mandatory feature-batch component
update/cost policy recorded. Temporary official tooling/cache removed after validation.
