# Internal cybersecurity and privacy review — EN v19

**Date:** 2026-12-03 UTC. **Status:** intermediate maintainer review; NOT final or owner-approved.
This is our own project review, not an independent auditor's assessment. Applicable-framework
mapping follows separately. Owner acceptance of EN still precedes corresponding PL and updated
EN/PL privacy policy; attestations/release preparation follow afterward. No push/Actions/publication.
Each report has its own local commit. The privacy policy remains a draft.

**Reviewed implementation:** Windows application 0.26.9, source
`c0ea13f937b8464be0f18570b9966bb716088676`, remains unchanged. The owner has now confirmed the
four UI steps and the scoped repair/uninstall series on Windows. The read-only maintenance kit
is source `2406bc9e392538507625de3057c31bd8117580dc`. No new installer, dependency/model update,
network capture or paid provider operation was performed for this follow-up. The filter remains
experimental, manually enabled and OFF by default, with a main-browser-only boundary. This
report is ready for owner review; successful maintenance does not itself approve residual risk,
change the default or prove whole-application network isolation.
All prior packages and [V1](2026-11-28-security-privacy-review-EN-v1.md),
[V2](2026-11-28-security-privacy-review-EN-v2.md), [V3](2026-11-28-security-privacy-review-EN-v3.md),
[native inventory](2026-11-28-native-component-inventory-EN.md),
[V4](2026-11-29-security-privacy-review-EN-v4.md) and
[V5](2026-12-01-security-privacy-review-EN-v5.md) and
[V6](2026-12-01-security-privacy-review-EN-v6.md) and
[V7](2026-12-01-security-privacy-review-EN-v7.md) and
[V8](2026-12-01-security-privacy-review-EN-v8.md) and
[V9](2026-12-01-security-privacy-review-EN-v9.md) and
[V10](2026-12-01-security-privacy-review-EN-v10.md) and
[V11](2026-12-01-security-privacy-review-EN-v11.md) and
[V12](2026-12-02-security-privacy-review-EN-v12.md) and
[V13](2026-12-02-security-privacy-review-EN-v13.md) and
[V14](2026-12-02-security-privacy-review-EN-v14.md) and
[V15](2026-12-02-security-privacy-review-EN-v15.md) and
[V16](2026-12-02-security-privacy-review-EN-v16.md) and
[V17](2026-12-02-security-privacy-review-EN-v17.md) and
[V18](2026-12-02-security-privacy-review-EN-v18.md) remain immutable.

## 1. Outcome and new evidence

### V19 — Windows UI, enabled-filter repair and uninstall pass

[Maintenance checkpoint](../../checkpoints/2026-12-03-f11-maintenance-review.md),
[reviewed aggregate evidence](../../checkpoints/2026-12-03-f11-maintenance-review-evidence.json),
[prior UI PASS](../../checkpoints/2026-12-02-f11-filter-ui-pass.md),
[maintenance kit and method](../../checkpoints/2026-12-02-f11-repair-uninstall-kit.md).

**Outcome:** the tested configuration, UI and ordinary repair/removal paths now pass on the
owner's workstation. There is no new functional defect in these returned results and no new
build or repeated test is proposed. F11 is a confirmed historical privacy finding with a tested,
limited mitigation; **residual acceptance remains OPEN**. The next step is owner review of this
EN report and its explicit boundaries, before PL, the updated privacy policy and release work.

| Current evidence | Result and limit |
|---|---|
| 0.26.9 UI instructions, steps 1–4 | Owner reports all PASS: themed applying/checking progress, concise ordinary/full statuses, restart and restored GUI interaction. The prior 0.26.9 setup report corroborates successful update/diagnostics. This is manual feedback, not instrumented proof of every theme, locale or failure path. |
| Maintenance SelfTest | Owner terminal reports PASS. The Windows-only private-file/locked-file assertions and actual atomic update/archive checks on that SelfTest path have now run successfully. Synthetic OS boundaries remain synthetic; this does not qualify every Windows reader or failure branch. |
| Start, 08:52:30 UTC | SESSION_READY; 2 checks pass for candidate identity and enabled-filter local state. Ordinary token, same-account private session; no full administrator inventory is inferred from this stage. |
| BeforeRepair, 08:56:28 UTC | PASS_BEFORE_REPAIR; 5 checks pass, including full administrator filter configuration, stable installation/filter identity and metadata baseline. |
| AfterRepair, 09:03:08 UTC | PASS_AFTER_REPAIR; 7 checks pass. The active runtime slot actually changed at the same 0.26.9 version, pinned native identity was verified, and the same owned filter GUID/compiled-policy hash and recorded model locations were preserved. All previously inventoried other policy IDs remain. |
| AfterUninstall, 09:06:56 UTC | PASS_AFTER_UNINSTALL; 5 checks pass: exact owned rule absent in PersistentStore and ActiveStore, owned policy absent from live CiTool inventory, known control artifacts and root/current-runtime application files absent, recorded data preserved. Previously inventoried other policy IDs remain; their contents and every unrelated firewall rule were not compared. |
| Model and work preservation | Both post-operation snapshots report 106 model files and 22 work files, missing=0, changed=0, workRefreshed=0. This verifies recorded presence/size, not content hashes, equal-size substitution or arbitrary external/custom work locations. Credential-store contents were never accessed or independently checked. |
| Repair report | 0.26.9, operation=repair, doctor ready=true with 11 pass entries; pinned models preserved, automatic diagnostics complete and installation ready. Synthetic stages asr_configured, alignment_pl, alignment_en and diarization complete. Installer preparation is online; these offline worker checks do not prove a full disconnected GUI workflow. |
| Uninstall report and manual ordering | Report records successful native-filter removal before program-file removal and the final application-removed marker. Owner confirms program files disappeared while the wizard remained open; its last file disappeared on close, leaving outputs and saved work. Final collector absence alone would not prove this ordering. The report also says an unrelated desktop shortcut was preserved; no assertion that all desktop shortcuts were removed is made. |

The returned metadata ZIP is 875 bytes, SHA256
`bb9a8729b53ff0236c06b97bcec26beb9e53aa5eb411cc356de4ed303bbc66b1`.
CRC, exact one-JSON membership, strict schema, four ordered stages, all 19 named checks,
monotonic UTC times and exact counters pass independent review. There is no failed attempt in
this submitted four-entry history; absence of other unsubmitted attempts is not established.
The repair report is 13,524 bytes, SHA256
`aaf8d3b36331040bba6ff7464206c708575787fe21a5e77508a280febaa8f111`;
the uninstall report is 1,604 bytes, SHA256
`0016cd52872f59009263801a12717c9aaf0588c5d4f573c44d27b0c5a0562ea1`.
Their operation/version/doctor/completion/order markers agree with the collector and owner
observations. Raw reports stay private; paths, account/installation identifiers and inventory
are not republished. PRIVATE-session.json was not requested or received.

**What changed between reviews:** V1 recorded the original application findings. V2–V3 applied
supported telemetry controls, transport/storage hardening, explicit provider policy and assessed
third-party updates; all F01–F09 and all 145 advisory rows remain below. V3 introduced F10 offline-readiness checks; V4–V7 incorporated the
Windows startup/self-test/save fixes and evidence and identified F11 native-egress limitations. V8–V11 progressively attributed runtime-update and account-profile/image traffic;
V12 rejected InPrivate; V13 measured partial AppId coverage; V14–V15 evaluated finite main-only
suppression and the inconclusive existing denial log. V16–V18 integrated the manual filter,
corrected ordinary inventory permissions, retained cancellation semantics and refined UI.
V19 adds actual 0.26.9 UI and enabled-filter maintenance qualification. Earlier failures and
unknown causes stay recorded; later successes do not retroactively turn earlier tests into passes.

**Scope explicitly excluded by the owner:** no current update or rollback/pre-filter-version
trial. The FIRST PUBLIC RELEASE becomes the reference for future transition/rollback scenarios.
Existing cleanup safeguards and negative code tests remain; excluded Windows branches are not
claimed qualified and are not reinstated as a new pre-release gate. No forced interruption,
full offline campaign or unchanged ASR/model/trace repeat is requested.

**Residual boundary and recommendation:** retain the experimental toggle and manual/OFF default
for the first release proposal. The tested AppId selector covers the main browser, not the five
measured untagged children, Python/cloud clients or OS brokers. It is computer-scoped across
matching EwP copies, requires explicit same-account UAC for changes/full verification and a
restart for newly applied tags. The earlier finite reduction observation is retained, but this
maintenance series adds no direct WFP-denial or all-egress proof. Evergreen/vendor updates can
change behavior; component/advisory/compatibility and selector/lifecycle checks remain recurring
maintenance costs. A dedicated runtime is only a fallback proposal with a larger download and
project-owned servicing obligations, not a component shipped or tested by this series.

The owner must explicitly decide whether to accept these documented remaining limits for the
first release. Successful GUI/repair/uninstall checks are not that decision. No separate ML-risk
approval is introduced: model/library behavior remains within the already agreed third-party
software/vendor trust boundary. No PL/final policy, attestations, push or Actions starts here.

### Historical V18 — 0.26.8 configuration paths pass; concise UI/progress candidate

The following dated V18 and older observations retain their original scope. Their pending and
next-action wording describes those earlier reviews; current V19 evidence and section 9 govern
what remains to do. In particular, UI/repair/uninstall are now completed in the tested scope.

[Checkpoint](../../checkpoints/2026-12-02-f11-filter-ui-feedback.md),
[actual Windows feedback](../../checkpoints/2026-12-02-f11-filter-ui-feedback-evidence.json),
[immutable0.26.9 delivery](../../checkpoints/2026-12-02-f11-filter-ui-delivery.json).

| Actual0.26.8 owner evidence | Result and explicit limit |
|---|---|
| Update | Owner reports success.13524-byte setup report SHA256`42dd9b791b9015aec19a6b9c3e08105dc07ec8629dbb0a13df153125bda0e224`; preserved models/completed diagnostics markers. No new download/ASR test requested. |
| Initial ordinary status and embedded product SelfTest | PASS_CONFIGURATION_ONLY, disabled/managed=true/desired=false; embedded synthetic-self-test exit0/code0.580-byte ZIP SHA256`5bdd2a23ef847276ae0fbd4d88878ab18ad6f9ef4894a6131b68a4275e531949`. Standalone JSON equals this initial record. Wrapper SelfTest PASS is also reported in the owner's terminal output. |
| Enable/restart/ordinary read | Owner observes configured/restart instruction, then limited ordinary state.591-byte ZIP SHA256`5224cd386b30ba5733ec788e47674bfd0ebcd5696e4bd19066a9de777e901038`: PASS_LOCAL_GUARDS_POLICY_UNVERIFIED, policy-check-required/desired=true/configured=false/managed=true, policy-inventory/-2147024891, CLI exit2. The exact local guard path now completes instead of a generic verification failure. Active-policy inventory remains unreadable by the ordinary token. |
| Full administrator verification | Owner observes the successful configured message in GUI. This is OWNER-OBSERVED success; the later enabled ZIP's last action is a subsequently CANCELLED verify, not the earlier full result. Do not invent a separate successful full-verification JSON snapshot. |
| Later cancelled verification | Owner cancellation message preserves setting; the metadata retains cancelled action separately while live ordinary configuration remains desired=true. Cancellation's result fields are not the current preference. |
| Live disable | PASS_CONFIGURATION_ONLY, disabled/desired=false/managed=true, last action disable succeeds/code0.526-byte ZIP SHA256`9429098e138f79aed34a7ddc55d9325790c956cfc2c232b5c88cff2290766ae5`. No fresh playback/ASR or disabled-restart observation is inferred from silence; previous actual0.26.7 evidence remains prior evidence. |

All three one-JSON archives pass independent member/CRC/SHA/schema/value checks. This series
qualifies those actual configuration paths, including the Windows embedded synthetic test.
It does not measure packet denial or qualify untagged children/OS brokers, active-filter
upgrade/repair/removal/rollback or a complete disconnected workflow. F11 remains **OPEN**.
The earlier one-off probe's unclassified SelfTest failure remains preserved in V17, not
converted into a pass by a different test succeeding.

**Owner-requested UI refinement in0.26.9:** ordinary partial status becomes “Filter is enabled
in settings. Verification requires administrator permission.” / “Filtr jest włączony w
ustawieniach. Weryfikacja wymaga uprawnień administratora.” Full configured status becomes
“Filter is enabled.” / “Filtr jest włączony.” The owner's typo is corrected. The native result
fields, partial/full checks, static scope description, guides and diagnostic detail remain;
brief text is not a new whole-application enforcement claim. Restart-required, error and
cancellation states remain distinct.

The confirmation surface also supplies themed owner-centered indeterminate progress after
explicit permission is accepted (or immediately for an already elevated explicit action).
Apply/disable says “Applying changes, please wait…”; read-only verification says “Checking the
filter, please wait…”, with corresponding PL. Owner input is disabled while pending and
restored/focused in the handler's finally disposal after success/failure. The progress window
cannot be dismissed to falsely imply the operation was cancelled. UAC cancellation returns
before the authorized callback and preserves preference. This improves visibility at the cost
of temporarily blocking GUI interaction while the existing bounded operation runs; no new
system permission/action/timeout, API, service, policy/rule writer or scope relaxation.
Normal startup/refresh remains ordinary-user. Actual new WPF/callback rendering is PENDING.

**0.26.9 delivery:** four-member ZIP136252741B,
SHA256`c08e548b1ad6e3f172808a08bbe7aaba1c55b79defdfe29d4b7e272315ac5be5`.
Installer142333774B,1024B above0.26.8; no second browser runtime, model or dependency pin change.
Source/manifest/CRC/native and installer AMD64 GUI/version/original native filename checks pass;
249 Windows/244 Ubuntu members verified. Extracted wrapper SelfTest passes locally. This is a
local candidate for a brief visual check, not a new full test campaign or owner risk approval.

### V17 — policy inventory returns access denied; scoped correction and candidate0.26.8

[Checkpoint](../../checkpoints/2026-12-02-f11-policy-read-permission.md),
[actual read evidence](../../checkpoints/2026-12-02-f11-policy-read-permission-evidence.json),
[immutable delivery receipt](../../checkpoints/2026-12-02-f11-policy-permission-delivery.json).

The owner ordinary read completes and produces one metadata JSON. The711-byte ZIP has
SHA256`56c3bbadd5b5ba691f041a6a6633fb52176b18dc1d1c3bf060528f4a8de11a05`; CRC/exact
member/standalone equality and seven stage records are independently checked.

| Actual ordinary read while filter OFF | Evidence and limit |
|---|---|
| Ledger and module | Read successfully; retained protected ledger is disabled/desired=false, policyIntent=true. |
| Profiles and compiled policy | Profile guards and protected compiled-file ACL/hash checks pass. This does not read active-policy enforcement. |
| Policy inventory | ONLY failed stage. CiTool native exit AND parsed JSON OperationResult=-2147024891, `0x80070005` (E_ACCESSDENIED); jsonRead=true. Earlier generic status-read had hidden this native code. |
| Own rule stores | PersistentStore and ActiveStore reads pass, both report absent rule. This matches the disabled preference; full enabled-rule shape is not measured by this off-state sample. |

**Conclusion:** the ordinary policy-inventory path is denied access on this Windows machine.
The retained compiled policy is readable; the result does not establish a missing/inactive
policy or actual packet denial. V16's CiTool-permission hypothesis is now supported by direct
native/operation codes, not inferred merely from elevated-versus-ordinary UI behavior. Earlier
rule/filter checks after the failing enabled inventory call were not reached; do not assume
their success from an absent-rule query.0.26.8 checks those guards before the inventory call.

**Diagnostic validation gap preserved.** The standalone Read-EwPNativeFilter v1 SelfTest actually
fails with generic -2146233087. Its exact failed assertion is unknown; Linux-only tests did not
qualify this Windows path. This failure is NOT relabelled PASS or silently attributed to the
application's separate CiTool error. The actual metadata read is independently schema/value/
CRC/hash-reviewed. The one-off historical probe is no longer an active release gate; no repeat
is requested. Current tests use the separate Test-EwPNativeFilter wrapper and embedded product
controller SelfTest. Their local checks are not a claim that the historical SelfTest was fixed.

**Correction in0.26.8.** Normal startup/refresh checks protected ledger, profiles, compiled policy
and exact owned rule shape in BOTH stores first. Only the exact native E_ACCESSDENIED for fixed
CiTool `-lp -json` maps to `policy-check-required`, desired=true/configured=false/managed=true,
fixed stage and code. Native parser, UI and metadata helper bind these fields. Other inventory
errors, missing/inactive policy, bad profiles, damaged/foreign files and absent/malformed rules
still fail; ownership, active-policy IsEnforced checks and remote ranges are not relaxed.

