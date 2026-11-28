# Internal cybersecurity and privacy review — EN v3

**Date:** 2026-11-28 (UTC). **Status:** intermediate maintainer review; owner acceptance of the
final report/privacy policy remains outstanding. This is our own project review, not an independent
auditor's assessment. Framework applicability/mapping will be separate work after this report.

**Reviewed source:** `7b3fd6fcbcf3d6e7bfc835238c92ab9571cc148d` (Unreleased candidate). Delivered **0.26.2** binaries, their accepted
behavior and hashes remain unchanged; no new installer has been built, pushed or published.

**History retained:** [V1](2026-11-28-security-privacy-review-EN-v1.md), local commit `673dc25`, preserves
the first findings/owner decisions; [V2](2026-11-28-security-privacy-review-EN-v2.md), local commit
`94c3c0c`, reviews source `a24505c`, its hardening, 145 advisory rows and remaining exposure. This V3
has its own local report commit. The first findings are not superseded out of the record. Final EN
and corresponding PL reports must carry forward the full before/after account and workstation results.
NO PUSH until the final report. Privacy TXT remains a draft; attestation/distribution stages 4–5 wait.

## 1. Outcome and limits

The owner authorized safe defaults, whole-library compatibility investigation and installation-time
preparation so local processing can work offline. The candidate now explicitly prepares the known
language/model resources and runs an offline synthetic smoke check after managed local installation,
update, repair and model maintenance. It does not treat queue start as permission to download files.
Local engine imports enforce Hub/Transformers cache-only controls; known telemetry remains disabled.

A full declared dependency graph resolves for both configured Python 3.12 platforms. Selected security
fixes update **20 packages**, adding **2 coordinated OpenTelemetry packages** (153 → 155 lock entries).
All 22 changed/additional entries have matching Windows CPython 3.12 wheel tags in the lock.
Installed dependencies, real CPU imports/native WAV decoding and the application gate pass. These
are compatibility evidence, not a successful Windows/GPU model run: this VM has neither a GPU nor
the model snapshots. Complete model/real-speech and observed egress checks remain pending.

The stable WhisperX/Torch/TorchAudio/TorchVision/TorchCodec/pyannote family and model revisions stay
fixed. New Torch/Transformers families cannot be substituted individually into the stable WhisperX
requirements. Actual pyannote/Lightning checkpoint loading remains a conditional production concern;
we do not accept it implicitly just because model files are pinned or other packages were updated.

## 2. Scope of the three reviews

| Review | Inspected/tested | Main outcome |
|---|---|---|
| First, V1 | Application/browser/native/CLI/installer data flows; recordings/transcripts/state/logs/secrets; telemetry/provider HTTP/consent; dependency inventory; sanitized development-VM authentication and permissions | F01–F09 and explicit proposed decisions. First evidence and findings remain immutable in V1. |
| Follow-up, V2 | Authorized source hardening, exact provider-route binding and consent, local HTTP regressions, dynamic labels/private state, reachability of 145 initial package/advisory-ID rows, Windows scenarios | Source mitigations plus residual limits; F10 identified NLTK fallback download. 1298 tests passed; real Windows/GPU/egress checks not performed. |
| This follow-up, V3 | Complete graph resolution/latest-family comparison, selected locked updates, fresh OSV query, actual offline imports/native decode, explicit language preparation and recheck, source/model-free tests of isolated offline workflow checks, installer ordering/progress/report failure handling | Better offline preparation and version remediation; new-to-review Mako/Pillow entries; 1315 tests passed. No actual GPU/model, Windows GUI, ACL/store or packet-capture qualification. |

This turn did not re-inspect private media, retrieve a real API key, alter VM credentials, spend on
providers, run Actions or publish anything. Detailed evidence stays local/private; only reviewed,
content-free evidence accompanies this report. VM facts from V1/V2 remain qualified by their original
scope: owner-only project Hyper-V VM on the owner's workstation, accessed through Windows Terminal
SSH (owner statements); observed repo SSH Deploy Key, filesystem permissions/helper configuration,
and separate connector identities do not independently establish every external service scope.

## 3. Architecture and boundaries relevant to this change

```mermaid
flowchart TD
    U[User or installer] --> P[Explicit online preparation]
    P --> R[Pinned model snapshots and tokenizer data]
    U --> D[Explicit offline diagnostics]
    D --> W[Isolated synthetic model workers]
    R --> W
    R --> L[Local speech adapters: cache only]
    A[CLI / browser / native app] --> L
    A --> C[Consented cloud adapters]
    C --> O[OpenRouter and selected downstream services]
    W --> B[Third-party Python / native libraries / drivers]
    L --> B
```

The local-model test is an explicit setup operation; its data is synthetic. The ordinary app keeps
its existing local/cloud choices, shared core, canonical outputs and saved-work behavior. The Python
network hook exists only in disposable diagnostic workers, not the GUI server, so loopback and
consented cloud operations remain available. Third-party/native code and the physical OS are
boundaries; process-scoped controls do not secure a machine already compromised by malware.

## 4. Decisions and safe defaults applied

- Disable known supported telemetry by default, using documented opt-outs, with existing Settings/CLI
  verification and queue/job rechecks/reactivation warnings. No extra consent step is required to
  disable optional pyannote metrics. Account/model-access terms remain separate and unchanged.
- Keep the current stable ML family. Update support packages when the complete graph resolves and
  available compatibility/regression checks pass; preserve explicit pending hardware qualification.
- Perform known model/language downloads in explicit setup. Reuse prepared snapshots/data; do not
  download missing resources during local transcription. Missing tokenizer data fails before the
  inspected WhisperX NLTK fallback. A separately selected online preparation action is the repair path.
- Automatically test installed local models after managed local maintenance; provide
  `doctor --test-local-workflow` for a repeat test and `scripts/setup-models.py --test-workflow`
  after explicit preparation. Cloud-only setup does not run local model tests.
- Preserve accepted cloud choices: ASR stays available with variable-provider warning; require
  `data_collection=deny`, not mandatory ZDR. Text operations require explicit per-model downstream
  provider selection, fixed request routing/no fallback and matching consent/provenance.

