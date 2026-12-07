# TODO and backlog reconciliation — 2026-12-07

Scope: review existing plans against delivered/accepted work through public **0.29.9**.
No product code, website content, workflow permissions, security report or privacy-policy text
is changed, and no new feature batch starts. This is planning maintenance, not a component scan.

## Findings and corrections

The previous TODO contained 1,000+ lines of mixed current tasks and historical handoffs. Some
unchecked entries still requested pre-first-release security decisions, AppId trials, report
approval and publication that had since completed. The roadmap's remaining-work table still
listed Quick update, hardware policy and CLI as future, and Ollama/dictionary comparison as pending.

Exact prior TODO/roadmap bytes and SHA256 records are
[archived](../../archive/project-status/2026-12-07-plan-review/README.md).
The new [TODO](../../TODO.md) is the action list; the [roadmap](../99-roadmap-v2.md) describes scope,
dependencies and responsibility without replaying intermediate trials as new requirements.

| Earlier apparent open item | Verified disposition |
| --- | --- |
| First release, attestations, Pages, publication actions | Complete through 0.29.9; [latest live closure](2026-12-07-release-0299-pages-live.md). |
| Profile/plan recovery and import failures | Fixed/owner accepted in 0.27.1/0.27.2 and later 0.29.x snapshot reconciliation; limited to recorded scopes. |
| Quick update, hardware policy, zoom and CLI/docs | Complete in public 0.28.2; [batch evidence](2026-12-04-four-features.md) and [closure](2026-12-05-release-0282-pages-live.md). Store-specific package/wizard is not implemented. |
| Ollama format/numeric failures, startup and dictionary storage | Functional follow-ups accepted and delivered in 0.29.9. [Owner acceptance](2026-12-07-ollama-owner-pass.md). Low correction usefulness remains a limitation, not an unstarted integration. |
| Dictionary comparison | Owner supplied short-source and longer S2E6 runs with/without dictionary. Functional comparison is performed; no independent semantic-quality score or broad benchmark is inferred. |
| F01/F03/F05/F07/F10 and final review approval | Delivered controls/tests and accepted limitations in [final EN v20](../security/2026-12-03-security-privacy-review-EN-v20.md). Old pending Windows/report steps are historical; no blanket offline/network/ACL/platform pass is invented. |
| F11 AppId trial/reconciliation/runtime fallback | Investigation, limited filter and repair/uninstall acceptance complete in report v20. Full isolation/direct packet-denial proof was not established. Separate runtime remains a conditional possibility, not the next automatic task. |
| Every-release checkbox lists | Recurring procedures, not unimplemented features. Existing CI/build/native/provenance/publication gates are delivered; remaining automation gaps are a separate assessment. |

## Retained plan

Bounded follow-ups: DOC-WORKFLOW-01, PRIV-LOC-01, GUI-ADV-PROMPT-01 and the remaining release
checklist automation assessment (REL-AUTO-01, a tracking label for an already retained task).
Independent research: SEC-02 frameworks, STORE-01 MSIX/Store and later free signing (SIGN-01).
Optional product work: E11 timing, R07 channels, R09 bounded preparation/separate poor-audio mode,
R10 subtitles and R11 non-speech authoring/experimental detection.

Keep artist-dependent illustrated manuals, suitable reference material, unavailable physical GPU
validation and explicitly unperformed full-disconnect/cross-platform transfer scopes separate.
Preserve cancelled topics as removed. Do not silently restore benchmarks, GTX1070, Scribe/MAI,
Docker, highlighting or another runtime project. No new priority order is imposed.

PRIV-LOC-01 remains for the next policy revision, as already recorded in the
[0.29.9 data-handling delta](../../releases/0.29.9/DATA_HANDLING_REVIEW.md). Existing v2/report
versions and dates remain unchanged. The workflow overview already exists in prose; the requested
complete described EN/PL diagram is still pending. Advanced prompt editors are not delivered.

Owner decisions/actions are needed only when selecting/implementing a next batch, approving a
policy/publication or handling accounts and necessary Windows/model/audio checks. This review
does not create a new mandatory risk-acceptance, manual regression or publication action.

## Handoff and verification

A single current Polish copy is available outside Git at
`/home/linuch/project-ewp/PLAN-EwP-AKTUALNY.txt`; its prior long narrative remains outside Git in
`deliveries/ewp-plan-review-2026-12-07/PLAN-before-review.txt`. The repository documents remain EN.
[Paired evidence](2026-12-07-plan-reconciliation.evidence.json) records source snapshots, scope,
requirement reconciliation and documentation checks. Release/app/site/security originals are
unchanged. No Actions dispatch, app build, inference or external API test is required by this edit.

Validation: **46 local links/anchors checked**, both snapshots match their recorded Git source
byte-for-byte, all 14 retained planned IDs appear in TODO and roadmap, and diff checks pass.
No app/site/release/security inputs changed. No application, model or OS test is claimed.