Settings offers explicit **Verify policy with administrator permission**, with themed native
read-only confirmation and existing same-account UAC/pipe/peer/extraction controls. This new
fixed worker action calls the strict administrator/read path, not rule/policy writers. It cannot
downgrade a denied full check into success. Cancellation preserves preference. Ordinary startup
and refresh never auto-elevate; later refresh does not reuse an earlier privileged success as
new proof. Last-action metadata includes UTC separately. No service, scheduled task, global
firewall/profile/ACL change or cached-success fallback is introduced. Emergency disable and
owned cleanup keep their previous fixed actions. The pre-UAC themed confirmation prepared after
V16 is included; system UAC remains OS-owned.

**Explicit tradeoffs:** ordinary checks can inspect the blocking rule and local safeguards but
cannot confirm active-policy inventory on this machine. A complete configuration read therefore
costs optional same-account UAC. Even that configuration result is point-in-time and is not a
traffic/enforcement verdict. The main-only/computer-wide selector, untagged children, OS brokers,
Python/cloud transport, Evergreen compatibility and maintenance/cleanup costs are unchanged.
The owner has not accepted those residual F11 limits or default-on adoption.

**Delivery:** `EwP-Windows-native-filter-0.26.8.zip`,136252358B,
SHA256`4ae3a58ca2df690284f70bc1d347fe599d25d0fabc8e17b0a817242ae512a068`.
The installer is142332750B (3584B above0.26.7); no separate browser runtime or model payload added.
Four packet members, all manifest/CRC/Git-source checks,249 Windows/244 Ubuntu members and native/
installer AMD64 GUI/version/original native filename checks pass. Source/extracted wrapper
SelfTest passes locally; actual0.26.8 Windows behavior remains PENDING. No final risk approval.

### V16 — elevated configuration succeeds; ordinary enabled-state read is unconfirmed

[Checkpoint](../../checkpoints/2026-12-02-f11-native-filter-feedback.md),
[content-free evidence](../../checkpoints/2026-12-02-f11-native-filter-feedback-evidence.json),
[read-only diagnostic delivery](../../checkpoints/2026-12-02-f11-native-filter-read-delivery.json).
Three independently CRC/member/hash-checked one-JSON archives preserve the distinction between
an earlier elevated action and a later ordinary live read. The separate JSON equals **initial**.
The following table concerns settings and owner observations, **not packet enforcement**.

| Actual owner step | Returned evidence and meaning |
|---|---|
| Update to0.26.7 | Owner reports success.13521-byte setup report SHA256`8d42330f8eceac208b095a1f8c704f7b34babd7de2a3320c64c27432096b36bc`; preserved pinned models and completed automatic diagnostics recorded. No model redownload is needed. |
| Initial ordinary read plus embedded SelfTest | PASS_CONFIGURATION_ONLY; disabled/desired=false, SelfTest stage synthetic-self-test/code0.529-byte ZIP SHA256`c6868581650c314b27af9fd80cb5aa10ea19a1548405a31f3a1c3de30f34bfb6`. Owner known-telemetry checks also remain disabled. |
| Cancel UAC after EwP's confirmation | Actual cancellation message preserves the preceding OFF preference. This tests that cancellation path; it is not every IPC/elevation failure mode. |
| Retry enable with same-account consent | GUI action reports configured=true/desired=true/code0 and requests save/restart. Elevated enable reaches its compiled-policy and disabled/enabled rule verification/commit success path. |
| Restart and ordinary enabled read | UNCONFIRMED_CONFIGURATION, status=unavailable/stage=status-read/code=-2146233087, desired=true/configured=false. Separate lastGuiAction retains the preceding successful enable result.536-byte ZIP SHA256`332fda0d2205a1dc0bc4a9fd5ac48317692332bb399eae7bf44fea16aa03ff5c`. The failure is in **reading/verifying**; it does not prove that the configured block was removed or inactive. |
| Workflow while status is unconfirmed | Owner opens a prior transcript and plays audio; a new local transcription completes. Positive compatibility evidence for those operations, without an assertion of active network blocking. |
| Live disable and ordinary read | PASS_CONFIGURATION_ONLY, disabled/desired=false; lastGuiAction disable succeeds/code0.505-byte ZIP SHA256`cbd65611e060c8fc88a3f17fb94938b840ca05c5607ea46dc3ff254d909620e7`. GUI navigation/player work; OFF persists after restart. |

**Functional defect versus privacy boundary.** Ordinary status verification is a functional
validation/UI defect. Automatic vendor identity traffic remains the independent F11 privacy
finding; a successful ASR/player run cannot close it. Conversely, an unreadable status is not
proof of a new leak or of filter loss. No network capture was performed in this series.

The coarse status-read failure cannot identify the failed check. Disabled reads already cover
ledger/ACL, module import and absent own-rule queries. Enabled-only profile guards, compiled
policy ACL/hash, CiTool inventory/active-policy check and full own-rule/filter guards remain
candidates. In particular **CiTool permission failure is a hypothesis, not a finding**.

The next bounded diagnostic leaves the filter **OFF**. Disable intentionally retains the inert
tag policy/compiled file/protected ledger while removing the outbound block, so ordinary access
to those retained artifacts and the policy inventory can still be tested. A missing rule means
its shape cannot be reverified in that state; this limitation is recorded explicitly. Do not
repeat enable/restart/local ASR merely to collect the same coarse failure.

The read-only kit selects exactly15 functions from the hash-pinned0.26.7 source by AST, never
executes the complete reference, and replaces the generic CiTool launcher with one accepting
only `-lp -json`. Independent stages export only fixed categories/booleans/field names and
bounded numeric error chains/native exit/operation codes. No raw inventory, exception text,
identity, destination, policy ID, path, headers, credentials, audio or transcript is exported.
No rule/policy/audit/trace is changed; only a fresh private user output directory is written.
It requires an ordinary same-account Windows PowerShell5.1 token, not automatic elevation.

**Explicit tradeoffs.** The filter remains a computer-scoped main-browser candidate. Children,
Python/cloud transport and OS brokers remain outside its selector; no whole-group/zero-egress
claim is added. Retaining an inert tag policy when disabled permits safe ordinary recovery
and subsequent enable, but leaves owned machine configuration until supported removal. The
ordinary-reader defect must be fixed without weakening ownership/hash/rule guards, silently
using cached success as live proof, or elevating normal application startup. UAC is accepted for
explicit filter changes, not for launching every normal application session. Maintenance,
forced cleanup, upgrade/repair/uninstall/rollback and future Evergreen compatibility remain
part of the integration cost and need their relevant actual Windows checks.

The owner also requests visual consistency. Source now uses a theme/language-matching EwP
confirmation with centered owner, title-bar preference and keyboard/default Cancel before UAC.
System UAC is unchanged. The change cross-compiles but is not yet a delivered or visually
qualified Windows build. No new installer is prepared until the failing read is identified.
F11 stays **OPEN**; these results are not risk acceptance or final EN/privacy approval.

### V15 — existing WFP log query completes with no matching recorded denial

The owner ran the unchanged read-only WFP-log v1 helper as same-account administrator against
the original completed main-filter v4 run. The earlier non-admin preflight stop is explained
by the owner and is not a filtering failure. No new activation, audit/firewall change, capture,
application build or raw upload was required. Source remains
`e6fb40fe0b0fc1fd8831d583135671338b5bcdb8`.

Returned ZIP382bytes, SHA256
`2930fd5438c0c31c3de24f6f4c6d7e53f4215ecf96a0fdf347ee5af4f45cb19f`, passes CRC and has exactly
one member, wfp-log-summary.json, identical to the separate supplied JSON. Status is
**NO_MATCHING_RECORDED_DENIALS**. The query window is74.9seconds, consistent with the earlier
74.86-second trace, and the helper rechecks13 trace events. readErrors/scopeErrors are0;
denials/ownRuleDenials/ownRuleNonLoopbackTcp443 are0. rawIncluded/policyChanged/newCapture and
wholeApplicationIsolation are false.

This completes the reported Windows preflight/original-trace identity and time checks,
Security query and metadata-export path without a reported read or scope error. It does
**not** exercise positive Security-record parsing or establish actual FilterOrigin availability:
originUnavailable=0 has an empty denominator because there are no matching records.
Historical audit settings and record retention are not provided. We cannot determine whether
logging was disabled, records were lost, or no matching denial was logged. In particular,
this is neither a direct own-rule denial nor evidence that no connection was blocked or
attempted. The filter's causal effect remains unproved by a kernel decision record.

