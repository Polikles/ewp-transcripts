# Dependency baseline

The authoritative dependency set is the committed pyproject.toml and uv.lock. Python/native
runtime manifests and installer/toolchain.json pin downloaded tooling; installer/models.json
pins model snapshots. Use these files rather than a copied lock hash in prose.

## Current stack

| Component | Pinned version |
| --- | --- |
| Managed Python | 3.12.16; application targets Python 3.12 |
| WhisperX / CTranslate2 NVIDIA | 3.8.6 / 4.8.1 |
| torch / torchaudio / torchvision | 2.8.0+cu128 / 2.8.0+cu128 / 0.23.0+cu128 |
| TorchCodec / pyannote-audio | 0.7.0 / 4.0.7 |
| CUDA / cuDNN | 12.8.90 / 9.10.2.21 |
| Typer / Pydantic | 0.27.0 / 2.13.4 |
| RapidFuzz / keyring / NLTK | 3.14.5 / 25.7.0 / 3.10.4 |
| Ruff / mypy / pytest | 0.16.1 / 2.3.0 / 9.1.1 |

Windows AMD uses the separately pinned [experimental overlay](AMD_EXPERIMENTAL.md).
[Hardware guidance](HARDWARE.md) describes capacity, driver and library compatibility.
Ubuntu 24.04/26.04, including WSL2, are maintained paths. Native library compatibility must be
checked independently of whether a system FFmpeg command runs; see [Ubuntu recovery](gui/ubuntu-upgrade.md).

## Pinning and updates

- Releases use committed locks and verified download manifests, not moving source branches.
- Model revisions are separate from application/dependency versions.
- Prerelease experiments use isolated environments.
- ML/native upgrades require compatibility and relevant workflow/GPU checks; unit tests alone
  do not establish inference quality or support for every device.
- results.json records versions actually used by the run.
- Review updates and advisories under [component maintenance](COMPONENT_MAINTENANCE.md).

## Model limitations

Mixed/overlapping speech can be misrecognized or assigned to the wrong speaker. Some numbers and
symbols lack aligned word timestamps; alignment depends on language and model. Group/channel
classification precedes diarization to preserve intentional speaker tracks. All machine output
requires human review; a pinned dependency set does not guarantee recognition accuracy.
