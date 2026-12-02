# F11 — first native-filter Windows feedback and read-only diagnosis

2026-12-02. Owner installed 0.26.7, source b2325dc, and completed the short initial/enabled/
disabled series. This checkpoint supersedes the earlier packet's pending first-run instructions.
[Reviewed evidence](2026-12-02-f11-native-filter-feedback-evidence.json),
[diagnostic delivery receipt](2026-12-02-f11-native-filter-read-delivery.json).

## Evidence and implication

Three one-JSON ZIPs from private incoming/ewp-native-filter-v1 independently pass CRC, member,
schema/value and SHA checks. Initial529B/c6868581… and disabled505B/cbd65611… return
PASS_CONFIGURATION_ONLY. Enabled536B/332fda0d… returns UNCONFIRMED_CONFIGURATION, ordinary
status-read RuntimeException HResult -2146233087, desired=true/configured=false. Its separately
recorded preceding GUI enable result is configured/desired=true/code0. That result comes from
the elevated action and is NOT the later ordinary live read. The separate JSON matches initial.
The saved setup report13521B/8d42330f… includes preserved-model,0.26.7 and completed automatic
diagnostic markers. Owner reports successful update; no model redownload is requested.

Owner confirms known-telemetry controls disabled, actual UAC cancellation preserves preference,
retry with consent succeeds, restart produces unknown status, existing audio/player and a new
local transcription work, live disable succeeds, navigation/player work and OFF persists after
restart. This qualifies those specific actual operations; it does not prove network enforcement,
full-group isolation or maintenance/forced-cleanup behavior. W02/W04 stay complete; full offline
workflow remains deferred. F11 remains OPEN, residual acceptance and final EN review pending.

## Cause still unknown; distinguish read failure from filter loss

The existing generic status-read stage cannot distinguish profiles, compiled policy ACL/hash,
CiTool inventory, or own rule/filter verification. Disabled-state reading imports NetSecurity,
reads the ledger/ACL and queries both own-rule stores; those paths pass in the disabled case.
Enabled-only checks remain candidates. Do not assert CiTool is the cause or that filtering is
inactive. Do not weaken guards, elevate ordinary startup automatically, or display cached
configuration as current verified enforcement.

The disabled operation retains the inert tag policy, compiled file and protected ledger, while
removing the own blocking rule. Therefore a new, ordinary-user diagnostic can test several
enabled-only reads NOW without repeating enable/restart/transcription. No rule shape can be
reverified while the rule is absent; the diagnostic records that fact rather than a false pass.

## Implemented and checked

Source7339f21 adds Read-EwPNativeFilter.ps1 and PL instructions. It verifies the exact normalized
0.26.7 reference hash, selects only15 enumerated read functions by AST, and substitutes a
CiTool wrapper accepting ONLY -lp -json. Each stage reports independently; numeric native exit/
operation codes and bounded exception types/HResults survive without raw error strings or
inventory. It refuses an elevated launch, changes no policy/rule/audit/trace, and saves only a
fresh user/SYSTEM-private output directory containing JSON and its one-member ZIP. No account,
path, policy ID, destination, credentials, audio or transcript is exported.

SelfTest exercises argument rejection, private-error projection and actual single-JSON ZIP.
Source/extracted SelfTests, independent AST selection/mutation-entrypoint checks, modified-reference
negative case, exact four-member packet/CRC/source/manifest checks PASS. Actual Windows readers
are PENDING. Linux PowerShell7.6.10 does not qualify Windows PowerShell5.1 permissions/ACL/API.

The source also replaces only EwP's pre-UAC MessageBox with a theme/language-matching modal:
owner-centered scrollable content, title-bar preference, keyboard/default Cancel, Continue.
System UAC is unchanged. Locked NuGet restore and cross-build with pinned SDK10.0.404 PASS,
0 warnings/errors. Windows visual review awaits the next actual installer; no new installer is
built before the reader cause is understood. No dependency/model/runtime pin or default changes.

Gate:1348passed/20skipped/2existing fork warnings; Ruff/324 formatted files/mypy127 PASS.
Integration19passed/4deselected after the sandbox denied one loopback-socket test and the
approved rerun passed. SDK download and NuGet restore likewise required approved network access;
the successful locked restore has no audit warning. Existing component-servicing obligations
remain; no fresh broad ML/vendor/advisory campaign or paid provider call is claimed.

## Delivery and next owner step

Workspace deliveries/ewp-f11-native-filter-read-v1/EwP-F11-native-filter-read-v1.zip,
13926B SHA256c6719c7bf64a73ce76239fee6c03e1b2fe5975023f0ff1f49f1f5c066ff7cced.
Four files: reader, frozen reference, CZYTAJ, SHA256SUMS. Source7339f215f9163c0a75995d2c306048cc0b3efa57.
Ordinary SAME-ACCOUNT terminal, leave filter OFF, new -SelfTest then reader without parameters.
No UAC/reinstall/restart/model/local-ASR/network trace repeat. EwP may stay closed or open.
Return ONLY emitted metadata ZIP to incoming/f11-native-filter-read-v1 plus terminal status.

Then review exact failing stage; correct reader/status semantics without weakening ownership or
ordinary-user startup. Cross-check the fix and include themed confirmation in a new immutable
installer. Subsequent targeted Windows enable/read/disable and maintenance tests follow actual
fix scope; current passes are retained. The final EN comparison must preserve all findings and
the original ordinary-read validation gap. ENv16 is intermediate and archived alone/local800b4f5; V1–V15,
145 dated advisory rows and prior packages remain immutable. No risk/final-policy approval,
PL/policy/attestations/release/push/Actions follows. Reviewed tooling methods/evidence retained
privately; disposable tooling removed after verification, public checked PS archive retained.
