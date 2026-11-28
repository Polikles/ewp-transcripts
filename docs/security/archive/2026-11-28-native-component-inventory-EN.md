# Native component inventory — Windows test candidate 0.26.3

Reviewed implementation: `8d1b17ab838b9a8685f15b1c7ec6fa5bc5a55730`.

Working technical evidence, 2026-11-28, for the next full English review **after Windows results**.
V1–V3 remain immutable. The owner treats assessed ML residuals under the same third-party software
trust boundary: reasonable checks cannot guarantee vendor behavior. There is no separate requested
ML-risk acceptance gate. Overall report/privacy approval is still pending. After returned results:
fixes → next EN report → owner acceptance → PL report and updated EN/PL policy → attestations/release.
No push, Actions, attestations or public release occur in this work.

## Inventory, source and application relevance

| Component | Candidate / ownership | Application use and assessment |
|---|---|---|
| .NET SDK / self-contained Windows runtime | Verified SDK10.0.404; runtime10.0.15, existing pins | SDK is a local build tool with telemetry opted out. WPF host/installer carry their own runtime. Official metadata reports10.0.15 as current10.0 security patch, active support through2028-11-14. Global .NET updates do not patch these self-contained executables: future runtime fixes require a rebuild. |
| WebView2 SDK | NuGet1.0.4370.26, existing lock/content hash; current stable metadata | This is the SDK/loader, **not** the browser engine version. NuGet restore/locked package checks and audit cover the package, not the installed Chromium runtime. |
| Evergreen WebView2 Runtime | OS/user-installed Microsoft component, version collected on Windows | Uses an isolated per-OS-user app profile. Evergreen security updates are retained. Runtime/update/Windows diagnostic services can contact Microsoft independently of page fetches. App navigation/resource filters are not a universal browser-network firewall. |
| Windows FFmpeg/ffprobe/shared DLLs | Previous Gyan7.1.1 → maintained7.1.5 shared LGPL build; archive and every packaged EXE/DLL plus license pinned | Parses user media before normalizing it. Malformed container/decoder input is relevant even when audio is extracted from video; do not dismiss all video-parser defects because output is audio. Update stays in the TorchCodec-compatible ABI. File hashes verify installed reuse; older/different files trigger replacement on update. |
| Linux private FFmpeg | Existing verified source7.1.5, small private shared PCM build | TorchCodec ABI bridge, no system replacement. System CLI FFmpeg remains distribution-managed. Private build deliberately enables only the synthetic/working PCM path. |
| PyAV18.0.0 | Existing locked wheel; separately bundled FFmpeg libraries | Linux wheel reports avutil60/avcodec62/avformat62 family. Windows library versions are collected by the test helper. This is distinct from the external7.1.x runtime. NVIDIA WhisperX receives working samples; AMD faster-whisper decodes generated PCM WAV. No raw-user-video API is added. Decoder advisories require that exact library/function/input path; we do not claim every bundled codec was assessed or patched by changing external FFmpeg. |
| CPython | Managed installation now explicitly selects3.12.16; source VM baseline3.12.13 remains intact | Python3.12.16 is a published security release supported by the pinned uv build table. A vague3.12 request can retain an older installed patch. The candidate chooses the patch explicitly, with --no-bin and --no-registry, avoiding new global Python aliases/PEP514 registration. Legacy registrations are not blindly removed. |
| CPython native TLS | Tested standalone3.12.16 reports OpenSSL3.5.9 | HTTPS/token transport depends on this native runtime and the applicable trust store/proxy configuration. No user certificate store is modified. Versions, trusted distribution/digests and tests are evidence, not a guarantee about every native dependency. |
| uv | Existing digest-pinned0.13.9 Windows/Linux archives | Explicit runtime/dependency setup; normal app launch uses the installed interpreter. Upstream standalone Python mapping selects known versioned downloads. Integrity pins do not eliminate upstream/build compromise risk. Models remain separate explicit preparation. |
| Torch/TorchAudio/TorchVision/TorchCodec | 2.8.0/2.8.0/0.23.0/0.7.0 retained | CUDA/native ML/checkpoint boundary previously assessed in V2/V3. No unsupported isolated Torch upgrade or new model family. Current CPU imports/decoding plus full Python3.12.16 regressions are available evidence; Windows GPU/model execution remains for the owner. |
| NVIDIA CTranslate2 / cuDNN / CUDA libraries | CTranslate2 4.8.1; existing cu128 wheel family, CUDA runtime12.8.90/cuDNN9.10.2.21 baseline | No separate full CUDA Toolkit is installed. Nsight/nvdisasm/nvJPEG-specific bulletins must not be applied indiscriminately to an audio runtime. Exact Windows DLL/driver versions are collected. Compatibility floors do not mean current security patches. |
| AMD overlay | Official HIP CTranslate2 4.9.1; two digest-pinned ROCm7.2.0.dev0 packages | Experimental, no physical AMD qualification. SHA checks gate archive/wheel/DLL identities. Newer ROCm exists; the dev-version label alone neither proves all stable7.2 security fixes present nor identifies a concrete exploit. Driver/kernel/product-specific bulletins and untested Windows behavior remain explicit boundaries. No AMD upgrade or expanded hardware campaign is implied. |
| Visual C++ runtime / GPU drivers / Windows | System components; app preflight checks availability/compatibility | The installer does not replace drivers or globally patch Windows/VC. Tests record version metadata, not serials. Vendor-supported security updates are the user's/system administrator's responsibility. |
| Other native Python dependencies | Locked PyPI packages, including numeric/audio/image helpers | Initial advisory triage and selected updates remain in V3. This review is not an exhaustive reverse engineering of every vendored binary or all crate/native transitive code. The exact tested package graph and candidate hashes remain evidence for this selected build. |

