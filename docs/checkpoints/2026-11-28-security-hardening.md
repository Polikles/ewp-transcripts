# Security hardening and offline readiness — 2026-11-28

## Authority and frozen baselines

Owner reviewed V1 and supplied D1–D9; V1 is archived in local commit673dc25. Source hardening is
in a24505c; V2 comparison/advisory triage is in94c3c0c. Each report has its own LOCAL commit.
NO PUSH until final EN report with corresponding PL. Intermediate reports stay in archive; policy
TXT remains draft. No framework mapping, attestation/distribution, public release or stages4–5
before acceptance of1–3. Delivered0.26.2/source040e008/native run45970090999 remain immutable.

Latest owner follow-up authorizes safe defaults without unnecessary workflow disruption, full
library compatibility assessment and explicit preparation/testing of local models during setup.
Supported telemetry remains off; no hidden downloads while processing. Earlier blanket pin-hold
instructions now permit selected support-library security updates; stable ML/model family stays fixed.

## V1 to V2

Implemented known telemetry opt-outs/Settings/CLI/queue/job checks, repaired-control warnings,
bounded no-redirect provider HTTP and loopback proxy bypass, literal candidate labels, private owned
state and fewer default identifiers. Explicit per-model text-provider choice uses only/order,
no fallback and route-bound consent/provenance/resume. Cloud ASR remains available with variable
provider warning; require data_collection=deny, not mandatory ZDR. Missing tokenizer fallback F10
is guarded. V2 gate1298 passed/20 skipped;145 initial package/advisory-ID rows retained separately.

## V3 candidate changes

Local backend imports enforce supported Hub/Transformers cache-only controls alongside telemetry.
Managed install/update/repair/model maintenance prepares/checks PL/EN Punkt data explicitly before
an automatic doctor --test-local-workflow. Windows preliminary checks defer model tests until after
preparation. Installed ASR variants, PL/EN alignment and diarization run sequentially in isolated
workers on synthetic silence/fixed alignment text, with a600-second model limit, no user media or
credential-store access, sanitized statuses and optional per-model installer progress. Workers deny
Python socket/DNS/datagram audit events; native/third-party/OS egress remains a boundary. Missing
models are untested, failed execution or malformed/absent diagnostic reports cannot imply success.
Cloud-only setup skips execution; there is no queue-time download fallback. Explicit CLI/helper
repeat mode and Windows scenarios are documented in security/LOCAL_OFFLINE_READINESS.md.

Whole graph resolved for configured Linux/Windows/Python3.12 environments:153 to155 lock entries;
20 updates and2 coordinated OpenTelemetry additions. Matching Windows CPython3.12 wheels exist for
all22 changes. Selected fixes include NLTK, HTTP/CA/cache helpers, Lightning, OpenTelemetry,
setuptools, Pillow and Mako. Stable WhisperX3.8.6/Torch2.8/TorchAudio2.8/TorchVision0.23/codec0.7/
pyannote4.0.7/Transformers4.57.6/Hub0.36.2 and immutable model revisions preserved. Latest stable
WhisperX constrains the older ABI/Hub family; a Torch/Transformers latest-version jump is not an
isolated compatible patch. Retain actual checkpoint-loading risk rather than blanket acceptance.

Latest OSV query:154 named/versioned lock entries,20 raw records in Torch and Transformers. These
are not20 independent exploitable bugs; aliases/source coverage differ from the initial165 raw
scanner records. All145 original review rows/reachability and new Mako/Pillow findings remain in V3.
Native-binary advisory coverage is still incomplete. New graph resolution is not GPU qualification.

## Verification and remaining work

Full final gate PASS:1315 passed/20 skipped/2 existing fork warnings; Ruff/format/mypy127 files PASS.
Separate integration18 passed/4 deselected. uv lock --check --offline and uv pip check PASS
(152 installed distributions). Actual offline imports of the speech family/CTC classes/native codec
PASS, from neutral and checkout CWD. Private FFmpeg7.1.5 source SHA verified and TorchCodec decoded
real synthetic PCM samples exactly. Explicit NLTK setup into a private temporary directory PASS;
repeat preparation with Python socket events denied PASS without a download. Temporary shared-mode
directory rejection was preserved, not bypassed; NLTK safe-import/path controls stay enabled.

No GPU or model snapshots on this VM: complete synthetic model execution and authorized real-speech
Windows/GPU/egress verification remain pending. PowerShell/C#/WebView/UI/OS-store/ACL scenarios are
prepared, not run here; no PowerShell/.NET/native CI.20 existing skips remain explicit. No new EXE,
public push, paid call, real recording or credential inspection; provider spendUSD0.0291461230985028369.

V3 source/test hashes and content-free compatibility evidence are in the matching offline-readiness
JSON checkpoint; private detailed logs/metadata are kept beside the repo in private-reviews/.
NEXT: review V3, qualify a concrete Windows/GPU candidate and incorporate workstation results.
Then finalize EN+PL report and policy for owner acceptance. Stages4–5 and framework mapping WAIT.
