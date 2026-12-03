# Experimental native main-browser filter: integration contract

Current Windows feedback, 2026-12-03: 0.26.9 UI steps 1–4 and the scoped enabled-filter
repair/uninstall series PASS. The reviewed cumulative metadata has four stages/19 passing checks;
repair preserves owned identity/configuration and publishes a new same-version runtime. Uninstall
removes exact owned rule/policy/control/app artifacts while preserving 106 model/22 work files by
presence/size. Two setup reports corroborate diagnostics and cleanup; owner confirms program files
removed before wizard close. [Maintenance review](../checkpoints/2026-12-03-f11-maintenance-review.md).
This adds no network-denial proof. On 2026-12-03 the owner accepted the documented remaining
limits, explicitly including no full offline guarantee despite dependency-network hardening.
Manual/OFF remains; no default-on change follows. Final self-contained reports and approved EN/PL
privacy policies record this decision. Report/policy approval is complete; public policy publication
and attestations/release implementation remain separate subsequent actions.
Current update/pre-public rollback trials are excluded; first public release is the future baseline.

2026-12-02. Owner authorizes integration after ENv15, with a Settings toggle. Owner explicitly
chooses MANUAL enablement in the first test package. This is a candidate for Windows tests,
not acceptance of F11 residual risk or qualification of all application egress.

## Boundary and user behavior

Regular WebView2 profile and Evergreen servicing remain. Only the publisher/file/parent AppId
selector already tested is eligible for the non-loopback outbound block. Native127/8 and::1
are excluded. Five measured children, DNS/OS brokers and Python/cloud transport are outside
this boundary. No full isolation or direct packet-denial claim follows from configuration.
The parent OriginalFilename selector applies to matching EwP copies on this COMPUTER, not a
per-window/per-installation/per-OS-user security boundary. Explain computer scope in Settings.

Start OFF for this candidate. Settings > Privacy and telemetry provides an experimental toggle,
configured/disabled/unknown/error status, and a refresh button. Enable/disable requires a clear
native confirmation and SAME-ACCOUNT UAC. Cancellation/failure must not display success. Normal
startup, queue and status reads remain ordinary-user and do not auto-elevate or auto-repair.
Enable requires restarting EwP for new process tags; save work first, no forced restart. Disable
removes the owned firewall rule first, including its effect on an already tagged running main;
if vendor requests need a retry the user can restart normally. Never turn off Windows Firewall,
change its default/global/profile behavior, or block the shared runtime by executable path.

## Ownership, lifecycle and recovery

Use one administrator/SYSTEM-owned machine ledger under ProgramData, readable but not writable
by ordinary users. Reject reparse points, unexpected owners/writers, malformed identities and
unknown artifacts. A fresh GUID/key/rule identity has absence checked before intent is saved.
Only this ledger's exact policy/rule may be touched; never enumerate-and-delete by prefix.
Record intent before mutation and compiled policy hash before deployment. Set explicit admin
file owners/descriptors at creation (the elevated user default owner is not sufficient),
including the operation lock and precreated compiler output; recheck compiler output ownership. State writes are
atomic. Serialize changes with an exclusive protected file lock; no unbounded wait.

Create rule disabled, validate all tested guards including tag/ranges/source/Package, enable,
then validate PersistentStore and traced ActiveStore. Any failed enable removes its own rule
before policy cleanup and retains an honest recoverable ledger. Disable leaves the inert tag
policy for inexpensive re-enable; uninstall explicitly removes the owned rule BEFORE tag policy,
verifies absence, and retains recovery information on error. No destructive unlink/permission
fallback or reboot request. Require Windows11 24H2+ for this initial candidate and actual built-in
ConfigCI/CiTool/PolicyAppId/profile capabilities; earlier/missing/managed-blocked configurations
are unavailable, without preventing normal unfiltered use of EwP.

Use the existing same-account named-pipe elevation pattern: explicit SID ACL, kernel peer PID,
expected child executable/parent identity, protected native extraction BEFORE elevated CLR,
fixed enable/disable/remove actions and embedded code only. No secret/root/command supplied by
a web page, no downloaded code and no persisted privileged service/task. Other-account elevation
fails closed. Export content-free fixed statuses only, no raw PowerShell exceptions or system
policy inventories. Ordinary startup reads configuration and live rule state; it cannot prove
wire behavior or unknown third-party paths. Bad/unavailable state is visible, not marked enabled.

