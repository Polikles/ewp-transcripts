# Documentation scope and consistency review — 2026-12-04

## Scope

The review covers current product/user instructions, technical reference and maintainer procedures
under docs, the root README, the package README template, Instructions and WSL source-setup guides.
Website recommendation text and packaged offline-help copies are reconciled with the same advice.

Dated security reports/policies, original licenses, workbooks, archived findings and test evidence
are historical/versioned records. They retain their original bytes; the index identifies their
role rather than importing their old project status into user guidance.

## Reconciliation

| Area | Current documentation rule |
| --- | --- |
| Local hardware advice | 8+ CPU cores, 32 GB RAM, NVIDIA RTX 30xx or newer with 12+ GB VRAM, SSD with 25 GB plus additional material. Cloud recommended below 12 GB VRAM; physical AMD use remains experimental/unqualified. |
| Platform prose | Windows 11; exact download filenames and machine-readable platform identifiers retain their original spelling. |
| Advice versus software | Documentation recommendations do not change installed runtime/preflight compatibility checks. Driver/library requirements remain explicit in hardware reference. |
| Product scope | Current functions and limitations, without personal decisions, task sequencing, artist availability or signing-project notes. |
| Planning/history | TODO/roadmap hold future work; dated records are separate from product instructions. Old standalone test-packet/research narratives have archived snapshots with source/hash provenance. |
| Polish voice | Singular maintainer voice and direct user instructions; EN/PL describe the same behavior. |
| Releases and links | Current package examples, version-aware README links, no stale claim that the public release is still pending. |
| Dependency authority | The committed lock and manifests, rather than a stale prose hash or historical Phase 0 environment. |
| Cloud privacy | ASR provider can vary; text operations bind explicit providers. Remove unsupported fixed-ASR routing claims from old implementation narratives. |
| Offline operation | Cache-only preparation/known telemetry controls reduce downloads; full dependency/OS offline behavior is not guaranteed. |
| Help packaging | Repository and bundled EN/PL guides must match exactly. |

## Maintenance

[Documentation writing rules](DOCUMENTATION_STYLE.md) describe placement, author voice, versioning
and verification. [Release checks](RELEASE_CHECKLIST.md) include package README, instructions,
hardware, licenses and notices against the actual artifact. Do not use a documentation correction
to overwrite released bytes, original legal text or a historical report.

The dated [review record](checkpoints/2026-12-04-public-documentation-review.md) and its paired
inventory record exact reviewed paths, checks, preserved records and remaining limits. This is
an editorial/source consistency review, not a fresh dependency advisory scan or platform test.