## Concrete observations and mitigations

**NATIVE-01 — older Windows media runtime and parser boundaries.** The old7.1.1 build predates
upstream fixes listed in7.1.2, including CVE-2025-1594, CVE-2025-9951 and CVE-2025-59728/59731/59732/59733.
Version exposure and an input parser being reachable do not prove a working exploit in EwP. Still,
parsing malformed user media is a real prerequisite in this workflow, so the candidate updates within
7.1.x instead of dismissing the alerts. The pinned archive is7.1.5-1-g7d0e842004 from the maintained
FFmpeg-Builds project (formerly BtbN), linked from FFmpeg's downloads. Its producer asset digest was
checked before execution; per-file hashes and original license text are retained. This is a vendor
binary trust step, not an independently reproduced upstream build.

`ffprobe`, audio preparation and mixing now explicitly allow only `file,pipe` protocols on every
input. Normal local media still decodes. A real synthetic playlist test verifies HTTP denial before
any resource fetch; this is defense in depth, not a claim that we demonstrated an earlier exploit.
It does not sandbox arbitrary local file access, native memory corruption or the entire process.
TorchCodec/PyAV operate on the controlled working-audio route; untrusted raw input is first normalized.

**NATIVE-02 — browser-owned diagnostic traffic.** Official WebView2 documentation describes
SmartScreen and crash minidump reporting, plus Windows-governed required/optional diagnostics. The
candidate uses supported `IsCustomCrashReportingEnabled=true` to stop default Microsoft crash uploads,
and `IsReputationCheckingRequired=false` inside the loopback-only embedded view. External links still
open in the user's browser with that browser's own protection; OS SmartScreen is unchanged. A
Settings bridge reads/restores the reputation setting and reports the applied crash configuration.
Only fixed controls/runtime version/time are written to `native-privacy.json`; no profile/dump contents.

