# WSL system requirements

## Recommended local configuration

- Windows 11 with virtualization enabled and current WSL2.
- Ubuntu 24.04 or 26.04; Ubuntu 26.04 is recommended for new installations.
- NVIDIA RTX 30xx or newer with 12+ GB VRAM, 32 GB RAM and a CPU with at least 8 cores.
- SSD storage with at least 25 GB free plus extra models, recordings and outputs.
- Windows host GPU driver meeting the [library compatibility baseline](../docs/HARDWARE.md).

The tested reference is RTX 3090/24 GB. Smaller VRAM configurations may work, but have not been
tested; below 12 GB, cloud transcription is recommended. Cloud/review mode does not require NVIDIA.
No Linux display driver or separate system CUDA Toolkit is required inside WSL.

## Software and storage

Use Python 3.12, uv with the committed lockfile, FFmpeg/ffprobe and compatible FFmpeg 7 audio
libraries for TorchCodec. Ubuntu's FFmpeg 8 executable may run while its libraries cannot be
loaded by TorchCodec 0.7; the setup/repair scripts prepare compatible private audio libraries.
See [troubleshooting](TROUBLESHOOTING.md).

Internet access is required for installation and explicit model preparation. Cache-only adapters
and known telemetry opt-outs reduce processing-time downloads, but complete offline behavior of
the app, dependencies and OS cannot be guaranteed. See [offline controls](OFFLINE_MODE.md).

Keep the checkout, environments, caches, temporary audio and active work on the Linux filesystem
for performance. Recordings can be read from Windows drives. Typical locations are:

```text
/home/<user>/transkrypcje/ewp-transcripts
/home/<user>/.cache/ewp-transcripts
/home/<user>/.cache/huggingface
```
