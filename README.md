# EwP Transcripts

EwP Transcripts is a local-first tool for transcribing, correcting, translating and exporting
recordings. I built it as part of my production workflow for the EwP podcast. The software is
publicly available, and I retain ownership of the EwP branding.

I tried several transcription tools and could not find the combination I needed. I wanted to
queue recordings for speech recognition (ASR), use optional automated correction and export
several formats, especially YouTube subtitles. The `transcriber` command-line interface lets me
use the same tools in my production pipeline.

[English user manual](docs/gui/README.md) · [Polska instrukcja użytkownika](docs/gui/pl/README.md) · [Quick start](Instructions/GUI_QUICKSTART.md) · [Advanced CLI runbook](Instructions/README.md)

## Current status

The **0.31.4 internal Windows update** clarifies active project removal and simplifies queue
controls. The [export guide](docs/gui/outputs.md) explains how to export selected recordings
before or after manual verification.

The **0.31.3 internal Windows update** adds stereo fallback for local single-speaker jobs,
faster queue edits, removal from the project list, long-path handling and TXT paragraphs.
The [transcription guide](docs/gui/transcribe.md) covers speaker attribution and review.

The **0.31.2 internal Windows update** speeds up subtitle exports for long, continuous
speaker turns. It includes the 0.31.1 fixes for missing speakers in exports and review,
one row per planned job and changes to waiting jobs.

The **0.31.0 internal Windows build** adds project switching, confirmation for grouped speaker
tracks, drag and drop, and retained video audio for review. New workspaces can use format 6.
Back up saved work and its files before updating. See the [saved work guide](docs/gui/saved-work.md).

The **0.30.0 internal build** added batch correction and export, pause after the current recording with
resume after a restart, and a fallback for importing text corrected outside EwP.

The latest public release, **0.29.13**, fixes large recording selection on Windows and improves
OpenRouter model selection, routing checks and key handling. It also adds workflow diagrams to the
English and Polish manuals and offline help. [Public release](https://github.com/Polikles/ewp-transcripts/releases/tag/v0.29.13) · [Changelog](CHANGELOG.md).

Later roadmap items include editable correction and translation prompts and additional tools for
difficult recordings. [Roadmap](docs/99-roadmap-v2.md).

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

EwP runs on Windows 11 and Ubuntu 24.04/26.04, including WSL2. On Windows you can use the
unsigned `EwP-Setup-0.29.13.exe` wizard. [Download the Windows installer](https://github.com/Polikles/ewp-transcripts/releases/download/v0.29.13/EwP-Setup-0.29.13.exe) · [Verify downloads](docs/VERIFY_DOWNLOADS.md).

The terminal commands below download and install the public version. For local transcription,
read and accept the [pyannote model terms](https://huggingface.co/pyannote/speaker-diarization-community-1)
before using the local and model acceptance flags. Omit those flags for cloud transcription or
working with existing results. The installer prompts for a Hugging Face read token when required
and reuses complete cached models. Local work can run without an OpenRouter key.

Installation prepares model/language resources and runs a synthetic local workflow check to
reduce later downloads. Fully offline operation cannot be guaranteed; see
[offline preparation and limits](docs/security/LOCAL_OFFLINE_READINESS.md).

### Windows PowerShell

```powershell
$version = '0.29.13'
$base = "https://github.com/Polikles/ewp-transcripts/releases/download/v$version"
$bundle = "EwP-$version-windows-x64.zip"
Invoke-WebRequest -UseBasicParsing -Uri "$base/$bundle" -OutFile $bundle
Expand-Archive -LiteralPath $bundle -DestinationPath .\EwPSetup
powershell -ExecutionPolicy Bypass -File .\EwPSetup\control\Install-EwP.ps1 -Bundle $bundle -Local -AcceptModelTerms
```

### Ubuntu Bash

```bash
version=0.29.13
base="https://github.com/Polikles/ewp-transcripts/releases/download/v$version"
bundle="EwP-$version-ubuntu-x64.tar.gz"
curl --fail --location --output "$bundle" "$base/$bundle"
mkdir -p EwPSetup
tar -xzf "$bundle" -C EwPSetup
bash EwPSetup/control/Install-EwP.sh install --bundle "$PWD/EwPSetup/bundle.zip" --local --accept-model-terms
```

[Full installation, update and removal instructions](docs/gui/installation.md) · [Instrukcja po polsku](docs/gui/pl/installation.md).

### Development checkout

```text
# Windows: powershell -ExecutionPolicy Bypass -File scripts/setup-windows.ps1 -Install
# Ubuntu: ./scripts/install-fresh-ubuntu.sh --install
uv run --locked transcriber gui
```

For source installs, prepare models separately with `scripts/setup-models.py` on Windows or
`./scripts/setup-models.sh` on Ubuntu. Save work and stop the server before updating the source
with `git pull --ff-only` and `uv sync --locked`. [Versioning and delivery policy](docs/VERSIONING.md).

### Backups and rollback

Always keep separate backups of recordings, results and saved work, especially before updating.
Profile exports exclude recordings, results and API keys. The saved-work format introduced in
0.27.2 is incompatible with versions earlier than 0.27.2. [Backup and transfer instructions](docs/gui/backups.md).

## Normal workflow

![EwP workflow navigation showing Transcribe, Optional correction, Source review and export, Optional translation, and Translation review and export](docs/gui/images/workflow-stages.png)

1. **Transcribe.** Choose the output folder and add recordings or existing canonical JSON. Plan, confirm and start the queue for new recordings.
2. **Optional correction.** Generate a correction draft or proceed directly to source review.
3. **Source review and export.** Check the text and speakers, save a verified revision and export the formats you need.
4. **Optional translation.** Prepare a translation from the source.
5. **Translation review and export.** Check the meaning, save the verified translation and export it.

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
- [Changelog](CHANGELOG.md), [testing strategy](docs/TESTING_STRATEGY.md) and [roadmap](docs/99-roadmap-v2.md).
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
guarantee. [Filter coverage and lifecycle](docs/security/F11_FILTER_INTEGRATION.md).

Settings also offers an additional, read-only check of the active Windows App Control policy.
Windows may request temporary administrator permission through UAC when you choose this check.
[Additional policy check and permissions](src/ewp_transcripts/web_assets/guides/windows-native.md#experimental-main-window-privacy-filter).
