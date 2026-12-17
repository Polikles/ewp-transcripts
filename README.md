# EwP Transcripts

Local-first transcript workflow for podcasts and similar recordings: local GPU or optional cloud ASR, human correction, optional translation and verified subtitle exports. The executable is `transcriber`; the GUI is served locally, with a dedicated Windows window for managed installations.

[English user manual](docs/gui/README.md) · [Polska instrukcja użytkownika](docs/gui/pl/README.md) · [Quick start](Instructions/GUI_QUICKSTART.md) · [Advanced CLI runbook](Instructions/README.md)

## Current status

**Latest public release: [0.29.13](https://github.com/Polikles/ewp-transcripts/releases/tag/v0.29.13), published 2026-12-17.**
[Download Windows installer](https://github.com/Polikles/ewp-transcripts/releases/download/v0.29.13/EwP-Setup-0.29.13.exe) ·
[All platform assets](https://github.com/Polikles/ewp-transcripts/releases/tag/v0.29.13) ·
[Verify downloads](docs/VERIFY_DOWNLOADS.md) · [Project website](https://polikles.github.io/ewp-transcripts/) · [Strona PL](https://polikles.github.io/ewp-transcripts/pl/).
The 11 public assets and nine attested subjects were independently downloaded and checked after
publication. [Verification record](releases/0.29.13/post-publication-verification.json).

The installer is unsigned. This release fixes large recording selection on Windows, adds an
OpenRouter model list and routing checks in translation, and keeps the entered API key available
after checking. It also adds workflow diagrams to the English and Polish manuals and offline help,
and updates the bundled Windows .NET runtime to 10.0.16. Always keep separate copies of recordings,
results and saved work before updating. Profile exports do not include recordings, results or saved
API keys. Restoring versions earlier than 0.27.2 is not recommended because saved-work formats differ.
The privacy policy and dated security review describe stored/transferred data and known limits.

Windows 11 and Ubuntu 24.04/26.04, including WSL2, provide native Windows, browser and terminal
workflows. The installed distribution retains CLI access. Windows AMD ASR is **experimental**,
with CPU alignment/diarization and no physical AMD GPU qualification; see [AMD support](docs/AMD_EXPERIMENTAL.md).

The workflow supports PL/EN/automatic source language, audio/video, synchronized speaker tracks,
a mixed-model queue, cancellation/retry, saved work, dictionaries and portable preferences.
Recognition and translation still require human review. See [product scope](docs/01-product-scope.md)
and [user instructions](docs/gui/README.md).

## Recommended hardware

For fully local transcription, I recommend an **NVIDIA RTX 30xx-series GPU or newer with
12+ GB VRAM**, **32 GB RAM**, a CPU with **at least 8 cores** and an SSD with **at least 25 GB
free**, plus space for additional models, recordings and results. The tested reference is
**RTX 3090/24 GB**. Smaller VRAM configurations may work, but have not been tested;
**below 12 GB VRAM, I recommend cloud transcription**.

Cloud transcription and reviewing existing results do not require an NVIDIA GPU. AMD ASR on
Windows is experimental. GPU/driver compatibility is separate from memory capacity; see
[full hardware requirements](docs/HARDWARE.md).

## Install and launch

Use the standalone Windows wizard `EwP-Setup-0.29.13.exe` from the
[public release](https://github.com/Polikles/ewp-transcripts/releases/tag/v0.29.13), or the terminal
packages below. [Verify downloaded files](docs/VERIFY_DOWNLOADS.md) before installation.
No manual repository clone or preinstalled Python/uv is needed.

Installation prepares model/language resources and runs a synthetic local workflow check to
reduce later downloads. Fully offline operation cannot be guaranteed; see
[offline preparation and limits](docs/security/LOCAL_OFFLINE_READINESS.md).

Windows PowerShell, after downloading `EwP-0.29.13-windows-x64.zip`:

```powershell
Expand-Archive .\EwP-0.29.13-windows-x64.zip -DestinationPath .\EwPSetup
powershell -ExecutionPolicy Bypass -File .\EwPSetup\control\Install-EwP.ps1 -Bundle .\EwP-0.29.13-windows-x64.zip -Local -AcceptModelTerms
```

Ubuntu 24.04/26.04, including WSL2, after downloading the corresponding tar.gz:

```bash
mkdir -p EwPSetup
tar -xzf EwP-0.29.13-ubuntu-x64.tar.gz -C EwPSetup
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

Local ASR uses pinned Whisper snapshots with pyannote/alignment models. The NVIDIA path uses WhisperX; the experimental Windows AMD path uses an isolated CTranslate2 ROCm/HIP worker for ASR and CPU alignment/diarization. Install/Update detects AMD display adapters and requires the experimental-support acknowledgement. AMD CPUs alone do not select this profile. [AMD setup, runtime pins and qualification](docs/AMD_EXPERIMENTAL.md) describe the additional download and hardware limits. Optional OpenRouter ASR uploads audio; assisted correction/translation sends text to OpenRouter or a separately operated LM Studio or Ollama server after scoped consent. Provider prices, availability and data policies can change. No API response is human approval. Cloud ASR requires real word timestamps and splits long audio into bounded requests; paid retries are explicit.

One OpenRouter key serves ASR, correction and translation. It can live only in the GUI server's memory or be deliberately saved in the OS credential store. Connected browsers share the server's active key. Workspaces/profiles/browser storage never contain it or upload/verification confirmations. The app is a single-user loopback tool, not a multi-user hosted service.

See [Ollama installation and setup](docs/gui/ollama.md) and
[profile, dictionary and saved-work backups](docs/gui/backups.md).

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

EwP Transcripts is free software licensed under the
[GNU Affero General Public License v3.0 only](LICENSE)
(`AGPL-3.0-only`).

You may use, modify, and redistribute the software, including commercially, subject to
the GNU AGPL. Modified versions remain subject to its copyleft requirements, including
the source-code requirements applicable to modified versions used for remote network
interaction.

The software is provided without warranty, as described in Sections 15 and 16 of the GNU
AGPL. Alternative licensing terms may be available directly from the copyright holder.

## Privacy and reviewed limits

I cannot guarantee fully offline operation or the absence of all outbound connections. I have
taken steps to limit dependencies' connections to external services: supported telemetry opt-outs,
explicit resource preparation, cache-only local adapters, synthetic offline checks and native controls.
Runtime/helpers/OS services remain separate boundaries. See the self-contained
[EN security/privacy report](docs/security/2026-12-03-security-privacy-review-EN-v20.md),
[raport PL](docs/security/2026-12-03-security-privacy-review-PL-v20.md), and privacy policies
[EN](docs/security/privacy-policy-EN-v2.txt) / [PL](docs/security/privacy-policy-PL-v2.txt). The policy
takes effect on its first public publication independently of the application release; later
changes are identified by their revision dates. First public publication and effective date: **2026-12-03**.

In Windows, Settings > Privacy and telemetry includes an optional
experimental filter for the main EwP browser process. It starts OFF and requires same-account
UAC to change, plus an EwP restart after enabling. It applies to matching EwP windows on the
computer; helper processes and Python/cloud traffic are outside its scope. It is not a zero-egress
guarantee. See the [native guide](src/ewp_transcripts/web_assets/guides/windows-native.md) and
[coverage, lifecycle and maintenance costs](docs/security/F11_FILTER_INTEGRATION.md).

Ordinary filter checks verify the owned rule and local safeguards. Windows may require
administrator permission to read the active AppControl policy; Settings reports that limit
and offers an explicit read-only verification with UAC. Startup never elevates automatically.