Updates and repair preserve the machine preference/owned identity rather than silently reset or
re-enable. Uninstall must complete cleanup before deleting its recovery executable; the manager's
confirmed Windows removal calls that embedded entry point and stops if cleanup cannot finish.
No automatic activation in SetupOnly or synthetic desktop tests. Other retained old packages are
immutable; uninstalling with an old maintenance executable cannot promise new-feature cleanup.

## Costs and validation gates

Cost: a small embedded controller/script/policy plus administrator-only ledger, no second browser
runtime download. Actual packaged byte delta is measured at delivery. Enable/disable/removal
need UAC; machine-scoped management is additional Windows integration and recovery work. No
hour/dollar estimate. Evergreen .NET/SDK/OS changes can change selector, effective scope, policy
removal and compatibility; recheck advisories/releases and this behavior every feature batch
and release. Own-runtime fallback keeps its separately documented servicing/size costs.

Local validation must execute actual state transitions with mock OS boundaries, real atomic IO,
negative ownership/shape/scope cases, source/bridge/locale tests and locked native cross-build.
These do not qualify Windows AppControl/firewall/elevation. Basic toggle/configuration and
progress UI have owner Windows passes through0.26.9. Current owner-authorized follow-up is ONLY
repair and confirmed uninstall with filter ON, preserved selected work/models and exact-owned
cleanup verification; these normal branches now PASS on the owner workstation. No current update/rollback/legacy-version trial; future transition tests
use the FIRST PUBLIC RELEASE as their reference. Existing code/negative cleanup tests remain,
but these excluded Windows branches are not claimed qualified or made a pre-release test gate.
Cloud stays Python-owned; use synthetic/no-spend transport checks. Direct own-rule denial proof
remains absent; no global audit/logging change is part of this integration. Do not repeat W02/W04,
model installation or a full offline campaign merely to test maintenance. See
[the scoped maintenance kit](../checkpoints/2026-12-02-f11-repair-uninstall-kit.md).

Primary references rechecked2026-12-02:

- [CiTool and Windows11 22H2+ availability](https://learn.microsoft.com/en-us/windows/security/application-security/application-control/app-control-for-business/operations/citool-commands)
- [Unsigned removal/restart differences](https://learn.microsoft.com/en-us/windows/security/threat-protection/windows-defender-application-control/disable-windows-defender-application-control-policies)
- [AppId tag availability/scope](https://learn.microsoft.com/en-us/windows/security/application-security/application-control/app-control-for-business/appidtagging/appcontrol-appid-tagging-guide)
- [New processes need restart for tags](https://learn.microsoft.com/en-us/windows/security/threat-protection/windows-defender-application-control/appidtagging/debugging-operational-guide-appid-tagging-policies)
- [PolicyAppId grammar/device scope; no Home qualification from CSP edition table](https://learn.microsoft.com/windows/client-management/mdm/firewall-csp)

Full component review and exact candidate evidence remain in the paired task checkpoints. The final
EN/PL v20 reports include the maintenance results; the corrected policy is approved. No default-on
change, attestations, push, Actions or publication is implied by that approval.

Emergency recovery without GUI/backend: the current native executable accepts
`--network-filter-disable` (remove block, retain inert tag) and `--network-filter-remove`
(full owned cleanup). Both use the same guarded same-account UAC path; neither starts the
backend/profile. Do not send these flags to retained versions older than0.26.7.

## Active-policy inventory privilege cost (0.26.8)

The first owner ordinary-reader measurement returns native E_ACCESSDENIED, not a missing or
inactive policy. The normal state checks owned PersistentStore/ActiveStore rule shape and all
profile/compiled-file safeguards FIRST. Only the exact native -lp/-json access-denied exit is
mapped to the limited policy-check-required state. It is not configured=true or a packet verdict.
Explicit Verify policy requires same-account consent; the worker reads with RequirePolicy and
cannot downgrade a permission error to success. It invokes no policy/rule writer. Cancellation
preserves the prior preference/status. Its last-action metadata includes UTC and is separate
from later ordinary reads. No helper service, scheduled task, system ACL relaxation or automatic
UAC startup was introduced. This costs an optional UAC round trip to fully inspect configuration.
Ownership, active IsEnforced guard, ranges/selector and update/cleanup obligations remain.
