# F11 native filter integration candidate — 2026-12-02

Owner authorizes integration after ENv15, specifically an escape toggle in Settings. Explicit
answer: MANUAL enablement in the first test package. No production default/risk/final-policy
acceptance or push/Actions. [Contract/costs/coverage](../security/F11_FILTER_INTEGRATION.md).

Implementation and local delivery complete; Windows qualification pending. Native-only toggle, same-account authenticated UAC worker,
admin-protected persistent machine ledger, fixed embedded commands, precise tested AppId/ranges,
disable removes rule first, enabled requires normal app restart. Uninstall cleanup before file
removal. Read-only refresh without elevation and honest unknown/failed/cancelled status. Preserve
ordinary-user startup, regular-profile persistence, Evergreen updates and Python cloud transport.
No global audit/capture/shared-runtime path block. Previous F11 metadata/raw/reports immutable.

Initial candidate targets Windows11 24H2+ plus actual built-in capability/profile checks, not
an inferred Home/CSP edition guarantee. Tag selector affects matching EwP copies on this machine;
5 measured children and OS/Python transports remain outside it. Direct WFP denial still unproved.

Component review at batch start: current pins .NET SDK10.0.404/runtime10.0.15,
WebView2 SDK1.0.4370.26, last measured Evergreen158.0.4370.45, uv0.13.9; full ML/native inventory
remains inherited from ENv15, no Python/model/FFmpeg change intended. Current authoritative
release/advisory review, compatibility decision, implementation/test/build evidence and final
byte costs must be filled BEFORE delivery; this initial inventory is not a fresh scan claim.

Windows tests will be supplied with the candidate; local synthetic/cross-build does not qualify
Windows elevation/AppControl/firewall or full app parity. No repeated W02/W04/reinstall/offline
model campaign. Formal report update after returned results, not before unperformed tests.

## Implemented candidate and local evidence

Native-only Settings switch with fixed boolean messages and shared native dispatcher; no REST
management route. Normal status reads do not elevate. Native confirmation + same-SID UAC
worker: SID ACL/FirstPipeInstance, kernel peer PID, exact child executable/parent, worker-side
server executable/SID check, protected native extraction/ACL check before policy work. The
worker accepts only enable/disable/remove. Common API-key/profiler/startup-hook environment
variables are not forwarded to the policy executor; this does not assert removal of every
possible secret from the initial OS elevation bootstrap or a malware-resistant environment.

Machine directory ProgramData/EwPTranscripts-NativeFilter is admin/SYSTEM-owned, ordinary users
read only. Explicit file owners/descriptors at CREATE protect the ledger/temp/lock/XML and
precreated compiler output; recheck compiler output rather than trust elevated default owners.
Fresh GUID absence + intent + compiled hash, atomic writes/exclusive lock, exact tested rule
shape/Package normalization/source/ranges. Actual CI inventory must identify owned non-system
policy; configured enable additionally requires reported active IsEnforced. No unrelated policy
is modified. Disabled-first rule/three18-field snapshots retained, no executable-path fallback.

Disable removes the block first and retains inert tags; removal verifies rule/policy absence
before removing its ledger. Unknown/corrupt state is preserved rather than guessing ownership.
C# management flags work without GUI/backend; --network-filter-disable is the documented escape.
Update/repair leave machine preference untouched; older-version rollback and confirmed removal
clean first. Missing current recovery executable or cleanup failure stops destructive removal.
Uninstall using an old immutable maintenance binary cannot promise new-feature cleanup; this is
an explicit legacy limitation. Empty admin-owned directory/operation-lock can remain after full
cleanup; no active rule/policy or user content is intentionally retained there.

Synthetic PowerShell tests execute real atomic IO and transaction/recovery with mocked OS/ACL
boundaries. Negative rule/tag/range/source/Package and CI system/duplicate/inactive states,
>64KiB schema validation/rejection, enable/disable/re-enable/failed enable, damaged compiler
state/emergency disable, rule-first full cleanup, corrupt ledger and exclusive-operation lock
pass on Linux PowerShell7.6.10. Windows-only locked-ledger preservation and user-temp ACL create
are included but remain owner execution pending. The privileged Windows file-security stream,
ConfigCI/CiTool and actual same-account UAC/persistence are not qualified by these mocks.

Actual C# controller source compiles/renders6 PowerShell scripts in a separate net10 console
probe; parser and actual rendered SelfTest pass. Arbitrary action/bad pipe are rejected. Native
WPF cross-build passes (final post-edit build/recheck pending). Full served Chromium GUI9 cases
PASS: browser-only absence, initial read/off, cancelled change, enabled/restart+refresh, EN/PL
and dark/light, disable, unknown recovery, malformed reply, busy controls and existing privacy/
save-close dispatcher. No page errors/external page requests or real policy/provider action.
The screenshot is checked locally. These are rendered GUI checks, not WPF/Win32 enforcement.

