# F11 — request purpose and further isolation options

Research note,2026-12-02; owner-authorized expansion after the unsuccessful InPrivate test.
This is source/documentation/design research, not a deployed fix, Windows isolation test, new
formal security-review version or acceptance of the residual. ENv12/local51f8a21 stays immutable.
All candidate effectiveness and full workflow compatibility below remain UNQUALIFIED.

## Owner-selected order, later2026-12-02

Owner chose finer filtering/AppId FIRST; dedicated runtime only if ineffective/impractical.
[Concrete staged plan](F11_APPID_PLAN.md) and draft-only readiness kit supersede the original
ranking below. A new per-app rule lead from issue369 merits actual capability/XML review;
no exclusive tag or network result is established. [Maintenance policy](../COMPONENT_MAINTENANCE.md)
requires update review during feature work and explicit retained-path cost, including runtime
servicing if adopted. This changes research order, not production behavior or F11 acceptance.

## What the actual requests concern

The secret-bearing native ETL reviewed in V11 showed four WinINet GETs by the attributed
WebView2 main browser, chained through OneAuth/Windows-labelled Internet roots:

| Target on https://substrate.office.com | Observed requests | Evidence-based interpretation |
|---|---|---|
| `/imageB2/v1.0/me/image/$value` |2 GET | Route strongly indicates retrieving the current account's profile picture. |
| `/profileb2/v2.0/me/V1Profile` |2 GET | Route strongly indicates retrieving the current account's profile. Exact response fields are unknown. |

These are interpretations of the recorded API paths/client label, not a recovered internal
API specification or vendor call stack. Microsoft's [Edge endpoint list](https://learn.microsoft.com/en-us/deployedge/microsoft-edge-security-endpoints)
places this hostname under profile sign-in. That is supporting Edge context; it does not prove
the trigger, complete WebView2 semantics or that EwP needs Microsoft sign-in.

Each original request-header record contained a populated opaque Authorization Bearer value
and a CID-formatted X-AnchorMailbox account-routing identifier. The credential/account metadata
was sent even though all four replies were401 with declared ContentLength0. No successful
profile/picture response was observed. Do not equate401 with safe credentials, identify the
account, infer token lifetime/scope/validity, or invent returned profile fields. No actual
credential/CID value, credential-store contents or active authentication probe enters this note.
There is no basis to label the opaque value an EwP OpenRouter/HF API key; its origin was not
established by comparing/opening those secrets either.

The follow-up synthetic host reproduces the profile/image categories in both InPrivate runs
and the later regular run without loading EwP, any recording/transcript or its key store. This
shows that those requests do not require a transcription or real media. Together with process
attribution, it strongly supports runtime/Windows identity-integration behavior. The exact
Microsoft component, account selection and why SSO-off does not prevent it remain unknown.
This is distinct from pyannote usage telemetry. The observed GETs are not evidence of recording
or transcript upload, and the limited measurements are not comprehensive absence proof.

Keep the component-updater flow separate: prior NetLog measured5592 outbound JSON body bytes
at edge.microsoft.com/componentupdater/api/v1/update and435 response bytes. Its unlogged body
was not recovered; do not identify it as an account profile request or disable security updates
as a shortcut. New InPrivate probe requested no header/UsageLog events; original credential
presence is V11 evidence, not newly recaptured in V12.

## Architecture facts relevant to preserving functionality

Source at d0df9a6, reviewed without starting the app or reading owner data:

- [DesktopWindow](../../desktop/windows/DesktopWindow.cs) creates the browser before starting
  OwnedBackend; page/navigation/resource controls restrict its documents/resources to the local
  origin. External user-selected HTTPS links use ShellExecute in the user's normal browser.
- [AppConfig](../../desktop/windows/AppConfig.cs) identifies http://127.0.0.1:8765 and local blob
  URLs. [Frontend requests](../../src/ewp_transcripts/web_assets/app.js) use relative local API
  paths. [Playback](../../src/ewp_transcripts/web_assets/source_playback.js) uses a backend-issued
  audio URL. Source indicates the renderer can be a loopback-only client, subject to runtime tests.
