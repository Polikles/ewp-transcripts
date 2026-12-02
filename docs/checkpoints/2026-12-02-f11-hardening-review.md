# F11 supported InPrivate experiment reviewed — 2026-12-02

Supersedes pending Windows execution in [probe checkpoint](2026-12-01-f11-hardening-probe.md).
Owner reports synthetic SelfTest PASS and full automatic four-run probe. Supplied metadata ZIP
8217 bytes, SHA256`d4a66c844ad700aa93739fb7ccd730e2c05bbfd9ebe1eeb89e0b4a55f581ca10`,
exactly nine expected JSON members, valid CRC/bounds; no raw ETL/browser profile. Private input
remains incoming/f11-hardening-v1, mode0600. No new raw/private-file request is needed.

## Measured result

| Case | Mode read-back | Seconds observed | Target request events |401 response events | Marker before → after |
|---|---|---|---|---|---|
| A1 | regular |35.08 |0 |0 | absent → regular-marker |
| B1 | InPrivate |35.39 |4 |4 | absent → private-marker |
| B2 | InPrivate |35.07 |4 |4 | absent → private-marker |
| A2 | regular |35.41 |4 |4 | regular-marker → regular-marker |

Each nonempty case: two image and two profile Event104 records associated by collector with
substrate.office.com;17 metadata events (101×4,103×4,104×4,203×4,305×1). GET occurs in multiple
phases: eight method labels are four requests, not eight. Four response-code events401 with
declared response ContentLength0 each nonempty case. Reduced metadata omits handles/headers,
so this review does not independently re-pair response handles or verify current auth values.
Prior V11 Bearer/CID evidence remains separate, not recaptured by the new five-ID filter.

Runtime158.0.4370.45 throughout, SDK1.0.4370.26, source4d8c004. Private getters true in B1/B2,
SSO request false, page ready/storage works all four. Four distinct host/browser PIDs. Normal
STOP each run;0 reported scope/unresolved-target/loss/read/socket errors. Startup gap0.6531–
0.6887s. All51 retained events agree with reported provider/PID/eventID/enabled time bounds;
exported counts reproduce console classification. B1 events2.8187–3.0063s after enable,
B2 2.2552–2.4325s, A2 2.2280–2.4079s. Observation140.95s;230 socket rounds/322 repeated public
IPv4 rows, one endpoint443 overall, all supplied owner-match flags true. Not upload counts.

**Reject plain InPrivate as a blocker/persistence-preserving mitigation.** Both private runs
made target requests; each lacked its predecessor's storage marker. Ordinary A2 retained A1's
marker. Existing app uses localStorage for preferences/layout/recovery: do not switch default
or build a persistence adapter solely for this failed network candidate.

A1's empty capture prevents a two-positive-control rate-reduction comparison and cannot prove
silence or causality. Positive B1/B2 evidence still disproves suppression in those measured
runs. Finite/PID-startup/main-process/WinINet/IPv4-TCP scope remains; no children/brokers/other
API/UDP/IPv6 or zero-egress claim. This separate WPF/.NET Framework host differs from app.NET10;
no full real-app feature parity, forced cleanup/failure or universal Windows qualification.

## Validation and handling

Independent bounded ZIP/JSON review on Linux checks exact members/CRC, mode/runtime/canaries,
retained provider/PID/time/ID scope, counts and summary; PASS. Ten mutated-copy rejection checks
PASS: wrong PID/provider/header event/count/mode/unknown secret field/summary/missing case/loss/
late startup. Content-free aggregate projection only, no PID/address/SID/header/credential/path
values in repo. Curated method/evidence retained privately under private-reviews/2026-12-02-
f11-hardening-review. Actual ETL not requested/read; OS/collector output not independent attestation.
No code change or broad Python/model rerun needed for documentation/evidence-only follow-up.

EN v12 DRAFT archived alone in local commit51f8a21:
[report](../security/archive/2026-12-02-security-privacy-review-EN-v12.md).
V1–V11 and complete frozen145-row Appendix A remain byte-identical; delivery unchanged.

## Next / authority

F11 confirmed native account-data exchange remains OPEN for mitigation/residual acceptance.
Owner authorized research first, not risk acceptance. Plain supported InPrivate is now tested
and rejected. No repeated unchanged capture/raw upload/reinstall/model/offline test requested.
Other remedies not disproved; supported vendor fix or genuinely app-scoped containment/different
renderer would need separately bounded design/effectiveness/functionality evidence. Avoid global
shared-runtime blocks, undocumented production flags and vendor security-update freezing. No
vendor message/issue/comment sent; explicit owner authorization is needed for external contact.

Owner reviews ENv12 and chooses whether retain documented residual for initial release or expand
research scope. No automatically added architectural/release gate. Final EN acceptance precedes
PL and EN/PL policy, then attestations/release. W02/W04 complete; full disconnected app deferred.
No app/profile/model/version changes, build, push/Actions/publication/policy/paid calls. Cumulative
provider spend USD0.0291461230985028369 unchanged. Diagnostic/profile raw stays local to owner.

Final local checks: previous archived reports compared byte-for-byte to fb00ebe; complete
145-row Appendix A identical; report51f8a21 contains ONLY ENv12. Affected local Markdown
links (URL-decoded), evidence JSON, unchanged diagnostic ZIP digest/CRC and git diff --check PASS.
No broad product gate repeat for documentation-only changes. Owned review scratch removed;
content-free reviewer method/aggregate retained privately. No private raw/header access.