Full gate1348PASS/20skips/2existing fork warnings, Ruff/format/mypy clean after local editable
metadata refresh0.26.6->0.26.7 and EN/PL guide mirrors were synchronized. First restricted pass
failed on2 sandbox socket cases; approved unrestricted rerun passed. Earlier mid-edit metadata/
guide mismatch and compile errors were corrected before qualification, not product releases.
Final gate/integration/post-build evidence and exact manifest/digests still pending below.

## Component review — 2026-12-02

Complete shipped-set inventory is reconciled with unchanged ENv15/native annex; no ML/model,
FFmpeg/VC runtime or application Python-library pin change. These retain earlier reachability/
compatibility/residual assessments; this batch is not a new complete OSV/GPU/vendor-code audit.
Relevant native/build release and advisory check:

| Component | Source/current observation | Decision and compatibility evidence |
|---|---|---|
| .NET SDK10.0.404 / Desktop10.0.15 | [Current .NET10 release](https://dotnet.microsoft.com/en-us/download/dotnet/10.0), Nov10 security patch/current listed | Retain same supported set; verified pinned SDK + locked Windows restore, no NuGet advisory warning; cross-build. |
| WebView2 SDK1.0.4370.26 | [SDK notes](https://learn.microsoft.com/en-us/microsoft-edge/webview2/release-notes/sdk/): current listed stable,1.0.4392 prerelease is159 | Retain stable; no prerelease API or runtime migration. |
| Evergreen runtime | Last owner measured158.0.4370.45, not a VM execution; [runtime notes](https://learn.microsoft.com/en-us/microsoft-edge/webview2/release-notes/runtime),159 preview/future ACL guidance | No owned runtime/download or update freeze. First candidate selector retains tested Microsoft publisher/parent/minimum version; future cert/runtime/OS behavior requires review and Windows scope/parity checks each feature/release. |
| uv0.13.9 ->0.13.10 | [Upstream release](https://github.com/astral-sh/uv/releases/tag/0.13.10), [GHSA-vjvj-3m3f-fgmm](https://github.com/astral-sh/uv/security/advisories/GHSA-vjvj-3m3f-fgmm), Nov24 | Applies conditionally to installing attacker-controlled wheel/ZIP: SHA of an archive alone does not prevent parser differentials.0.13.10 narrative/release recommends fix; structured patched-version line on advisory is inconsistent (>0.13.10), no universal independent verification inferred. Adopt maintenance patch, pinned Windows/Linux upstream hashes verified, same MIT/Apache bytes. New binary offline lock check155 packages PASS; actual Windows install remains pending. |
| Python3.12.16 | [Python release](https://www.python.org/downloads/release/python-31216/), Oct25 security patch; [source list](https://www.python.org/downloads/source/) | Same installer pin/compatible3.12 family, no major migration or new Python runtime qualification. |
| ML/model/native media set | ENv15 + [retained native inventory](../security/archive/2026-11-28-native-component-inventory-EN.md); [FFmpeg security source](https://ffmpeg.org/security.html) reconsulted | No change to parser/ABI/decoder/ML load path; preserve full earlier145-row comparison/known risks and Windows reference. Full source/ABI refresh/newer ML family is not inferred safe from newest releases. |

Before public release recheck the complete inventory/advisory state as required; this candidate
is not that publication gate. Continuing feature/release work must recheck native scope/selector,
Windows support/removal, SDK/.NET/runtime updates and servicing effects. Cost: small embedded code,
owned ledger and UAC/lifecycle maintenance instead of a separate250MB+ runtime. Actual installer/
packet byte delta will be recorded at delivery. No new paid service, vendor contact or Actions.

## Owner test scope and remaining work

Supply0.26.7 installer + Test-EwPNativeFilter.ps1 + PL instructions. First short series:
update/no model redownload, initial off + synthetic native self-test/read-only status; cancelled
UAC; enable/UAC/save/restart; GUI/player/one short existing large-v2; enabled status; live disable,
disabled status and restart. Return only one-JSON metadata ZIPs + update report + observations.
No network capture/audit change. Follow-up update/repair/uninstall/rollback Windows scenario
remains unqualified and is scheduled after first feedback, not claimed passed from unit tests.
No unchanged SetupOnly/W02, deleted-output/W04, model download/offline campaign or raw ETL request.
Formal ENv16 only after returned tests, retain ENv1–V15/145 rows/deliveries unchanged; no final
approval/PL/policy/attestations/push/Actions/publication. No F11 residual-risk acceptance inferred.

## Final source review before build

[Content-free evidence](2026-12-02-f11-filter-integration-evidence.json). Final controller
cross-compiles without warnings. Actual C# fixed-frame protocol tests run in the standalone
net10 probe; six rendered scripts parse and actual rendered SelfTest passes. Protocol rejects
missing/duplicate/malformed/inconsistent/bad-exit/oversize results while tolerating unrelated
OS module information. Production template is copied separately from diagnostic tools and
normalized-SHA pinned before GUID/key substitution; broadened parent-selector regression fails.

Final rule-shape/schema/CI-scope/transaction tests and wrapper metadata/privacy SelfTest pass.
Full gate1348PASS/20skips/2warnings, integration19PASS/4deselected; restricted loopback failures
were rerun with approval, not treated as application regressions. Initial stale editable metadata
and guide mirror failures were corrected; no native binary from those interim states was delivered.
The changed manager tests cover fixed arguments/private extraction, retained old-host avoidance,
missing current executable refusal, cleanup-before-model/program deletion, failure preservation and
older-version rollback ordering. No new model execution was needed for this controller batch.

Native modal confirmation is inside the busy/close guard. Ordinary refresh preserves the restart
notice. Optional last-GUI-action diagnostic records only action/version/time and fixed result,
stage/code/bools; no raw exception/path/SID/PID/policy ID. Test projection collects it separately
from live configuration and tolerates missing/damaged optional history. Management failures use
fixed content-free phases (including handshake/result), not unbounded exception text.

Trust tradeoff: same-SID/executable-path/PID authentication is not Authenticode/code integrity of
an unsigned user-writable installation. Protected extraction checks cover the base directory;
this batch does not independently verify every vendor-created extracted DLL's ownership/loader
behavior. The owner-defined trusted single-user physical-machine/third-party/resident-malware
boundary remains; no malware resistance or new risk acceptance is claimed. Signing/attestations
are still later approved stages. Explicit admin ownership at creation hardens our own persistent
files independent of the elevated token's default owner; actual Windows constructor/ACL behavior
is a required pending test.

Native CLI recovery and test instructions are concrete. No unchanged SetupOnly/model/offline
repeat; first test packet uses manual default-off and no real network capture. Source commit,
final package byte counts/digests and content/PE/license verification follow in delivery receipt.

## Delivery READY — 2026-12-02

[Immutable delivery receipt](2026-12-02-f11-filter-delivery.json). Clean source
`b2325dc9578f8b263b9d4de86c71df3e0ec9b4cb`. Packet
`deliveries/ewp-native-filter-0.26.7/EwP-Windows-native-filter-0.26.7.zip` (workspace parent),
136248484bytes, SHA256 `6fa59c2ad8ddbc10279c6624e624ee19807850baed22e7c91c58f2c1c068052b`.
Exactly4 members: installer/PL instructions/checker/sums. Extracted member/source/CRC/hash checks
and actual extracted wrapper SelfTest (Europe/Warsaw) PASS. Both bundle manifests/all hashes/
committed source match: Windows249 members, Ubuntu244. AMD64 GUI PE/version/original native
filename checks pass. No production policy activation or Windows execution on this VM.

Installer142329166bytes SHA256 `ca76bc58c84bc75d477d829761f1c3d2a887f637d1260a0a8b8446c96dfbdee7`;
delta versus0.26.6 installer142227790 is101376bytes (~99KiB, includes the uv patch). Actual
native EXE65445442bytes; no separately maintained browser/runtime is added. Recurring cost is
Windows/UAC/ownership/lifecycle/selector validation, not a second runtime download. Keep current
Evergreen servicing and mandatory feature/release component review; own-runtime fallback still
has its independent update/footprint costs if ever adopted.

Initial Setup restore/build succeeded with NU1900 because sandbox blocked NuGet advisory reads;
approved force-restore afterward succeeds without warning. It does not establish a complete
native/ML vendor audit. Post-build docs/evidence only; prior binaries/reports/145 rows untouched.
Standalone protocol/rendered PS/state-machine/wrapper and source browser checks remain local
qualification. Final full gate1348PASS/20skips/2warnings and integration19PASS/4deselected retained.

Owner downloads the one ZIP, follows CZYTAJ-FILTR-NATYWNY.txt, updates then runs the short initial/
enabled/disabled series. Same-account UAC only for changes, no SetupOnly/model/offline repeats.
Send only the three metadata ZIPs, update report and GUI/player/short local-work observations to
incoming/f11-native-filter-0.26.7. No raw ETL/netlog/EVTX or paid cloud call needed. Subsequent
repair/update/uninstall/rollback Windows scenarios follow the first feedback; not silently
qualified by source mocks. ENv15 remains latest DRAFT; next EN comparison only after results,
then owner review before PL/privacy/attestations/release. NO PUSH/Actions/paid calls.

Task-owned temporary SDK/NuGet/browser/PowerShell/rendered files/GUI state were removed after
verification; only reviewed content-free methods/evidence stay in the protected private review
folder. The exact owned disposable GUI was stopped after identity/environment matching; no
unrelated process or delivered artifact was removed. Public checked PS archive cache retained.
