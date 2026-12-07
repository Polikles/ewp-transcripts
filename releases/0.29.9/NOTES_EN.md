# EwP Transcripts 0.29.9

## What's changed

- Add local Ollama correction and translation, with Windows server start and automatic model discovery for Ollama and LM Studio.
- Make long, multi-speaker correction more robust while preserving numeric notation, speaker ownership and bounded retries. Show saved versus new replies, fresh attempts and per-recording errors.
- Keep named profiles and readable dictionary folders outside outputs; restore the bundled example dictionaries and prevent repeated profile imports from creating conflicting workspace snapshots.
- Add bilingual Ollama setup and backup/transfer instructions, automatic dictionary catalogs and clearer local-provider controls and Windows checks.

[Installation and user guide](https://github.com/Polikles/ewp-transcripts/blob/v0.29.9/docs/gui/README.md) · [Ollama setup](https://github.com/Polikles/ewp-transcripts/blob/v0.29.9/docs/gui/ollama.md) · [Full changelog](https://github.com/Polikles/ewp-transcripts/blob/v0.29.9/CHANGELOG.md)

Back up recordings, results and saved work before updating. Profile export excludes recordings, results and saved API keys. Automated corrections and translations still require manual review.

## Distribution details

The Windows installer is unsigned. Final files require verified GitHub attestations; signing/provenance status is recorded in the release index and package README. Ollama is installed and maintained separately; its server can log supplied text.
