# F11 existing-log review: successful query, no matching recorded denial — 2026-12-02

## Outcome

Owner reran the unchanged WFP-log v1 helper as same-account administrator against the
original main-filter v4 run. The earlier ordinary-user preflight stop is explained and
resolved. Actual status NO_MATCHING_RECORDED_DENIALS; this is a completed read, not a
failed test or a filtering verdict. F11 remains OPEN. Product/runtime/models/defaults,
audit/firewall settings and delivered kits are unchanged. No new capture or raw request.

## Evidence and narrow qualification

[Content-free evidence](2026-12-02-f11-wfp-log-review-evidence.json).
ZIP382bytes, SHA2562930fd5438c0c31c3de24f6f4c6d7e53f4215ecf96a0fdf347ee5af4f45cb19f;
CRC PASS, exactly wfp-log-summary.json, same JSON as the separately supplied file.
74.9-second query window agrees with earlier74.86-second trace within0.04seconds;
13 original trace events rechecked. readErrors/scopeErrors0. Matching denials, own-rule
denials and own-rule non-loopback TCP443 denials all0. No raw inclusion, policy change,
new capture or whole-application isolation claimed by the helper.

The reported Windows original-run/private-folder/preflight/time/identity/query/export path
completes. Positive Security-record parsing and actual FilterOrigin fields remain untested.
originUnavailable=0 has an empty denominator: it does not prove the field was available.
Historical audit settings/retention are unknown. Do not conclude that logging was off,
that no connection was attempted or that nothing was blocked. No direct own-rule WFP
decision has been obtained.

[Microsoft FilterOrigin](https://learn.microsoft.com/en-us/windows/security/operating-system-security/network-security/windows-firewall/filter-origin-documentation)
rechecked2026-12-02: rule-origin audit fields require relevant logged events. The page's
configuration commands were not executed. This is a source/coverage review, not a new
component scan; no dependency was changed. Mandatory component/update/compatibility and
future owned-runtime servicing/cost policy remains applicable.

## Comparison and remaining work

[Completed main-filter review](2026-12-02-f11-main-filter-review.md) remains separate evidence:
54 passing guards across three snapshots; main tagged but5children untagged;4known request handles,
0 response events/0 Established non-loopback samples; normal cleanup; owner GUI/player PASS.
These observations support suppression but do not prove causality, packet denial or zero
egress. This empty log result neither reverses nor upgrades those observations. Earlier
confirmed automatic profile/image/Bearer/CID exchange remains in the historical findings.

Next prepare a lifecycle/cost/compatibility proposal for this main-only boundary before
production adoption: same-account helper UAC, owned persistence/recovery/disable/uninstall,
Windows/GPO/firewall support, Evergreen servicing and actual queue/cloud/CLI regressions.
No broader shared-runtime block, hidden profile migration, update freeze or token change.
Dedicated runtime remains a fallback with footprint and independent servicing costs.
If direct kernel-denial evidence is needed, design bounded collection/privacy/cleanup first;
no automatic global audit enablement or fresh live activation follows from an empty query.

Owner has no additional test/file request now. Do not repeat unchanged read-only/main-filter/
tag/model/reinstall/offline tests or ask for raw EVTX/logs. W02/W04 complete; disconnected
workflow remains deferred. No acceptance of F11 residual risk or final report/policy inferred.
EN review/acceptance precedes PL+EN/PL policy, then attestations/release. NO PUSH/Actions/paid calls.

## Recordkeeping and checks

[ENv15 draft](../security/archive/2026-12-02-security-privacy-review-EN-v15.md) is archived in its
own local commit. V1–V14 and all145 advisory rows are preserved; Appendix A is byte-identical
to v14. Input exact-members/CRC/hash/JSON/counter/time consistency checked independently
using Python standard library only. Repository gate and final commit references are recorded
below after completion. No private raw material, identifier, process ID, address or credential
is added to Git.

Local gate after all new link targets exist:1344 passed/20 skipped/2 existing fork warnings;
Ruff,324-file format check and mypy127 files PASS. No code change or new integration/GPU test;
previous19 integration passes remain prior evidence. Report-relative links resolve; original
v14 and complete advisory appendix remain unchanged. No new build, upload or system-policy action.

ENv15 archived ALONE in local commit `0a5ef85`; no push. Prior report/kit files untouched.
