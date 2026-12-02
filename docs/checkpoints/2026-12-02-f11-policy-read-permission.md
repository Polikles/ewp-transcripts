# F11 — ordinary CiTool inventory access denied; explicit verification candidate

2026-12-02. Supersedes the unknown-cause/read-only-next status in the0.26.7 feedback checkpoint.
The owner supplies a failed standalone probe SelfTest plus a completed ordinary read. Returned
one-JSON ZIP711B SHA25656c3bbadd5b5ba691f041a6a6633fb52176b18dc1d1c3bf060528f4a8de11a05,
CRC/member/standalone equality PASS. No raw inventory or additional private file requested.

Ledger/ACL, NetSecurity module, all profile guards and compiled-file ACL/hash read successfully.
Both own-rule stores read successfully with absent rule, matching disabled preference. Policy
inventory alone fails: CiTool exit AND parsed OperationResult=-2147024891 (0x80070005,
E_ACCESSDENIED), jsonRead=true. Retained ledger disabled/desired=false/policyIntent=true.
This identifies the ordinary inventory permission obstacle; it does not prove a missing/inactive
policy or qualify network denial. Rule shape was not exercised while absent. Later checks after
an enabled inventory failure were not reached in the earlier0.26.7 reader; new candidate tests
those first, without assuming them from this off-state result.

Standalone Read-EwPNativeFilter v1 SelfTest fails on actual Windows with generic -2146233087;
exact assertion remains unknown. Preserve that FAILED result and the Linux-only validation gap.
Do not repeat or reuse this disposable probe as a release gate. Its actual one-JSON read is
independently reviewed, not declared valid merely because a self-test passed. The working
Test-EwPNativeFilter wrapper plus embedded product controller test cover the new candidate.

## Correction and boundary

0.26.8 checks profiles, protected compiled file/hash and exact owned rule shape in BOTH stores
before querying policies. Only observed native E_ACCESSDENIED from fixed CiTool -lp/-json maps
to policy-check-required/desired=true/configured=false/managed=true with fixed stage/code.
All other errors/missing policy/rule/ACL/hash/profile failures still fail. No cached configuration
is advertised as current complete verification or traffic proof. Native parser, UI and metadata
helper enforce the partial state's bound fields, not just its name. CLI returns2 for this partial
state; the test wrapper distinguishes PASS_LOCAL_GUARDS_POLICY_UNVERIFIED from full configured.

Explicit Verify policy in Settings (or new --network-filter-verify) asks for read-only native
confirmation and same-account UAC. The existing peer/SID/pipe/extraction checks and fixed action
allowlists remain. Worker calls Assert-FilterAdministrator + Get-FilterStatus -RequirePolicy;
no rule/policy writer, repair or preference change. Cancellation preserves state. No auto-UAC on
startup/refresh; no service/scheduled task/ACL relaxation. An earlier full action result with UTC
is retained separately, and ordinary refresh does not reuse it as a new proof. Partial state
preserves the restart notice and offers normal toggle-off. The themed pre-UAC dialog from7339f21
is included. First candidate stays manual/default OFF; F11 residual risk remains unaccepted.

## Checks and resume

Real embedded PowerShell synthetic test now rejects missing rule, damaged compiled state,
non-permission failure and RequirePolicy denial; partial state never means configured=true.
Actual C# protocol tests bind all partial fields; arbitrary script/pipe input rejected. Seven
rendered PowerShell scripts parse and actual rendered SelfTest passes on portable PS7.6.10.
Windows APIs/PowerShell5.1 execution remain pending owner checks, not qualified by mocks.
Full gate1348PASS/20skips/2existing warnings; Ruff/324 formatted files/mypy127 PASS. Approved
rerun resolves sandbox socket/hatchling build restrictions and stale installed0.26.7 metadata;
new development metadata0.26.8 agrees with source. Eleven real Chromium GUI cases pass with
synthetic native replies: partial/full distinction, consent cancellation, no change on verify,
no cached-proof reuse, restart/disable/localization/busy and telemetry/durable-close dispatcher.
No external browser request or cloud call. Initial browser/socket/download/NuGet sandbox failures
are retained as environment failures; approved retries pass. Final bundle checks follow delivery.

No dependency/model pin changes. Pinned .NETSDK10.0.404/runtime10.0.15/WebViewSDK1.0.4370.26,
uv0.13.10 and stable ML family retain same-day component review from the0.26.7 checkpoint.
No new broad advisory scan/universal vendor-code assurance. Current local checks do not qualify
Windows packet enforcement, helper-process scope, actual new UAC/ACL/CLI/maintenance operations
or offline workflow. Prior integration19PASS/4deselected remains unchanged-area evidence.

Next build immutable0.26.8 from clean committed sources; verify complete bundles/source/PE/hash/
CRC and extracted wrapper. Owner instructions target ONLY new enabled-state/read-only-verify
and cancel/refresh/disable paths, initial embedded SelfTest, short GUI/player and update report.
No unchanged ASR/model/SetupOnly/deleted-output/offline/new trace repeats. Preserve existing
owner passes and still-pending relevant maintenance tests. Archive ENv17 ALONE, retain V1–V16/
145 dated advisory rows. No risk/final EN/policy approval, PL/privacy/attestations/release/push/
Actions/paid call. Evidence and delivery receipts will be linked after validation; temporary
methods/content-free results retained privately and disposable tools removed after checks.

## Delivery completed

Clean source cd04d4a947b6ae4b4633342e8ab89901f79a20e2; ENv17 archived ALONE/local4f1fb75.
[Evidence](2026-12-02-f11-policy-read-permission-evidence.json),
[delivery receipt](2026-12-02-f11-policy-permission-delivery.json).
Packet deliveries/ewp-native-filter-0.26.8/EwP-Windows-native-filter-0.26.8.zip in workspace,
136252358B SHA2564ae3a58ca2df690284f70bc1d347fe599d25d0fabc8e17b0a817242ae512a068.
Four members, CRC/manifest/Git-source; all249 Windows/244 Ubuntu members/hashes/source, native
and installer AMD64 GUI/version/original native filename, extracted wrapper SelfTest PASS.
Native65448061B; installer142332750B, +3584B vs0.26.7. No own runtime/model/new dependency pin.
First setup bundling fails with SDK file-access retry/manifest error; a later small write
confirms temporary EDQUOT. Freeing finished task browser/env and SDK archive permits successful
fresh-output build; both pre/post-retry source bundles are byte-identical. This supports a
quota-related build obstacle without reconstructing the SDK's unrecorded original inner error.
Failed artifacts not delivered. The bounded test server is stopped after exact task-env matching;
methods/content-free results retained privately and remaining disposable tools removed.
Owner follows ONLY new packet instructions; no unchanged ASR/probe/network capture repeat.
