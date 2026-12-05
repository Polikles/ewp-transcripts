# E05 component and external-service review — 2026-12-05

This is a feature-batch delta review, not a new independent security audit. The approved dated security report remains unchanged. Paired JSON retains exact-lock results, sources, current-version queries, pin hashes and per-case assessments.

## Decision

No Ollama Python SDK, binary or model is bundled. The native API adapter uses the existing HTTP transport and faithful text contracts. Retain the coordinated ML/native/model pins: the exact-lock scan of 154 PyPI entries has no new advisory IDs against the 2026-12-04 baseline. This does not imply that prior accepted findings disappeared or that unmatched software is safe.

Current stable external Ollama 0.40.21 (published 2026-12-04) and its pinned API types were reviewed. OSV returns nine broad Go-module findings whose ranges have no fixed upper event. GitHub source advisories identify older affected versions, with no first-patched version supplied. Being outside those ranges is a triage fact, not an independently proven vendor fix.

| Finding | Stated affected version | EwP applicability and boundary |
| --- | --- | --- |
| [GO-2025-3557](https://github.com/advisories/GHSA-fccc-8m69-8r78) / CVE-2025-0315 | <= 0.3.14 | Malicious GGUF model creation can exhaust memory. The adapter does not create or upload models. Imported/downloaded third-party weights remain a server/operator trust boundary. |
| [GO-2025-3558](https://github.com/advisories/GHSA-89qx-m49c-8crf) / CVE-2024-12055 | <= 0.3.14 | Malformed GGUF can trigger out-of-bounds reads/crash during model creation. No model creation/upload endpoint is used by EwP; model parsing in the external server is not independently qualified. |
| [GO-2025-3559](https://github.com/advisories/GHSA-9gcr-28rp-cc24) / CVE-2025-0317 | <= 0.3.14 | Malformed GGUF metadata can cause division by zero during creation. No create/upload request is made; retain trusted model sources and current server maintenance. |
| [GO-2025-3582](https://github.com/advisories/GHSA-p2wh-w96x-w232) / CVE-2025-0312 | <= 0.3.14 | Malformed GGUF creation can dereference a null pointer. No create/upload path in this adapter; external model parser remains untrusted third-party code. |
| [GO-2025-3689](https://github.com/advisories/GHSA-2xf2-gjm6-g2c6) / CVE-2024-8063 | <= 0.3.3 | A crafted GGUF block count can cause division by zero. No model upload or creation in EwP; user-managed model installation remains outside that boundary. |
| [GO-2025-3695](https://github.com/advisories/GHSA-wrh5-cmwx-q2qr) / CVE-2025-1975 | <= 0.5.11 | A malicious model manifest can cause denial of service through pull. EwP never invokes pull; manual model download still exposes the separately operated server to its own model-management code. |
| [GO-2025-3824](https://github.com/advisories/GHSA-x9hg-5q6g-q3jr) / CVE-2025-51471 | <= 0.9.6 | A pull authentication realm can expose a token. EwP sends no credentials and never calls pull. Manual registry authentication/download is a separate Ollama responsibility; do not infer that this removes vendor-side token risk. |
| [GO-2025-4251](https://github.com/advisories/GHSA-f6mr-38g8-39rg) / CVE-2025-63389 | <= 0.13.5 | Unauthenticated model management is relevant to a reachable server. Keep default loopback and no arbitrary remote exposure. Same-machine software can still use the unauthenticated service. Newer version number is not proof of API authentication; explicit remote opt-in only records informed intent. |
| [GO-2026-5750](https://github.com/advisories/GHSA-x99g-8v8j-25j2) / CVE-2026-7020 | <= 0.20.2 | Image-generation tensor transfer may permit path traversal. The adapter sends text-only chat and no images, tools, tensor-transfer or image-generation requests. The separately installed server still needs vendor updates. |

## Controls and explicit trade-offs

- EwP calls only tags, show and text chat. No account/key, automatic install/start/pull, audio, tools, image generation, cloud fallback or redirect following. Stable vendor metadata is checked before every text request; exact advertised model digest binds provenance and resume identity. That digest is not an independent hash of the server model files.
- Loopback is the default. Remote use requires explicit opt-in and permits a separately trusted server; the server can lie about metadata or forward content. Unknown third-party behavior and same-machine malware cannot be guaranteed away. Local management remains unauthenticated.
- Manual OLLAMA_NO_CLOUD=1 plus restart disables supported cloud features. It is not a blanket update/download/telemetry/zero-egress guarantee. Browser readiness sends metadata only; generation requires scoped consent.
- Keep the server independently serviced. Avoiding a bundled runtime reduces package size and project servicing load but makes version/model installation and third-party logs the user’s responsibility. No version freeze or automatic vendor update is introduced.
- Context is bounded to 8192 tokens and output to 4096; implicit truncation/context shift is disabled and incomplete output is rejected. This can fail on oversized prompts instead of silently omitting source. Schema output is the default; compatibility modes retain faithful validators and manual review.
- Ollama can retain VRAM after a request. Manual ollama stop is documented before local ASR. EwP does not forcibly kill or unload another application’s model.

## Compatibility and servicing

The JSON lists current availability for CT2, HF Hub, NumPy, pyannote, Pydantic/core, Torch family and Transformers. New upstream versions alone do not justify splitting the qualified CUDA/TorchCodec/WhisperX family. Existing FFmpeg ABI, experimental AMD pins and model revisions stay unchanged. No newly reachable exact-lock advisory or integration prerequisite was found that requires that upgrade.

.NET SDK10.0.404/runtime10.0.15 and WebView2 SDK1.0.4370.26 remain current in the queried channels; actual Windows Evergreen version belongs to CI evidence. Shipped uv0.13.10 is behind0.13.13. Reviewed patch paths include trusted PyPI publishing and preview proxy-index authentication, neither used by EwP locked install/run or its GitHub publisher. A separately tested tool update is deferred; this is not a claim that older tools have no unknown defects. Native/driver CVEs and real GPU inference are not exhaustively audited by this delta.

Playwright1.56/Chromium141 are disposable test tools, not application dependencies or a shipped browser. They exercise synthetic loopback DOM/transport paths only. Actual installed Ollama generation, first Windows installation, quality and hardware remain owner trials.

## Primary references

[Ollama native chat](https://docs.ollama.com/api/chat), [local-only configuration](https://docs.ollama.com/faq), [stable API types](https://github.com/ollama/ollama/blob/v0.40.21/api/types.go), [stable release](https://github.com/ollama/ollama/releases/tag/v0.40.21), [uv patch release](https://github.com/astral-sh/uv/releases/tag/0.13.13). Each advisory is linked above.
