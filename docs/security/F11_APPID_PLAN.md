# F11 — finer filtering and AppId first

Owner order2026-12-02 supersedes the earlier suggestion to try a dedicated runtime first.
Investigate exact attribution/filtering and AppId tags FIRST, use a dedicated runtime only
if that route is ineffective or impractical. InPrivate remains rejected; no risk acceptance.
Costs and mandatory component-update review are in [maintenance policy](../COMPONENT_MAINTENANCE.md).
ENv12/local51f8a21 remains latest formal report; no old finding/report/delivery is rewritten.

## New concrete lead and its limits

Public vendor feedback [issue369](https://github.com/MicrosoftEdge/WebView2Feedback/issues/369)
contains a parent/child candidate: generate a WebView2 FilePublisher rule with the parent
application passed as New-CIPolicyRule's AppID. An initial attempt did not produce tags; the
later2024 example adds a complete tag-policy creation/identity/deployment sequence and restart.
This is a technical lead, NOT proof of our2026 runtime, unsigned EwP host or all descendants.
It is not a new Microsoft support assurance, despite being in the vendor's repository.

Official [New-CIPolicyRule](https://learn.microsoft.com/en-us/powershell/module/configci/new-cipolicyrule?view=windowsserver2025-ps)
documents AppID in per-app module rules; [tag policy creation](https://learn.microsoft.com/en-us/windows/security/application-security/application-control/app-control-for-business/appidtagging/design-create-appid-tagging-policies)
describes generating tagging policies and identity finalization. Parameter availability varies
between the guide and reference views; inspect the actual Windows module, not an assumed API.
Proper policy type matters. A Base Policy must not be deployed as a substitute for tag-only
behavior. Never tag all shared Microsoft WebView binaries and call that EwP-only isolation.

[Windows Firewall](https://learn.microsoft.com/en-us/windows/security/operating-system-security/network-security/windows-firewall/rules)
supports PolicyAppId tagging. Standard executable identity still names a path, not a parent PID.
The [WFP application condition](https://learn.microsoft.com/en-us/windows/win32/fwp/filtering-condition-identifiers-)
and a diagnostic ETW PID filter are different mechanisms. Polling sockets then adding rules
would miss startup traffic. DNS/broker scope, children, reuse and both IP families still matter.

## Stage A — draft-only Windows readiness kit v1

Small standalone packet, no runtime download/application launch or policy change. Source:
[Test-EwPAppIdReadiness](../../tools/security/Test-EwPAppIdReadiness.ps1),
[pure projection](../../tools/security/appid_draft_metadata.ps1),
[self-tests](../../tools/security/Test-EwPAppIdMetadata.ps1),
[PL instructions](../../tools/security/CZYTAJ-F11-APPID.txt).

Owner runs synthetic SelfTest, then same-account administrator draft-only check with explicit
InstallRoot. Script verifies the managed installation/active native host and standard-location
Evergreen candidate. It reads built-in ConfigCI/NetSecurity command metadata plus the firewall
CIM class. Built-in modules load by full System module path; missing modules have no writable-
module search fallback. Candidate file selection is NOT proof of effective runtime selection.

If supported, generate ONLY a local XML draft from runtime FilePublisher + host AppID, request
tag-only creation, optionally finalize its tag identity when that actual parameter exists.
No Set-RuleOption, policy compilation/deployment/CiTool/refresh/firewall mutation, process-token
inspection or reboot. Windows module certificate validation is outside our network-silence
assurance; no app/network measurement or key/provider call is performed here.

Protected SID+SYSTEM local output, fixed one/two-file metadata ZIP; full draft stays local.
Projection preserves structure and internally aliased references, known path categories,
recognized policy type and a count of direct host-binding attributes. It omits arbitrary values,
unknown names, paths, signer bytes, account IDs and any raw XML. DTD/oversize input rejected.
A structurally plausible draft is not proof of effective tagging/filtering; all complete drafts
return DRAFT_REVIEW_REQUIRED, never an isolation PASS. Unsupported commands/failures are reported
with bounded phase/type/code metadata for review. Do not manually deploy the generated XML.

## Stage B — tagging proof, only after returned draft/capability review

Prepare a concrete tag-only candidate and owned rollback before requesting activation. Define
exact target parent/runtime/network-child identities and a separate unrelated WebView control.
Prefer unique synthetic host paths over PowerShell.exe as a parent selector. Verify effective
tags on live instances, including descendants/restarts and no tags on unrelated controls.
Do not export broad token dumps or credentials. Existing processes may need restart; any OS
reboot requirement must be explicit and scheduled, never silently forced by a test script.
Official [tag debugging guidance](https://learn.microsoft.com/en-us/windows/security/application-security/application-control/app-control-for-business/appidtagging/debugging-operational-guide-appid-tagging-policies)
requires checking real process tags after deployment. No activation/rollback kit is claimed
ready in Stage A; no broad Base Policy or existing-policy removal is authorized by the draft.

## Stage C — bounded enforcement and workflow proof

Only with correct exclusive tags: enforce before browser creation; permit required loopback
without overlapping block/allow mistakes; validate actual deny decisions rather than absence
of a socket sample. Keep host ordinary-user, Python intended cloud transport allowed. Check
persistent profile/local API/audio+seek/closing, no impact on unrelated WebViews and owned cleanup.
Distinguish blocked attempts from successful authenticated transfers. Keep IPv6/UDP/DNS/broker/
startup limits explicit; no zero-egress claim from one API/one process. No new kernel-driver
project, global shared-runtime blocks, undocumented production flags or security-update freeze.

If this fails, document the precise unsupported selector/tag/compatibility/effectiveness reason.
Then prepare the dedicated-runtime pilot as owner-approved fallback, retaining the normal
persistent profile. Measure its cost and agree security servicing before production adoption.
No default migration, F11 acceptance, new release gate, repeated model/offline tests or publication.
