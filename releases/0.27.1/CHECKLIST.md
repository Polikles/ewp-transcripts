# 0.27.1 candidate checklist

Status: unpublished candidate. Publication has not been approved; no tag has been created.
Application source/run/final-byte identities will be recorded in release.json after verification.

| Area | Result / remaining work |
|---|---|
| Profile/saved-work correction | Implemented: HEX normalization, source/legacy identity, preserving edited work, distinct names, IO rollback, selection versus active save target and asynchronous serialization. |
| Local checks | 31 profile unit cases and eight full Chromium cases PASS; seven missing/damaged-record recovery cases PASS; integration19PASS/4deselected. Full gate in linked evidence. |
| Components/privacy | Dated exact-lock OSV/release/compatibility review; existing assessed advisory IDs and dependency/model/runtime pins retained. No new egress or credential transfer. Local UUID aliases are private metadata. |
| Native packaging/attestation | PENDING trusted workflow build, actual Windows checks and final-byte provenance verification/retention. |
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
