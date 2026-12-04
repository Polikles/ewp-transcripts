# Product scope

## Purpose

EwP Transcripts turns recordings into editable transcripts, speaker-labelled text and subtitles.
It is a post-production tool: review automatic output against the source before publishing it.
The same application core serves the Windows window, local browser interface and CLI.

Typical workflow:

```text
record audio → edit tracks on a shared timeline → export audio/video
→ transcribe → review text and speakers → export TXT / SRT / VTT
```

## Supported workflow

- Individual audio/video files, directory processing and explicitly enabled recursion.
- Groups of synchronized mono files representing one recording; mono/stereo channel inspection.
- Local WhisperX ASR or optional OpenRouter ASR, word alignment and mixed-recording diarization.
- Explicit speaker names from parameters, filenames or track metadata.
- Manual source review, immutable revision history and correction dictionaries.
- Optional model-assisted correction and translation with explicit data-transfer consent.
- Manual translation review, source/target provenance and verified exports.
- Canonical results JSON and derived TXT, SRT, VTT, segments JSON and supported styled exports.
- Queue planning, explicit start, cancellation/retry, saved work and recovery.
- English/Polish interface, personalization, managed installation/update/repair/removal and CLI.

Local processing uses explicitly prepared models and disables known supported telemetry settings.
The application cannot guarantee that all third-party components or OS services remain offline.
Cloud use has separate keys, costs and consent; it does not require the recommended local GPU.
See [hardware guidance](HARDWARE.md) and [security/privacy](11-security-and-privacy.md).

## Boundaries

The app is a single-user local tool, not a public multi-user service. It does not provide voice
biometrics/cloning, clock-drift correction, parallel GPU jobs or a Docker distribution. Audio
sources and canonical results are preserved; diagnostics and review do not silently rewrite them.
Planned enhancements belong to the [roadmap](99-roadmap-v2.md), not the current feature contract.

## Input assumptions

- Grouped tracks use one shared timeline, sample rate and practically identical duration.
- Each separate speaker track contains one speaker; crosstalk is minimal or removed beforehand.
- Clear, normalized recordings generally yield better recognition than distorted/noisy audio.
- Polish and English are supported workflow languages; quality still depends on the model/material.
- A typical recording is up to 60 minutes; this is guidance rather than a technical duration limit.

## Quality priorities

1. Preserve user data and avoid overwriting.
2. Transcribe faithfully, retaining meaningful repetition and self-correction.
3. Keep word timing and speaker assignments usable for source review.
4. Produce readable subtitles from reviewed text.
5. Preserve provenance and reproducibility.
6. Improve performance without silently weakening the preceding requirements.