- Cloud speech/correction/translation use Python HTTP adapters, including
  [speech](../../src/ewp_transcripts/engines/openrouter.py) and
  [correction](../../src/ewp_transcripts/openrouter_adapter.py). Blocking ONLY a distinct browser
  binary should leave backend cloud transport available: architectural inference, not tested parity.
- [OwnedBackend](../../desktop/windows/OwnedBackend.cs) currently launches Python from the native
  host and manages its lifecycle with a job object. This is not a network-isolation boundary.
  Confining the entire host to AppContainer would typically also constrain its Python child;
  retaining cloud/GPU/filesystem capabilities would require a deliberate split/broker design.
- Existing browser storage supports preferences/layout/recovery. Plain InPrivate lost its marker
  and still made the requests; a new pilot must preserve an ordinary persistent profile.

## Options compared

| Option | Useful boundary | Key tradeoff / unresolved issue | Research disposition |
|---|---|---|---|
| Dedicated Fixed Version WebView2 + narrowly scoped Windows network rules | Unique runtime executable paths distinguish EwP from other apps; Windows can deny non-loopback connections irrespective of the browser HTTP stack | Separate runtime footprint and project-owned security-update channel; rules, helper executables, IPv4/IPv6/UDP, startup and cleanup must be verified | Best bounded first proof-of-concept; NOT a demonstrated no-impact fix |
| AppContainer for a split UI/browser host | OS resource/credential/network capability boundary, not just browser settings | Existing Python launch inheritance, localhost, file dialogs, profile writes, clipboard and closing need adaptation | Stronger second candidate; larger integration cost |
| WFP with precise runtime-instance attribution | Filtering below WinINet/Chromium; potentially reusable dynamic policy | Ordinary application identity is an executable path, not parent PID; instance binding and fail-open cleanup are nontrivial | Design research; no simple PID-rule claim or new driver project |
| App Control AppId tags + firewall | Documented process-tag matching can avoid a hardcoded path rule | Must prove only EwP browser instances are tagged; tagging shared Microsoft binaries by signer/hash can include other apps; OS support and policy deployment vary | Conditional/managed-Windows research, not first consumer default |
| Different embedded renderer | Removes dependency on this WebView2 identity integration | New runtime/vendor/update boundary; native bridge, audio, CSP, storage migration and GUI regression work | Fallback if OS isolation cannot meet requirements; no third-party safety guarantee |

### 1. Dedicated runtime and a loopback-only network boundary

Microsoft documents [Fixed Version distribution](https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/evergreen-vs-fixed-version):
a separate runtime can be used only by the owning app. This separates paths; it is NOT itself
an identity or network sandbox. It may make identical account requests until Windows policy
blocks them. Do not copy/rename parts of the shared Evergreen installation or call a new data
folder a separate runtime. Use the complete official redistributable and its intended loader.

