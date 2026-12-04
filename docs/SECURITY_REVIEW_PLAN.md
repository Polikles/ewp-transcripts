# Security and privacy review process

This maintainer process produces a source-based internal review of actual data handling and
trust boundaries. The [published review and policies](security/README.md) are the public baseline.
Framework applicability/mapping is separate and must not be presented as an independent audit.

## Review scope

- Native Windows/browser/CLI entry points, local API boundaries and child-process ownership.
- Recordings, transcripts, outputs, drafts, saved work, profiles and temporary/cache files.
- Credential acquisition, transmission, memory/environment/IPC use and OS-user storage.
- Optional cloud transfers, exact consent, selected provider routing and retention declarations.
- Dependency/model downloads, telemetry controls, native runtime and OS network activity.
- Installation, update, repair, rollback, removal, logs/reports and failure/crash preservation.
- Build/publication Actions, provenance and release integrity.
- Development VM authentication (PAT/deploy keys/other actual mechanism), credential scope and
  storage, privileges, account access, lifecycle and compromise tradeoffs. Do not print secret values.

## Findings and evidence

Describe the concrete reachable path, effect on privacy/security or workflow, reproducible checks,
remediation, residual limits and explicit tradeoffs. Compare initial and later reviews: what was
inspected, found, changed and retested. A scanner count alone is not proof of an exploitable path.
Separate observed facts, source analysis, vendor declarations and unperformed tests. Third-party
code/ML/runtime behavior remains a boundary even after reasonable checks.

Use synthetic input and the least required collection scope. Raw captures can contain account
metadata or credentials; keep them private and publish only reviewed content-free evidence.
Windows scenarios belong in a bounded test plan, not an instruction to disable OS safeguards.

## Reports and publication

Drafts/intermediate reports are versioned in security/archive and committed separately. Final
reports are self-contained in security/, with corresponding EN/PL versions. Obtain maintainer
review before publication; preserve earlier versions and explicitly record revisions. Operational
notes and task assignments belong in TODO/roadmap/checkpoints, not the report's product guidance.

Privacy policy text must follow verified storage/transfers/retention and actual contact details.
Review both languages and record the actual first-publication/revision effective date independently
of application release. Do not invent legal roles or provider guarantees.

## Separate framework mapping

Assess applicable frameworks before producing a mapping (including ISO 27001/42001, GDPR and
other relevant candidates). Describe applicability, scope, evidence gaps and limitations for
this project; do not equate feature controls with organization-wide conformity. Track the work
in the roadmap and publish separately from the general report after review.