The pinned pyannote README explicitly supports disabling telemetry, its reviewed MIT terms contain
no telemetry participation prerequisite, and model account gating is a separate flow. That is the
basis for the default, rather than an assumption that local processing implies silence on the network.
Sources: [pyannote 4.0.7 telemetry](https://github.com/pyannote/pyannote-audio/blob/4.0.7/README.md#telemetry),
[code license](https://github.com/pyannote/pyannote-audio/blob/4.0.7/LICENSE),
[Community-1 access/model terms](https://huggingface.co/pyannote/speaker-diarization-community-1).

## 5. Findings: first state, previous changes, current state

| ID | Initial/reviewed problem | V2 action/state | V3 action and remaining boundary |
|---|---|---|---|
| F01 | Optional pyannote metrics were enabled despite local/privacy expectations. | Supported opt-outs before imports; Settings/CLI and queue/job checks; visible repaired-control warning. | Policy retained across updated support libraries and diagnostic workers. Real end-to-end observed egress still pending; checking known settings is not proof about unknown code or previous traffic. |
| F02 | urllib redirects could carry authorization across host/scheme boundaries; local/API paths needed hardening. | Reject redirects; bound reads; validate provider URLs; bypass proxies for loopback. | HTTP regressions still pass; CA/HTTP helper updates reduce separate dependency exposure. Python text-adapter and native/third-party clients remain distinct; no promise about all remote/native HTTP implementations. |
| F03 | Candidate filename entered dynamic HTML markup. | Fixed structure and literal textContent. | Regression retained. Original demonstrated markup injection is not inflated into proven JavaScript execution; browser/native validation is still pending. |
| F04 | Unbounded remote reads could grow memory. | Text adapters/readiness use bounded reads. | Regressions retained. Slow-peer/strict whole-operation deadlines and separate native-client behavior are not universally solved. |
| F05 | State/log/report retention, owned-default permissions and identifiers could disclose more than necessary. | Private atomic owned state, private new owned directories, fewer default recording IDs; no blind permission changes on selected shared paths. | Synthetic workers pass only model config, omit secret-like environment values, discard third-party output and clean owned temporary audio. Existing outputs/retained work and Windows ACL/inheritance remain explicit tradeoffs/scenarios. |
| F06 | Loopback/physical-user boundary could be misunderstood as multi-user application authorization. | Owner accepts trusted single-user physical-machine scope and per-OS-user credential store; no multi-account feature. | Scope unchanged. Loopback/CSRF controls do not isolate hostile same-machine processes or guarantee secrecy from malware. This is an explicit product boundary, not a closed multi-user security requirement. |
| F07 | Cloud retention/routing could be weaker or different than expected. | Deny-only data policy, no weaker retry; keep variable-provider ASR disclosure; explicit model-bound text route with fresh consent and provenance. | No weakening. Audio endpoint does not support fixed only/order routing; provider declarations/retention and remote model changes are external trust limits. |
| F08 | Raw dependency alerts lacked concrete reachability and compatibility context. | 145 initial rows/143 alias groups from 165 raw records, with feature/path-specific relevance; ML checkpoint concern retained. | Whole graph assessed, selected fixes applied, fresh OSV query returns entries only in Torch/Transformers. All original rows/reasons are preserved in V2 and the per-ID comparison below. No blanket risk acceptance or complete native inventory claim. |
| F09 | VM/PAT/Deploy Key/connector capabilities and compromise scope needed assessment. | Sanitized observed SSH key/permissions/helper state plus owner VM facts; connector identities/scopes separated from VM-held credentials. | No authentication changes this turn. Git helper store configuration is not proof an active PAT exists; unknown service scopes/lifecycle controls remain qualified, and VM isolation is not independently proven by owner statements alone. |
| F10 | WhisperX alignment may download missing Punkt data during processing. | Early failure guard, explicit repair guidance. | Explicit setup prepares PL/EN data before managed Windows model checks; cache-only adapters and isolated offline model smoke tests added. Recheck of prepared data succeeds with socket events denied. NLTK data-index trust and complete real-speech/GPU egress checks remain boundaries. |
| F11 (new to review) | Mako Windows TemplateLookup drive-letter URI path traversal appeared in refreshed dependency results, absent from the original reviewed inventory. | Not previously recorded. | Mako 1.3.12 → 1.4.3, beyond reported fix 1.4.2; final OSV result has no Mako entry. EwP does not route user template URIs into Mako; the observed chain is Optuna → Alembic → Mako, not the app's stdlib HTTP UI. No exploitation of EwP demonstrated. |
| F12 (new advisory under image dependency boundary) | A refreshed Pillow entry reports uninitialized-memory disclosure in Image.quantize with an empty palette. | The first Pillow advisory set covered other image paths. | Pillow 12.3 → 13.0, the reported fix. No matching untrusted image/empty-palette call in the inspected audio workflow; build artwork is separate controlled input. Final OSV result has no Pillow entry; TorchVision/speech imports still pass. |

F11 sources: [GHSA-5639-2j2p-m4mx](https://github.com/advisories/GHSA-5639-2j2p-m4mx),
[OSV alias](https://osv.dev/vulnerability/PYSEC-2026-4243).
F12 source: [GHSA-rfgq-q3w2-pmv2](https://github.com/advisories/GHSA-rfgq-q3w2-pmv2).
These are newly noticed in this review, not claims about when the defects first existed.

## 6. Explicit local preparation and offline test

Managed local setup prepares selected snapshots, checks/downloads missing PL/EN Punkt resources,
checks the installed version, then invokes the full explicit diagnostic. Windows preliminary native
checks defer model tests until those resources exist. Model maintenance now prepares language data
as well as selected snapshots. Already-present data is checked without a downloader/index request.

For each available configured/optional ASR, PL and EN alignment, and diarization stage, a new worker
uses five seconds of 16 kHz mono PCM silence and fixed alignment text. Production adapters are reused;
AMD uses its production HIP worker implementation directly in the already-isolated test process.
There is no user recording or paid request. Model configuration is supplied through stdin; no API key
or credential-store lookup is part of this operation. Workers omit secret-like environment values.

Workers enforce cache-only settings before ML imports and deny Python socket connection, DNS and
send-datagram audit events. Each worker has a 600-second limit; model stages are sequential to release
memory between them. Temporary audio is owner-marked under the parent's private temporary directory
and cleaned after completion/failure/timeout. Unavailable models are explicitly untested; failed
execution, invalid diagnostic JSON or missing workflow diagnostics cannot be reported as success.
Installer progress shows an offline-test stage and item count; ordinary CLI JSON stays clean.

**What this cannot establish:** silence need not drive the ASR speech decoder or speaker embedding
through every speech-dependent branch. It does not establish recognition quality, long-audio VRAM
use, complete native/child-process egress behavior or universal third-party safety. On this VM, no
model snapshots/GPU are available, so actual model execution is still unperformed. The tested
orchestration/failure handling and CPU imports are not presented as such execution.

Repeat command in the candidate's installed application environment:

```sh
python -m ewp_transcripts doctor --test-local-workflow --json-output
```

An explicit online preparation plus test is available from a source checkout with its installed
runtime: `uv run --locked --no-sync python scripts/setup-models.py --test-workflow` (add `--yes`
for noninteractive authorized downloads). Use the existing managed repair/model actions when needed.
See [offline readiness](../LOCAL_OFFLINE_READINESS.md) and [Windows scenarios](../windows-validation-scenarios.md).

## 7. Whole-stack compatibility and selected updates

The comparison inspected current public package metadata, the entire configured-platform graph and
actual installed imports, rather than upgrading an alert's package in isolation. A broad latest-with-
core-pins resolver experiment was kept in scratch; the production candidate uses only selected fixes.
Both universal graph resolution and Windows wheel availability are declared/package evidence; Windows
installation, ABI/driver interaction and actual GPU inference remain distinct checks.

| Family | Current stable constraint / candidate choice | Why latest is not a drop-in default |
|---|---|---|
| WhisperX | 3.8.6 retained (latest stable inspected); 3.8.7rc1 is prerelease | Safe default avoids a prerelease/fork just to relax dependencies. |
| Torch / Audio / Vision | 2.8.0 / 2.8.0 / 0.23.0 with CUDA 12.8 retained | Stable WhisperX requires these minor families; newer security fixes require coordinated migration and GPU regression. |
| TorchCodec | 0.7.0 retained; WhisperX requires >=0.6,<0.8 | Codec native ABI follows Torch; newer codec is not an independent patch. |
| pyannote | 4.0.7 retained; latest inspected 4.1.1 | Latest metadata can fit the broad Torch minimum, but changes its core/database/pipeline family; no demonstrated need to import those additional changes into this bounded fix without model qualification. |
| Transformers / Hub | 4.57.6 / 0.36.2 retained | Latest inspected Transformers 5.24.1 needs Hub >=1.31; stable WhisperX requires Hub <1.0. Known checkpoint paths/reachability remain explicit. |
| Support families | Selected versions below | Resolve and test the coordinated dependency family, without blindly taking every unrelated new minor/major version. Some advisory fixes themselves require a major helper version (FileLock/Pillow); those were checked with the actual imports, not assumed risk-free. |

Sources: [stable WhisperX requirements](https://github.com/m-bain/whisperX/blob/v3.8.6/pyproject.toml),
[WhisperX releases](https://github.com/m-bain/whisperX/releases),
[TorchCodec ABI table](https://github.com/meta-pytorch/torchcodec#installing-torchcodec),
[pyannote releases](https://github.com/pyannote/pyannote-audio/releases),
[Transformers package metadata](https://pypi.org/pypi/transformers/5.24.1/json).

| Package | V1/V2 lock | V3 lock |
|---|---|---|
| aiohttp | 3.14.3 | 3.14.5 |
| certifi | 2026.7.22 | 2026.11.20 |
| filelock | 3.32.2 | 4.3.2 |
| lightning | 2.6.5 | 2.6.6 |
| mako | 1.3.12 | 1.4.3 |
| multidict | 6.7.1 | 6.9.1 |
| nltk | 3.10.1 | 3.10.4 |
| opentelemetry-api | 1.44.0 | 1.45.2 |
| opentelemetry-exporter-http-transport | not present | 0.66b2 |
| opentelemetry-exporter-otlp | 1.44.0 | 1.45.2 |
| opentelemetry-exporter-otlp-common | not present | 0.66b2 |
| opentelemetry-exporter-otlp-proto-common | 1.44.0 | 1.45.2 |
| opentelemetry-exporter-otlp-proto-grpc | 1.44.0 | 1.45.2 |
| opentelemetry-exporter-otlp-proto-http | 1.44.0 | 1.45.2 |
| opentelemetry-proto | 1.44.0 | 1.45.2 |
| opentelemetry-sdk | 1.44.0 | 1.45.2 |
| opentelemetry-semantic-conventions | 0.65b0 | 0.66b2 |
| pillow | 12.3.0 | 13.0.0 |
| pytorch-lightning | 2.6.5 | 2.6.6 |
| setuptools | 83.0.0 | 84.2.1 |
| urllib3 | 2.7.0 | 2.8.0 |
| yarl | 1.24.5 | 1.25.1 |

OpenTelemetry additions/updates are coordinated requirements, not permission to send telemetry:
`OTEL_SDK_DISABLED=true` and the existing dependency opt-outs remain in force. The two new modules
are part of that packaging split. NLTK safe-import/path protections remain enabled. A group-writable
scratch data directory was refused during testing; the test used a new owned private directory,
without disabling the protection or changing arbitrary user directories. Existing shared/custom
locations may require a deliberate private preparation path instead of weakened dependency checks.

### Fresh dependency query and concrete residuals

An unauthenticated OSV query covered all **154 named/versioned lock entries** (the remaining entry
is the local workspace). Torch's local wheel suffix was normalized to its public base version for
this query. It returned **20 raw records in two packages**: Torch 2.8.0 and Transformers 4.57.6.
The raw list includes aliases/overlap; it is not 20 independently exploitable defects. This query is
supplementary to the original scanner's 165 raw records/145 reviewed rows, not a replacement or a
claim that the counts have identical source/alias coverage. Package metadata/OSV have coverage and
time limits; native FFmpeg/.NET/WebView/CUDA/AMD/driver coverage is still incomplete.

**torch 2.8.0**: `GHSA-63cw-57p8-fm3p`, `GHSA-qfhq-4f3w-5fph`, `GHSA-rrmf-rvhw-rf47`, `GHSA-vgrw-7cvw-pwgx`, `PYSEC-2025-203`, `PYSEC-2025-204`, `PYSEC-2025-206`, `PYSEC-2026-139`, `PYSEC-2026-2286`.

**transformers 4.57.6**: `GHSA-29pf-2h5f-8g72`, `GHSA-69w3-r845-3855`, `GHSA-fgcw-684q-jj6r`, `GHSA-x9r9-c232-4q39`, `GHSA-xrqw-3rrv-vx5w`, `PYSEC-2025-217`, `PYSEC-2026-2288`, `PYSEC-2026-2289`, `PYSEC-2026-2290`, `PYSEC-2026-3929`, `PYSEC-2026-4174`.

For Torch, the concrete relevant path remains pyannote's checkpoint loading with `weights_only=False`
and Lightning checkpoint reconstruction. Pinned trusted-origin downloads/local-only loading reduce
exposure to arbitrary remote input, but cannot make unsafe deserialization safe after a compromised
upstream/cache/local model file. The application must not load arbitrary user-supplied checkpoints
as a new feature, and a future coordinated ML migration must recheck these exact paths. Other Torch
alerts must retain the function-specific V2 distinctions rather than being declared reachable from
library presence alone. Updating Lightning removes its reported version condition; it does not erase
pyannote's explicit trust in a pickle checkpoint.

For Transformers, production uses local Wav2Vec2 CTC alignment. Trainer/resume, CausalLM and unrelated
remote model features are not the inspected app route. That narrower exposure is not proof about all
transitive import/native behavior. Version remediation for the retained family is not claimed;
V2's per-advisory evidence/reasons stay applicable pending a compatible migration and real model test.

## 8. Validation actually performed

| Check | Result / scope |
|---|---|
| Full local gate | **1315 passed, 20 skipped, 2 existing multiprocessing fork warnings**; Ruff, formatting and strict mypy pass (127 source files). Includes loopback HTTP privacy/routing regressions without real credentials or paid providers. |
| Required separate integration target | **18 passed, 4 deselected**. Sandbox socket denial on an earlier attempt was rerun outside sandbox for loopback tests, not treated as a product defect or a skipped transport check. |
| Universal lock / installed dependencies | `uv lock --check --offline` passes; `uv pip check` passes for 152 installed distributions. Full configured-platform graph resolves; all 22 changed/additional packages have matching Windows CPython3.12 wheel tags. |
| Real CPU imports, with Python network audit denied | Torch/TorchAudio/TorchVision/TorchCodec, WhisperX ASR/alignment entry points, pyannote Pipeline, Lightning, Wav2Vec2 processor/CTC, faster-whisper/CTranslate2 and relevant helpers pass from both neutral and source-checkout CWD. `cuda_available=false` is recorded, not hidden. |
| Native decode | Existing verified-source repair script built private FFmpeg7.1.5 in scratch; source SHA-256 matched. TorchCodec decoded actual synthetic PCM WAV and exact sample values passed. No system FFmpeg replacement. Initial absence of shared FFmpeg was handled by the existing explicit repair, not presented as library compatibility success. |
| Explicit language preparation | Real public NLTK data preparation passed in an owned private temporary directory; subsequent preparation passed with socket events denied, demonstrating reuse without a downloader/index request. No safe-import/path control was disabled. |
| New offline test contract | Model-free tests cover absent vs tested models, sequential execution, timeout/failure preservation, no secret-bearing environment or media payload, neutral CWD, synthetic PCM shape/cleanup, explicit CLI forwarding, opt-in progress/clean stdout and local-only installer invocation. Real worker socket/DNS/datagram attempts are rejected before contacting any host. |
| Installer diagnostic reporting | A malformed/absent report cannot imply success; a failed executed offline stage stops local setup with repair guidance. Model maintenance calls model prep, language prep and diagnostics in order; selected cloud-only setup skips model execution. |

No model inference result is inferred from the successful CPU imports or test doubles. The audit hook
is a Python-level boundary and does not demonstrate containment of arbitrary native/subprocess code.
No GPU/model snapshots, PowerShell, .NET/native installer, WebView browser, actual OS credential/ACL
workstation test, packet trace or real-speech run was available here. Existing prepared Windows tests
remain unperformed, including the candidate's new visual progress and fresh-install ordering.

Evidence: [source/test/compatibility JSON](../../checkpoints/2026-11-28-offline-readiness-evidence.json).
Detailed metadata/query outputs/logs are retained in an owner-only local review directory beside the
repository, not published. No real key, private corpus, recording name, transcript, environment dump
or VM secret is included in the evidence JSON. Provider spend stays **USD0.0291461230985028369**.

## 9. Explicit tradeoffs and next steps

| Tradeoff | Why used / boundary |
|---|---|
| Stable supported ML family versus newer security versions | Avoid an unsupported ABI/Hub combination or unqualified fork; apply compatible helper fixes now. Remaining checkpoint/library risk is recorded, not implicitly accepted. A coordinated migration/adapter remains a distinct possible remediation. |
| Known opt-outs/cache-only controls versus universal third-party containment | Preserve local/cloud/loopback workflow with supported controls. Unknown/native behavior remains outside this guarantee; use the prepared real offline/egress check to validate the selected runtime. |
| Setup-time downloads/test latency versus queue-time surprises | Pay preparation/testing cost once at explicit maintenance, show progress and reuse resources; do not fetch dependencies while processing a recording. A test may add minutes and is bounded per stage. |
| Synthetic silence versus user audio in setup | Avoid privacy consent/recording requirements; validates initialization and selected adapter paths but cannot establish accuracy, full speech-path coverage or long-audio resource needs. |
| Sanitized worker diagnostics versus full backend trace | Keep model paths/content/library output out of routine setup reports; retain fixed failing stage and explicit repair steps. Existing dependency doctor/private targeted investigation is needed for deeper diagnosis. |
| NLTK upstream index/data versus project-pinned tokenizer manifest | Retain supported preparation with current path/download protections. Explicit setup is still a supply-chain trust step; project model revisions are separately pinned. No claim of immutable project-verified tokenizer data. |
| Cloud ASR variable provider / deny-only policy | Owner explicitly preserves ASR and does not mandate ZDR. Provider retention/training/routing declarations are outside independent verification; no fixed-ASR-provider guarantee. |
| Trusted physical single-user machine and retained work | Preserve recovery/output workflow and per-OS-user key storage. Same-machine malware, permissive selected shared folders and deliberate retained user outputs are not fully isolated. |

No further product-choice question is necessary for these safe defaults. Next evidence is the
prepared candidate's Windows/GPU/real-speech/offline/egress validation. Review its failures before
choosing any additional risk acceptance or larger ML migration. Then prepare the final EN report,
matching PL report and factual final policy for owner approval; only afterward proceed to the
accepted attestation/distribution stage and push. This intermediate report is not a public release.

## 10. Per-ID comparison preserving the first advisory review

All **145** original package/advisory-ID rows are retained below. Original detailed feature/path
reasoning, evidence and aliases remain in [V2 sections 8 and 13](2026-11-28-security-privacy-review-EN-v2.md)
and are not erased by an upgraded version. **130 rows in 11 packages** now meet the first scan's
reported fixed-version thresholds and have no entries for those packages in the refreshed OSV
response. This is version remediation evidence, not 130 proven exploits removed or complete runtime
qualification. **15 original Torch/Transformers rows** retain their first reachability classification
and have no claimed version remediation. New F11/F12 are described separately above.

| Package / original ID | Original feature and assessment | V3 version / action |
|---|---|---|
| aiohttp / [PYSEC-2026-4366](https://github.com/advisories/GHSA-5wr8-gcqf-gqf3) | Server initial keepalive timeout. **Not reached by inspected workflow.** | 3.14.5. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| aiohttp / [PYSEC-2026-4365](https://github.com/advisories/GHSA-494j-54xm-rwp3) | Client Secure-cookie transport scope. **Conditional / transitive HTTP client use unproven.** | 3.14.5. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| aiohttp / [PYSEC-2026-4368](https://github.com/advisories/GHSA-9xw5-w5jj-pvcg) | Server multipart descriptor exhaustion. **Not reached by inspected workflow.** | 3.14.5. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| aiohttp / [PYSEC-2026-4369](https://github.com/advisories/GHSA-f9xw-jh8m-3mwq) | Server request-target scheme trust. **Not reached by inspected workflow.** | 3.14.5. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| aiohttp / [PYSEC-2026-4370](https://github.com/advisories/GHSA-gx76-c99x-2c96) | Client parent-domain cookie scope. **Conditional / transitive HTTP client use unproven.** | 3.14.5. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| aiohttp / [PYSEC-2026-4367](https://github.com/advisories/GHSA-6cjc-53gc-5rqm) | HTTP Max-Age connection closure. **Conditional / transitive HTTP client use unproven.** | 3.14.5. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| aiohttp / [PYSEC-2026-4371](https://github.com/advisories/GHSA-pqxq-w44r-73xw) | Pure-Python server framing. **Not reached by inspected workflow.** | 3.14.5. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| aiohttp / [PYSEC-2026-4389](https://github.com/advisories/GHSA-2g87-pp6c-29x5) | WebSocket incomplete-frame buffering. **Not reached by inspected workflow.** | 3.14.5. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| aiohttp / [PYSEC-2026-4394](https://github.com/advisories/GHSA-24c4-3p7v-29cm) | Multipart base64 chunk scanning. **Not reached by inspected workflow.** | 3.14.5. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| aiohttp / [PYSEC-2026-4393](https://github.com/advisories/GHSA-xgw8-8ccx-rmqh) | Server URL-encoded form processing. **Not reached by inspected workflow.** | 3.14.5. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| aiohttp / [PYSEC-2026-4391](https://github.com/advisories/GHSA-jm3w-gw2p-xjfj) | Server add_domain wildcard matching. **Not reached by inspected workflow.** | 3.14.5. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| aiohttp / [PYSEC-2026-4395](https://github.com/advisories/GHSA-3rp8-rxj8-mvjw) | Native WebSocket frame-length arithmetic. **Not reached by inspected workflow.** | 3.14.5. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| aiohttp / [PYSEC-2026-4392](https://github.com/advisories/GHSA-5pv8-vvhc-h7jv) | Client Set-Cookie jar growth. **Conditional / transitive HTTP client use unproven.** | 3.14.5. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| aiohttp / [PYSEC-2026-4398](https://github.com/advisories/GHSA-28qf-cpwq-vmc2) | Pipelined server queue duplication. **Not reached by inspected workflow.** | 3.14.5. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| aiohttp / [PYSEC-2026-4400](https://github.com/advisories/GHSA-5rmc-48h2-hvcm) | WebSocket queue backpressure. **Not reached by inspected workflow.** | 3.14.5. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| aiohttp / [PYSEC-2026-4397](https://github.com/advisories/GHSA-pw86-h8fm-j323) | Server upgrade buffering. **Not reached by inspected workflow.** | 3.14.5. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| aiohttp / [PYSEC-2026-4399](https://github.com/advisories/GHSA-h4cc-hm5h-fmm9) | HTTP decompression member buffering. **Conditional / transitive HTTP client use unproven.** | 3.14.5. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| certifi / [PYSEC-2026-4320](https://github.com/advisories/GHSA-6q48-6c7w-9gw2) | CA bundle / compromised intermediate chain trust. **Conditional production download/TLS exposure.** | 2026.11.20. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| filelock / [CVE-2026-112940](https://github.com/advisories/GHSA-v4x8-3wr5-3wq8) | SQLite reader-writer lock journal paths (POSIX). **Not reached by inspected downloader lock choice.** | 4.3.2. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| filelock / [CVE-2026-112913](https://github.com/advisories/GHSA-9vhv-jxww-xfm5) | SQLite reader-writer lock sidecars (Windows). **Not reached by inspected downloader lock choice.** | 4.3.2. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| filelock / [CVE-2026-112907](https://github.com/advisories/GHSA-567q-5qvw-pf92) | Windows soft-lock oplock races. **Conditional cache/filesystem exposure.** | 4.3.2. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| filelock / [CVE-2026-112938](https://github.com/advisories/GHSA-m462-7rxw-wvpg) | StrictSoftFileLock directory path race. **Not reached by inspected downloader lock choice.** | 4.3.2. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| filelock / [CVE-2026-112936](https://github.com/advisories/GHSA-j8f7-rjxc-mr56) | SQLite reader-writer lock symlinks. **Not reached by inspected downloader lock choice.** | 4.3.2. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| filelock / [CVE-2026-112910](https://github.com/advisories/GHSA-8mx5-7m5m-r77g) | Windows lock ACL inheritance. **Conditional cache/filesystem exposure.** | 4.3.2. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| filelock / [CVE-2026-112909](https://github.com/advisories/GHSA-69hj-f68j-2879) | UnixFileLock existing-file truncation. **Conditional cache/filesystem exposure.** | 4.3.2. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| filelock / [CVE-2026-112911](https://github.com/advisories/GHSA-9c4x-gm8v-wgc4) | Soft lock ownership-tree adoption. **Not reached by inspected downloader lock choice.** | 4.3.2. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| filelock / [CVE-2026-112939](https://github.com/advisories/GHSA-rfpc-qcw5-3pc4) | Soft-lock stale-owner marker forgery. **Conditional cache/filesystem exposure.** | 4.3.2. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| filelock / [CVE-2026-112915](https://github.com/advisories/GHSA-cwqr-hh33-gh44) | SQLite reader-writer schema loading. **Not reached by inspected downloader lock choice.** | 4.3.2. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| filelock / [CVE-2026-112935](https://github.com/advisories/GHSA-fq56-3cx3-fjxp) | Soft-lock stale-inode/mtime identity. **Conditional cache/filesystem exposure.** | 4.3.2. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| filelock / [CVE-2026-112908](https://github.com/advisories/GHSA-6627-m3xw-93mp) | StrictSoftFileLock claim-directory permissions. **Not reached by inspected downloader lock choice.** | 4.3.2. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| lightning / [PYSEC-2026-3624](https://github.com/advisories/GHSA-qqmf-gpg7-g8gw) | Checkpoint _load_state / _instantiator execution. **Conditional production model-loading path VERIFIED.** | 2.6.6. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| multidict / [PYSEC-2026-4244](https://github.com/advisories/GHSA-54p9-h82j-f925) | items-view reflected union/subtraction reference leak. **Not reached by inspected workflow.** | 6.9.1. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [PYSEC-2026-3726](https://github.com/advisories/GHSA-3hhw-38pf-pxj6) | IPIPAN corpus reader. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [PYSEC-2026-3736](https://github.com/advisories/GHSA-3gq4-3j92-5w49) | Corpus-reader constructors / SQLite roots. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [PYSEC-2026-3739](https://github.com/advisories/GHSA-cw6x-m8jw-qmrh) | FeatStructReader recursive grammar. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [PYSEC-2026-3738](https://github.com/advisories/GHSA-ww6m-cw3f-q94g) | PorterStemmer long-token processing. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [PYSEC-2026-3735](https://github.com/advisories/GHSA-x99w-6fgc-pmfw) | AllowlistUnpickler namespace resolution. **Path-specific / unsafe loader not reached in inspected Punkt branch.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [PYSEC-2026-3737](https://github.com/advisories/GHSA-p4rw-rvv2-7xwr) | Corpus-reader symlink paths. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [PYSEC-2026-3741](https://github.com/advisories/GHSA-f794-5jv7-7672) | Downloader extraction into existing hardlinks. **Conditional setup/download exposure.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [PYSEC-2026-3740](https://github.com/advisories/GHSA-8mgp-746c-j5xp) | Model artifact path APIs. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [PYSEC-2026-3733](https://github.com/advisories/GHSA-6ww7-3frv-cqxh) | Proxied pathsec HTTP requests. **Conditional setup/download exposure.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [PYSEC-2026-3749](https://github.com/advisories/GHSA-m4rf-3fr8-xwx3) | Java per-call JVM options. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [PYSEC-2026-3748](https://github.com/advisories/GHSA-97qj-x29f-37w7) | XML internal entity parsing. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [PYSEC-2026-3751](https://github.com/advisories/GHSA-w3v8-gmh9-3wv7) | tgrep caller regex. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [PYSEC-2026-3752](https://github.com/advisories/GHSA-8mpw-7fpc-4gqj) | Pl196x TEI regex parsing. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [PYSEC-2026-3790](https://github.com/advisories/GHSA-cv22-g7mw-8v73) | Crubadan language-table paths. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [PYSEC-2026-3789](https://github.com/advisories/GHSA-f833-7jw8-xwrv) | Framenet frame path traversal. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [PYSEC-2026-3868](https://github.com/advisories/GHSA-6hwm-xvph-95vm) | Graphviz dot program lookup. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [PYSEC-2026-3871](https://github.com/advisories/GHSA-vp2x-qp44-57v7) | XMLCorpusView fragment scanning. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [PYSEC-2026-3867](https://github.com/advisories/GHSA-5gh2-94qg-qppq) | AllowlistUnpickler dotted global traversal. **Path-specific / unsafe loader not reached in inspected Punkt branch.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [PYSEC-2026-3869](https://github.com/advisories/GHSA-ff5c-cp5c-9wjf) | RecursiveDescentParser search. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-126303](https://github.com/advisories/GHSA-8fx7-8jr8-84rv) | SteppingRecursiveDescentParser search. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-126304](https://github.com/advisories/GHSA-qg35-44qx-7vrr) | YCOECorpusReader nested roots. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-126300](https://github.com/advisories/GHSA-ffr9-mgrr-wcvr) | TreebankWordTokenizer span quote restoration. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-126301](https://github.com/advisories/GHSA-gpwc-27cw-rh9r) | LegalitySyllableTokenizer vowels. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-126295](https://github.com/advisories/GHSA-fg9w-wfp5-j933) | BllipParser native model paths. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-126298](https://github.com/advisories/GHSA-r53h-rw34-8h97) | Tree.chomsky_normal_form wide nodes. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-126299](https://github.com/advisories/GHSA-89p3-fcch-88ph) | CCG lexicon width parsing. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-126297](https://github.com/advisories/GHSA-v8f3-6phw-6mh9) | CoNLL SRL column scanning. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-126302](https://github.com/advisories/GHSA-xmfg-f9cm-w86q) | chat80 SQLite query path. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-126296](https://github.com/advisories/GHSA-59f9-gqg8-mqpj) | MaxEnt parameter load/save paths. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-128134](https://github.com/advisories/GHSA-7mxv-7h3q-9324) | DependencyGraph Graphviz program lookup. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-129231](https://github.com/advisories/GHSA-q4c8-9gwf-255x) | SeekableUnicodeStreamReader long lines. **Uncertain transitive data-reader reachability.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-129222](https://github.com/advisories/GHSA-rh8m-wqhc-qmrf) | DependencyGraph tree/triples recursion. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-128140](https://github.com/advisories/GHSA-pcm8-fqjx-rvx8) | Downloader package-index parsing. **Conditional setup/download exposure.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-129227](https://github.com/advisories/GHSA-63wh-5r5m-wxr7) | Tree.fromlist recursion. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-129230](https://github.com/advisories/GHSA-53pg-5qp8-mhvr) | WordNet hypernym walks. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-129221](https://github.com/advisories/GHSA-9ffx-rrgx-mhgx) | Weka ARFF label encoding. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-129232](https://github.com/advisories/GHSA-cj8f-5fp3-6m88) | XMLCorpusView nested contexts. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-128139](https://github.com/advisories/GHSA-j8g8-j4j7-8j54) | XMLCorpusView entity expansion. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-129224](https://github.com/advisories/GHSA-3h95-x772-4765) | CCG bracket recursion. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-129234](https://github.com/advisories/GHSA-cc5r-64rf-75hg) | Prover9/Mace program paths. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-129223](https://github.com/advisories/GHSA-8846-p9w9-5frf) | WordNet Synset tree traversal. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-129226](https://github.com/advisories/GHSA-w3pv-xfw4-ghr7) | Semantic-logic type recursion. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-129225](https://github.com/advisories/GHSA-xfcv-m889-fmqg) | DependencyGraph recursion. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-129229](https://github.com/advisories/GHSA-32p6-cwhc-8r78) | TokenSearcher caller regex. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-129228](https://github.com/advisories/GHSA-f2h2-f4fc-p978) | Toolbox settings-tree recursion. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-129233](https://github.com/advisories/GHSA-w674-vqhw-g3pg) | Corpus view metadata path checks. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-128136](https://github.com/advisories/GHSA-c59x-vh6j-3w8v) | AllowlistUnpickler NumPy global resolution. **Path-specific / unsafe loader not reached in inspected Punkt branch.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-128137](https://github.com/advisories/GHSA-g58v-j9g9-5gfg) | CorpusReader absolute paths. **Not reached by inspected workflow.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| nltk / [CVE-2026-128135](https://github.com/advisories/GHSA-wr3g-j6qj-xpgh) | Downloader ZIP extraction boundary. **Conditional setup/download exposure.** | 3.10.4. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| opentelemetry-api / [CVE-2026-114603](https://github.com/advisories/GHSA-xcq7-p3pf-p88h) | TraceState.from_header. **Not reached by inspected inbound HTTP path.** | 1.45.2. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| opentelemetry-api / [CVE-2026-126360](https://github.com/advisories/GHSA-mf5v-w3w3-f6cg) | TraceContextTextMapPropagator.extract. **Not reached by inspected inbound HTTP path.** | 1.45.2. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [PYSEC-2026-4327](https://github.com/advisories/GHSA-4558-3h8r-v8xp) | Raw P;2L/P;4L unpacker bounds. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [PYSEC-2026-4328](https://github.com/advisories/GHSA-4rr5-89j8-mwwm) | TIFF error-path use-after-free. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [PYSEC-2026-4326](https://github.com/advisories/GHSA-27h8-gf7j-v5hc) | Empty-image rank filter storage. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [PYSEC-2026-4339](https://github.com/advisories/GHSA-v9pv-5gc8-w2m6) | Multi-frame storage mode changes. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [PYSEC-2026-4340](https://github.com/advisories/GHSA-4rm8-3hmm-39fg) | PILfont signed text-width arithmetic. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [PYSEC-2026-4343](https://github.com/advisories/GHSA-9v9v-9qvf-h2hj) | WMF/EMF native dimensions. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [PYSEC-2026-4334](https://github.com/advisories/GHSA-pchr-8j38-3x4p) | TIFF palette encoder bounds. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [PYSEC-2026-4337](https://github.com/advisories/GHSA-p8hx-v2p6-rp84) | MPO/DCX frame-size checks. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [PYSEC-2026-4341](https://github.com/advisories/GHSA-3j72-p6qg-6xp7) | TarIO negative archive sizes. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [PYSEC-2026-4330](https://github.com/advisories/GHSA-5x8w-8jj5-q52h) | FlashPix JPEG tile output bounds. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [PYSEC-2026-4338](https://github.com/advisories/GHSA-g842-9rc4-69pw) | SPIDER frame-size checks. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [PYSEC-2026-4335](https://github.com/advisories/GHSA-xgh8-jp6q-p5x8) | XBM header regex. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [PYSEC-2026-4336](https://github.com/advisories/GHSA-654x-cwwv-5j9c) | Arrow image-row alignment. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [PYSEC-2026-4331](https://github.com/advisories/GHSA-7mwm-ghpf-9vrm) | Affine-scaling allocation cleanup. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [PYSEC-2026-4332](https://github.com/advisories/GHSA-8g5g-8vmr-9782) | JPEG draft decode width. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [PYSEC-2026-4329](https://github.com/advisories/GHSA-58r4-6rv3-gfh8) | ImageMorph empty-width input. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [PYSEC-2026-4333](https://github.com/advisories/GHSA-cp9v-662q-vvx9) | Image.merge first-band validation. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [PYSEC-2026-4342](https://github.com/advisories/GHSA-g4qv-2jxx-769h) | Nested EXIF header copying. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [PYSEC-2026-4363](https://github.com/advisories/GHSA-xvh5-g6gv-559v) | TIFF encoder tag argument types. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [CVE-2026-112895](https://github.com/advisories/GHSA-p4wg-p73j-c528) | PDF append page-tree recursion. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [CVE-2026-112400](https://github.com/advisories/GHSA-65qm-jvmh-6pqg) | GIF rejected frame-size reuse. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [CVE-2026-112897](https://github.com/advisories/GHSA-q45j-58j2-45rg) | TIFF truncated-strip memory disclosure. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [CVE-2026-112395](https://github.com/advisories/GHSA-462x-pgg6-55fp) | Tiled TIFF decode rows. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [CVE-2026-112404](https://github.com/advisories/GHSA-c6hw-5grf-ff96) | TIFF tile/RGBA output bounds. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [CVE-2026-112899](https://github.com/advisories/GHSA-vx6w-vv9f-6gvg) | EPS Ghostscript render size. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [CVE-2026-112900](https://github.com/advisories/GHSA-w889-685w-c8fh) | EPS Ghostscript filename options. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [CVE-2026-112893](https://github.com/advisories/GHSA-j4m9-6w36-pw47) | FreeType stroke cleanup. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [CVE-2026-112891](https://github.com/advisories/GHSA-fc9g-5qg7-mf45) | GIF save comment concatenation. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [CVE-2026-112390](https://github.com/advisories/GHSA-22hg-r758-rrw9) | MIC frame-count cycles. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [CVE-2026-112401](https://github.com/advisories/GHSA-74r2-7ff9-mjj2) | GIF read comment concatenation. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [CVE-2026-112391](https://github.com/advisories/GHSA-254f-3936-288h) | PDF append object recursion. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [CVE-2026-112894](https://github.com/advisories/GHSA-jg86-v3jv-hrpm) | PDF save_all object ID complexity. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [CVE-2026-112406](https://github.com/advisories/GHSA-f2g6-542v-9j58) | PDF page-parent cycles. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [CVE-2026-112399](https://github.com/advisories/GHSA-5xm2-6676-qcp9) | APNG disposal allocation. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [CVE-2026-112892](https://github.com/advisories/GHSA-gg2r-wvfm-q9rx) | MSP RLE expansion. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [CVE-2026-112393](https://github.com/advisories/GHSA-332p-7hrc-92wf) | TIFF in-memory encoder buffer. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [CVE-2026-96638](https://github.com/advisories/GHSA-24rc-8hj2-v98c) | BMP RLE expansion. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [CVE-2026-96640](https://github.com/advisories/GHSA-mrfp-p49p-3hf2) | PDF append page-tree complexity. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [CVE-2026-96778](https://github.com/advisories/GHSA-g7cr-3p24-7wf7) | JPEG comment output bounds. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [GHSA-78g4-xqwv-q3g8](https://github.com/advisories/GHSA-78g4-xqwv-q3g8) | Bundled OpenJPEG heap write. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [CVE-2026-128067](https://github.com/advisories/GHSA-xcvg-w56q-r89m) | TIFF encoder dimension-tag mismatch. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pillow / [CVE-2026-128066](https://github.com/advisories/GHSA-wqgw-9xfh-qf2g) | TIFF/EXIF overlapping-tag memory use. **Not reached by inspected workflow.** | 13.0.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| pytorch-lightning / [PYSEC-2026-3967](https://github.com/advisories/GHSA-qqmf-gpg7-g8gw) | Checkpoint _load_state / _instantiator execution. **Conditional production model-loading path VERIFIED.** | 2.6.6. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| setuptools / [GHSA-xmj3-9gf7-h52w](https://github.com/advisories/GHSA-xmj3-9gf7-h52w) | Legacy wheel namespace_packages.txt path handling. **Not reached by inspected installation mechanism.** | 84.2.1. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| torch / [PYSEC-2025-206](https://www.cve.org/CVERecord?id=CVE-2025-55554) | nan_to_num integer conversion. **Not directly exposed; transitive tensor use uncertain.** | 2.8.0+cu128. Unchanged; original reachability/risk retained; no version remediation claimed. |
| torch / [PYSEC-2025-204](https://www.cve.org/CVERecord?id=CVE-2025-55552) | rot90 / randn_like interaction. **Not directly exposed; transitive tensor use uncertain.** | 2.8.0+cu128. Unchanged; original reachability/risk retained; no version remediation claimed. |
| torch / [PYSEC-2026-139](https://www.cve.org/CVERecord?id=CVE-2026-4538) | PT2 archive loading. **Not reached / affected-version ambiguity.** | 2.8.0+cu128. Unchanged; original reachability/risk retained; no version remediation claimed. |
| torch / [PYSEC-2025-203](https://www.cve.org/CVERecord?id=CVE-2025-55551) | linalg.lu slicing. **Not directly exposed; transitive tensor use uncertain.** | 2.8.0+cu128. Unchanged; original reachability/risk retained; no version remediation claimed. |
| torch / [PYSEC-2025-193](https://github.com/advisories/GHSA-vgrw-7cvw-pwgx) | unpack_sequence. **Not directly exposed; transitive tensor use uncertain.** | 2.8.0+cu128. Unchanged; original reachability/risk retained; no version remediation claimed. |
| torch / [PYSEC-2025-194](https://github.com/advisories/GHSA-rrmf-rvhw-rf47) | jit.script. **Not directly exposed; transitive tensor use uncertain.** | 2.8.0+cu128. Unchanged; original reachability/risk retained; no version remediation claimed. |
| torch / [PYSEC-2025-195](https://github.com/advisories/GHSA-qfhq-4f3w-5fph) | lstm_cell. **Not directly exposed; transitive tensor use uncertain.** | 2.8.0+cu128. Unchanged; original reachability/risk retained; no version remediation claimed. |
| torch / [PYSEC-2026-2286](https://github.com/advisories/GHSA-63cw-57p8-fm3p) | weights_only unpickler memory corruption. **Conditional checkpoint exposure; exact variant needs confirmation.** | 2.8.0+cu128. Unchanged; original reachability/risk retained; no version remediation claimed. |
| torch / [PYSEC-2026-1856](https://github.com/advisories/GHSA-63cw-57p8-fm3p) | weights_only unpickler opcode/storage checks. **Conditional checkpoint exposure; exact variant needs confirmation.** | 2.8.0+cu128. Unchanged; original reachability/risk retained; no version remediation claimed. |
| transformers / [PYSEC-2025-217](https://www.cve.org/CVERecord?id=CVE-2025-14929) | X-CLIP checkpoint conversion. **Not reached by inspected alignment workflow.** | 4.57.6. Unchanged; original reachability/risk retained; no version remediation claimed. |
| transformers / [PYSEC-2026-2288](https://github.com/advisories/GHSA-69w3-r845-3855) | Trainer RNG checkpoint restore. **Not reached by inspected alignment workflow.** | 4.57.6. Unchanged; original reachability/risk retained; no version remediation claimed. |
| transformers / [PYSEC-2026-2289](https://github.com/advisories/GHSA-29pf-2h5f-8g72) | AutoModelForCausalLM attention implementation. **Not reached by inspected alignment workflow.** | 4.57.6. Unchanged; original reachability/risk retained; no version remediation claimed. |
| transformers / [PYSEC-2026-2290](https://github.com/advisories/GHSA-fgcw-684q-jj6r) | LightGlue trust_remote_code. **Not reached by inspected alignment workflow.** | 4.57.6. Unchanged; original reachability/risk retained; no version remediation claimed. |
| transformers / [PYSEC-2026-3929](https://github.com/advisories/GHSA-xrqw-3rrv-vx5w) | Tokenizer/processor save_pretrained chat_template paths. **Not reached by inspected alignment workflow.** | 4.57.6. Unchanged; original reachability/risk retained; no version remediation claimed. |
| transformers / [PYSEC-2026-4174](https://github.com/advisories/GHSA-x9r9-c232-4q39) | load_custom_generate pre-consent download. **Not reached by inspected alignment workflow.** | 4.57.6. Unchanged; original reachability/risk retained; no version remediation claimed. |
| urllib3 / [PYSEC-2026-4177](https://github.com/advisories/GHSA-vxq7-64xx-v4gw) | Chunked-response size-line buffering. **Conditional setup/download HTTP exposure.** | 2.8.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| urllib3 / [PYSEC-2026-4176](https://github.com/advisories/GHSA-gh4c-6fx4-qh6g) | Compressed chunk streaming loop. **Conditional setup/download HTTP exposure.** | 2.8.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
| urllib3 / [PYSEC-2026-4175](https://github.com/advisories/GHSA-8988-9cw3-xx77) | HTTPS proxy versus origin TLS settings. **Conditional setup/download HTTP exposure.** | 2.8.0. Reported fixed-version threshold met; no package entry in refreshed OSV; hardware qualification pending. |