[Windows Firewall application rules](https://learn.microsoft.com/en-us/powershell/module/netsecurity/new-netfirewallrule?view=windowsserver2025-ps)
can match a full program path. A rule for EwP.Transcripts.exe alone would not target the observed
msedgewebview2.exe traffic. A rule for shared Evergreen would affect other apps. A dedicated
runtime enables a proposed narrower binding, including all relevant network-capable executables
actually inventoried in that distribution. Do not assume one parent rule covers every helper.

The target policy is renderer loopback only, backend intended cloud traffic retained. It must
exclude loopback from its block predicates, handle both IP families and relevant protocols,
validate effective policy/managed-policy conflicts before launch and be active before runtime
creation. A broad block-all plus an overlapping allow-localhost rule is not a sound exception
design: [explicit blocks override conflicting allows](https://learn.microsoft.com/en-us/windows/security/operating-system-security/network-security/windows-firewall/rules).
No actual rule or production patch was applied during this research.

Microsoft's [distribution guidance](https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/distribution)
states the Fixed Version binaries exceed250MB. That is runtime size, not a measured compressed
installer delta. Automatic Evergreen servicing does not update this copy. A production decision
needs a maintained security-update source, signature/version verification, rollout/rollback and
rule/path refresh policy; freezing it is not an acceptable hidden consequence. Fixed Version
cannot run from a network/UNC location per that distribution guide; keep its own runtime local
and distinguish this from recordings/outputs that may live elsewhere. Installation
could manage narrowly owned persistent rules, avoiding per-launch UAC, but requires cleanup/
repair/update tests and an explicit production design decision.

Boundary limit: this primarily controls attributable sockets from those executables. DNS can
be delegated to a system service, and identity/broker traffic may leave through other processes.
Do not claim zero OS egress or credential-store isolation from an executable firewall rule.
A Windows proof-of-concept must distinguish blocked attempts from successful transfer: HTTP
initialization/GET ETW events may still appear even when Windows denies the connection.

### 2. AppContainer / restricted UI host

[AppContainer](https://learn.microsoft.com/en-us/windows/win32/secauthz/appcontainer-isolation)
provides resource/network and credential isolation. [Legacy unpackaged apps](https://learn.microsoft.com/en-us/windows/win32/secauthz/appcontainer-for-legacy-applications-)
can use it too; this is not conditional on finishing the Store channel. Packaging and isolation
are [separate choices](https://learn.microsoft.com/en-us/windows/apps/get-started/intro-pack-dep-proc):
MSIX by itself does not mean the desktop app runs sandboxed or cannot access the Internet.

Isolating only the intended UI/browser while keeping Python outside is a proposed architecture,
not supported WPF/WebView2 compatibility proof. Current host launches Python, so dropping the
whole current host into a sandbox would change backend token/resource inheritance. Need a
trusted launcher/owned backend, narrowly authenticated IPC/lifecycle and constrained UI host.
The existing renderer sandbox is not confinement of the main browser process observed in F11.

[Loopback isolation documentation](https://learn.microsoft.com/en-us/windows/security/operating-system-security/network-security/windows-firewall/troubleshooting-uwp-firewall)
shows why localhost access needs explicit attention in AppContainer/UWP designs. Scope a required
exception only to the new container; do not apply a global exemption or assume a UWP recipe is
already qualified for EwP/WPF. Test file selection, local media ranges/audio, storage, clipboard,
external link launch, saving/closing and backend ownership before claiming workflow preservation.
Do not grant Internet capability simply to fix a blank page without understanding the boundary.

### 3. WFP and exact-instance filtering

[WFP application identity](https://learn.microsoft.com/en-us/windows/win32/fwp/filtering-condition-identifiers-)
is normally the fully qualified executable device path. The ETW collector's PID filter does NOT
provide a WFP enforcement filter by analogy. [Callout metadata](https://learn.microsoft.com/en-us/windows/win32/api/fwpsu/ns-fwpsu-fwps_incoming_metadata_values0)
can include processId when its validity flag is present; that is a different API/context from
an ordinary user-mode path filter. No promise of a small driver-free parent-PID rule follows.

For shared Evergreen, prove reliable parent/instance/child attribution before enabling any rule.
Polling process lists and installing rules after observing sockets has a startup/reuse race,
so it cannot be the privacy boundary. Prefer a distinct runtime or real app/container identity
for a bounded first experiment; keep any custom-callout/driver requirement out of scope until
its maintenance/signing/deployment cost is separately justified.

[Dynamic WFP sessions](https://learn.microsoft.com/en-us/windows/win32/api/fwpmtypes/ns-fwpmtypes-fwpm_session0)
automatically remove their objects when the session ends. This helps a diagnostic avoid stale
rules, but means fail-open if the controller dies while the browser survives. The FWPM_SESSION0
processId identifies the WFP client, not the browser to block. A pilot must stop owned test
processes safely and report incomplete policy/abnormal exit; it is not a production fail-closed
implementation. A timed cleanup watchdog does not by itself solve the security gap.

### 4. AppId tags: interesting but not established for a shared runtime

Microsoft documents [AppId tagging](https://learn.microsoft.com/en-us/windows/security/application-security/application-control/app-control-for-business/appidtagging/appcontrol-appid-tagging-guide)
and [creating tag policies](https://learn.microsoft.com/en-us/windows/security/application-security/application-control/app-control-for-business/appidtagging/design-create-appid-tagging-policies).
Tags are based on policy/file matching, not an ordinary parent-PID firewall parameter. The
reviewed material does not establish an EwP-only descendant tag that survives all WebView
launch/reuse paths. Do not match all Microsoft-signed msedgewebview2.exe instances and call that
per-EwP isolation. Verify effective tags on host/browser/network children, unrelated WebView
controls, supported Windows editions/builds and policy rollback first. Tagging is not itself
application-execution enforcement; firewall policy must actually reference the tag.

The overview lists specific OS availability; generic Applies-to banners are insufficient.
Windows Firewall's current guide mentions PolicyAppId, while the viewed NetSecurity parameter
reference does not list it. Feature-detect on the actual host rather than assume it exists in
PowerShell5.1 or every supported Windows10 build. No CI/App Control policy was installed here.

### 5. Alternative renderer

A maintained non-WebView2 embedder could reuse the current web frontend and Python/domain core;
it need not rewrite transcription logic. It would still require new WPF/native message bridges,
secure navigation/resources, storage migration and runtime/audio/lifecycle checks. This removes
one vendor component, not third-party risk in general or the need for network qualification.
No alternate engine/package or licence choice has been made or downloaded in this research.

## Controls not promoted as a no-impact boundary

- Fresh browser profile/InPrivate: already measured; profile separation does not isolate Windows
  credentials and the simple InPrivate candidate failed. Do not repeat that unchanged test.
- Page/resource filters: retain them, but the current native flow appears despite them.
- Chromium proxy/DNS/undocumented WAM switches: not a trustworthy native-stack boundary. The
  [external report5760](https://github.com/MicrosoftEdge/WebView2Feedback/issues/5760), fetched
  read-only2026-12-02, is still open; its one later comment reports proxy/flag failures on157.
  These are other users' observations, not an EwP proxy experiment or Microsoft resolution.
- hosts/global DNS/shared executable rules/Office account-cache deletion: affect other apps,
  rely on endpoint lists that can change, or change account behavior. No such changes adopted.
- Windows Sandbox/VM or another Windows account: possible diagnostic separation, but changes
  storage/desktop/credentials/GPU/online workflow and is not a transparent first consumer fix.

## Original dedicated-runtime fallback design and stop conditions

Original research ranking, superseded by the owner-selected AppId-first order above. The
dedicated-runtime fallback remains a **design candidate**, not a shipping change: ordinary persistent-profile
synthetic host + complete dedicated official Fixed Version runtime + narrowly scoped Windows
network enforcement. It has the clearest path identity while reusing the present UI. AppContainer
comes next if a separate runtime/update burden is unacceptable or credentials isolation is needed.
Tagging/exact-instance WFP remain conditional alternatives; renderer replacement is larger fallback.

A future kit must be concrete and reviewable before asking the owner to change workstation policy:

1. Verify official runtime version/signature/package hashes/licences and select the SAME runtime
   for control/restricted runs. No silent shared-runtime fallback, profile reset or app update.
2. Inventory all relevant executables; restrict rules to fresh dedicated paths and own random IDs.
   Enforce before browser creation; keep test host ordinary-user, collector/policy helper elevated
   same-account only. Inspect prerequisites without changing existing defaults/rules.
3. Prove a synthetic non-loopback connection is denied by effective Windows policy, with owned
   drop metadata/counters. Lack of a socket sample or disappearance of401 is not sufficient.
   Retain bounded WinINet/request/error/socket metadata without headers/raw recursive exports.
4. Check loopback page/API and audio/seek, persistent canary/settings/recovery, restart/close and
   independent allowed backend transport. Use synthetic data/no paid keys. A real-app candidate
   would later need its relevant native/browser regression checks, not all model tests again.
5. Check unrelated WebView apps are not targeted, no broker/unexpected egress is silently ignored,
   no IPv6/UDP loophole or connect-before-policy gap, and stop on unsupported policy/host attribution.
6. Remove only owned temporary policy, prove cleanup and report any failure. Decide separately
   whether production uses protected persistent rules and a maintained updater. Crash removal
   of dynamic rules must not be presented as production fail-closed behavior.

No new Windows kit/policy-change script is claimed implemented here. No new workstation action
or raw ETL/profile is requested yet. No production/source/dependency/model version change,
installer rebuild, package/Store/signing/Actions work, external message or paid request. Owner
has authorized this research, not accepted F11. All old reports/deliveries and frozen145 advisory
rows remain unchanged. Formal EN acceptance still precedes PL/policy and attestations/release.
