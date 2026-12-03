# EwP Transcripts 0.27.0 — first public release proposal

**DRAFT. Not published.** Version0.27.0 is prepared under the pre-1.0 feature-release policy;
publication requires the maintainer's explicit decision after the final candidate is checked.
Exact source/run/file hashes belong in the generated index; this text is not an attestation.

## Included workflow

- Dedicated Windows application window and standalone installer, with install/update/repair,
  optional local models, rollback and uninstall. Window geometry, personalization and saved work
  persist. The installed CLI remains available for terminal use and pipelines.
- Local speech recognition, speaker/word alignment and a mixed-model queue; optional ASR through
  OpenRouter. Default local ASR is large-v2; large-v3 and large-v3-turbo are optional downloads.
- Source review, manual corrections, optional provider-based correction/translation, dictionaries,
  work checkpoints and TXT/SRT/VTT exports. Machine output still needs human verification.
- English/Polish interface, light/dark/system appearance and bundled offline help. Illustrated
  documentation/new artist artwork remains deferred without blocking this release.

## Hardware and installation

Recommended fully local configuration: compatible NVIDIA GPU with **12+ GB VRAM**, **32 GB RAM**,
multicore x64 CPU and SSD. Tested reference: RTX3090/24GB. Lower VRAM may work, but is untested
and not guaranteed; cloud ASR is recommended below12GB. The locked CUDA12.8 Update1 stack needs
supported Compute Capability7.0+ hardware and project driver baseline Windows/WSL572.61 or
native Linux570.124.06. Maxwell/Pascal, including GTX1070, cannot use this local pipeline.
VRAM capacity alone does not establish library compatibility. No separate CUDA Toolkit is needed.

Windows11 x64 and Ubuntu24.04/26.04, including WSL2, are the current paths. Windows needs WebView2
Evergreen; the .NET runtime is bundled. Allow25GB plus extra models/media/outputs. Installation
is online; models are not embedded in the EXE. Local language/model preparation and a synthetic
workflow check add installation time to reduce later downloads. AMD ASR remains **experimental**,
with CPU alignment/diarization and no physical AMD inference qualification.

## Privacy, security and known limits

The approved privacy policy was first publicly published/effective on **2026-12-03**, independently
of application release. Read [EN](../../docs/security/privacy-policy-EN-v2.txt) /
[PL](../../docs/security/privacy-policy-PL-v2.txt) and the self-contained
[security review](../../docs/security/2026-12-03-security-privacy-review-EN-v20.md).

Supported telemetry controls default off, are checked before local work and can be checked in
Settings. Resource preparation/cache-only adapters reduce runtime downloading. **Fully offline
operation and absence of external dependency/OS connections cannot be guaranteed.** Local media,
transcripts, work and profiles are not encrypted by the app. Optional saved keys use the OS-user
credential store; its protection does not extend to recordings or outputs.

OpenRouter requests require `data_collection=deny` based on provider declarations; no independent
retention or mandatory ZDR guarantee is made. Cloud ASR can change underlying provider. Text
correction/translation requires an explicit provider selection bound to its model and consent.

The optional native network filter is **experimental, manual and OFF by default**. Enabling it
needs same-account UAC and restart. It covers the marked main EwP browser process on the computer,
not all helpers, Python, cloud traffic or OS brokers. It is not complete network isolation.
Third-party code/model/runtime behavior is a trust boundary, even after reasonable checks.

The EXE is **unsigned**: no Windows Authenticode certificate is included. GitHub attestations
check final bytes and build identity, not software safety or Windows reputation. Do not disable
system protections to install it. See [verification EN](../../docs/VERIFY_DOWNLOADS.md) /
[PL](../../docs/VERIFY_DOWNLOADS_PL.md).

## Validation and release boundary

Owner Windows testing of0.26.9 covers local large-v2 transcription, recovery/close, filter controls,
playback and normal filter-enabled repair/uninstall with data preservation.0.27.0 retains that
application behavior; its fresh model-free native/installer/provenance checks require their own
run evidence. Unit tests are not GPU tests. Full disconnected operation, unavailable GPUs and
every crash/failure path are not qualified. The0.27.0 Windows profile trial confirmed
personalization import, but found saved-work bugs: closing after import can fail with
`GUI_WORKSPACE_NAME_EXISTS`; reimport after saving can fail with `GUI_PROFILE_INVALID`
and duplicate workspace names can appear. Corrections are scheduled after the first release.
Keep separate copies of valuable saved work; importing a profile is not a full work backup.
Native zoom works at an unspecified scale; exact browser200% remains unmeasured. Full
cross-platform profile/media migration remains untested.

This first public release will become the reference for later public-version rollback tests;
pre-filter internal-version transitions are intentionally excluded. There is no Store/MSIX,
automatic publisher, free signing entitlement or newly promised AMD support in this release.
Pages, quick update, MSIX/Store research and further features follow the agreed post-release plan.
