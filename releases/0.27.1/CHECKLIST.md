# 0.27.1 candidate checklist

Status: unpublished candidate. Publication has not been approved; no tag has been created.
Application source18f4ece00719abe2ea46572f9ced3f798197df1d; run47327920895 SUCCESS.
Final-byte identities are in [release.json](release.json); reviewed publication remains false.

| Area | Result / remaining work |
|---|---|
| Profile/saved-work correction | Implemented: HEX normalization, source/legacy identity, preserving edited work, distinct names, IO rollback, selection versus active save target and asynchronous serialization. |
| Local checks | 31 profile unit cases and eight full Chromium cases PASS; seven missing/damaged-record recovery cases PASS; integration19PASS/4deselected. Full gate in linked evidence. |
| Components/privacy | Dated exact-lock OSV/release/compatibility review; existing assessed advisory IDs and dependency/model/runtime pins retained. No new egress or credential transfer. Local UUID aliases are private metadata. |
| Native packaging/attestation | PASS build/installer50 checks/filesystem18/six desktop phases/AMD library import; all9 final subjects independently verified with gh2.106.1. Exact archive retained on VM. |
| Windows profile regression | PENDING focused maintainer trial using tests/manual/profile-saved-work-v2. No unrelated ASR/filter/maintenance repeat required. |
| Documentation | README complete EN then PL; all30 offline help pairs match. Public recommendations aligned; actual hardware support unchanged. |
| Release body | Concise English changelog plus instructions link. Existing0.27.0 assets/descriptions stay immutable. |
| Signing | Unsigned, disclosed. Attestations are provenance, not Authenticode or a safety verdict. |
| Approval/publication | PENDING explicit approval of final reviewed candidate, source tag and owner-only publication workflow. No automatic release. |
| Post-publication | PENDING anonymous downloads/hash/provenance checks, index/latest update and separately authorized Pages link update. |

Evidence: [profile correction](../../docs/checkpoints/2026-12-04-profile-saved-work.md),
[aggregate checks](../../docs/checkpoints/2026-12-04-profile-saved-work.evidence.json),
[component review](../../docs/checkpoints/2026-12-04-profile-components.evidence.json).
Public text: [release body](RELEASE_BODY.md). Process: [publishing](../../docs/PUBLISHING.md).

Final qualification/retention: [delivery receipt](../../docs/checkpoints/2026-12-04-profile-delivery.evidence.json).
Owner ZIP: deliveries/ewp-0.27.1-profile-fix/EwP-test-profilu-0.27.1.zip (project parent).
The first native run exposed an obsolete harness assumption about draft names; corrected native
checks cover both allowed draft-name close and refused actual save failure. The failed run is
recorded in the task checkpoint; its candidate was not distributed. Public approval remains pending.
