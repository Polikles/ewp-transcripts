# Public documentation consistency review — 2026-12-04

## Scope and result

Current product/user/operator/maintainer documents were inventoried and scanned for scope,
hardware/version/voice/spacing inconsistencies, with focused rewrites of affected sections.
The README template incorporates the maintainer's edited preview, with EN aligned to PL.
The user-facing index now starts with instructions and separates contracts, maintainer
procedures, plans and dated evidence. [Writing rules](../DOCUMENTATION_STYLE.md) prevent
conversation/task chronology from becoming product guidance again.

Recommendations are consistent: 8+ CPU cores,32 GB RAM, NVIDIA RTX 30xx or newer with12+ GB VRAM,
SSD with25 GB free plus material, and cloud guidance below12 GB. Windows11/CPU prose omits the
architecture suffix; exact artifact names/platform keys retain it. Existing runtime/preflight
support is unchanged. The old speculative6–8 GB/older-card matrix is removed from hardware
guidance. The roadmap preserves future hardware/Store work separately from current advice.

Polish author statements use singular voice. The source review removes unrelated artist/signing
work, private decisions and package-test narratives from current guides.28 dated narratives are
preserved byte-for-byte outside product docs, with original source/hash mapping in
[the archive](../../archive/project-status/documentation-history-2026-12-04/README.md).
Former version-specific test-sheet paths retain short links to that history and current guides.

Other corrections include stale unpublished-beta statements, old package examples, a stale
literal lock hash and unsupported fixed-ASR routing claims in development narratives. Dependency
reference now describes the actual committed lock/manifests. NFR-019 now describes cache-only
GUI resources and explicit setup errors rather than implying universal native/OS offline behavior;
its ID and traceability remain. Profile import/save defects now have user-facing workarounds.

## Preserved boundaries

Published0.27.0 assets/tag/provenance, runtime configuration/pins, native code and application
logic are unchanged. Only packaged help Markdown changes under src/. Original licenses,
published report/policy versions, old evidence and input workbooks retain their bytes. These
dated records are not rewritten to match new editorial conventions. This is a documentation
review, not a new advisory scan, cybersecurity report, inference test or compliance mapping.

Base source:1ed41db3edc75fef3fea070ac7a636d2b3fa4956. Edited README input SHA-256:
eaa65e66a54e876f4a8e718c469069f730dffa04a7a479119b4ece299ee7601b.
Input deletion of excess README verification prose is respected; it is not restored.

## Checks and evidence

- 133 current Markdown documents checked for local navigation:518 file references and5 anchor
  references, no failures. External URLs are not exhaustively HTTP-qualified.
- All153 original normative requirement IDs retained and covered by traceability.
- All30 source/bundled EN/PL guide pairs match bytes, including README.md → index.md mappings.
- 269 dated/security/legal/catalog records match their pre-review hashes; archive snapshots
  also match their exact original Git blobs.
- Actual README writer statements render UTF-8 EN then PL, preserve the edited wording and
  resolve version placeholders without a build/download. Preview6345 bytes, SHA-256
  b5932aa9d8f6ebde2a1b84fcb63fc7c8d459aeed8a28be08c5f8bef819024c44.
- Full gate: Ruff/format330 files, mypy127 source files;1424 PASS,20 SKIP,2 known fork warnings.
  Two initial socket PermissionErrors were resolved by rerunning the complete unchanged gate
  with permitted loopback access. No failed functional check was waived.
- Pages/CLI/documentation-navigation checks:11 PASS; current EN/PL site output builds from
  unchanged verified release metadata. No fresh full browser/layout or live-deployment claim.
- GitHub billing guidance rechecked2026-12-04 against its official source; compute/storage
  boundaries are documented without reproducing personal invoice conversations or changing
  budgets. Other existing pinned-library sources are retained, not claimed freshly audited.

[Paired inventory](2026-12-04-public-documentation-review.evidence.json) records paths, roles,
hashes and the exact scope. Temporary audit tooling used only repository documents, metadata
and the supplied text; no recordings, transcripts, credentials or provider requests.

## Handoff

Current source is ready for the next package; no new application build or workstation test is
required for this editorial batch. The previous0.27.0 published/tagged documentation remains
a version-specific historical record. Parent README-PACZKI-EN-PL.txt is the updated preview;
PRZEGLAD-DOKUMENTACJI-2026-12-04.txt provides a portable owner summary.

Website recommendation copy also changed in source. Publishing it requires one NEW owner
Publish project website run on main. Existing Pages settings stay; no workflow was dispatched.
After the run, verify the live routes/resources. Other profile/zoom/installer/research work
retains its proposed order and is not started by this documentation task.
