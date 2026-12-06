# User manual

This manual describes the EwP Transcripts interface. Choose English or Polish in the application; recording language is a separate setting. Every guide is bundled with the program and opens without internet. The same numbered steps appear at the top of each workflow stage. Keep the application tab open while reading help.

## Start here

1. Follow [Installation and updates](installation.md) for Windows 11 or WSL2 Ubuntu 24.04/26.04.
2. [Transcribe](transcribe.md): choose an output folder, add audio/video, plan all recordings, confirm the plan, add to queue and start.
3. [Optional correction](optional-correction.md): generate an assisted candidate or skip assistance.
4. [Source review & export](source-review.md): check speaker names/colors and wording, Apply the draft, confirm manual verification, save a verified revision and export subtitles.
5. [Optional translation](optional-translation.md): skip assistance for manual translation or generate a candidate.
6. [Translation review & export](translation-review.md): compare source and target, apply the draft, confirm meaning, save the translation and export.

The shortest local workflow is Transcribe → Source review & export. Correction dictionaries, LLM assistance and translation are optional. Importing an existing canonical result skips ASR. Completing ASR does not mean the recording is ready for publication.

## Keep work and transfer it

- [Saved work & cleanup](saved-work.md): checkpoints, restart, backups, recent locations and managed source copies.
- [Dictionaries](dictionaries.md): create, compare, edit a new edition, import and export independently.
- [Settings & About](settings.md): portable user profiles, shared OpenRouter key, diagnostics, optional ETA and temporary cleanup.
- [Files and exports](outputs.md): raw results, editable drafts, verified versions and download locations.
- [Troubleshooting](troubleshooting.md), [Windows setup](windows-native.md) and [Ubuntu upgrade recovery](ubuntu-upgrade.md).
- [Command-line reference](cli.md): configuration, command families and safe terminal examples.

- [Ollama: install and use local text models](ollama.md), including standalone chat/CLI use.

## Recommended hardware

For fully local transcription, I recommend an **NVIDIA RTX 30xx-series GPU or newer with
12+ GB VRAM**, **32 GB RAM**, a CPU with **at least 8 cores** and an SSD with **at least 25 GB
free**, plus space for additional models, recordings and results. The tested reference is
**RTX 3090/24 GB**. Smaller VRAM configurations may work, but have not been tested;
**below 12 GB VRAM, I recommend cloud transcription**.

Cloud transcription and reviewing existing results do not require an NVIDIA GPU. AMD ASR on
Windows is experimental and untested on a physical AMD GPU. Compatible drivers and libraries
are required for local processing; see [hardware and driver compatibility](https://github.com/Polikles/ewp-transcripts/blob/main/docs/HARDWARE.md).

## Privacy and supported scope

Local GPU transcription uses explicitly downloaded models. Optional OpenRouter ASR uploads audio; optional API correction/translation sends text. Provider checks and price refresh do not upload recordings. A candidate always needs human review. API keys and upload/verification confirmations are excluded from workspaces and profiles.

This is a single-user local tool for podcasts and similar recordings, not a public multi-user web service. It binds to loopback. Reference testing used RTX 3090 with 24 GB VRAM. Smaller compatible configurations may work but are untested/unguaranteed; cloud ASR is recommended below 12 GB. There is no promised recognition accuracy for any language/model.

- [Back up and move your work](backups.md): what to copy and how to restore profiles, dictionaries and saved tasks.
