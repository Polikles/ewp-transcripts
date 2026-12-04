# Documentation

## User instructions

- Full user manual: [English](gui/README.md), [Polski](gui/pl/README.md).
- Installation, updates and removal: [English](gui/installation.md), [Polski](gui/pl/installation.md).
- [Hardware recommendations and driver/library compatibility](HARDWARE.md).
- Verify downloads: [English](VERIFY_DOWNLOADS.md), [Polski](VERIFY_DOWNLOADS_PL.md).
- [Privacy policies and dated security review](security/README.md).
- [Windows launch and repair](gui/windows-native.md), [Ubuntu repair](gui/ubuntu-upgrade.md).
- [Advanced CLI runbook](../Instructions/README.md) and [WSL source setup](../WSL%20config/README.md).

These pages describe available behavior and practical limitations. Future features, task
assignments and development conversations are not product requirements.

## Technical contracts

The requirements, schemas, API/CLI contracts and architecture describe implementation boundaries.
Hardware advice is maintained centrally in HARDWARE.md; machine-readable platform/asset names
retain their exact spelling even when ordinary prose omits redundant architecture suffixes.

- [Product scope](01-product-scope.md).
- [Requirements](02-requirements.md).
- [Architecture](03-architecture.md).
- [Input, Grouping, and Channel Classification](04-input-and-grouping.md).
- [CLI Specification](05-cli-specification.md).
- [TOML Configuration](06-configuration.md).
- [Canonical `results.json` Data Model](07-results-data-model.md).
- [Export Formats](08-export-formats.md).
- [State, Errors, Logging, and Versioning](09-state-errors-and-logging.md).
- [Reference Environment: WSL2](10-wsl2-installation.md).
- [Security and privacy](11-security-and-privacy.md).
- [Testing and Acceptance Criteria](12-testing-and-acceptance.md).
- [Transcript Revisions](13-transcript-revisions.md).
- [Dependency baseline](14-dependency-baseline.md).
- [Glossary](15-glossary.md).
- [Risk Register](16-risk-register.md).
- [Definition of Done — MVP](17-definition-of-done-mvp.md).
- [Corpus lexical quality evaluation](18-quality-evaluation.md).
- [v0.3 Automated Transcript Correction](22-v0.3-automated-correction.md).
- [v0.4 Translation Contract](23-v0.4-translation-contract.md).
- [Warning and error code catalogue](25-warning-error-catalog.md).
- [Local interface contract](26-local-web-gui-contract.md).

- [Revision design](21-v0.2.0-transcript-revision-plan.md).
- [Timed-event semantics](24-v0.4-timed-event-semantics.md).
- [Native Windows process/window architecture](NATIVE_WINDOWS_APP.md).
- [Experimental AMD adapter](AMD_EXPERIMENTAL.md).
- [Queue progress and ETA](30-queue-progress-and-eta.md).
- [Runtime diagnostic messages](32-runtime-log-notes.md).
- [Architecture and coding rules](ARCHITECTURE_AND_CODING_RULES.md).
- [Schemas](../schemas/README.md) and [examples](../examples/).
- [Technical sources](SOURCES.md).

## Maintainer procedures

- [Testing strategy](TESTING_STRATEGY.md), [responsive verification](27-gui-34a-verification.md).
- [Guided workflow/help packaging](29-guided-workflow-and-prototype.md).
- [Frontend preview boundaries](28-integrated-gui-preview.md), [visual review-package builder](31-artist-review-package.md).
- [Versioning](VERSIONING.md), [managed distribution](DISTRIBUTION_PLAN.md).
- [Release policy](RELEASE_POLICY.md), [checklist](RELEASE_CHECKLIST.md), [publisher](PUBLISHING.md).
- [Attestations](ATTESTATION_WORKFLOW.md), [GitHub Actions and costs](GITHUB_ACTIONS.md), [Pages](PAGES.md).
- [Component maintenance](COMPONENT_MAINTENANCE.md), [security review process](SECURITY_REVIEW_PLAN.md).
- [Installer size measurements](INSTALLER_SIZE.md), [documentation review](DOCUMENTATION_AUDIT.md), [writing rules](DOCUMENTATION_STYLE.md).
- [Interface copy references](ui-language/README.md), [installer copy archive](installer-copy-review/README.md).

Translation workbooks and CSVs record strings from particular source revisions; they are not
current hardware guidance or user manuals. Edit runtime copy and its maintained catalog together.
Original licenses, published policies/reports and dated evidence retain their own wording/version.

## Plans and history

[TODO](../TODO.md) and [the roadmap](99-roadmap-v2.md) hold priorities and future work, including
[Store/MSIX research](MSIX_STORE_PLAN.md). [Checkpoints](checkpoints/), [evidence](evidence/) and
[archived project records](../archive/project-status/) are development history, not installation
instructions or evidence that an untested device/branch works. Archived reports retain findings
at their stated review date. Current user instructions are the first section above.

## Architecture decision records

These dated records explain design decisions and their original evidence; they do not assign
new development work or supersede current release instructions.

- [ADR-0001: WSL2 as the Reference Environment](adr/0001-wsl2-reference-environment.md).
- [ADR-0002: Canonical `results.json`](adr/0002-canonical-results-json.md).
- [ADR-0003: Conservative Channel Classification](adr/0003-channel-classification.md).
- [ADR-0004: SHA-256, Episode Signatures, and Non-Destructive Versioning](adr/0004-hashing-and-versioning.md).
- [ADR-0005: No Audio Repair in the MVP](adr/0005-no-audio-repair-in-mvp.md).
- [ADR-0006: Interface-Independent Application Core](adr/0006-interface-independent-core.md).
- [ADR-0007: Accurate-Preset ASR Model Selection](adr/0007-accurate-preset-asr-model.md).
- [ADR-0008: Mixed-source speaker diarization](adr/0008-mixed-source-diarization.md).
- [ADR-0009: Long-duration operational baseline](adr/0009-long-duration-operational-baseline.md).
- [ADR-0010: Isolated wheel installation procedure](adr/0010-isolated-wheel-installation.md).
- [ADR-0011: Language-specific offline alignment selection](adr/0011-multilingual-alignment-selection.md).
- [ADR-0012: Explicit group identity and validation contract](adr/0012-explicit-group-contract.md).
- [ADR-0013: Release observability and chronological default speakers](adr/0013-release-observability-and-speaker-order.md).
- [ADR-0014: Defer dataset-dependent quality gates beyond the functional MVP](adr/0014-dataset-dependent-quality-gates.md).
- [ADR-0015: Accept the MVP input format matrix](adr/0015-input-format-matrix.md).
- [ADR-0016: Subtitle readability and correction boundary](adr/0016-subtitle-readability-and-correction-boundary.md).
- [ADR-0017: Content-aware directory discovery after MVP](adr/0017-content-aware-directory-discovery.md).
- [ADR-0018: Synthetic fast-speech and recorder-noise acceptance](adr/0018-fast-noisy-audio-acceptance.md).
- [ADR-0019: Fresh Ubuntu 24.04 WSL installation](adr/0019-fresh-wsl-installation.md).
- [ADR-0020: Versioned full-snapshot transcript revisions](adr/0020-versioned-transcript-revisions.md).
- [ADR-0021: One local browser GUI across deployment environments](adr/0021-local-browser-gui.md).
