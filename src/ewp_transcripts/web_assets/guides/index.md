# User manual

This manual describes the EwP Transcripts interface. Choose English or Polish in the application; recording language is a separate setting. Every guide is bundled with the program and opens without internet. The same numbered steps appear at the top of each workflow stage. Keep the application tab open while reading help.

## Start here

New to EwP? Follow [Installation and updates](installation.md) for Windows 11 or WSL2 Ubuntu 24.04/26.04.

### Get a transcript

```text
Audio / video
↓
Plan → Confirm → Add to queue
↓
Start queue
↓
Local ASR or OpenRouter ASR
↓
Canonical results JSON
↑
Import an existing JSON
```

1. **Choose the output folder and input.** Add audio/video or an existing canonical `*_results.json` from EwP. An imported result goes straight to the review queues as a completed transcription, bypassing automatic speech recognition (ASR).
2. **For audio or video, prepare the queue.** Set the language, speakers and model for each recording. Use **Dry-run**, review the entire plan, confirm it and choose **Add to queue**. You can check the entire queue before processing.
3. **Start the queue.** A prepared local model processes the recording on this computer. If you chose OpenRouter ASR, authorize the audio upload for the staged jobs before using **Start queue**. A successful transcription produces a canonical JSON file with timed words and speaker assignments. See [Transcribe](transcribe.md).

### Verify and export the source

```text
Canonical results JSON
↓
Skip correction or make
a correction candidate
↓
Correct the result by hand
↓
Save the verified review
↓
Export subtitles
```

- **Optional correction.** Generate a candidate with OpenRouter, LM Studio or Ollama. Choose the exact model and, if useful, a correction dictionary. With **Skip LLM-assisted correction**, review the transcription as produced by ASR. See [Optional correction](optional-correction.md).
- **Manual source review.** Listen to the selected part of the recording when available and fix wording, names and speaker assignments. **Apply** saves and validates the draft. Confirm that you checked it by hand, then choose **Save and prepare for export**. Select formats and use **Export verified revision**. You can finish here or translate later. See [Source review & export](source-review.md) and [Files and exports](outputs.md).

### Translate and verify a second language (optional)

```text
Source transcript
↓
Translate by hand or make
a translation candidate
↓
Correct the translation by hand
↓
Save a verified translation
↓
Export the translation
```

- **Choose a source and direction.** Prefer the manually verified ASR result from the previous steps. If you choose text before manual verification, EwP records its source status. Use **Skip LLM-assisted translation** to translate manually, or choose OpenRouter, LM Studio or Ollama to generate a translation draft. A translation dictionary can supply terms for that direction. See [Optional translation](optional-translation.md).
- **Manual translation review.** Compare every unit with the source and check meaning, names and speakers. Use **Apply translation**, confirm manual semantic verification, then **Save and prepare for export**. Choose formats and use **Save and export**. Review the exported files before sharing them. See [Translation review & export](translation-review.md).

### Know what is sent

- **ASR.** Local transcription uses models prepared during installation. OpenRouter ASR sends audio after explicit consent for the staged jobs. The downstream cloud provider can change, and I have no control over that choice.
- **Correction and translation.** The API sends text and relevant dictionary data or context to the selected server, either locally or in the cloud. Confirm the disclosure for that operation even for a server on this computer. OpenRouter also requires an explicit downstream provider for the selected text model. For local text models read the [Ollama setup and privacy guidance](ollama.md).
- **Control before sharing.** Provider checks and price refresh do not upload recordings or grant consent to send data. Local APIs run in separate processes with their own logs and connections. EwP disables known telemetry mechanisms in its dependencies. Other components and the operating system can still connect to the network. I cannot guarantee that the entire workflow can run offline.
- **Check output quality.** Treat raw ASR output and model suggestions as drafts. Review them by hand before using or exporting them.

## Keep work and transfer it

- **Saved work** restores selections, plans, queue references and draft checkpoints. Save before closing and load the workspace to continue with its associated files. See [Saved work & cleanup](saved-work.md).
- **Profiles** carry preferences, color palettes, catalog records and optionally dictionary editions. Profile exports exclude recordings, transcript results, saved API keys and processing confirmations. See [Settings & About](settings.md).
- **Dictionaries** preserve editions of project terms and conventions. Import or export an edition independently and select it for the intended correction or translation. Check candidate text against the source yourself. See [Dictionaries](dictionaries.md).
- **Backups** need the workspace and associated recordings, results, review files and chosen external folders. These working files are stored in plaintext. When restoring, check that the referenced paths still work and give fresh consent before any transfer. See [Back up and move your work](backups.md).

For setup and diagnostics, see [Troubleshooting](troubleshooting.md), [Windows setup](windows-native.md), [Ubuntu upgrade recovery](ubuntu-upgrade.md) and the [command-line reference](cli.md).

## Recommended hardware

For fully local transcription, I recommend an **NVIDIA RTX 30xx-series GPU or newer with
12+ GB VRAM**, **32 GB RAM**, a CPU with **at least 8 cores** and an SSD with **at least 25 GB
free**, plus space for additional models, recordings and results. The reference configuration is
**RTX 3090/24 GB**. Smaller VRAM configurations may work, but have not been tested;
**below 12 GB VRAM, I recommend cloud transcription**.

Cloud transcription and reviewing existing results do not require an NVIDIA GPU. AMD ASR on
Windows is experimental and untested on a physical AMD GPU. Compatible drivers and libraries
are required for local processing; see [hardware and driver compatibility](https://github.com/Polikles/ewp-transcripts/blob/main/docs/HARDWARE.md).

## Supported scope

EwP serves one user on a local computer and binds to loopback. Recognition accuracy varies with the recording, language and chosen model.
