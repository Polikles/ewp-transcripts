# Experimental native main-browser filter: integration contract

The Windows application offers an optional filter for non-loopback connections from its marked
main WebView2 browser process. It is manual and OFF by default. Configuration checks and finite
traffic observations do not prove complete isolation. The dated [security review](2026-12-03-security-privacy-review-EN-v20.md)
records findings, remediation, tests and remaining boundaries.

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
fallback or reboot request. Require Windows 11 24H2+ for this initial candidate and actual built-in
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
Synthetic checks do not qualify Windows AppControl/firewall/elevation. Dated Windows UI and
repair/uninstall results are in [the maintenance record](../checkpoints/2026-12-03-f11-maintenance-review.md).
Direct own-rule packet-denial proof and comprehensive isolation are not established. Synthetic
transport checks must not incur provider charges or require enabling global network auditing.

Primary references rechecked2026-12-02:

- [CiTool and Windows 11 22H2+ availability](https://learn.microsoft.com/en-us/windows/security/application-security/application-control/app-control-for-business/operations/citool-commands)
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
backend/profile. Do not send these flags to retained versions older than 0.26.7.

## Active-policy inventory privilege cost (0.26.8)

Ordinary users may receive E_ACCESSDENIED when enumerating active policies. That does not
establish absence of a configured filter; offer an explicit same-account elevated read check.
Local guard checks, full policy verification and traffic measurement have separate meanings.
