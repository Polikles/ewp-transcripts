# EWP Transcriber

Local-first transcript workflow for podcasts and similar recordings: local GPU or optional cloud ASR, human correction, optional translation and verified subtitle exports. The executable is `transcriber`; the GUI is served locally, with a dedicated Windows window for managed installations.

[English user manual](docs/gui/README.md) · [Polska instrukcja użytkownika](docs/gui/pl/README.md) · [Quick start](Instructions/GUI_QUICKSTART.md) · [Advanced CLI runbook](Instructions/README.md)

## Current status

**First public release: [0.27.0](https://github.com/Polikles/ewp-transcripts/releases/tag/v0.27.0), published2026-12-03.**
[Download Windows installer](https://github.com/Polikles/ewp-transcripts/releases/download/v0.27.0/EwP-Setup-0.27.0.exe) ·
[All platform assets](https://github.com/Polikles/ewp-transcripts/releases/tag/v0.27.0) ·
[Verify downloads](docs/VERIFY_DOWNLOADS.md) · [Project website](https://polikles.github.io/ewp-transcripts/) · [Strona PL](https://polikles.github.io/ewp-transcripts/pl/).
The11 public assets and nine attested subjects were independently downloaded and checked after
publication; [evidence](docs/checkpoints/2026-12-03-first-public-release.md).

The installer is unsigned. Known profile-transfer defects can affect saved-work close/reimport
and create duplicate entries; personalization imports correctly. These corrections are planned
after the first release. Keep separate copies of valuable saved work. Native zoom works at an
unmeasured percentage. Local ASR/recovery/filter/maintenance acceptance remains separately recorded;
full disconnected operation, other hardware and all failure paths are not qualified. The approved
EN/PL security review and privacy policy are public; policy effective2026-12-03.

The previously accepted 0.26.2 packages remain unchanged. The project includes managed installation/update/removal, a standalone Windows wizard and a dedicated Windows application window. Installer and desktop qualification are recorded separately from GPU inference. The owner has accepted the current GUI, EN/PL interface copy and focused Windows workflow fixes. Native Windows 11 x64 and WSL2 Ubuntu 24.04/26.04 are the current paths; the reference GPU is RTX 3090 with 24 GB VRAM. Recommendations and older-card limits are stated below; VRAM alone does not establish compatibility. Profile personalization passes; saved-work transfer has known post-release corrections, as described in the release notes. Windows AMD ASR is available as **experimental**, with CPU word alignment/diarization and no physical AMD inference qualification; see [AMD implementation and limits](docs/AMD_EXPERIMENTAL.md).

The workflow supports PL/EN/automatic source language, audio and video, synchronized speaker tracks, explicit cancellation/retry, work checkpoints, dictionaries and portable preferences. Recognition and translation quality still require human checking. Latest cloud qualification used short Polish samples; no representative English sample was supplied. Broad comparative research/benchmark programs are removed from the active plan; annotated-quality limits remain explicit. See the [scope and roadmap](docs/99-roadmap-v2.md).

## Recommended hardware

For fully local transcription, use a compatible **NVIDIA GPU with 12 GB VRAM or more**, **32 GB RAM**, a
multicore x64 CPU and SSD. The tested reference remains **RTX 3090/24 GB**.12 GB is approximate guidance.
Smaller configurations may work, but have not been tested and are not guaranteed; **cloud ASR is
recommended below 12 GB VRAM**.

The locked stack uses CUDA 12.8 Update 1 (runtime 12.8.90) and requires a supported **Compute Capability
7.0+** architecture: Volta, or Turing and later for common GeForce (RTX 20xx/GTX 16xx onward).
The project driver baseline is **Windows/WSL 572.61 / native Linux 570.124.06**. Maxwell/Pascal, including GTX 1070,
cannot use this local pipeline. No separate system CUDA Toolkit is needed. Installer host checks
explain unsupported hardware and low VRAM; preflight does not guarantee inference/performance.
See [exact hardware/library compatibility](docs/HARDWARE.md).

Allow 25 GB for a fresh install plus optional models, recordings and outputs. Cloud ASR/result review
need no local NVIDIA GPU. AMD Windows remains [experimental](docs/AMD_EXPERIMENTAL.md), with CPU
alignment/diarization and no physical-card qualification.

## Install and launch

The current candidate includes explicit model/language preparation followed by an offline synthetic
readiness test; ordinary local processing must not fetch missing resources. See
[local offline readiness and its limits](docs/security/LOCAL_OFFLINE_READINESS.md). This change is
not included in the immutable 0.26.2 packages. Use GitHub Releases for published packages; before publication use the reviewed candidate
provided in the maintainer handoff.

Use the standalone Windows wizard `EwP-Setup-0.27.0.exe`, or the terminal packages below.
The reviewed build/Windows/attestation workflow prepares a verifiable candidate; actual qualification is tracked in the [checkpoint](docs/checkpoints/2026-12-03-release-provenance.md). Earlier acceptance builds are retained separately. Public release downloads/online launchers remain pending the deliberate first public release. The test EXE is unsigned; the first several public releases may also be unsigned. [Release policy](docs/RELEASE_POLICY.md) tracks early provenance attestations, per-version verification and deferred signing. No manual repository clone or preinstalled Python/uv is needed for these packages.

Windows PowerShell, after downloading `EwP-0.27.0-windows-x64.zip`:

```powershell
Expand-Archive .\EwP-0.27.0-windows-x64.zip -DestinationPath .\EwPSetup
powershell -ExecutionPolicy Bypass -File .\EwPSetup\control\Install-EwP.ps1 -Bundle .\EwP-0.27.0-windows-x64.zip -Local -AcceptModelTerms
```

Ubuntu 24.04/26.04, including WSL2, after downloading the corresponding tar.gz:

```bash
mkdir -p EwPSetup
tar -xzf EwP-0.27.0-ubuntu-x64.tar.gz -C EwPSetup
bash EwPSetup/control/Install-EwP.sh install --bundle "$PWD/EwPSetup/bundle.zip" --local --accept-model-terms
```

Accept the linked [pyannote model terms](https://huggingface.co/pyannote/speaker-diarization-community-1) first. The HF read-token prompt is hidden; complete cached snapshots are reused. Omit the local/model flags for cloud-only or existing-result review. An OR key is optional and never required for local work. Check `SHA256SUMS.txt`; let the installer finish before closing it. The wizard offers host tests, model/token fields, optional deliberate OR OS-store save and a desktop launch shortcut. Read [complete EN installation/update/uninstall instructions](docs/gui/installation.md) or [pełne instrukcje PL](docs/gui/pl/installation.md).

For a development/source checkout, existing scripts remain supported:

```text
# Windows: powershell -ExecutionPolicy Bypass -File scripts/setup-windows.ps1 -Install
# Ubuntu: ./scripts/install-fresh-ubuntu.sh --install
uv run --locked transcriber gui
```

Source model preparation is a separate explicit step: `scripts/setup-models.py` on Windows or `./scripts/setup-models.sh` on Ubuntu. Save work/stop the server before a source update, then `git pull --ff-only` and `uv sync --locked`. Managed installs use their Update/Repair/Rollback actions instead. Neither path silently starts ASR or redownloads every model. See [versioning and delivery policy](docs/VERSIONING.md).

## Normal workflow

1. Choose the output folder and add audio/video or existing canonical result JSON.
2. Dry-run checks all unqueued selections. Review/confirm the plan, Add to queue, then Start queue.
3. Optionally generate assisted correction, or go directly to source review.
4. Correct speakers/text, Apply the draft, confirm manual verification, Save and prepare for export, then export subtitles.
5. Optionally translate, review meaning, save a verified translation and export it.

The default raw ASR files are `*_results.json`, `*_segments.json` and `*_transcript.txt`. They are not manually verified publication files. Canonical JSON stays unchanged; verified source revisions and translations are immutable. GUI source exports default to `exports`; translation exports use `translation-exports`. See [files and downloads](docs/gui/outputs.md) and [saving/backups](docs/gui/saved-work.md).

## Local processing and optional providers

Local ASR uses pinned Whisper snapshots with pyannote/alignment models. The NVIDIA path uses WhisperX; the experimental Windows AMD path uses an isolated CTranslate2 ROCm/HIP worker for ASR and CPU alignment/diarization. Install/Update detects AMD display adapters and requires the experimental-support acknowledgement. AMD CPUs alone do not select this profile. [AMD setup, runtime pins and qualification](docs/AMD_EXPERIMENTAL.md) describe the additional download and hardware limits. Optional OpenRouter ASR uploads audio; assisted correction/translation sends text to OpenRouter or a separately operated LM Studio endpoint after scoped consent. Provider prices, availability and data policies can change. No API response is human approval. Cloud ASR requires real word timestamps and splits long audio into bounded requests; paid retries are explicit.

One OpenRouter key serves ASR, correction and translation. It can live only in the GUI server's memory or be deliberately saved in the OS credential store. Connected browsers share the server's active key. Workspaces/profiles/browser storage never contain it or upload/verification confirmations. The app is a single-user loopback tool, not a multi-user hosted service.

## Documentation and development

- [Complete EN manual](docs/gui/README.md) and [complete PL manual](docs/gui/pl/README.md).
- [Advanced CLI](Instructions/README.md), [Windows](Instructions/WINDOWS_NATIVE.md), [Ubuntu upgrade repair](WSL%20config/UBUNTU_UPGRADE.md).
- [Configuration defaults](src/ewp_transcripts/resources/default-config.toml), [schemas](schemas), [examples](examples).
- [AMD acceleration (experimental): implementation, installation and limits](docs/AMD_EXPERIMENTAL.md).
- [Native Windows application: window, lifecycle and qualification](docs/NATIVE_WINDOWS_APP.md).
- [GitHub Actions: builds, Windows checks and costs](docs/GITHUB_ACTIONS.md).
- Download provenance verification: [EN](docs/VERIFY_DOWNLOADS.md) / [PL](docs/VERIFY_DOWNLOADS_PL.md).
- [Changelog](CHANGELOG.md), [testing strategy](docs/TESTING_STRATEGY.md), [current checkpoint](WORK_STATUS.md), [tasks](TODO.md), [roadmap](docs/99-roadmap-v2.md).
- [Reviewed EN/PL interface reference](docs/ui-language/README.md), [artwork and third-party notices](src/ewp_transcripts/web_assets/brand/NOTICE.txt).

Run `make check` for lint, formatting, typing and model-free tests. Relevant media/filesystem changes also require `make test-integration`. GPU or paid-provider tests need actual hardware/material and explicit scope; model-free tests do not establish GPU quality. Keep private recordings, transcripts, secrets and generated work out of Git.

## License

Copyright © 2025–2026 Damian Szczech.

EWP Transcriber is free software licensed under the
[GNU Affero General Public License v3.0 only](LICENSE)
(`AGPL-3.0-only`).

You may use, modify, and redistribute the software, including commercially, subject to
the GNU AGPL. Modified versions remain subject to its copyleft requirements, including
the source-code requirements applicable to modified versions used for remote network
interaction.

The software is provided without warranty, as described in Sections 15 and 16 of the GNU
AGPL. Alternative licensing terms may be available directly from the copyright holder.

## Privacy and reviewed limits

We cannot guarantee fully offline operation or the absence of all outbound connections. We have
taken steps to limit dependencies' connections to external services: supported telemetry opt-outs,
explicit resource preparation, cache-only local adapters, synthetic offline checks and native controls.
Runtime/helpers/OS services remain separate boundaries. See the self-contained
[EN security/privacy report](docs/security/2026-12-03-security-privacy-review-EN-v20.md),
[raport PL](docs/security/2026-12-03-security-privacy-review-PL-v20.md), and approved privacy policies
[EN](docs/security/privacy-policy-EN-v2.txt) / [PL](docs/security/privacy-policy-PL-v2.txt). The policy
takes effect on its first public publication independently of the application release; later
changes are identified by their revision dates. First public publication and effective date: **2026-12-03**.

Windows native 0.26.9 test candidate: Settings > Privacy and telemetry includes an optional
experimental filter for the main EwP browser process. It starts OFF and requires same-account
UAC to change, plus an EwP restart after enabling. It applies to matching EwP windows on the
computer; helper processes and Python/cloud traffic are outside its scope. It is not a zero-egress
guarantee. See the [native guide](src/ewp_transcripts/web_assets/guides/windows-native.md) and
[coverage, lifecycle and maintenance costs](docs/security/F11_FILTER_INTEGRATION.md).

Ordinary filter checks verify the owned rule and local safeguards. Windows may require
administrator permission to read the active AppControl policy; Settings reports that limit
and offers an explicit read-only verification with UAC. Startup never elevates automatically.