API references: [custom crash reporting](https://learn.microsoft.com/en-us/dotnet/api/microsoft.web.webview2.core.corewebview2environmentoptions.iscustomcrashreportingenabled),
[embedded reputation control](https://learn.microsoft.com/en-us/dotnet/api/microsoft.web.webview2.core.corewebview2settings.isreputationcheckingrequired).

The tradeoff is deliberate: local-only rendered resources lose the embedded reputation requests,
while the app's strict origin/navigation/resource restrictions remain. Required Windows diagnostics
cannot all be disabled by EwP; Windows optional diagnostics follow OS privacy settings. No global
policy/registry/firewall/diagnostic-service setting is changed. Page request filters and Python
telemetry flags do not establish silence of Chromium or OS services. A local workflow may work
without external connectivity while the OS attempts its own network activity.

Custom crash reporting still permits **local** minidump creation. Dumps can contain in-memory text
or secrets; no automated uploader/collector is added. The user-specific WebView profile/cache/crash
state is under LocalAppData/EwPTranscriptsState/desktop/(installation-and-user key), separate from
program files. Existing retained local state is not silently purged; the final policy must describe
its retention. The test ZIP deliberately excludes browser profiles, dumps, work-state and audio.
Past crash uploads cannot be retrospectively ruled out by a current settings check.

**NATIVE-03 — interpreter patch/side effects.** Explicit3.12.16 selection closes the setup ambiguity
where an already-installed older3.12 patch was reused. No new global executable/registry registration
is requested. Existing source environments are not silently migrated; the exact managed candidate
and test helper report the actual interpreter. A real second interpreter was tested against the same
locked dependencies without replacing the VM's original environment. Patch-level compatibility is
checked, rather than assuming all3.12 versions are identical or changing the ML ABI family.

**NATIVE-04 — attribution gap in the prepared TCP sampler.** Previous sampling only selected
executables under InstallRoot, which misses Microsoft-installed WebView children. The updated sampler
also follows observed owned descendants, including browser executables outside that path. Creation
times help avoid PID-reuse misattribution; no command lines are retrieved/exported. This still misses
short/UDP/detached-service activity, inaccessible processes and roots not observed during the sample.
Zero samples is not proof of zero attempted traffic. Pair observation with a real disconnected run.

## Advisory applicability notes

- .NET10.0.15's official current release lists16 CVE identifiers across runtime, ASP.NET and Visual
  Studio/tooling. The candidate already uses that fixed release. EwP is WPF, not an ASP.NET/Blazor
  server or Visual Studio workload, so presence of the .NET product name does not expose every
  feature. Keep servicing the self-contained runtime; no zero-unknown-vulnerability claim is made.
- NVIDIA January2026 bulletin5755 identifies Nsight Systems/Visual Studio tooling paths, which are
  not installed by EwP. September2025 bulletin5661 includes nvJPEG/nvdisasm/Nsight-related conditions,
  not a reason to blindly swap the pinned cu128 wheel for CUDA13. A user's separately installed
  Toolkit remains their own software boundary. Display-driver bulletins concern the actual system
  driver and require the matching platform/product branch; the preflight compatibility floor is not
  an assertion that such a driver is security-current.
- CUDA12.8 Update2 describes a cuBLAS correctness issue involving selected algorithms/Tensor Memory
  on specified newer compute capabilities. The reference RTX3090 is CC8.6 and does not match those
  stated hardware conditions. This does not qualify all other supported GPUs/algorithms. Preserve
  the tested family and record unsupported/experimental hardware limits.
- AMD-SB-6031 is a Device Metrics Exporter service/configuration issue. That exporter/container/server
  is not part of the two SDK wheels or app workflow. AMD-SB-6028 covers driver/kernel/ROCm issues with
  platform/product-dependent fixes; the experimental dev wheels and an unavailable physical card do
  not establish their universal remediation. Keep driver updates and the experimental label.

These are conditional code/component assessments, not exploit demonstrations or vendor warranties.

## Evidence and Windows follow-up

Available local checks: locked NuGet restore/audit; WPF self-contained cross-compilation; PowerShell7.6.10
parser; V8 syntax checks; source tests and real local media/protocol tests; full regression on original
Python and3.12.16; native speech imports/actual PCM decode with Python socket events denied. Record
exact final counts and hashes in the checkpoint/build-info, rather than treating compilation as a
Windows execution result. GPU/models are unavailable on this VM.

The Windows package provides one script for installer self-test, actual candidate/native identity,
synthetic media, optional explicit model workflow, synthetic Credential Manager and ACL checks, plus
owned-process TCP sampling. The owner supplies real-speech/offline/UI results. Runtime/driver versions
from that machine and any failures become input to the next full EN report. No final report/policy
approval is inferred from this inventory.

## Primary references (reviewed 2026-11-28)

- [.NET release metadata](https://builds.dotnet.microsoft.com/dotnet/release-metadata/10.0/releases.json),
  [.NET10 CVE/feature guidance](https://github.com/dotnet/core/blob/main/release-notes/10.0/cve.md).
- [WebView2 data/privacy and supported controls](https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/data-privacy),
  [Evergreen distribution/update model](https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/distribution).
- [FFmpeg security fixes](https://ffmpeg.org/security.html), [downloads/build providers](https://ffmpeg.org/download.html),
  [pinned shared-build release](https://github.com/FFmpeg-Builds/FFmpeg-Builds/releases/tag/autobuild-2026-06-30-13-34).
- [Python3.12.16 security release](https://www.python.org/downloads/release/python-31216/),
  [uv Python management/patch behavior](https://docs.astral.sh/uv/concepts/python-versions/),
  [uv release/advisory history](https://github.com/astral-sh/uv/releases).
- [NVIDIA5755](https://nvidia.custhelp.com/app/answers/detail/a_id/5755),
  [NVIDIA5661](https://nvidia.custhelp.com/app/answers/detail/a_id/5661),
  [driver bulletin index](https://www.nvidia.com/en-us/product-security/),
  [CUDA12.8 Update2](https://docs.nvidia.com/cuda/archive/12.8.2/).
- [AMD-SB-6028](https://www.amd.com/en/resources/product-security/bulletin/amd-sb-6028.html),
  [AMD-SB-6031](https://www.amd.com/en/resources/product-security/bulletin/amd-sb-6031.html).