[Microsoft's FilterOrigin documentation](https://learn.microsoft.com/en-us/windows/security/operating-system-security/network-security/windows-firewall/filter-origin-documentation),
rechecked2026-12-02, describes rule-origin fields and the prerequisite audit configuration.
Its enablement examples were not executed. This neutral log result does not erase the V14
finite reduction or the owner's GUI/player PASS; both remain separate evidence with the
same main-only coverage and servicing limits. F11 remains OPEN. No production adoption,
whole-group isolation or owner residual-risk acceptance is inferred.

[Review checkpoint](../../checkpoints/2026-12-02-f11-wfp-log-review.md) and
[content-free evidence](../../checkpoints/2026-12-02-f11-wfp-log-review-evidence.json) record the
input and interpretation. Do not repeat the unchanged read-only query or main-filter/tag/model/
reinstall/offline tests, request raw Security logs, or silently enable broader logging. Next
prepare the lifecycle/cost/compatibility assessment for the measured main-only candidate.
If direct kernel-denial evidence is needed for adoption, first design a bounded collection
with explicit coverage/privacy/cleanup costs; no such active collection is authorized here.

The retained V14–V1 sections describe their dated evidence. V15 is the current state.

### V14 — narrow main-browser filter completes; observed network reduction, denial proof pending

The owner-authorized main-only candidate now completes on Windows. The owner separately
confirms that workflow/settings navigation and local audio playback/seeking worked normally.
This qualifies those observed GUI/player operations, not every cloud/queue/servicing/lifecycle
path. No installed application/default, model, SDK or runtime was changed for this test.

Input metadata ZIP2067bytes, SHA256
`8b24c04e1ea82b8c23ef95753203d79100149fc6045cedb3e1ca291032e170fe`;
CRC/exact four JSON members and independent rule/tag/cleanup classification pass. Native
runtime158.0.4370.45 is shared with the unrelated ordinary control. Target found in7.42seconds.
Three guard snapshots (disabled, enabled PersistentStore, enabled ActiveStore) each pass all18
conditions: own identity/group, Local source, expected enabled state, outbound block, all
profiles, fresh tag, exact application/port/address filters and loopback-excluding ranges.
Package is actually **null** in all three snapshots; the documented unset-selector correction
is therefore qualified for this v4 Windows presentation. V3's exact raw value was not recorded.

The main browser has the expected non-disabled marker/flags0x41. Five measured target children
and control main+five children remain untagged; all12 reads succeed. Original whole-group
coverage remains PARTIAL. The actual boundary is the marked main browser, not all WebView2,
Python/cloud transport, Windows brokers/DNS or every future descendant.

| Observation | Earlier unfiltered native capture (V10/V11) | Current narrow filter v4 |
|---|---|---|
| Known profile/image request handles |4 |4: two image, two profile |
| HTTP response records |4, all401, confirmed in V11 raw review |0 selected response events |
| Established external main TCP samples |120 repeated rows in67 rounds; not120 connections |0 in24 finite rounds |
| Observation duration |121.89seconds |74.86seconds ETW, approximately60seconds TCP sampling |
| Startup trace gap |2.098seconds |1.7116seconds |
| Runtime |158.0.4370.45 |158.0.4370.45 |

This comparison is **consistent with suppression**, not a randomized paired A/B experiment or
an independent kernel-denial verdict. Sampling can miss short connections; other timings and
background conditions differ. Four request-handle creations are not four requests proved sent.
[Microsoft's WinINet lifecycle](https://learn.microsoft.com/en-us/windows/win32/wininet/http-sessions)
separates HttpOpenRequest handle creation from actual HttpSendRequest transmission.

An already supplied private327680-byte metadata ETL (SHA256
`d7a2f1d827088c9d3c79789063250d8587d9beecf523b7da2ce506b1072df343`) is locally cross-checked
without networking: exactly13 WinINet events/one PID, four root-handle101, four connect-handle103,
four request-handle104 and one DNS-stop305. Matching full manifest and earlier registered Windows
schemas decode all13 complete payloads. Four roots classify as OneAuth; handle correlation gives
the two fixed known image/profile routes. All13 events span0.027025seconds within the longer
capture. No203 response, no headers/body event;305 is a DNS completion with address-list data,
not an error event. No DNS address/account/header/handle/PID/path is exported. A DNS result
may come from cache or the OS resolver; it does not prove DNS egress or its absence.

The13-event count matches the Windows summary. Read/scope/socket errors and event/buffer loss
are all0; circular-cap flag false. Error-code dictionary is empty because these events provide
no recorded failure code, not because a connection was proved successful. No packet/WFP decision
was collected. Both own rule/policy absence and normal trace STOP are confirmed. Forced exit,
power loss/watchdog branches and other Windows versions remain unqualified.

**Current result:** promising bounded hardening candidate, with owner-observed GUI/player parity
and no established external main TCP/HTTP response seen. The vendor still constructs the known
request objects. F11 remains OPEN: no zero-egress claim, no full-group coverage, no final residual
acceptance or production-policy approval. Do not equate rule installation or zero sampled sockets
with proved denial, and do not infer that the old automatic account-data exchange never occurred.

### Diagnostic failures and corrections retained in V14

- Main-filter v1 stopped before rule creation: PowerShell converted literal null to an empty
  File.Replace backup path. True NullString plus own-temp cleanup preserves atomic writes.
  New actual create/repeated-update/failed-commit/Windows-lock tests close a lifecycle-mock gap;
  owner v2 onward confirms those temporary-file tests pass.
- V2 prepared the ledger, then stopped with a generic exception. Exact condition remains
  unknown because dynamic source location/reason was discarded. Normal own-rule/policy absence
  was confirmed; do not reconstruct an unrecorded enabled lifecycle.
- V3 requests ActiveStore source tracing as documented, keeps Local ownership strict and adds
  bounded per-condition snapshots. This corrected a query-contract gap, but is not proved to
  have caused v2. V3 creates/reads the disabled rule; only packageAny fails,17other checks pass.
  No enable attempt. V4 accepts a PRESENT null/exact-empty/Any package selector, rejects missing/
  assigned/unknown/whitespace/array/object forms and still requires the tag. Current v4 records
  null and passes. The created rule command is unchanged; raw v3 Package is still unknown.

All failed deliveries/checkpoints and insufficient-test-coverage limits remain available; later
success does not erase them. The diagnostic changes do not modify product application code.

The retained sections below describe their original review state; V15 above is the current state.

### Retained V13 — actual AppId marker scope, not network enforcement

Owner selected finer filtering/AppId before a separately maintained runtime. Readiness generation
succeeded, then three diagnostic-package defects were corrected: missing required Signer.Name
(v1 compilation), wrong retained-payload versus desktop-root process path (v2 discovery), and
null process access during normal startup (v3 polling). These were instrumentation failures,
not evidence that AppId was ineffective. Their prior SelfTest coverage was insufficient; fixes
add required-field/installed-schema checks, actual installer launch-contract comparison and
simulated no-host/no-browser/delayed/ambiguous/stale/query-failure polling. Old artifacts remain.

The returned v4 two-JSON ZIP is950 bytes, SHA256
`0f642133832f4de7aedcf307ad165cf5ffbdb36537da6cdaecfdcef85c683ac9`.
CRC, bounded schema and independent classification pass. Native runtime158.0.4370.45 is shared
by target and unrelated ordinary WPF control; actual root discovery takes6.47 seconds.

| Measured role | Count | Own trial marker present | Read errors |
|---|---:|---:|---:|
| EwP main browser |1 |1, expected string value, not disabled, flags65 (0x41) |0 |
| Direct EwP browser children |5 |0 |0 |
| Unrelated control main browser |1 |0 |0 |
| Direct control browser children |5 |0 |0 |

This is a successful diagnostic with **PARTIAL_TARGET_TAG_COVERAGE**, not an isolation PASS.
Tag-only compilation/update/list and guarded removal with absence confirmation succeed on
reported Windows. All12 own-marker reads return READ/error0. No new HTTP/socket capture,
header/key inspection, audio/transcript transmission test or actual firewall-denial proof.
No unknown token attributes, PID/SID/path or source XML enter the metadata ZIP. Earlier
WinINet evidence still identifies the main browser as the source of the four observed account
profile/image exchanges; this tag test does not repeat those exchanges' attribution or headers.

The observed0x41 includes bit0x1, consistent with the non-inheritable attribute flag used in
[Chromium's NT attribute implementation](https://chromium.googlesource.com/chromium/src/+/refs/tags/145.0.7632.1/base/win/access_token.cc).
This supports a non-inheritance explanation; it is not proof of the exact vendor/kernel
child-token creation path. Other bits are not interpreted as proof of Firewall matching.
The parent-context selector cannot be broadened to all shared WebViews without losing scope.
No supported recursive inheritance switch was established by the current official tag-policy
references. Do not copy/mutate OS security-token attributes, weaken sandboxing or tag the shared
runtime globally as a workaround. A token marker alone does not establish a network decision.

**Owner decision after this result:** first prepare a narrowly scoped filtering experiment for
this marked main browser, before considering the dedicated-runtime fallback. This explicitly
changes the next experiment's scope; it does not turn partial group coverage into full coverage
or accept F11 residual risk. Untagged children and OS/broker networking remain outside that
candidate's boundary. The experiment must preserve loopback/UI and unrelated WebViews, install
its own rule before browser creation, bind it to a fresh trial key, verify and remove only its
owned artifacts, and report finite/negative observations honestly. Dedicated-runtime size and
independent security servicing remain explicit fallback costs, not a production commitment.

### Retained V12 — InPrivate experiment

**Earlier result:** owner-authorized supported-hardening research tested ordinary versus InPrivate
WebView2 profiles on the owner's Windows machine. **InPrivate did not prevent the identified
Microsoft account profile/image requests and did not retain the synthetic browser-storage
marker after restart.** It is rejected as a mitigation meeting the owner's requirement to
preserve functionality. No production profile/default or app change is made from this result.

The returned metadata ZIP has nine expected JSON members, valid CRC,8217 bytes, SHA256
`d4a66c844ad700aa93739fb7ccd730e2c05bbfd9ebe1eeb89e0b4a55f581ca10`.
The independently verified sequence is A1 regular, B1 InPrivate, B2 InPrivate, A2 regular:

| Run | Effective InPrivate | Observation seconds | Profile/image request events |401 response events | Storage marker before → after |
|---|---|---|---|---|---|
| A1 | false |35.08 |0 |0 | absent → regular-marker |
| B1 | true |35.39 |4: two image, two profile |4 | absent → private-marker |
| B2 | true |35.07 |4: two image, two profile |4 | absent → private-marker |
| A2 | false |35.41 |4: two image, two profile |4 | regular-marker → regular-marker |

All four use the same reported runtime158.0.4370.45, explicit SSO-off, ready synthetic pages,
working storage within each session, source PID+event-ID filters, normal trace STOP and zero
reported scope/read/socket/loss counters. Retained provider/PID/time/ID and exported
counts agree.51 metadata events total; startup gaps0.6531–0.6887s. Network presence in BOTH
InPrivate runs defeats a guarantee of suppression. A1 is empty, so this is **not** a controlled
estimate of rate reduction, proof that regular mode is silent, or evidence that InPrivate
causes more traffic. Startup gaps and finite samples still limit negative observations.

Both private runs lack the preceding marker; A2 retains A1's regular marker. Current app
preferences/layouts and part of edit recovery use browser storage. There is no reason to build
a persistence adapter for this failed network candidate. A later materially different, effective
candidate could reopen that design only with relevant real-app validation.

Earlier V11 remains evidence of four native profile/image GETs with populated opaque Bearer
and CID routing headers, all401, locally correlated to OneAuth-labelled roots. New probe
intentionally requests no header/UsageLog events and provides NO new evidence about header
values, credentials/account origin or exact vendor caller. These captures do not establish
an audio/transcript upload, retention behavior or comprehensive absence of egress. The prior
5592-byte updater JSON is a separate flow; its unlogged body remains unknown.

**F11 remains CONFIRMED historical native account-data exchange; a production blocking mitigation has not
been demonstrated and residual acceptance remains OPEN.** Supported InPrivate has now been
measured and rejected, rather than left as a theoretical next step. No repeat of this probe,
raw upload, reinstall/model/disconnection test is requested. Further isolation/interface or
vendor-remedy research would be a different scope, not an already qualified simple fix.

W02's complete0.26.6 Windows synthetic self-test and W04's owner-confirmed save-close after
clearing outputs remain complete. No new application/model/runtime change or repeated test is
needed. No final owner approval, privacy-policy finalization, PL, attestations or publication.

The owner reports a successful update to0.26.5, but did not save its setup report. This does
not warrant reinstalling or redownloading models. It also supplies no new independent evidence
for the update's language/model diagnostic stages. The installed native probe returns PASS.
The owner subsequently explicitly confirmed the deleted-output save-close scenario after update;
this closes W04 for the reported Windows case, retaining its earlier failed state and corrections.

The0.26.5 wizard self-test advanced past the previous cached-model assertion and failed in the
synthetic same-user broker startup: `Elevated bootstrap exited before authentication`. Source
inspection found that test mode launches without UAC but creates an administrator-owned
CommonProgramFiles extraction directory with an Administrators/SYSTEM-only ACL. That fixture
requires rights it intentionally does not request. The old report contains no actual token/
bootstrap error, so the precise underlying OS exception was not captured. The corrected0.26.6
fixture uses private current-user temporary extraction, checks its ACL inside the authenticated
worker and reports bounded failure-stage/type/exit metadata. Production elevated extraction and
kernel peer-PID/SID authentication remain protected. The returned0.26.6 native self-test now
passes on Windows, including actual worker authentication and private extraction ACL assertions.
The same-user test path does not request or qualify a genuine UAC transition.

The previous180-second observation **CONFIRMS public HTTPS belongs to EwP's embedded WebView2**.
The native host reports the browser PID; the sampled process tree links that browser to EwP and
its network child to that browser. Birth times precede the observation. Installed Office, uncertain
Outlook/Teams activity and a Slack notification do not explain away this process attribution.
At that earlier review, purpose and payload were UNKNOWN. The new raw evidence below
identifies the API/host, profile/image routes,401 status and account-header presence; exact
vendor caller, credential origin/validity and retention remain unknown. Neither
run proves transcript/audio transmission or no disclosure. F11 remains OPEN. Known telemetry settings being disabled does not provide
a runtime-wide network boundary. Current V14 adds the bounded main-filter observation above; production adoption and owner risk acceptance are not implied.

## 2. Scope and review history

| Review / state | Scope, findings and action |
|---|---|
| V1 /673dc25 | First code-grounded F01–F09 inventory: media/state/secrets/logs, HTTP/cloud, dependencies and VM credentials. Own review, not external assurance. |
| V2 /94c3c0c | Default-off supported telemetry, bounded/no-redirect HTTP, literal dynamic UI labels, private state, explicit cloud data/provider policy;145 per-ID applicability rows. |
| V3 /bd7e7d0 | Coordinated support-library updates, stable ML/model constraints, cache-only adapters, F10 language-data guard and explicit preparation/synthetic offline orchestration;1315 tests. Frozen per-ID comparison in Appendix A. |
| Native annex /4815b6d | Native/runtime relevance and opt-outs;0.26.3 packet,1322 tests per Python3.12.13/3.12.16 and19 integration. Cross-build was not Windows execution. |
| V4 /500ca2c | Actual0.26.3 native/synthetic GPU/store passes, GUI/self-test failures;0.26.4 W01–W03 corrections and1324 local tests/19 integration/browser checks. |
| V5 /e652c81 | Actual0.26.4 update/Settings/real large-v2/close-reopen; cached-model fixture error; old180s WebView2 sockets without exported instance attribution; W04 deleted-state fix;0.26.5 packet,1328 tests/19 integration/17 packaged browser groups. |
| V6 | Owner0.26.5 update and native probe PASS; new180s process-attributed public WebView2 traffic; later self-test failure before broker authentication;0.26.6 unprivileged fixture/diagnostics correction. Windows corrected self-test remains pending. |
| V7 | Owner returned0.26.6 SetupOnly: complete native WPF synthetic self-test PASS, exit0,50 named groups; actual same-user broker/private extraction ACL assertions pass. No code/build/model/network change; previous limits retained. |
| V8 | Owner confirms W04 save-close after clearing outputs; diagnostic kit source859ef40,1344 tests/16 new privacy cases, parser/actual ZIP-block raw exclusion PASS; actual Windows startup-idle-close trace collected. NetLog edge.microsoft.com POST/200/declared JSON435-byte response; second browser-main TCP endpoint unresolved. Existing raw log requested privately, not read yet. |
| V9 | Existing raw Default NetLog received privately; exact prior-summary match; endpoint/CUP-like query names and11-source/203-event dependency graph strongly attribute a component-update check.5592 outbound JSON body bytes, no recorded application body buffers. Second browser-main destination absent textually from full parsed log; native scoped tracing scenario documented, not implemented/run. |

| V10 | Native kit9ecf06b portable scope/privacy/compile checks and returned Windows capture success;121.89s,267 owned events, WinINet/Substrate identified and prior main-browser address reproduced. No lost events/read errors, normal stop. Precise native route/status/headers/caller unknown; existing private ETL requested, not yet supplied/read. |

| V11 | Owner supplies existing private ETL.267 target events/time/PID match;48 full payload records cross-checked. Four OneAuth-labelled profile/image GETs have populated Bearer/CID headers, all401. Local handle/DNS correlation strengthens attribution. No credentials/CID values disclosed or actively tested. F11 automatic identity-data exchange confirmed, residual acceptance/hardening still undecided. |

| V12 | Owner selected hardening study first; standalone source4d8c004, pinned SDK1.0.4370.26. Actual four-run Windows probe completes:0/4/4/4 identified request events, private mode read-back true, all same runtime, no reported loss/errors; private marker absent after restart, regular marker retained. InPrivate rejected as blocker/persistence-preserving fix. No production change, new header capture, risk acceptance or repeated test. |

| V14 | Main-filter v1 journal IO and v2 observability gaps retained; v3 disabled rule stops only on packageAny. V4 records null, passes54 guard checks, tags only main, completes74.86s/13 metadata events/zero response records and zero established external TCP in24 rounds. Owner GUI/player PASS; own rule/policy and trace cleanup confirmed. No packet-denial/full-group/production acceptance claim; read-only existing WFP evidence check next. |
| V19 | Owner 0.26.9 UI steps 1–4 and enabled-filter repair/uninstall pass. One cumulative metadata ZIP independently verifies 4 stages/19 checks; two setup reports corroborate diagnostics and cleanup ordering. 106 model/22 work files preserved by presence/size. No new traffic evidence, default-on decision or residual acceptance; owner excludes current update/pre-public rollback trials. |
| V18 | Owner0.26.8 initial/embedded test, ordinary local safeguards and live disable pass in metadata; full administrator verify observed in GUI, then overwritten by a later cancelled action. No new network evidence.0.26.9 changes only concise status/progress UI; actual new Windows UI pending. |
| V17 | Actual ordinary read narrows failure to CiTool native/operation E_ACCESSDENIED; six other stages read successfully while OFF. Historical probe SelfTest FAIL remains unclassified, not an app/root-cause inference.0.26.8 preserves strict guards, separates partial ordinary checks and adds explicit read-only UAC verification. Local candidate checks pass; new Windows paths pending, no enforcement/risk acceptance. |
| V16 | Actual owner0.26.7 initial/UAC-cancel/elevated-enable/ordinary-restart-read/disable series. Elevated configuration succeeds, ordinary enabled read fails with coarse status-read; local playback/ASR and disabled persistence pass. Cause unknown; bounded read-only diagnostic while OFF next, no enforcement/risk-acceptance claim. |
| V15 | Same-account admin existing-log check completes:74.9s/13 original trace events,0 read/scope errors,0 matching5157 records and no own-rule origin. Positive-record/FilterOrigin shape remains unqualified. Historical audit state unknown; no new capture/configuration/production change or denial/no-block/zero-egress inference. |

| V13 | AppId readiness and diagnostic v1–v3 defects/fixes reviewed. Actual v4 root browser has correct marker/flags0x41; five direct target children lack it; unrelated root+five children are untagged; all12 reads succeed. Policy lifecycle/normal cleanup pass, no network enforcement. Owner chooses narrow main-browser filtering trial first; full-group isolation/residual acceptance remain open. |

No new vulnerability-database scan, broad binary audit, paid provider call or private recording
inspection was performed here. Raw reports remain private outside Git; checkpoint hashes/aggregates
retain reviewed evidence. Earlier applicability dates, known conditional vendor risks and validation
limits carry forward. No finding disappears merely because another candidate exists.

## 3. Architecture and retained trust boundaries

```mermaid
flowchart TD
    U[Trusted single user / physical Windows machine] --> I[Explicit online setup and language/model preparation]
    I --> S[Synthetic isolated offline model checks]
    U --> N[Native host / dedicated WebView2 environment]
    U --> B[Browser / CLI]
    N --> A[Loopback shared application core]
    B --> A
    A --> L[Cache-only local speech adapters]
    A --> C[Explicitly consented cloud adapters]
    C --> O[OpenRouter / selected text provider]
    A --> W[Local work / checkpoint catalogs / OS-user key store]
    N --> R[Vendor-controlled runtime and diagnostic/update behavior]
    L --> T[Third-party Python / native libraries / models / drivers]
```

Assessed ML-family residuals remain under the same general third-party software/vendor boundary,
as the owner decided. Reasonable source/version/configuration/regression checks cannot guarantee
vendor behavior; there is no separate ML-specific acceptance gate. The loopback service retains
CSRF/origin controls but is not an untrusted multi-user authenticated service. Per-OS-user key
stores do not turn plaintext results/reviews/recovery files into an encrypted vault. Existing
owner-only Hyper-V/SSH VM and credential-channel observations keep their original qualified scope;
no credentials/service grants were inspected or changed in this follow-up.

## 4. Every initial finding carried forward

| ID | First finding / action | V18 state and explicit limit |
|---|---|---|
| F01 — privacy | Known pyannote telemetry on by default → supported opt-outs before imports/setup, Settings/CLI and queue/job repair/rechecks. | Owner Settings results confirm known controls and WebView2 flags disabled. New F11 shows this is not a zero-egress claim. Unknown/native/OS behavior and prior traffic remain outside configuration proof. |
| F02 — security/privacy | urllib redirect/Authorization risk → reject redirects, bypass inherited loopback proxies, preserve explicit calls. | Synthetic and real loopback regressions pass. No production-provider credential probe or claim about unrelated native clients. |
| F03 — security/UI | Dynamic basename in innerHTML → static structure and textContent. | Actual hostile-label browser check passes again; restrictive CSP retained. Specific path coverage, not an exhaustive DOM audit. |
| F04 — availability/security | Unbounded provider reads →16MiB text and1MiB readiness/catalog caps. | Exact-limit/oversize/normal-response regressions retained. Ordinary socket timeouts are not strict total deadlines for every slow peer. |
| F05 — privacy/storage | Broad defaults/log IDs/retained copies → private state/atomic writes and reduced recording identifiers. | Prior Windows ACL/store evidence retained. W04 fixes current checkpoint creation without dropping data-path safeguards. Plaintext local copies/dumps/failure retention/user sharing remain explicit tradeoffs. |
| F06 — deployment | Loopback API lacks per-OS-user authentication. | Accepted trusted single-user physical-machine scope retained. No port exposure/forwarding or new account product. OS compromise/resident malware are outside this app's assurance. |
| F07 — provider behavior | Missing explicit data/routing policy → deny-only; variable-provider ASR warning; explicit model-bound text provider/no fallback, consent/provenance binding. | Backend and full browser routing/persistence/reset regressions pass. Provider declarations do not prove actual retention/use. No paid production probe; ASR provider can vary; ZDR is not mandatory. |
| F08 — third-party/supply chain | Raw counts lacked relevance →145 per-ID applicability rows, coordinated compatibility/update work, native annex. | Appendix retained. Stable ML/model family unchanged; selected actual Windows execution improves compatibility evidence, not universal code safety. No blind latest-family migration or fresh scan claimed. |
| F09 — VM/development operations | Distinct Git/connector/VM identities and credential/permission risks. | Prior Deploy Key observations and owner one-project Hyper-V/SSH statements retained. No independent proof of all service-side PAT/App/connector grants/backups; no secret inspection/rotation/permission expansion. |
| F10 — offline/privacy | Missing language data could trigger nltk.download → guard before backend, explicit setup preparation and synthetic offline workers. | Owner installation/synthetic checks and real online local large-v2 pass. Full disconnected application run remains NOT PERFORMED. Workers' Python socket denial is not an OS/native firewall. |
| F11 — new privacy/attribution | Public WebView2 HTTPS samples despite disabled known configuration controls. | CONFIRMED native account-data exchange; residual/remediation OPEN. Earlier updater5592 JSON bytes and V11 profile/image/Bearer/CID/401 evidence retained. Actual supported InPrivate experiment now records four profile/image request events in each private run while losing its storage marker; reject this candidate. No new header values captured/reviewed. A1 empty prevents a rate-reduction comparison, not the observed failure to block. Exact vendor caller/account origin/retention and comprehensive egress remain unproven; owner has not accepted this tradeoff. Actual AppId v4 marks only main browser, not five measured children; negative control stays untagged, all reads succeed. Narrow filtering now completes in V14 with all guard/lifecycle snapshots and owner GUI/player PASS. Four request handles persist but no response or established external main TCP is observed in the finite sample; this supports reduction without direct WFP-denial/whole-group proof. The V15 read-only Security query reports0 matching records/0 read or scope errors; no direct denial evidence is added. V16 installs the manual/default-off experimental0.26.7 candidate: elevated configuration succeeds, ordinary enabled verification fails; local player/ASR and live disable/OFF persistence pass. V17 actual ordinary inventory returns E_ACCESSDENIED; six other off-state reads pass.0.26.8 candidate separates partial local checks and strict explicit administrator verification; new Windows paths pending. V18 owner0.26.8 initial/embedded/local guards/disable pass, full verification observed in GUI; later cancellation retained in metadata.0.26.9 concise UI/progress is owner-confirmed in V19. V19 also verifies all 19 scoped maintenance checks: repair preserves owned identity/configuration; uninstall removes owned rule/policy/control/app files while preserving 106 model and 22 work files by presence/size. Residual acceptance remains OPEN; no new network evidence, production-default approval or whole-group assurance. |

## 5. Native ETW, prior raw NetLog and retained Windows evidence

### Current V19 evidence boundary

The new maintenance packet contains configuration/preservation metadata only, not ETL, NetLog,
packets, private state or credential values. Its successful full administrator reads now qualify
the actual enabled-filter inventory and normal repair/uninstall success paths on this workstation.
They add no network measurement to the older V14/V15 observations below. The private setup logs
corroborate operations/diagnostics/order; the owner supplies the before-wizard-close observation.
The two evidence kinds are not conflated. Prior secret-bearing traces stay private and unchanged.

### New main-filter evidence (V14)

See V14 outcome above and [review checkpoint](../../checkpoints/2026-12-02-f11-main-filter-review.md).
Current metadata input is checked independently; the already available metadata-only ETL is
read locally with sockets disabled,512MiB/20-second bounds, no built-in payload printer and
only13 selected event payloads. Parser pins match the prior approved standalone reader, not
application dependencies. Its manifest SHA256 remains
`d62889612efe8e03f82c9c91d58e448a45c7dead891b17103932386b32e1df29`; full schemas match
previously returned Windows field/type projections. No new header/credential/audio review.

Native WFP verdicts were not part of this capture. A separate bounded read-only check can
query already existing Security5157 records for the same prior PID/time window. On supported
Windows, [FilterOrigin](https://learn.microsoft.com/en-us/windows/security/operating-system-security/network-security/windows-firewall/filter-origin-documentation)
can identify the originating rule even after its runtime filter has disappeared. Only an
exact own-rule match may be attributed; old/missing origin stays unattributed. Missing log
records may mean audit was off or records were lost, not that no block occurred. The check
must not enable audit, capture all-machine traffic, repeat activation, or emit raw event fields.
V15 now completes that Windows query/export path with no reported errors and no matching
records. The actual positive-record/FilterOrigin shape remains unqualified; historical audit
state is unknown. This does not prove that no block occurred.

### Retained AppId evidence (V13)

[Readiness/tag candidate](../../checkpoints/2026-12-02-f11-appid-tags.md),
[v1 compiler defect](../../checkpoints/2026-12-02-f11-appid-tags-compiler-fix.md),
[v2 desktop-target defect](../../checkpoints/2026-12-02-f11-appid-tags-target-fix.md),
[v3 null polling defect](../../checkpoints/2026-12-02-f11-appid-tags-empty-poll-fix.md)
and [v4 measured scope](../../checkpoints/2026-12-02-f11-appid-tags-review.md)
retain inputs, provenance, source, tests and limitations. Original AppIDTags empty-namespace
claim in the early technical checkpoint was corrected explicitly: actual serialized XML uses
the SiPolicy namespace. No archived formal finding/145-row advisory appendix was removed.
Same-account helper UAC/ACL/CiTool/own-marker success paths are now measured on owner Windows;
forced-close/watchdog/power-loss/all-OS paths are not thereby qualified. One depth1 snapshot
is not an all-descendant or startup/network-coverage proof. Class39 remains reserved diagnostic
API use; this result does not promote that reader to a supported production boundary.



### New supported-hardening experiment (V12)

Owner instruction: investigate reducing these requests **without losing or restricting
functionality**, before deciding risk acceptance. Source/API review and the new diagnostic
kit are documented in [F11 hardening study](../F11_HARDENING.md) and
[checkpoint](../../checkpoints/2026-12-02-f11-hardening-review.md). Existing native/product kits
and reports remain byte-for-byte unchanged. No paid provider, real recording or new installer.

The separate host uses WPF/.NET Framework4.8, the SAME pinned WebView2 SDK1.0.4370.26 and
installed Evergreen runtime, unlike the real app's .NET10 host. It creates a fresh protected
synthetic data directory and one loopback origin for all four runs. Ordinary-user windows;
explicit same-account elevated collector only. Existing EwP/browser profiles, user work,
credential stores and models are not used. Parent/host/browser identity/birth/token checks
and distinct browser instances are reported; the returned metadata confirms four distinct
host/browser PIDs without publishing those identifiers.

Owner console reports new synthetic SelfTest PASS, all four automatic runs and
`INPRIVATE_STILL_MAKES_IDENTITY_REQUESTS`. ZIP integrity/member/bounded JSON checks pass on the
VM, and the classifier is independently reproduced from actual counts/mode/coverage rather
than trusting the console string. No failure artifact is present. Ten mutated-copy rejection
checks cover PID/provider/forbidden-header-event/count/mode/unexpected-field/summary/missing-case/
loss/startup-gap failures; sensitive-value canary is omitted by the actual aggregate projection.
This is consistency checking of supplied metadata, not independent raw-ETL or OS attestation.

Detailed results:

- Nonempty B1/B2/A2 each retain17 WinINet events:101×4,103×4,104×4,203×4,305×1. Event104 has
  two fixed image and two profile categories, associated locally with substrate.office.com.
  GET appears in more than one event phase: count four request events per run, not eight
  requests from eight method labels. Each run also has four401 response events with declared
  response ContentLength0. Exported reduction does not preserve request/response handles, so
  this follow-up does not independently re-pair each response to a request or examine headers.
- Total12 identified request events across the three nonempty cases. B1 events occur2.8187–
  3.0063s after enable; B2 at2.2552–2.4325s; A2 at2.2280–2.4079s. These are captured well
  inside the observation window, not merely inferred from sockets. A1's zero events/public
  samples do not prove zero network activity before capture or outside the measured APIs.
- All retained events match the reported browser PID, provider, event allowlist and enabled
  UTC interval. Normal STOP each run;0 source scope errors, unresolved target handles,
  event/buffer losses, read errors and socket errors. Five event IDs were requested, excluding
  header/UsageLog210/211/1057. There are no such event IDs or arbitrary header/body fields in
  this ZIP; raw ETL/profile were not supplied or requested for this follow-up.
- Observation140.95s total,230 socket query rounds,322 public IPv4 sample rows, one distinct
  endpoint443 overall, all exported owner-match flags true. Repeated socket rows are not
  request counts or upload volumes. Coverage still excludes children/brokers/other native
  APIs/UDP/IPv6; startup PID-filter gap is reported. Forced cleanup/failure paths are not
  qualified by this successful four-run sequence.
- Storage works during every run, private getter agrees with requested mode, and SSO request
  stays false. Before markers: A1 absent, B1 absent, B2 absent, A2 regular-marker. B2's lost
  private marker and A2's retained regular marker demonstrate the persistence tradeoff on
  this configuration. No real edit/recovery state was exposed or tested, and no production
  feature parity is claimed from the synthetic host.

Conclusion: **reject plain InPrivate for the current requirement**. Positive native request
presence in both private sessions is sufficient, despite A1 failing to reproduce; it does not
quantify relative rate or establish causality. Do not prepare a persistence migration solely
for this unsuccessful network experiment. No production hardening benefit is claimed from it.
Other remedies are not disproved; supported API/vendor fixes or genuinely app-scoped containment
need their own evidence. No global firewall, undocumented flag, security-update freeze, TLS
interception or replacement renderer was installed/tested.

### Earlier private ETL review (V11)

Owner supplied the existing `PRIVATE-native.etl`,655360 bytes, SHA256
`09bac0c1762bacb07d3ed3d436f8d56b9ba589251e41eb7aa91819ba6b48153a`.
It was found beside the native diagnostic delivery and relocated unchanged to owner-private
incoming/f11-native-v1, mode0600, preventing accidental packaging with future public assets.
No evidence of prior public access is asserted. The diagnostic ZIP's digest remains unchanged.
Raw is secret-bearing diagnostic data and remains outside Git/public services.

| Observation / cross-check | Result and limit |
|---|---|
|267 target manifested event headers: provider/PID/ID/version counts equal Windows; paired timestamps differ by at most2microseconds | Confirms the same capture. Two additional local-reader system infrastructure records are not HTTP events; Windows and the reader enumerate infrastructure differently. No other manifested provider/PID was found in the raw. |
|48 selected payload records: full template consumed exactly, matching Windows field projection and exported safe values; no guessed trailing bytes | Supports the decoded route/header/status fields. Selected13 event IDs, not every vendor payload/body path or universal parser qualification. |
|Four distinct request handles linked through connection→root handles labelled OneAuth/Windows | Client-family self-identification and request relationships, not exact binary/call-stack proof. No other application's process is substituted for the owned browser. |
|2 GETs `/imageB2/v1.0/me/image/$value`;2 GETs `/profileb2/v2.0/me/V1Profile` at substrate.office.com | Static public image/profile routes, no query fields/userinfo/account identifiers in these observed paths. Route names strongly support retrieval attempts, not successful delivery of profile/image data. |
|Each handle has one actual Event210 request-header record with Authorization schemeBearer and CID-formatted X-AnchorMailbox | One distinct populated opaque Bearer value and one CID routing value. Actual values omitted; token validity/signature/expiry/scope/account source were not checked. No Windows credential-store inspection or active login request. |
|Each request has one Event203 response401/ContentLength0, agreeing with response-header status and usage summary | Server rejected these requests. Account/auth metadata is still in the requests;401 is not proof of no disclosure or that the opaque value is safe/invalid for every other use. |
|All4 usage-log RequestHeaders omit Authorization; all4 actual request-header events contain it | A sanitized/incomplete log view cannot establish which secrets were absent on the request. Native header records add evidence that the earlier metadata deliberately omitted. |
|DNS result request handle belongs to a target request; its address list contains the sampled/earlier main-browser IPv4 address | Strengthens API/hostname/socket association beyond timing alone. Actual PIDs/IPs/handles stay private; only correlations/counts are exported. |

Request header NAMES observed: Authorization, Host, If-None-Match, User-Agent,
X-AnchorMailbox, X-ClientRequestId. Their values, including account/credential/correlation/cache
identifiers, are not reproduced. The opaque Bearer value is not assumed to be a JWT and is not
decoded or used. No account identity, token validity or origin is independently established.
The metadata/head-of-request paths describe attempts to fetch Microsoft identity profile/image
information. They are not blanket evidence about all WebView2 behavior, vendor retention or
absence of audio/transcript disclosure in other states. No application body capture or updater
JSON recovery is claimed. Preserve the earlier unknowns where the file cannot answer them.

```mermaid
flowchart LR
    E[EwP native host] --> W[Owned WebView2 main browser]
    W --> H[WinINet request handles; root User-Agent labels OneAuth]
    H --> S[Microsoft Substrate image and profile GETs; Bearer plus CID headers]
    S --> R[Four HTTP401 responses; declared response length zero]
```

Method: a temporary isolated dissect.etl3.14 reader with dissect.cstruct4.7, dissect.util3.24
and defusedxml0.7.1, not application dependencies. Raw parsing stayed in the restricted local
sandbox, with Python socket creation disabled before reader import,512MiB memory/20s CPU bound
and66MiB file bound. Public dependency download required approved network access; raw data was
never submitted to that network command or any online parser. Use buffer/header reading rather
than an automatic old-manifest payload printer. Match canonical provider/ID/version against
registered Windows schema metadata, then preserve underscore length fields/length references
from a full matching packaged template. Length fields can be UInt16 or UInt32; incomplete
projections were rejected, not silently padded. The [Microsoft Tx generated WinINet schema](https://github.com/microsoft/Tx/blob/master/Generated/Microsoft_Windows_WinINet.cs)
independently describes explicit counted fields. Full payload consumption, metadata comparison
and redundant status/header relationships check this trace without claiming universal parser
safety. Synthetic counted-string/malformed-bound and auth/CID/cookie/UA/query/path/loopback
canary tests pass. Curated methodology and content-free evidence are recorded in the checkpoint;
raw tokens, CID values, arbitrary bodies, local paths and command lines never enter the report.

### Earlier native metadata-only review (V10)

The following records what the minimized export alone established; V11 raw findings above
supersede its missing-route/status/header observations and pending-file request.


Input: `EwP-F11-native-metadata-20261201-204703-513.zip`,7908 bytes,
SHA256`b281ecc9b2221f9aad6a591270d33312568a6653818622d9dd0f508092e0dc01`.
CRC succeeds, exactly the intended three metadata JSON members, no ETL. Owner says the task is
done and offers the private file if needed. No separate self-test console result was supplied;
a successful capture must not be presented as a separately observed SelfTest PASS.

| Observation | Supported interpretation / limit |
|---|---|
| Requested120s/actual121.89s; normal STOP confirmed;0 events/buffers lost,10 buffers written; no overwrite/read/schema/socket error or export cap | Reported capture success on this workstation. Does not independently qualify every raw record or forced watchdog/ACL-failure/reuse/other-OS branch. |
| PID-filter EnableTraceEx2 path; fresh managed-root/native metadata, process owner/token/parent/birth preconditions passed | All267 exported event PIDs and every sampled actual/query socket owner agree with the reported browser. Raw source-scope and rejected-record contents are not independently reviewed yet. |
| Startup gap2.098s; first retained API event3.006954s after enable/5.104844s after browser birth | This burst occurred after enable. Earlier calls, other native APIs/brokers/children/UDP/IPv6 remain outside coverage. |
|268 ETL records seen,1 excluded,267 retained:243WinINet/24WinHTTP | WinINet URL/host fields identify substrate.office.com. WinHTTP records are queue/notification IDs, not evidence of additional WinHTTP requests. |
|67 TCP rounds,7 empty,0 errors;120 Established rows at one public IPv4 endpoint443 | Address matches earlier main-browser destination, checked privately. Rows repeat sockets, not120 uploads. Timing overlaps HTTP, but exported handles/DNS lists do not provide exact per-request-to-socket joins. |
|4 WinINet Event104 GET-labelled records,4 Event203 response records,4 Event1057 summary records |20 GET labels across phases are not20 distinct requests. Handle/retry/redirect correlation requires raw review. |
|4 response ContentLength fields0; request-header lengths1737/1651 each twice; response-header lengths1393/1429 each twice | Response length is not upload length; header length is not body/audio size. GET/empty response do not exclude account identifiers, auth headers or query data. |
|14 HRESULT0 values; ResponseCode/Status omitted by reducer | Successful individual API operations are not proof of HTTP200. Actual response status is UNKNOWN in this export. |
|71 observed provider/event/version variants;73 registered schema variants;149 events with no exported payload fields | The extra manifest versions are schema possibilities, not observed records. Unknown/omitted fields stay unknown rather than being called empty. |

Public origin/GET metadata comes from the owned browser's WinINet records, not DNS speculation
about an address or an unrelated Office process. The precise function/call stack/runtime feature
and request contents still cannot be inferred. At V10, no account type, signed-in identity, token or payload presence was read or verified.
V11 confirms header presence above, without checking credential validity or account source. Hostnames/IPs/times remain identifying metadata; exact
addresses and PIDs are retained privately rather than unnecessarily reproduced here.

The registered schemas for observed IDs include ObjectName/URL, UserAgent, Headers,
RequestHeaders/ResponseHeaders and ResponseCode/Status. Their actual values were omitted from
the ZIP, not shown to be absent in raw. Existing `PRIVATE-native.etl` from this same run is
therefore useful to review the public route, status, header names/presence and local opaque-
handle correlations. It may contain authentication/account information, and values/body
coverage are not guaranteed. Request only that existing file, optional ZIP, to the private
project VM; no new capture/profile dump/model test. Filter before any output: never publish
query values, credentials, authorization/cookie/header values, arbitrary body/buffers, private
work paths or command lines. Raw ETL had NOT yet been supplied/read in V10; the V11 section above now records its private review.

### Earlier raw NetLog review retained

The owner deliberately supplied the existing raw file after a specific request, not a new
capture or blanket permission to publish its contents. SHA256:
`05f4af016e55ba1cf7966bc2ccaf200a481f32008fdcf0bd1b75fafa25fbd307` (1669141 bytes).
The original reducer reproduces the previous summary exactly; this binds the raw/metadata
review to the same10403-event Default capture. Raw bytes remain outside Git. Only allowlisted
derived facts were printed: no full parameter dictionaries, cookies/credentials/query values,
loopback work/media URLs, command lines or application bodies. No credential-store entries,
recordings or transcript files were opened. Parsing authorized raw is broader than reading the
reduced ZIP; its potential sensitive fields are not declared absent merely because the owner
was idle. No raw file was submitted to external documentation/search services.

| New raw-derived evidence | Interpretation / practical limit |
|---|---|
| edge.microsoft.com/componentupdater/api/v1/update, query names cup2key/cup2hreq | Strong endpoint/protocol-based attribution to runtime component-update checking. Query values/challenges/hashes are withheld. Not an independently audited Microsoft binary or exact vendor data-field proof. |
| POST request Content-Type application/json, Content-Length5592 | Actual request-header metadata now known, unlike V8's response-only length. JSON field values are not recorded or reconstructed. |
| Upload stream total5592 and linked HTTP/2 SEND_DATA5592 | Corroborates outbound body size for this request, not total encrypted wire bytes or content classification. |
| Response200, JSON Content-Length435; HTTP/2 RECV_DATA435; filtered body byte count1460 | The435-byte response length is separate from the5592-byte request. Count1460 is a decoded/filtered byte-count observation, not decoded body contents. |
|11 linked sources/203 event records connect the request/controller/jobs/socket/HTTP2 stream | Consistent dependency-graph correlation. TLS handshake byte buffers are present; application payload byte fields are absent. No request/response JSON inspection was possible. |
| Second browser-main destination: zero textual occurrences in events or entire decoded JSON | This NetLog does not expose that destination. Prior actual owning PID/tree/birth evidence remains valid. The absence does not prove WinHTTP/WinINet, an early logging gap or any other specific cause. |

Chromium's [update-client network implementation](https://chromium.googlesource.com/chromium/src/+/HEAD/components/update_client/net/network_impl.cc)
and [client documentation](https://chromium.googlesource.com/chromium/src/+/main/components/update_client/)
describe component/extension update checks using OS/browser/component-version and identifier
metadata. These are **expected generic protocol characteristics**, not field values observed
in this Microsoft runtime request. The endpoint and query pattern support the attribution;
we do not claim the installed binary equals upstream Chrome. The logged numeric traffic
annotation was not matched to the tested upstream update_client identity, and is not used as
an exact binary/source proof. No specific component inventory, account identifiers or transcript
fields can be asserted from this file. No audio-upload or no-sensitive-data guarantee follows.

Treat this first flow as runtime maintenance with a privacy-relevant metadata exchange, not
a newly proved ASR telemetry channel. Do not blanket-disable component updates, browser/runtime
security updates or shared Windows services to make the trace quiet. Existing supported known
telemetry opt-outs remain; exact content/need of this vendor flow is bounded by the third-party
software boundary. Its acceptance is not silently inferred, and the second flow is still open.

### Earlier reduced diagnostic evidence, now supplemented by the raw review

The owner supplied the three-file reduced metadata ZIP and offered the existing raw NetLog.
The ZIP CRC is valid and it includes no raw log/profile/payload. Session metadata reports installed
app0.26.5, WebView2 runtime158.0.4370.45, startup-idle-normal-close, native host/browser identity
and exit0. The host/browser tree, creation times and every actual socket OwningProcess agree
with the queried PID. This corroborates attribution rather than relying solely on a filter.
The owner reports nothing important was occurring; that is context, not proof that raw logs
lack earlier saved-work references. The script did not request transcription/cloud operations.

| Observation | Supported interpretation / remaining limit |
|---|---|
|10403 NetLog event records; reducer limits_reached=false | Real log captured/parsed on Windows. Event counts are not request/upload counts; reducer only exports selected fields and source groups. |
| One exported origin-bearing group: edge.microsoft.com, POST | A public service origin is known; full endpoint path, request headers/body/length and purpose were not exported. One group does not prove only one operation occurred. |
| Response200; declared Content-Type application/json; Content-Length435 | Response-header evidence.435 is not measured uploaded/request bytes, actual decoded response body or encrypted wire size. |
| Public address in reduced NetLog matches browser-child sampled destination | Consistent address-level correlation. Full source/dependency graph was not exported; do not infer every request/socket association. |
| Second public HTTPS destination belongs to the reported browser main process | Confirmed actual socket owner/parent/birth metadata. This destination has no explanation in the reduced NetLog; its presence in raw events has not been checked. Native API/other runtime logging paths or redaction remain hypotheses. |
| Requested120s, sampled135.28s,8 rounds,13 processes,92 queries,70 no-socket responses,0 read errors | Coarse roughly17s/round, with bounded-loop overshoot. Short TCP, UDP and separate services can escape sampling. No implication of improved privacy from fewer samples than previous runs. |
|26 rows:13loopback Python/native,13public WebView2 (10browser-main,3child),2 endpoints | Repeated socket rows, not13 separate uploads. No sampled public socket for Python/native host; no universal egress guarantee. |
| Native exit0; rawFileIncludedInZip=false | Normal close and reduced ZIP delivery succeed on this Windows run. Not exhaustive failure/ACL/UAC/hardware coverage or global traffic containment. |

Microsoft's [Edge endpoint documentation](https://learn.microsoft.com/en-us/deployedge/microsoft-edge-security-endpoints)
uses the same general hostname for multiple services. That supports the need for endpoint-path
analysis; it does not identify which browser service, if any, this WebView2 request implements.
No updater/configuration/sync/diagnostics label is assigned to the observed request yet. The
request could be legitimate vendor support traffic; its necessity/content are unproven here.

V8 requested the existing Default raw log because endpoint and source relationships had been
removed from the metadata ZIP. That step is now complete. The raw-derived results above resolve
the updater endpoint and outbound size but not its JSON contents or the second connection.
No fresh/repeated NetLog, IncludeSensitive/Everything, key export or TLS interception occurred.

### Earlier Windows self-test and app evidence retained

The new result ZIP passes CRC validation; its two JSON members exactly match the separately
uploaded JSON files. The self-test reports version0.26.6 and Windows10.0.26300.0; wrapper
recorded start13:16:40.1290451UTC, actual Windows PowerShell5.1.26100.9818, exit0 and
packetDigestsVerified=true. Its `COMPLETED - inspect individual results and manual scenarios`
status is a collection summary; the actual installer report independently says PASS.

All50 reported check-group descriptions match source
`2c81089962425aff80dd06ae06ddcc8ea5e2f19d` exactly. This list describes suite coverage; it is
not50 independently timed records. The corresponding source only reports PASS after SelfTest
returns successfully. Actual assertions include kernel peer-PID/SID authentication, synthetic
secret redaction, worker verification of the private extraction ACL, and a structural guard
that real elevated extraction retains administrator-only CommonProgramFiles. It does not execute
a real UAC change, actual install/registry/model/provider operation, GPU architecture case or
native application update. Synthetic host/model scenarios do not qualify physical AMD or a new
GPU. Wrapper says no Windows settings changes or paid calls. The manual checklist is blank and
adds no save-close/offline acceptance. No private media or real provider secret was requested.

The local immutable packet and installer hashes were reverified against the known source,
without rebuilding or modifying them. Results remain private; the content-free checkpoint
retains filenames, hashes and aggregate findings. Prior reports keep their original pending
statements as historical facts; V7 records the completed Windows test instead of rewriting V6.

The returned wrapper verifies packet digests and parses both PowerShell scripts under actual
Windows PowerShell5.1.26100.9818 without syntax errors. The installed native probe reports0.26.5
with sourceb1c33fd, CPython3.12.16/OpenSSL3.5.9, the expected library versions and all11 pinned
FFmpeg7.1.5 file hashes matching. The private native status reports WebView2 runtime158.0.4370.45
with automatic crash uploads and embedded-window reputation requests disabled. Synthetic local
media decoding and nested HTTP protocol rejection pass. No fresh local-model/store test was
requested in this invocation; previous actual Windows synthetic/GPU/store evidence is retained
within its original scope. Probe PASS is not a blanket privacy/egress PASS.

| New TCP observation | Evidence and limit |
|---|---|
| Requested180s, elapsed182.32s,34 rounds,15 processes | Real bounded sampling, not continuous packet/UDP capture or complete job timing. |
|444 process queries;326 no-socket responses;0 read errors | Ordinary socketless processes are distinct from failed reads. Old combined304 counter from0.26.4 is not retroactively reclassified. |
|142 socket rows:66 loopback,76 public HTTPS,2 public endpoints | Repeated socket observations, not142 unique connections or76 uploads. Exact source ports were not collected, so distinct connection counts are unknown. |
| Public rows belong to reported native browser and its child | Parent relationships and creation times correlate with native host/browser IDs: CONFIRMED EwP WebView2 attribution. No need to blame other applications. |
| Python/native host loopback only among samples | No sampled public socket for those processes; short TCP, UDP, separate native paths/services can evade sampling. |
| Native privacy flags disabled | Supported configuration confirmed, not proof that all runtime/OS behavior is disabled or that these sockets carry diagnostic data. |

Public destinations fit the previously verified ARIN MSFT registrations:
[40.74.0.0–40.125.127.255](https://rdap.arin.net/registry/ip/40.74.0.0) and
[150.171.0.0/16](https://rdap.arin.net/registry/ip/150.171.0.0). Exact addresses/PIDs/birth times
remain in private reports. Registration is not DNS/SNI, service attribution or content inspection.
No request URLs, headers, payloads, audio, transcript contents, command lines or browser profiles
were captured. We cannot conclude what caused the sockets, what bytes were transferred, or whether
any sensitive information crossed them. No claims of malware, known harmless traffic or complete
absence of audio disclosure follow from this report.

The owner mentioned a Slack notification during the sample and Office installed, with no visible
Teams/Outlook tray icon. These contextual observations are retained without overriding the
process evidence. Missing installation logs and missing save-close confirmation are recorded as
missing evidence, not automatically failed installation or successful recovery tests.

## 6. Functional and validation defects compared

V19 adds no new application defect. The earlier ordinary-read/UI defects now have owner-confirmed
Windows passes. The previously pending normal enabled-filter repair and confirmed uninstall
paths also pass, with recorded data preserved and owned cleanup independently checked. This
narrows a validation gap, not the scope of the historical privacy finding: native account-data
exchange and untagged-helper/vendor boundaries remain separate from functional correctness.
Current update/pre-public rollback and forced-interruption branches were not performed; owner
scope does not require the first two for this series. Previous diagnostic failures remain below.

| ID | Before / diagnosis | Fix, evidence and remaining limit |
|---|---|---|
| W01 — GUI availability |0.26.3 DOM/provider initialization stopped workflow/version/recovery. |0.26.4 corrected order, label ancestry and route/model reset. Owner real large-v2/close-reopen and actual browser checks pass; no new GUI behavior change in0.26.6. |
| W02 — validation reliability | Self-test first consulted real installation discovery, then cached model availability. After isolating both it reached a synthetic broker that launched without UAC but required admin-only extraction. |0.26.6 confines synthetic extraction to user-temp/current SID+SYSTEM, verifies actual protected owner/allow ACL in the authenticated worker, and adds fixed phase/bootstrap diagnostics. Production uses CommonProgramFiles/admin+SYSTEM and peer PID/SID checks. Full corrected Windows self-test now PASS with all50 named groups reported and exit0. Same-user probe does not qualify UAC crossing or other-account elevation. |
| W03 — resource/reporting | Seven retained runtimes and hardlink-name overcount; size registered before cleanup. |0.26.4 retains active+one genuine previous runtime, protects user files/models, deduplicates file IDs/excludes work-state/outputs and refreshes size after cleanup. Synthetic transaction tests retained; no forensic unique-block measurement claimed. |
| W04 — save-close | Missing checkpoint left recoveryReady=false/autosave disabled; close could not force a save, manual Save unblocked. |0.26.5 recreates a confirmed missing checkpoint, saves separately while preserving existing unavailable/damaged records, normalizes unchanged stale fields and uses millisecond names. Seven actual-browser cases and ten GUI groups passed both source and exact packaged app. Owner explicitly confirms special deleted-output save-close works after update; W04 COMPLETE for the reported Windows case. |
| W05 — filter diagnostic reliability | v1 real journal overwrite missed by mocks; v2 generic error lost failing condition; v3 rejected non-literal package state. | Actual IO tests/NullString, bounded stage/condition evidence and strict unset-package normalization. Owner v4 null/54 checks/normal lifecycle pass. V2 exact condition and forced cleanup remain unproved; these were diagnostic defects, not installed-app failures. |

Actual permission/unsafe-path/write failures still protect the native window. No blanket close
success fallback was added, and deleted recording/result bytes cannot be reconstructed. V4's
documentation-mirror timing limitation and its later source/bundled-help resynchronization remain
in V5 and current evidence; old reports/binaries were not rewritten.

## 7. Current implementation checks

V19 is an evidence/documentation-only follow-up: exact archive membership/CRC, strict field and
stage/check sequence, timestamps/counters, report doctor/operation/completion/order and source
semantics were independently checked. No application, model, SDK or dependency pin changed.
No repeat full code suite or new broad advisory scan is claimed. The unchanged maintenance kit
previously passed the actual portable entry lifecycle fixture (four stages, three private
reloads, five cumulative snapshots including a deliberate failed attempt), atomic IO/archive/
privacy/AST checks, local gate 1348 passes/20 skips/2 existing warnings and integration 19 passes/
4 deselected; those remain prior-source evidence. Owner Windows SelfTest and successful actual
four-stage reads now add real Windows private-session/continuation/CiTool/NetSecurity/normal
maintenance evidence. Forced failure/watchdog/all-OS branches remain outside this run.

All prior reports and Appendix A advisory rows are checked for immutability. New local Markdown
links, content-free JSON, source identities and diff hygiene are checked for this version.
Earlier validation records below retain their dates; old PENDING statements are not current
instructions to repeat a completed series.

V18 independently reviews all three one-member archives, live-versus-last-action fields,
UTCs, hashes/CRC and matching initial standalone JSON; successful full GUI verification is
explicitly distinguished from the later machine-readable cancellation. Actual Windows0.26.8
embedded product synthetic SelfTest passes; do not conflate it with the older failed probe.
Local0.26.9 gate1348PASS/20skips/2existing fork warnings, Ruff/324 formatted files/mypy127 PASS;
initial two sandbox socket failures resolve in the approved rerun. Eleven real Chromium cases
with synthetic native responses now assert exact short EN/PL partial/full messages; no page
error/external browser request. Custom QA lint/format passes after semantics-preserving line
wrapping outside the application bundle. Actual C# protocol tests,7 rendered script syntax,
actual rendered synthetic controller and source/extracted wrapper SelfTests pass on portable
PS7.6.10. None of these substitutes for actual Windows progress-window rendering.

Existing isolated WPF personalization checks now add progress visibility/theme, premature-close
refusal and owner restoration in both theme/locale pairs, without UAC/security changes. These
added WPF assertions are compiled but PENDING actual Windows execution; no repeated SetupOnly
request follows solely from this cosmetic change. New native and installer build/locked native
restore succeed without warning, with identical SDK10.0.404/runtime10.0.15/WebViewSDK1.0.4370.26
pins. Browser tooling is removed before packaging to avoid prior temporary quota pressure;
verified public SDK/PS archives are retained as reusable caches. No new broad advisory/model/
vendor audit or paid provider call. Previous unchanged-area19 integration passes remain prior
evidence;145 dated advisory rows and all earlier findings/limits remain below.

V17 retains all prior evidence and checks the711-byte actual read ZIP/JSON/codes independently.
The new code passes1348 tests/20skips/2existing fork warnings, Ruff/324 formatted files/mypy127.
Actual C# protocol tests bind the partial-state fields and reject arbitrary action/pipe input;
seven rendered PowerShell scripts parse and actual rendered synthetic controller tests pass on
portable PS7.6.10. Permission tests reject missing rule, damaged compiled state, other inventory
failure and denied strict verification. Eleven actual Chromium GUI cases use synthetic native
replies for partial/full/cancel/refresh/restart/disable/localization/busy and shared durable-close
handling; zero external browser requests. They do not execute Windows firewall/UAC/PowerShell5.1.
Prior unchanged-area integration19PASS/4deselected remains, no repeated model/provider campaign.

Native and installer cross-build/locked native restore pass with the same pinned SDK10.0.404,
runtime10.0.15/WebViewSDK1.0.4370.26. No dependency/model pin changes or broad new advisory scan.
Same-day component/uv0.13.10 review remains referenced by the0.26.7 checkpoint; vendor/ML trust
limits and145 dated applicability rows remain. Initial sandbox network/socket/hatchling failures
and stale installed dev-version metadata were resolved by approved sync/retries. First setup
bundle attempt failed in SDK file-access/manifest retry; a subsequent small write directly
reported EDQUOT. After removing finished task browser tooling and the SDK archive, fresh-output
packaging passed. Pre/post-retry source bundles are byte-identical; do not attribute an unknown
original inner SDK error beyond this observed quota/cleanup/retry sequence. No failed EXE is
shipped. Final packet manifest/source/PE/CRC and extracted wrapper SelfTest checks pass; a
successful cross-build does not qualify actual new Windows privilege or maintenance behavior.

V16 adds independent verification of all three native-filter ZIPs, the matching initial
standalone JSON, exact returned status/action fields and setup success markers. The unchanged
1348-test local gate passes with20skips/2existing fork warnings; Ruff/324 formatted files/mypy127
pass. Integration19passes/4deselected after an initial sandbox loopback-socket denial and the
approved rerun. These gates do not execute Windows firewall/elevation or live ML operations.
The owner supplies the actual Windows workflow/elevated enable/cancel/disable evidence above.

The new diagnostic's source and extracted SelfTests exercise actual one-member ZIP creation,
private-error projection, rejected non-read CiTool arguments and pinned AST-function selection.
An independent AST check finds exactly15 read definitions and no mutation entrypoints; a changed
reference is rejected. Four packet members/CRC/manifest/Git-source identity pass. New Windows
readers/permissions are PENDING, not qualified by Linux PowerShell7.6.10. The themed confirmation
uses the same pinned SDK10.0.404/.NET10.0.15/WebView2 SDK1.0.4370.26; locked restore and native
cross-build pass with0 warnings/errors. Initial sandbox network restrictions required approved
SDK/NuGet retries; the successful locked restore has no audit warning. No GUI screenshot test
on Windows, new installer, model/dependency pin, vendor-code assurance or fresh broad advisory
scan is claimed. The previous0.26.7 component review and uv0.13.10 patch evidence are recorded in
the integration checkpoint; the145 historical advisory rows stay frozen and are not rewritten
as a current full inventory.

V15 independently checks the382-byte ZIP's exact member/CRC/SHA256, equality with the separate
JSON, all returned counters and the original trace count/time consistency. The unchanged
repository gate passes again:1344 tests,20 skipped,2 existing fork warnings; Ruff/format and
mypy127 files pass. No broad advisory rescan or new hardware/network test is claimed. This
adds documentation/evidence only; previous successful and failed test records are retained.

V14 independently checks the four-file ZIP,54 guard booleans/three null categories,12 marker
reads, network counter/error/loss bounds and rule/policy/trace cleanup. The owner confirms GUI/
player functionality. The private13-event ETL cross-check is schema/length bounded, network
disabled, and emits only fixed categories/counters/hashes. Existing main-filter v4 source
local gate1344passed/20skipped/2existing warnings and extracted manifest/source/negative cases
remain. The read-only helper retains its synthetic parser/query/privacy/ZIP checks. V15
adds owner Windows preflight, original file-time/WinEvent identity checks, accepted scoped
Security XPath and one-JSON export with0 reported read/scope errors. No matching Security
records were returned, so positive-record parsing and real FilterOrigin remain unqualified.
No new app build, dependency update, live provider call, full GPU/model test or broad advisory
rescan. Application/integration area unchanged; prior19 integration passes remain prior evidence.

V13 independently verifies the two-file v4 result archive,12 bounded marker rows, fixed role
counts/flags/value/disabled fields, scope classification and cleanup report. Earlier v1–v3
errors are retained with exact null-failure reproduction and fixes, not hidden by later success.
Latest diagnostic source local checks:1344 passed/20 skipped/2 existing warnings, Ruff/format/
mypy PASS; actual extracted kit SelfTest UTC/Warsaw, CRC/manifest/source match and six
fail-closed delivery cases pass. Script ASTs, unchanged C#5 inspector mocks, schema/privacy/
ownership tests and actual installer/diagnostic launch contract pass. These portable checks
preceded and did not substitute for Windows v4 measurements. No fresh vulnerability scan,
product/SDK/model migration, provider call or new header review is claimed.

Retained earlier validation:


This V12 follow-up verifies the returned diagnostic ZIP, exact nine-file allowlist/CRC/bounds,
synthetic profile/mode/storage metadata, provider/PID/time/event scope, response/request counts,
independent result classification and ten deliberately corrupted-copy rejection cases. These
checks pass. No production source/dependency/model change, broad gate rerun/new app binary,
provider call, raw header review or fresh vulnerability scan is claimed for this metadata-only
review. Owner SelfTest PASS and the successful actual Windows four-run source-filtered WPF/
collector path are now recorded; failure/timeout/all-OS paths remain unqualified.

Probe source4d8c004 previously passed C#5/NET48 reference compilation for host/page/controller,
five PowerShell ASTs, instantiated watchdog AST, actual loopback/CSP/marker/404 checks, unmanaged
PID+event-ID/no-fallback mocks, old decoder/status privacy regression and real success/failure
archive canaries. Full gate1344PASS/20skips/2warnings and integration19PASS/4deselected were run
for that source; the initial sandbox loopback restriction was rerun with approval. Extracted
kit passed UTC/Warsaw SelfTests, exact source/manifest/CRC and tamper/missing/duplicate/link/
oversize/unsupportedOS rejection. Those local checks preceded, and did not substitute for,
the returned Windows evidence. NuGet canonical contentHash, signature integrity and crypto
signature were checked against existing pin; no independent chain audit or dependency change.

Earlier V11 forensic checks remain:267 raw event counts/times match the owner Windows export;
48 selected payloads consume the full data and match retained fields, with response-code/header
agreement. Known parser limits and rejected incomplete-schema projections are explicit above.

The native kit9ecf06b separately passed PowerShell7.6.10 Linux parsing, C#5 compilation,
actual120/16/48-byte struct checks, fake-API descriptor/no-fallback/collision/stop-failure tests,
XML canary exclusions, actual three-member ZIP/raw exclusion and UTC/Europe-Warsaw self-tests.
Full local gate1344PASS/20skips/2warnings and dedicated integration19PASS/4deselected were run
when building it; initial integration loopback permission denial was rerun with approval.
The extracted delivered kit also passed source/manifest/tamper/link/incomplete checks. These
portable checks did not qualify Windows. The returned Windows trace now qualifies its reported
compile/preflight/PID-enable/observe/normal-stop/decode/export success path, not every failure
branch or every raw source-scope detail. No fresh broad test/build was run for this metadata-only
follow-up; ZIP/JSON/time/count/ownership consistency and prior-address match were checked.

Earlier NetLog kit qualification follows, separately from the native collector:

For the diagnostic-only kit, the full gate passed **1344 tests,20 skipped,2 existing warnings**;
Ruff/format and mypy127 files passed.16 new privacy/failure cases use synthetic secret/path
canaries. Actual PowerShell7.6.10 parser checks plus execution of the real ZIP construction block
on Linux confirm three explicit members and private raw-canary exclusion. A stdlib-only `-I -S`
CLI check preserves useful metadata and omits the canary. These were local kit checks, not then
Windows qualification. The new returned Windows capture now confirms its actual successful
startup/observation/normal-close/summary/three-file export path; other platform/failure cases
remain unperformed. Initial sandbox socket/cache denials and a UTF16 upstream checksum-manifest
decode issue were resolved, not hidden product regressions. No model/library/native-app update.

Earlier unchanged product checks retained below; no repeat test/build was run for this new
metadata review. Only ZIP/JSON consistency, source/owner relationships, existing artifact/report
immutability and documentation were verified on the VM.

Full local gate: **1328 passed,20 skipped,2 existing fork warnings**; Ruff/format and mypy127 files
PASS. Separate integration: **19 passed,4 deselected**. Initial sandbox attempts denied loopback
sockets; an offline editable-version sync plus authorized local-socket execution produced the
reported passing gate. This is not a production code failure concealed by a rerun.

Locked toolchain self-contained native cross-build and every bundle member/source manifest,
AMD64 Windows GUI PE headers and artifact digests PASS. Installer SHA256:
`384858ff15b5abb3aef0ea6509a63d7fd8aacd3afd155c25fe8bd65e18ee8f2b` (142227790 bytes).
All24 prior0.26.2–0.26.5 standalone products and three previous test packets verify unchanged.
Actual PowerShell parser from NuGet7.6.10 reports no syntax errors for both test scripts and
both production/test bootstrap scripts rendered from the actual C# method. Grammar checks do
not execute Windows5.1 ACL/pipe operations. Native cross-build and manifest checks do not execute
Windows/WPF, ACL creation or kernel named-pipe authentication by themselves. The new owner
Windows self-test independently confirms the synthetic suite, same-user authentication and
private extraction ACL assertion PASS; genuine UAC transition remains unqualified. No new
GPU/model family qualification or browser/network mitigation
is claimed. Stable model/library pins are unchanged.0.26.5 browser regressions remain prior
qualified evidence because the application scripts did not change in this installer-test fix.

Full disconnected application workflow remains **NOT PERFORMED/deferred**, because the owner
needs connectivity for work. No deadline, cancellation, PASS or owner risk acceptance is inferred.
No extra heavy model repeat or disconnection is required merely to correct the synthetic test.

## 8. Supported WebView2 controls and explicit tradeoffs

### Current V19 limited mitigation and operating costs

Manual main-browser filtering is available and the tested normal repair/removal path now passes.
Supported known telemetry opt-outs, regular WebView2 persistence and Evergreen servicing remain.
The accepted implementation compromise is to preserve workflow and easy disable/recovery while
blocking only the measured selector scope. Acceptance of the remaining privacy risk for public
release is still the owner's decision. No account-origin/retention guarantee follows from vendor
documentation, supported opt-outs, observed reduction or maintenance success.

The filter adds machine-scoped AppControl/firewall state, a protected ledger and UAC/restart
steps. Other Windows accounts/matching EwP copies and managed policy changes can affect this
shared boundary. Same-account controls and exact-owned cleanup avoid broad rule/policy deletion;
normal startup stays unprivileged and does not silently repair state. Nonadministrator limited
status is deliberately weaker than full administrator inventory, which itself is weaker than a
network-enforcement measurement. The shorter GUI text does not change those distinctions.

Maintaining the embedded controller, host/SDK, WebView2 Evergreen compatibility, tag selector,
rule shape, cleanup and future first-public-release transition tests is ongoing work. Component
updates/advisories/compatibility must be reviewed during functional batches and each release.
The dedicated-runtime alternative would add download/disk size and explicit runtime update
ownership; it is not automatically safer and is not adopted merely because this filter is narrow.

Data-preservation checks minimize disclosure by retaining private path/identity anchors locally
and exporting counters only. That trades byte-level integrity and custom-location coverage for
privacy and inexpensive checks. Preserved plaintext output/work remains local user data, not
an encrypted archive. Key-store contents were outside this collector, so preservation selection
and GUI feedback must not be relabelled an independent credential-store audit.

Earlier research and dated tradeoffs follow; older statements that integration/maintenance had
not yet occurred describe that review date and are superseded only by the specific V19 evidence.

V14 main-only filtering keeps the regular profile/current Evergreen and excludes native
loopback. Observed UI/player parity and finite response/TCP reduction support continuing this
smaller-footprint path. It does not stop vendor request-object creation or qualify every
transport/child/broker, hidden short session or startup-gap exchange. DNS/OS services and
component/network behavior remain separate boundaries. Production persistence, UAC, owned
policy recovery/uninstall/update/version support and native component-servicing effects are
not implemented/qualified by a temporary diagnostic. Do not deploy it silently based on this
report. Mandatory component/advisory/compatibility review on each work batch includes changed
request origin/tag scope and future owned runtime if chosen; no security-update freeze.

The completed existing-log check used same-account admin read access and changed no audit
setting or firewall rule. It returned no matching records; the historical audit state remains
unknown. This tradeoff avoids activating machine-wide logging just to obtain a better status.
It leaves direct denial evidence absent. Any later active collection/configuration requires
its own bounded design and authorization.

Microsoft's [WebView2 privacy documentation](https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/data-privacy)
describes Windows-governed diagnostic collection and APIs to control SmartScreen/crash uploads.
EwP already uses those opt-outs, disables password/autofill features and filters page navigation/
resource requests to its local origin. These page/resource controls are not an OS firewall for
every browser-process background connection. No identified public socket is labelled as required
diagnostics solely because Microsoft's generic documentation mentions diagnostics.

The documented [ExperimentationAndConfigurationServiceControl](https://learn.microsoft.com/en-us/deployedge/microsoft-edge-webview-policies#experimentationandconfigurationservicecontrol)
policy can restrict that service, but is a shared WebView2 policy under the current listed policy
path, not an EwP-only control, and does not establish a general egress guarantee. It is not
automatically changed: doing so can affect unrelated software and vendor compatibility settings.
Microsoft warns against using [browser feature flags in production](https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/webview-features-flags),
because they can change or disappear. We do not add unqualified background-networking/proxy flags
merely to improve this one test result, disable Evergreen security updates, or install a shared
WebView executable firewall rule that could break other applications.

New primary-reference context, with explicit inference limits:

- Microsoft's [Edge endpoint list](https://learn.microsoft.com/en-us/deployedge/microsoft-edge-security-endpoints)
  includes substrate.office.com for profile sign-in; the same document describes another route
  on that host for Copilot suggestions. A shared hostname cannot identify this request's purpose.
  This is Edge documentation, not proof of a particular WebView2 caller or transmitted fields.
- A first-hand [WebView2 report5760](https://github.com/MicrosoftEdge/WebView2Feedback/issues/5760)
  describes startup traffic to that host despite SSO-off, absent from NetLog. Its author reports
  an undocumented feature flag affecting runtime155; a later commenter reports it ineffective
  on157. These are other users' observations, not a Microsoft resolution or an EwP reproduction
  of that switch. Similarity supports an identity/background hypothesis, not a confirmed cause.
- EwP's source does not enable OS-account SSO; it leaves the
  [documented false default](https://learn.microsoft.com/en-us/dotnet/api/microsoft.web.webview2.core.corewebview2environmentoptions.allowsinglesignonusingosprimaryaccount?view=webview2-dotnet-1.0.3719.77).
  The API describes enabling website SSO, not a guarantee of no native identity networking.
  Effective SSO/account state was not exported by this capture. No unsupported WAM switch,
  global Edge/WebView policy or runtime downgrade is adopted as a security boundary.

The raw findings now go beyond the shared hostname: actual profile/image route strings,
OneAuth-labelled handle roots, populated opaque authorization and CID routing headers, and401
responses. These are native runtime identity exchanges despite no account feature in EwP's
reviewed application design. They are not explained by turning pyannote telemetry off. The
precise internal trigger/token source/retention is still vendor-controlled and unverified.

Supported InPrivate experiment is now **completed and rejected** for the measured configuration.
WebView2's [profile options](https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/multi-profile-support)
are a supported way to create off-record sessions, not a documented network block. Both actual
private sessions made the target requests and did not retain the synthetic storage marker after
restart. Existing GUI preferences/layouts and translation recovery depend on browser storage.
Neither the network nor persistence part of the owner's requirement is satisfied by this simple
switch. No production default migration or persistence adapter is justified by this result.

Primary references rechecked2026-12-02 still caution against production browser flags. Microsoft's
[security-tools guidance](https://learn.microsoft.com/en-us/deployedge/webview2-security-tools)
warns that disrupting child processes/folder access can break initialization and recommends
preserving Evergreen updates. These vendor documents are context, not independent proof that
EwP requires the observed account requests. Application-scoped containment or a different
renderer remain architectural research possibilities, not tested no-impact fixes. Global rules
for the shared runtime, DLL injection or blocking its security updates are not adopted.

Tradeoff: supported app-level opt-outs and local-page restrictions preserve the existing workflow
and updated vendor runtime, but do not guarantee silent/offline browser internals. F11 remains
OPEN and requires an explicit owner risk/remediation decision during EN review; no acceptance is
inferred from the general third-party software boundary. Stronger application-scoped containment
or narrower content-free tracing would need separately defined coverage and Windows validation.
AppId-only tagging has been tested with partial coverage and the temporary main-only firewall
candidate completed in V14. V15's existing-log query adds no denial record. No production
containment or packet/TLS-key capture was implemented by this review. The owner supplied existing potentially sensitive Default NetLog and native ETL for private
filtered review. NetLog body bytes were not recorded; ETL contains secret-bearing request
headers and stays private. No successful authentication or token-validity probe was attempted. Privacy-minimized output trades immediate diagnostic precision for controlled disclosure.

Other retained tradeoffs: explicit online language/model preparation and sequential synthetic
checks lengthen installation in exchange for greater offline readiness; cache-only adapters guard
known missing resources, without proving every vendor/native branch. Active+one previous runtime
bounds disk growth while retaining useful rollback. Private state/PID metadata improve recovery/
attribution without encrypting plaintext results or guaranteeing immunity from resident malware.
The stable compatible ML family retains assessed conditional third-party risks; vendor promises
are not a safety guarantee. Cloud ASR keeps variable-provider routing with deny-only policy; text
routing is explicit/model-bound. Provider declarations cannot prove actual retention or use.

## 9. Next steps and owner decisions

### Current V19 next step — owner EN and residual-risk review

1. Review this EN draft and the current result/limit table. All F01–F11, before/after steps,
   diagnostic failures, tests, third-party caveats and 145 dated advisory rows are retained.
   Decide whether the limited main-browser filter and explicit remaining F11/privacy boundaries
   are acceptable for the first release with experimental manual/OFF behavior. There is no
   default-on change proposed and no separate ML/vendor guarantee or approval campaign.
2. If the owner requests additional mitigation, scope that work against the concrete unresolved
   boundary before producing new software or tests. There is no current test/file request and
   no reason in these results to repeat successful repair/uninstall/ASR/configuration tests.
   Update and pre-public rollback trials stay excluded; future rollback starts from the first
   public release. Full disconnected app use remains deferred, not silently passed or a new gate.
3. ONLY after owner acceptance of EN, prepare the corresponding PL report and updated EN/PL
   privacy policy reflecting native runtime traffic, filter scope, local storage, cloud routing,
   known opt-outs and vendor limits. Their approval remains required; the current TXT is a draft.
4. After the agreed report/privacy approval, proceed to attestations and the formal first-release
   checklist. No push, Actions, signing/paid service, public publication or release work is
   triggered by this returned PASS series. Framework mapping follows as separate work.

No new installer is needed. The program was intentionally removed by this series; reinstalling
it is the owner's ordinary use choice after the completed absence check, not an additional test.

### Historical V18 next step — completed or narrowed by the owner

The short 0.26.9 UI series is now owner-confirmed PASS. The additional maintenance scope was
explicitly limited to repair and uninstall, now passed in V19; update/pre-public rollback were
excluded by the owner. Prior text that proposed all transition branches is not an active gate.

### Retained V17 next step (basic owner configuration series now completed)

Owner follows the NEW0.26.8 packet instructions: update/preserve models and state/save report,
initial wrapper/embedded SelfTest, enable/save/restart, ordinary limited-status check, NEW explicit
read-only verify/UAC-cancel/retry/refresh behavior, brief GUI/player, disable/OFF restart and
metadata ZIPs. Do not repeat prior enable-cancel, ASR/models, SetupOnly, deleted-output, offline,
new trace or the historical standalone read-probe SelfTest. No new raw private file is needed.
Targeted actual maintenance scenarios remain after the basic fix is checked. F11 remains OPEN.
Final EN/risk review follows corrected Windows checks; only then corresponding PL and EN/PL
privacy policy, followed by attestations/release. No push/Actions/paid call/publication follows.

### Retained V16 next step (ordinary read now completed)

Run the new read-only diagnostic as the ordinary same Windows account, **leave the filter OFF**,
and return only its metadata ZIP. No reinstall, UAC, restart, new trace or repeated transcription
is required. Then identify/correct the actual failing reader, preserve the distinction between
saved preference/elevated configuration/current verified state, and build a new immutable
candidate containing the themed confirmation. Only targeted changed Windows paths and the
still-pending relevant maintenance scenarios need follow-up; already confirmed W02/W04, local
workflow and cancelled-UAC results remain evidence. No automatic default-on adoption.

Final EN review/owner risk decisions follow corrected Windows checks. Only then prepare the
corresponding PL report and updated EN/PL privacy policy; attestations/release follow afterward.
No push/Actions/paid call, signing or broad logging change is authorized by this feedback.

### Retained V15 decision context (historical; current actions above take precedence)

W02/W04 remain complete; full disconnected application workflow stays deferred while the owner
needs connectivity. InPrivate remains rejected. The original full-group tag coverage criterion
still fails for the five untagged children. Do not repeat unchanged tag-only/model/reinstall/
offline tests or request new raw headers merely because the candidate is not a universal proof.

The owner-selected narrower candidate now completes and preserves the reported GUI/player
operations. The bounded existing-log WFP check is now complete with0 matching records and
0 reported read/scope errors. No new direct denial evidence follows, and the historical audit
state remains unknown. Do not rerun this unchanged query, request raw Security logs or
activate broader logging automatically. If direct own-rule denial proof is needed, propose
a bounded collection design and its costs first; even a positive result would qualify only
those specific decisions, not all egress.

Next assess whether this limited main-browser boundary is worth production integration. The current choice authorized a trial, not persistent policy/UAC/installer changes
or acceptance of untagged-child/broker/servicing risks. Prepare an explicit lifecycle/cost plan
before such adoption. Dedicated-runtime fallback remains authorized research if impractical;
its footprint, independent security updates and159+ ACL servicing are still explicit costs.
No maintenance freeze, broad shared-runtime block, token mutation or undocumented flag.

F11's historical automatic account-data exchange remains confirmed. New observations are
consistent with suppression but do not prove packet denial or zero disclosure. Exact vendor
trigger, account/token origin/retention, unobserved third-party paths and full offline/servicing
parity remain limited. Owner EN/risk review still precedes corresponding PL and updated EN/PL
privacy policy; attestations/release preparation follow afterward. Framework mapping is separate.
No final approval, push/Actions/signing/publication, vendor contact or paid call follows from
GUI success. All earlier findings and145 dated per-advisory rows remain unchanged below.


## Appendix A. Preserved per-advisory comparison from V3

Appendix-local F11/F12 refer to V3 dependency findings, not the current report's network F11.
The original wording below is frozen; current Windows findings/limits are in sections4–7.


The following original per-ID tables are retained verbatim as a frozen comparison, not a new scan.
Their references to pending hardware apply to V3's date; sections4–5 above add the narrower actual
Windows synthetic evidence and its limits. Conditional vendor/model risks stay under the general
third-party boundary. No original finding is removed because a new report/version exists.


All **145** original package/advisory-ID rows are retained below. Original detailed feature/path
reasoning, evidence and aliases remain in [V2 sections 8 and 13](2026-11-28-security-privacy-review-EN-v2.md)
and are not erased by an upgraded version. **130 rows in 11 packages** now meet the first scan's
reported fixed-version thresholds and have no entries for those packages in the refreshed OSV
response. This is version remediation evidence, not 130 proven exploits removed or complete runtime
qualification. **15 original Torch/Transformers rows** retain their first reachability classification
and have no claimed version remediation. New F11/F12 are described separately above.

| Package / original ID | Original feature and assessment | V3 version / action |
|---|---|---|
| aiohttp / [PYSEC-2026-4366](https://github.com/advisories/GHSA-5wr8-gcqf-gqf3) | Server initial keepalive timeout. **Not reached by inspected workflow.** | 3.14.5. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| aiohttp / [PYSEC-2026-4365](https://github.com/advisories/GHSA-494j-54xm-rwp3) | Client Secure-cookie transport scope. **Conditional / transitive HTTP client use unproven.** | 3.14.5. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| aiohttp / [PYSEC-2026-4368](https://github.com/advisories/GHSA-9xw5-w5jj-pvcg) | Server multipart descriptor exhaustion. **Not reached by inspected workflow.** | 3.14.5. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| aiohttp / [PYSEC-2026-4369](https://github.com/advisories/GHSA-f9xw-jh8m-3mwq) | Server request-target scheme trust. **Not reached by inspected workflow.** | 3.14.5. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| aiohttp / [PYSEC-2026-4370](https://github.com/advisories/GHSA-gx76-c99x-2c96) | Client parent-domain cookie scope. **Conditional / transitive HTTP client use unproven.** | 3.14.5. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| aiohttp / [PYSEC-2026-4367](https://github.com/advisories/GHSA-6cjc-53gc-5rqm) | HTTP Max-Age connection closure. **Conditional / transitive HTTP client use unproven.** | 3.14.5. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| aiohttp / [PYSEC-2026-4371](https://github.com/advisories/GHSA-pqxq-w44r-73xw) | Pure-Python server framing. **Not reached by inspected workflow.** | 3.14.5. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| aiohttp / [PYSEC-2026-4389](https://github.com/advisories/GHSA-2g87-pp6c-29x5) | WebSocket incomplete-frame buffering. **Not reached by inspected workflow.** | 3.14.5. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| aiohttp / [PYSEC-2026-4394](https://github.com/advisories/GHSA-24c4-3p7v-29cm) | Multipart base64 chunk scanning. **Not reached by inspected workflow.** | 3.14.5. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| aiohttp / [PYSEC-2026-4393](https://github.com/advisories/GHSA-xgw8-8ccx-rmqh) | Server URL-encoded form processing. **Not reached by inspected workflow.** | 3.14.5. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| aiohttp / [PYSEC-2026-4391](https://github.com/advisories/GHSA-jm3w-gw2p-xjfj) | Server add_domain wildcard matching. **Not reached by inspected workflow.** | 3.14.5. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| aiohttp / [PYSEC-2026-4395](https://github.com/advisories/GHSA-3rp8-rxj8-mvjw) | Native WebSocket frame-length arithmetic. **Not reached by inspected workflow.** | 3.14.5. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| aiohttp / [PYSEC-2026-4392](https://github.com/advisories/GHSA-5pv8-vvhc-h7jv) | Client Set-Cookie jar growth. **Conditional / transitive HTTP client use unproven.** | 3.14.5. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| aiohttp / [PYSEC-2026-4398](https://github.com/advisories/GHSA-28qf-cpwq-vmc2) | Pipelined server queue duplication. **Not reached by inspected workflow.** | 3.14.5. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| aiohttp / [PYSEC-2026-4400](https://github.com/advisories/GHSA-5rmc-48h2-hvcm) | WebSocket queue backpressure. **Not reached by inspected workflow.** | 3.14.5. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| aiohttp / [PYSEC-2026-4397](https://github.com/advisories/GHSA-pw86-h8fm-j323) | Server upgrade buffering. **Not reached by inspected workflow.** | 3.14.5. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| aiohttp / [PYSEC-2026-4399](https://github.com/advisories/GHSA-h4cc-hm5h-fmm9) | HTTP decompression member buffering. **Conditional / transitive HTTP client use unproven.** | 3.14.5. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| certifi / [PYSEC-2026-4320](https://github.com/advisories/GHSA-6q48-6c7w-9gw2) | CA bundle / compromised intermediate chain trust. **Conditional production download/TLS exposure.** | 2026.11.20. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| filelock / [CVE-2026-112940](https://github.com/advisories/GHSA-v4x8-3wr5-3wq8) | SQLite reader-writer lock journal paths (POSIX). **Not reached by inspected downloader lock choice.** | 4.3.2. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| filelock / [CVE-2026-112913](https://github.com/advisories/GHSA-9vhv-jxww-xfm5) | SQLite reader-writer lock sidecars (Windows). **Not reached by inspected downloader lock choice.** | 4.3.2. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| filelock / [CVE-2026-112907](https://github.com/advisories/GHSA-567q-5qvw-pf92) | Windows soft-lock oplock races. **Conditional cache/filesystem exposure.** | 4.3.2. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| filelock / [CVE-2026-112938](https://github.com/advisories/GHSA-m462-7rxw-wvpg) | StrictSoftFileLock directory path race. **Not reached by inspected downloader lock choice.** | 4.3.2. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| filelock / [CVE-2026-112936](https://github.com/advisories/GHSA-j8f7-rjxc-mr56) | SQLite reader-writer lock symlinks. **Not reached by inspected downloader lock choice.** | 4.3.2. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| filelock / [CVE-2026-112910](https://github.com/advisories/GHSA-8mx5-7m5m-r77g) | Windows lock ACL inheritance. **Conditional cache/filesystem exposure.** | 4.3.2. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| filelock / [CVE-2026-112909](https://github.com/advisories/GHSA-69hj-f68j-2879) | UnixFileLock existing-file truncation. **Conditional cache/filesystem exposure.** | 4.3.2. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| filelock / [CVE-2026-112911](https://github.com/advisories/GHSA-9c4x-gm8v-wgc4) | Soft lock ownership-tree adoption. **Not reached by inspected downloader lock choice.** | 4.3.2. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| filelock / [CVE-2026-112939](https://github.com/advisories/GHSA-rfpc-qcw5-3pc4) | Soft-lock stale-owner marker forgery. **Conditional cache/filesystem exposure.** | 4.3.2. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| filelock / [CVE-2026-112915](https://github.com/advisories/GHSA-cwqr-hh33-gh44) | SQLite reader-writer schema loading. **Not reached by inspected downloader lock choice.** | 4.3.2. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| filelock / [CVE-2026-112935](https://github.com/advisories/GHSA-fq56-3cx3-fjxp) | Soft-lock stale-inode/mtime identity. **Conditional cache/filesystem exposure.** | 4.3.2. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| filelock / [CVE-2026-112908](https://github.com/advisories/GHSA-6627-m3xw-93mp) | StrictSoftFileLock claim-directory permissions. **Not reached by inspected downloader lock choice.** | 4.3.2. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| lightning / [PYSEC-2026-3624](https://github.com/advisories/GHSA-qqmf-gpg7-g8gw) | Checkpoint _load_state / _instantiator execution. **Conditional production model-loading path VERIFIED.** | 2.6.6. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| multidict / [PYSEC-2026-4244](https://github.com/advisories/GHSA-54p9-h82j-f925) | items-view reflected union/subtraction reference leak. **Not reached by inspected workflow.** | 6.9.1. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [PYSEC-2026-3726](https://github.com/advisories/GHSA-3hhw-38pf-pxj6) | IPIPAN corpus reader. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [PYSEC-2026-3736](https://github.com/advisories/GHSA-3gq4-3j92-5w49) | Corpus-reader constructors / SQLite roots. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [PYSEC-2026-3739](https://github.com/advisories/GHSA-cw6x-m8jw-qmrh) | FeatStructReader recursive grammar. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [PYSEC-2026-3738](https://github.com/advisories/GHSA-ww6m-cw3f-q94g) | PorterStemmer long-token processing. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [PYSEC-2026-3735](https://github.com/advisories/GHSA-x99w-6fgc-pmfw) | AllowlistUnpickler namespace resolution. **Path-specific / unsafe loader not reached in inspected Punkt branch.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [PYSEC-2026-3737](https://github.com/advisories/GHSA-p4rw-rvv2-7xwr) | Corpus-reader symlink paths. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [PYSEC-2026-3741](https://github.com/advisories/GHSA-f794-5jv7-7672) | Downloader extraction into existing hardlinks. **Conditional setup/download exposure.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [PYSEC-2026-3740](https://github.com/advisories/GHSA-8mgp-746c-j5xp) | Model artifact path APIs. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [PYSEC-2026-3733](https://github.com/advisories/GHSA-6ww7-3frv-cqxh) | Proxied pathsec HTTP requests. **Conditional setup/download exposure.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [PYSEC-2026-3749](https://github.com/advisories/GHSA-m4rf-3fr8-xwx3) | Java per-call JVM options. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [PYSEC-2026-3748](https://github.com/advisories/GHSA-97qj-x29f-37w7) | XML internal entity parsing. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [PYSEC-2026-3751](https://github.com/advisories/GHSA-w3v8-gmh9-3wv7) | tgrep caller regex. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [PYSEC-2026-3752](https://github.com/advisories/GHSA-8mpw-7fpc-4gqj) | Pl196x TEI regex parsing. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [PYSEC-2026-3790](https://github.com/advisories/GHSA-cv22-g7mw-8v73) | Crubadan language-table paths. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [PYSEC-2026-3789](https://github.com/advisories/GHSA-f833-7jw8-xwrv) | Framenet frame path traversal. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [PYSEC-2026-3868](https://github.com/advisories/GHSA-6hwm-xvph-95vm) | Graphviz dot program lookup. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [PYSEC-2026-3871](https://github.com/advisories/GHSA-vp2x-qp44-57v7) | XMLCorpusView fragment scanning. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [PYSEC-2026-3867](https://github.com/advisories/GHSA-5gh2-94qg-qppq) | AllowlistUnpickler dotted global traversal. **Path-specific / unsafe loader not reached in inspected Punkt branch.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [PYSEC-2026-3869](https://github.com/advisories/GHSA-ff5c-cp5c-9wjf) | RecursiveDescentParser search. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-126303](https://github.com/advisories/GHSA-8fx7-8jr8-84rv) | SteppingRecursiveDescentParser search. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-126304](https://github.com/advisories/GHSA-qg35-44qx-7vrr) | YCOECorpusReader nested roots. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-126300](https://github.com/advisories/GHSA-ffr9-mgrr-wcvr) | TreebankWordTokenizer span quote restoration. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-126301](https://github.com/advisories/GHSA-gpwc-27cw-rh9r) | LegalitySyllableTokenizer vowels. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-126295](https://github.com/advisories/GHSA-fg9w-wfp5-j933) | BllipParser native model paths. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-126298](https://github.com/advisories/GHSA-r53h-rw34-8h97) | Tree.chomsky_normal_form wide nodes. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-126299](https://github.com/advisories/GHSA-89p3-fcch-88ph) | CCG lexicon width parsing. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-126297](https://github.com/advisories/GHSA-v8f3-6phw-6mh9) | CoNLL SRL column scanning. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-126302](https://github.com/advisories/GHSA-xmfg-f9cm-w86q) | chat80 SQLite query path. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-126296](https://github.com/advisories/GHSA-59f9-gqg8-mqpj) | MaxEnt parameter load/save paths. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-128134](https://github.com/advisories/GHSA-7mxv-7h3q-9324) | DependencyGraph Graphviz program lookup. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-129231](https://github.com/advisories/GHSA-q4c8-9gwf-255x) | SeekableUnicodeStreamReader long lines. **Uncertain transitive data-reader reachability.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-129222](https://github.com/advisories/GHSA-rh8m-wqhc-qmrf) | DependencyGraph tree/triples recursion. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-128140](https://github.com/advisories/GHSA-pcm8-fqjx-rvx8) | Downloader package-index parsing. **Conditional setup/download exposure.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-129227](https://github.com/advisories/GHSA-63wh-5r5m-wxr7) | Tree.fromlist recursion. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-129230](https://github.com/advisories/GHSA-53pg-5qp8-mhvr) | WordNet hypernym walks. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-129221](https://github.com/advisories/GHSA-9ffx-rrgx-mhgx) | Weka ARFF label encoding. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-129232](https://github.com/advisories/GHSA-cj8f-5fp3-6m88) | XMLCorpusView nested contexts. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-128139](https://github.com/advisories/GHSA-j8g8-j4j7-8j54) | XMLCorpusView entity expansion. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-129224](https://github.com/advisories/GHSA-3h95-x772-4765) | CCG bracket recursion. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-129234](https://github.com/advisories/GHSA-cc5r-64rf-75hg) | Prover9/Mace program paths. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-129223](https://github.com/advisories/GHSA-8846-p9w9-5frf) | WordNet Synset tree traversal. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-129226](https://github.com/advisories/GHSA-w3pv-xfw4-ghr7) | Semantic-logic type recursion. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-129225](https://github.com/advisories/GHSA-xfcv-m889-fmqg) | DependencyGraph recursion. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-129229](https://github.com/advisories/GHSA-32p6-cwhc-8r78) | TokenSearcher caller regex. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-129228](https://github.com/advisories/GHSA-f2h2-f4fc-p978) | Toolbox settings-tree recursion. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-129233](https://github.com/advisories/GHSA-w674-vqhw-g3pg) | Corpus view metadata path checks. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-128136](https://github.com/advisories/GHSA-c59x-vh6j-3w8v) | AllowlistUnpickler NumPy global resolution. **Path-specific / unsafe loader not reached in inspected Punkt branch.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-128137](https://github.com/advisories/GHSA-g58v-j9g9-5gfg) | CorpusReader absolute paths. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-128135](https://github.com/advisories/GHSA-wr3g-j6qj-xpgh) | Downloader ZIP extraction boundary. **Conditional setup/download exposure.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| opentelemetry-api / [CVE-2026-114603](https://github.com/advisories/GHSA-xcq7-p3pf-p88h) | TraceState.from_header. **Not reached by inspected inbound HTTP path.** | 1.45.2. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| opentelemetry-api / [CVE-2026-126360](https://github.com/advisories/GHSA-mf5v-w3w3-f6cg) | TraceContextTextMapPropagator.extract. **Not reached by inspected inbound HTTP path.** | 1.45.2. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [PYSEC-2026-4327](https://github.com/advisories/GHSA-4558-3h8r-v8xp) | Raw P;2L/P;4L unpacker bounds. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [PYSEC-2026-4328](https://github.com/advisories/GHSA-4rr5-89j8-mwwm) | TIFF error-path use-after-free. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [PYSEC-2026-4326](https://github.com/advisories/GHSA-27h8-gf7j-v5hc) | Empty-image rank filter storage. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [PYSEC-2026-4339](https://github.com/advisories/GHSA-v9pv-5gc8-w2m6) | Multi-frame storage mode changes. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [PYSEC-2026-4340](https://github.com/advisories/GHSA-4rm8-3hmm-39fg) | PILfont signed text-width arithmetic. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [PYSEC-2026-4343](https://github.com/advisories/GHSA-9v9v-9qvf-h2hj) | WMF/EMF native dimensions. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [PYSEC-2026-4334](https://github.com/advisories/GHSA-pchr-8j38-3x4p) | TIFF palette encoder bounds. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [PYSEC-2026-4337](https://github.com/advisories/GHSA-p8hx-v2p6-rp84) | MPO/DCX frame-size checks. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [PYSEC-2026-4341](https://github.com/advisories/GHSA-3j72-p6qg-6xp7) | TarIO negative archive sizes. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [PYSEC-2026-4330](https://github.com/advisories/GHSA-5x8w-8jj5-q52h) | FlashPix JPEG tile output bounds. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [PYSEC-2026-4338](https://github.com/advisories/GHSA-g842-9rc4-69pw) | SPIDER frame-size checks. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [PYSEC-2026-4335](https://github.com/advisories/GHSA-xgh8-jp6q-p5x8) | XBM header regex. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [PYSEC-2026-4336](https://github.com/advisories/GHSA-654x-cwwv-5j9c) | Arrow image-row alignment. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [PYSEC-2026-4331](https://github.com/advisories/GHSA-7mwm-ghpf-9vrm) | Affine-scaling allocation cleanup. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [PYSEC-2026-4332](https://github.com/advisories/GHSA-8g5g-8vmr-9782) | JPEG draft decode width. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [PYSEC-2026-4329](https://github.com/advisories/GHSA-58r4-6rv3-gfh8) | ImageMorph empty-width input. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [PYSEC-2026-4333](https://github.com/advisories/GHSA-cp9v-662q-vvx9) | Image.merge first-band validation. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [PYSEC-2026-4342](https://github.com/advisories/GHSA-g4qv-2jxx-769h) | Nested EXIF header copying. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [PYSEC-2026-4363](https://github.com/advisories/GHSA-xvh5-g6gv-559v) | TIFF encoder tag argument types. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [CVE-2026-112895](https://github.com/advisories/GHSA-p4wg-p73j-c528) | PDF append page-tree recursion. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [CVE-2026-112400](https://github.com/advisories/GHSA-65qm-jvmh-6pqg) | GIF rejected frame-size reuse. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [CVE-2026-112897](https://github.com/advisories/GHSA-q45j-58j2-45rg) | TIFF truncated-strip memory disclosure. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [CVE-2026-112395](https://github.com/advisories/GHSA-462x-pgg6-55fp) | Tiled TIFF decode rows. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [CVE-2026-112404](https://github.com/advisories/GHSA-c6hw-5grf-ff96) | TIFF tile/RGBA output bounds. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [CVE-2026-112899](https://github.com/advisories/GHSA-vx6w-vv9f-6gvg) | EPS Ghostscript render size. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [CVE-2026-112900](https://github.com/advisories/GHSA-w889-685w-c8fh) | EPS Ghostscript filename options. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [CVE-2026-112893](https://github.com/advisories/GHSA-j4m9-6w36-pw47) | FreeType stroke cleanup. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [CVE-2026-112891](https://github.com/advisories/GHSA-fc9g-5qg7-mf45) | GIF save comment concatenation. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [CVE-2026-112390](https://github.com/advisories/GHSA-22hg-r758-rrw9) | MIC frame-count cycles. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [CVE-2026-112401](https://github.com/advisories/GHSA-74r2-7ff9-mjj2) | GIF read comment concatenation. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [CVE-2026-112391](https://github.com/advisories/GHSA-254f-3936-288h) | PDF append object recursion. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [CVE-2026-112894](https://github.com/advisories/GHSA-jg86-v3jv-hrpm) | PDF save_all object ID complexity. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [CVE-2026-112406](https://github.com/advisories/GHSA-f2g6-542v-9j58) | PDF page-parent cycles. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [CVE-2026-112399](https://github.com/advisories/GHSA-5xm2-6676-qcp9) | APNG disposal allocation. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [CVE-2026-112892](https://github.com/advisories/GHSA-gg2r-wvfm-q9rx) | MSP RLE expansion. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [CVE-2026-112393](https://github.com/advisories/GHSA-332p-7hrc-92wf) | TIFF in-memory encoder buffer. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [CVE-2026-96638](https://github.com/advisories/GHSA-24rc-8hj2-v98c) | BMP RLE expansion. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [CVE-2026-96640](https://github.com/advisories/GHSA-mrfp-p49p-3hf2) | PDF append page-tree complexity. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [CVE-2026-96778](https://github.com/advisories/GHSA-g7cr-3p24-7wf7) | JPEG comment output bounds. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [GHSA-78g4-xqwv-q3g8](https://github.com/advisories/GHSA-78g4-xqwv-q3g8) | Bundled OpenJPEG heap write. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [CVE-2026-128067](https://github.com/advisories/GHSA-xcvg-w56q-r89m) | TIFF encoder dimension-tag mismatch. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [CVE-2026-128066](https://github.com/advisories/GHSA-wqgw-9xfh-qf2g) | TIFF/EXIF overlapping-tag memory use. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pytorch-lightning / [PYSEC-2026-3967](https://github.com/advisories/GHSA-qqmf-gpg7-g8gw) | Checkpoint _load_state / _instantiator execution. **Conditional production model-loading path VERIFIED.** | 2.6.6. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| setuptools / [GHSA-xmj3-9gf7-h52w](https://github.com/advisories/GHSA-xmj3-9gf7-h52w) | Legacy wheel namespace_packages.txt path handling. **Not reached by inspected installation mechanism.** | 84.2.1. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| torch / [PYSEC-2025-206](https://www.cve.org/CVERecord?id=CVE-2025-55554) | nan_to_num integer conversion. **Not directly exposed; transitive tensor use uncertain.** | 2.8.0+cu128. Unchanged; original reachability/risk retained; no version remediation claimed. |
| torch / [PYSEC-2025-204](https://www.cve.org/CVERecord?id=CVE-2025-55552) | rot90 / randn_like interaction. **Not directly exposed; transitive tensor use uncertain.** | 2.8.0+cu128. Unchanged; original reachability/risk retained; no version remediation claimed. |
| torch / [PYSEC-2026-139](https://www.cve.org/CVERecord?id=CVE-2026-4538) | PT2 archive loading. **Not reached / affected-version ambiguity.** | 2.8.0+cu128. Unchanged; original reachability/risk retained; no version remediation claimed. |
| torch / [PYSEC-2025-203](https://www.cve.org/CVERecord?id=CVE-2025-55551) | linalg.lu slicing. **Not directly exposed; transitive tensor use uncertain.** | 2.8.0+cu128. Unchanged; original reachability/risk retained; no version remediation claimed. |
| torch / [PYSEC-2025-193](https://github.com/advisories/GHSA-vgrw-7cvw-pwgx) | unpack_sequence. **Not directly exposed; transitive tensor use uncertain.** | 2.8.0+cu128. Unchanged; original reachability/risk retained; no version remediation claimed. |
| torch / [PYSEC-2025-194](https://github.com/advisories/GHSA-rrmf-rvhw-rf47) | jit.script. **Not directly exposed; transitive tensor use uncertain.** | 2.8.0+cu128. Unchanged; original reachability/risk retained; no version remediation claimed. |
| torch / [PYSEC-2025-195](https://github.com/advisories/GHSA-qfhq-4f3w-5fph) | lstm_cell. **Not directly exposed; transitive tensor use uncertain.** | 2.8.0+cu128. Unchanged; original reachability/risk retained; no version remediation claimed. |
| torch / [PYSEC-2026-2286](https://github.com/advisories/GHSA-63cw-57p8-fm3p) | weights_only unpickler memory corruption. **Conditional checkpoint exposure; exact variant needs confirmation.** | 2.8.0+cu128. Unchanged; original reachability/risk retained; no version remediation claimed. |
| torch / [PYSEC-2026-1856](https://github.com/advisories/GHSA-63cw-57p8-fm3p) | weights_only unpickler opcode/storage checks. **Conditional checkpoint exposure; exact variant needs confirmation.** | 2.8.0+cu128. Unchanged; original reachability/risk retained; no version remediation claimed. |
| transformers / [PYSEC-2025-217](https://www.cve.org/CVERecord?id=CVE-2025-14929) | X-CLIP checkpoint conversion. **Not reached by inspected alignment workflow.** | 4.57.6. Unchanged; original reachability/risk retained; no version remediation claimed. |
| transformers / [PYSEC-2026-2288](https://github.com/advisories/GHSA-69w3-r845-3855) | Trainer RNG checkpoint restore. **Not reached by inspected alignment workflow.** | 4.57.6. Unchanged; original reachability/risk retained; no version remediation claimed. |
| transformers / [PYSEC-2026-2289](https://github.com/advisories/GHSA-29pf-2h5f-8g72) | AutoModelForCausalLM attention implementation. **Not reached by inspected alignment workflow.** | 4.57.6. Unchanged; original reachability/risk retained; no version remediation claimed. |
| transformers / [PYSEC-2026-2290](https://github.com/advisories/GHSA-fgcw-684q-jj6r) | LightGlue trust_remote_code. **Not reached by inspected alignment workflow.** | 4.57.6. Unchanged; original reachability/risk retained; no version remediation claimed. |
| transformers / [PYSEC-2026-3929](https://github.com/advisories/GHSA-xrqw-3rrv-vx5w) | Tokenizer/processor save_pretrained chat_template paths. **Not reached by inspected alignment workflow.** | 4.57.6. Unchanged; original reachability/risk retained; no version remediation claimed. |
| transformers / [PYSEC-2026-4174](https://github.com/advisories/GHSA-x9r9-c232-4q39) | load_custom_generate pre-consent download. **Not reached by inspected alignment workflow.** | 4.57.6. Unchanged; original reachability/risk retained; no version remediation claimed. |
| urllib3 / [PYSEC-2026-4177](https://github.com/advisories/GHSA-vxq7-64xx-v4gw) | Chunked-response size-line buffering. **Conditional setup/download HTTP exposure.** | 2.8.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| urllib3 / [PYSEC-2026-4176](https://github.com/advisories/GHSA-gh4c-6fx4-qh6g) | Compressed chunk streaming loop. **Conditional setup/download HTTP exposure.** | 2.8.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| urllib3 / [PYSEC-2026-4175](https://github.com/advisories/GHSA-8988-9cw3-xx77) | HTTPS proxy versus origin TLS settings. **Conditional setup/download HTTP exposure.** | 2.8.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
