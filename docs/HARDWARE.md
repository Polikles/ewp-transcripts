# Hardware recommendations and library compatibility

## Recommended configuration

For fully local transcription, I recommend:

- An NVIDIA RTX 30xx-series GPU or newer with **12 GB VRAM or more**.
- **32 GB RAM** and a processor with **at least 8 cores**.
- An SSD with **at least 25 GB free**, plus space for additional models, recordings and results.
- Windows 11 or Ubuntu 24.04/26.04, including WSL2. Ubuntu 26.04 is recommended for new installations.

The tested reference is **RTX 3090 with 24 GB VRAM**. These are recommendations, not a guarantee
for every card, model or recording. Smaller VRAM configurations may work, but have not been
tested; **below 12 GB VRAM, I recommend cloud transcription**.

Cloud transcription and reviewing existing results do not require an NVIDIA GPU. Cloud ASR,
correction and translation need an internet connection, an OpenRouter key and consent to send
the corresponding audio or text. Provider charges apply. Installation requires internet access,
including for local mode, to prepare dependencies and selected models.

## NVIDIA libraries and drivers

GPU memory alone does not establish compatibility. The selected GPU must also be supported by
the installed libraries and driver. No separate system CUDA Toolkit is required.

| Component | Pinned version or requirement |
| --- | --- |
| Python / PyTorch | CPython 3.12; torch and torchaudio 2.8.0 from the cu128 index; TorchCodec 0.7.0 |
| Speech recognition | WhisperX 3.8.6; CTranslate2 NVIDIA 4.8.1 |
| CUDA / cuDNN | CUDA runtime 12.8.90 (12.8 Update 1); cuDNN 9.10.2.21 |
| Library architecture check | Supported Compute Capability 7.0+ kernels must exist in both pinned PyTorch and CTranslate2 binaries. This technical limit is separate from the recommended configuration above. |
| Driver baseline | Windows/WSL: 572.61; native Linux: 570.124.06 |
| Known preflight capability values | 7.0, 7.5, 8.0, 8.6, 8.9, 9.0, 10.0, 12.0; unknown values require diagnostics rather than an assumed success. |

The driver versions are compatibility baselines, not current security-patch recommendations.
Keep the GPU driver updated through NVIDIA/AMD and system updates. EwP does not install or patch
the system GPU driver. In WSL, use the Windows host GPU driver rather than a Linux display driver.
The CUDA version displayed by `nvidia-smi` describes driver compatibility, not a model test.

### Installation checks

The installer reads GPU identity, driver, compute capability and dedicated VRAM without loading
models. Unsupported or unverified devices receive diagnostics and cloud guidance. A compatible
device below 12 GB VRAM receives a warning; a deliberate local choice may remain available.
The classification below separates compatibility, minimum memory and recommendations.
Automatic post-install diagnostics test the prepared runtime separately.

From 0.28.0 the installer/model-preparation gate uses these shared tiers:

| Result | Local-model preparation |
| --- | --- |
| Unsupported runtime/driver or known dedicated VRAM below 6 GB | Unavailable; cloud ASR remains available. |
| Compatible lower-memory or older NVIDIA | Experimental; below 12 GB cloud ASR is recommended. |
| AMD, including 8 GB+ | Experimental and physically untested. Unknown dedicated memory is unverified. |
| Compatible NVIDIA Ampere or newer (GeForce RTX 30xx+) with 12 GB+ | Recommended capacity; actual diagnostics still apply, no blanket performance guarantee. |

Unknown memory never becomes a recommendation. AMD dedicated memory is read through DXGI when
it can be matched unambiguously, rather than the legacy 32-bit AdapterRAM value; multiple cards'
VRAM is not summed. CPU physical-core/RAM inventory is compared with 8+ cores / 32 GB as advice,
not a cloud-installation blocker. The cloud path does not require the fully local recommendation.

VRAM from separate GPUs is not added. The check respects an explicit `CUDA_VISIBLE_DEVICES`
selection (index/UUID), an unambiguous single GPU or explicit `PCI_BUS_ID` ordering; otherwise
multi-GPU selection remains unverified. Unknown memory is not treated as sufficient. Capacity
guidance accounts for small driver reservations on nominal 12 GiB devices; it does not promise
that a model will fit in currently free memory.

## AMD on Windows — experimental

The [experimental AMD adapter](AMD_EXPERIMENTAL.md) runs ASR on the GPU and word alignment and
speaker diarization on the CPU. Physical AMD inference and performance have not been tested.
Detection alone does not confirm HIP or float16 support; the prepared runtime must pass
diagnostics. An AMD processor alone does not select this adapter. AMD acceleration is not
provided for Ubuntu/WSL by this adapter.

## Sources for the pinned stack

These references describe the versions used by the project. Review the dependency lock and
runtime manifests when updating them.

- [PyTorch cu128 architecture policy](https://dev-discuss.pytorch.org/t/cuda-toolkit-version-and-architecture-support-update-maxwell-and-pascal-architecture-support-removed-in-cuda-12-8-and-12-9-builds/3128)
- [CTranslate2 4.8.1 Windows build](https://github.com/OpenNMT/CTranslate2/blob/v4.8.1/python/tools/prepare_build_environment_windows.sh)
- [CTranslate2 float16 capabilities](https://github.com/OpenNMT/CTranslate2/blob/v4.8.1/docs/quantization.md)
- [CUDA 12.8 Update 1 driver table](https://docs.nvidia.com/cuda/archive/12.8.1/cuda-toolkit-release-notes/)

The installer summary displays OS-visible RAM using binary units (labelled GB, as in Windows).
Hardware-reserved memory may make it slightly lower than the capacity of installed DIMMs.
Processor/core details and successful dependency checks remain in diagnostics; failures and
necessary GPU compatibility warnings remain visible. Computer checks require at least 25 GB
free on the target volume, including updates and model maintenance.
