# DOC-REL-01 — package README EN then PL, 2026-12-04

## Result

The next package README has one complete English block followed by one complete Polish block,
instead of alternating translations. Editable copy now lives in `installer/README.txt.in`.
`tools/build_setup.py` reads and writes UTF-8 explicitly, substitutes the existing build version
and emits the same README.txt asset in the same place. This adds no application option,
dependency, runtime change or new publication mechanism.

The standalone text explains Windows wizard/terminal and Ubuntu entry paths, online installation
and model downloads, recommended hardware, cloud consent/costs, offline/third-party limits,
backups and unsigned EXE verification. Full URLs replace repository-relative instructions that
do not resolve alongside downloaded assets. Documentation links use the matching version's tag;
website links use the public EN/PL Pages routes. Release notes remain the version-specific source
for known issues, rather than copying defects into an automatically reused template.

Hardware values remain recommendations and defer exact GPU/driver compatibility to HARDWARE.md.
Cloud mode remains usable without NVIDIA; Windows AMD is experimental/unqualified on physical
hardware. The original staging-only phrase about maintainer acceptance/publication is replaced
by user-relevant verification limits. Online bootstrap still explicitly requires publication
of its matching GitHub Release. No safety guarantee or removal of OS protections is suggested.

The release checklist now requires reviewing both language blocks, UTF-8, filenames/version,
version-specific links, signing and limits. Later signing/policy changes must update the template
alongside the actual release; the current unsigned status and approved policy v2 remain correct.
This wording/build-copy task does not trigger a new dependency/advisory campaign under
COMPONENT_MAINTENANCE.md. No dependency, native SDK, Action or model pin changes.

## Preview and immutable release

Owner-readable preview: `README-PACZKI-EN-PL.txt` in the project workspace parent, also retained
with the reviewed evidence under `deliveries/ewp-package-readme-2026-12-04-v1` outside Git.
The preview uses current source version0.27.0 only to demonstrate substitution. It is not a new
release or a replacement for the published README. Preview6522 bytes, SHA-256
`897749f8265b308a3deb69e848d32660e156cf95887f7c44ed8569a5f8f15f1d`.

The original archived public README payload still has SHA-256
`0945d9d62a8bcc11e9de40c6a77dd40c9f443b1be835f51da84081248529a398`.
Its archive member was read/hash-checked, not extracted over or replaced. Released0.27.0 assets,
version/tag/provenance, policy/report and Pages are unchanged. No EXE build, source-version bump,
Actions dispatch, release mutation or new owner workstation test is part of this task.

## Checks

- Executed only the actual final template-read/README-write statements from the reviewed build
  script in a dedicated temporary directory, without running SDK/build/download steps.
- UTF-8 without BOM, EN before PL, unsigned disclosure, resolved placeholders and release-tool
  size limit pass. Synthetic future0.99.1 substitution updates filenames/URLs without retaining
  the current build version. That is a synthetic text check, not a future release.
- All14 URLs have expected project hosts/routes; nine distinct documentation paths exist both
  in current source and the public v0.27.0 Git tag. This is Git/path checking, not a fresh HTTP
  availability audit or review of every historical example inside the manuals.
- Full gate: Ruff/format330 files, mypy127 source files; **1424 passed,20 skipped**, two known
  multiprocessing/fork warnings. Initial restricted run hit two socket PermissionErrors;
  the complete unchanged checks passed with permitted loopback socket access.
- Dedicated integration: **19 passed,4 deselected**. No real Windows/install/GPU inference
  qualification is inferred from this copy change or synthetic checks.

Reviewed evidence is in [the paired record](2026-12-04-package-readme.evidence.json).
No new test file mirrors the wording; existing release/distribution checks are retained.

## Resume

DOC-REL-01 source and preview are ready; the next versioned package will render this template.
No owner action or decision is required to complete the source change. Owner can edit the
workspace preview to supply further wording corrections. Next suggested product batch remains
GUI-PROFILE-01/02/03, followed by GUI-ZOOM-01 and the rest of the proposed post-release queue;
this README task does not establish a newly approved ordering or start those features.
