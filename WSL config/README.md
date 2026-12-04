# EWP-transcripts operator guide

**GUI:** [Update and launch in WSL](../Instructions/GUI_QUICKSTART.md).

This directory provides source-checkout setup, maintenance and terminal workflow instructions
for Ubuntu under WSL2. For packaged installation, use the user manual.

For one complete command-oriented entry point, start with
[`../Instructions/README.md`](../Instructions/README.md). The files below provide the
detailed WSL setup and revision procedures linked from that runbook.

## Fresh WSL installation

Follow these documents in order:

1. [`SYSTEM_REQUIREMENTS.md`](SYSTEM_REQUIREMENTS.md) — supported host and hardware.
2. [`INSTALL_WSL.md`](INSTALL_WSL.md) — install Ubuntu 24.04 or 26.04 under WSL2.
3. [`INSTALL_TOOLS.md`](INSTALL_TOOLS.md) — install FFmpeg, Git, uv, and Python 3.12.
4. [`CUDA_SETUP.md`](CUDA_SETUP.md) — verify Windows-driver GPU passthrough.
5. [`INSTALL_APPLICATION.md`](INSTALL_APPLICATION.md) — clone and synchronize the
   committed lockfile.
6. [`MODEL_SETUP.md`](MODEL_SETUP.md) — explicitly download the pinned local models.
   First-time users: [`HUGGING_FACE_TOKEN.md`](HUGGING_FACE_TOKEN.md) explains gated
   pyannote access and read-only token handling with screenshot placeholders.
7. [`OFFLINE_MODE.md`](OFFLINE_MODE.md) — verify normal local-only operation.

Use [`VERIFY_ENVIRONMENT.md`](VERIFY_ENVIRONMENT.md) before changing an existing system
and [`TROUBLESHOOTING.md`](TROUBLESHOOTING.md) when a check fails. The complete
clean-distribution acceptance procedure is retained as
[`RUN_RELEASE_FRESH_WSL_INSTALL.md`](RUN_RELEASE_FRESH_WSL_INSTALL.md).

## Use the application

- [`USE_CURRENT_MVP.md`](USE_CURRENT_MVP.md) — inspect, plan, transcribe, export,
  version, and clean jobs safely.
- [`REVISE_TRANSCRIPTS.md`](REVISE_TRANSCRIPTS.md) — prepare, edit, preview, apply,
  audit, and export immutable corrected transcript revisions.
- [`TRANSLATE_TRANSCRIPTS.md`](TRANSLATE_TRANSCRIPTS.md) — migrate legacy English
  review copies into exact-lineage translation reviews, then preview, apply, audit, and
  export English TXT/SRT/VTT.


## Historical validation material

Phase spikes, implementation gates, benchmark procedures, and release-specific retests
are preserved under [`../archive/mvp-validation-runbooks/`](../archive/mvp-validation-runbooks/README.md).
They document how the MVP was accepted; they are not installation or usage instructions.

## Safety rules

- Do not install a Linux NVIDIA display driver inside WSL.
- Keep the repository, environment, model cache, and work directories in the WSL Linux
  filesystem rather than under `/mnt/c` or `/mnt/d`.
- Never store `HF_TOKEN` in repository files, configuration, logs, or shared feedback.
- Source recordings and transcripts remain local unless the owner explicitly chooses to
  share a sanitized excerpt.
- Never edit or overwrite `*_results.json`; it is the canonical source of truth.
