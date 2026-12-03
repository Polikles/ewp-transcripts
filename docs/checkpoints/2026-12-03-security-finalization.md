# Security review finalization — accepted substance, standalone EN/PL and policy drafts

2026-12-03. The owner accepts EN v19 and the disclosed remaining limitations, requires a
self-contained final report and specifically requires stating that full offline operation cannot
be guaranteed despite measures limiting external dependency connections. This is report/risk
acceptance, not a new whole-egress result or automatic policy/release approval.

## Work delivered

Final consolidated [EN v20](../security/2026-12-03-security-privacy-review-EN-v20.md) and
[PL v20](../security/2026-12-03-security-privacy-review-PL-v20.md), each in its own local commit
under the parent security directory. Both contain the scope/method/physical-machine threat model,
architecture diagram and prose, data inventory/locations/retention, HF/OR/local capability lifecycle,
F01–F11 first state/actions/evidence/residual decisions, supported telemetry controls, cloud consent/
routing, offline preparation compromise, F11 attribution/filter scope/cost, compatibility/version
triage, VM SSH/helper/connector/CI separation, actual tests/failures/corrections, evidence hashes,
accepted tradeoffs, unperformed/excluded cases and next steps. Important facts do not require
opening archive/checkpoint files; those are optional corroboration only.

All 145 original advisory rows are present in EN exactly as in accepted v19. PL translates all
145 affected-feature/assessment/action rows, preserving IDs/links/order/versions and classifications.
DEP-MAKO and DEP-PILLOW retain V3-local F11/F12 under distinct names, avoiding collision with network
F11. The report explains dated thresholds/OSV counts and narrower later Windows evidence; no fresh
scan or universal remediation claim. Archive reports and the original policy draft are unchanged.

Updated plain-text policies [EN v2](../security/privacy-policy-EN-v2.txt) and
[PL v2](../security/privacy-policy-PL-v2.txt) are separate DRAFTS awaiting owner approval, with no
invented effective/publication date. They explain actual local plaintext/copies, OS secret store
and transient token limits, optional cloud/API transfers and provider declarations, setup traffic,
known opt-outs, observed native account traffic, optional/default-OFF main-only filter, lack of full
offline guarantee, deletion steps/limits, support attachments and external development tools.
No fixed automatic support-attachment expiry, encryption or legal role is invented. Confidential
support handling/retention should be agreed before transfer. Contact is the approved Damian Szczęch,
szczech.dam+transcripts@gmail.com. Framework/legal-role mapping remains separate future work.

README/current artifact examples and technical/privacy/offline/release docs link the reports/drafts
and no longer assert a universal no-telemetry/no-network guarantee. Product version/source, all
existing installers, telemetry/filter defaults and provider/OS permissions are unchanged.
Owner does not need to repeat the passing Windows series or approve the same residuals again.
Only updated policy approval remains before the agreed attestations/release stage. No push,
Actions, attestations, paid provider/service, framework analysis, publication or new build occurs.

## Evidence and validation

This is documentation/translation work. Validate exact archive immutability, all original advisory
rows/IDs/version/classification mapping, EN/PL section/findings/critical facts and numeric/hash
parity, policy coverage/pending status/contact, new local links, JSON, privacy projection and diff.
Inspect new report text against the accepted source/evidence, including no actual disconnected GUI
or kernel denial claim. No new application test/advisory campaign is represented. Each report is
committed alone. Build a small source-documents-only ZIP with exact member/hash/CRC verification;
include no app/installer, raw trace, PRIVATE-session, personal paths, recordings or secrets.

Review scripts/receipts/frozen-hash manifest remain private in the dated workspace review folder.
Final report and delivery hashes/commit identities are in the paired content-free evidence/receipt.
Next: owner reviews the updated EN/PL policy; after approval, separately plan and perform the
already agreed attestations/release work with its own checks and publication authorization.

## Verified document packet

Committed document source 1133c0df75051756d6abd126e952a5e571ae2828; EN and PL reports are separately
committed as 591087a and 70dca0f. Workspace artifact
`deliveries/ewp-security-final-v20/EwP-security-review-v20-EN-PL.zip`, 64,896 bytes, SHA256
`c0fafb9fa0bda6af13f86cbc3613f5480ea56fa613e651a0c899b923a8364b7b`.
[Delivery receipt](2026-12-03-security-finalization-delivery.json).
Exactly six members: both final reports, both pending-approval policies, Polish README and SHA
manifest. CRC, manifest, exact member set and committed document byte identity pass. No scripts,
installer or private evidence. The owner can read each report/policy independently; archive links
remain optional detail. Owner policy approval is next, not another report-risk/Windows campaign.
