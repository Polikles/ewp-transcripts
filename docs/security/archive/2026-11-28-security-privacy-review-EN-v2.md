# EwP Transcripts — internal security and privacy review v2

**Status:** intermediate project review, 2026-11-28. Local commit only. Final report/policy approval and push remain pending.

**Baseline:** [v1](2026-11-28-security-privacy-review-EN-v1.md), first review dated 2026-11-27, archived in commit `673dc25`. **Reviewed remediation source:** `a24505c` (`fix(security): enforce privacy controls and explicit provider routing`). Delivered version **0.26.2** remains unchanged; these changes are in Unreleased source, with no new installer build. Runtime/model/dependency pins are unchanged.

This is the project's own internal review. It records first-review findings, authorized actions, follow-up inspection and tests, new findings, explicit tradeoffs and remaining work. Framework-specific studies follow closure of this general review. This intermediate report does not close stages 1–3 or start attestation/distribution work.

## 1. What the two reviews cover

| Review | Scope and method | Evidence and limits |
| --- | --- | --- |
| First review, v1 | Application/native/browser/CLI boundaries; data/secret lifecycle; providers; installer/supply chain; development VM access; code inspection, synthetic probes, lockfile advisory lookup and model-free tests. | 1,261 tests passed, 20 skipped, two fork warnings. Six bounded probe categories. 165 raw advisory records in 13 packages. No production audio/GPU run, provider use with real keys, Windows ACL/store test or packet capture. Original detailed evidence remains in the private workspace review bundle. |
| Follow-up review, v2 | Reinspect changed telemetry, HTTP, rendering, persistence/logging, consent/routing and implicit-download paths. Relate every original package/advisory-ID entry to actual used APIs and prerequisites. Incorporate owner-supplied deployment facts. Prepare workstation scenarios. | Full local quality gate passed: **1,298 tests**, 20 skipped, two existing fork warnings; Ruff, format and mypy passed. Real loopback HTTP exercised seven paths. Tests used synthetic data, not private recordings or actual keys. No new advisory-database query or native binary scan: dependency triage reuses the frozen v1 scan. Real Windows/UI/GPU/egress qualification remains pending. |

The follow-up is targeted at the changed boundaries; it is not a claim that every untouched dependency/function was dynamically tested. Evidence distinguishes inspected code, synthetic/live-loopback tests, owner statements and unresolved assumptions.

## 2. First findings compared with the current source

| ID / type | First-review state | Action and reason | Follow-up state / remaining work |
| --- | --- | --- | --- |
| **F01 — privacy/contract** | Pinned pyannote enabled telemetry by default; no application opt-out. | Verify official opt-out support; disable known telemetry before application imports and in installer/setup children. Check from Settings/CLI and at queue/job boundaries; repair unexpected changes and record a conspicuous content-free warning. | Code/configuration and regression checks pass. Actual complete inference with network observation/offline isolation is pending on available hardware. No claim about unknown telemetry or previous traffic. |
| **F02 — security/privacy** | Some text-provider/readiness calls followed urllib redirects, potentially forwarding Authorization. | Shared redirect refusal for correction/translation, both readiness paths and local API metadata; loopback bypasses inherited proxies. Preserve normal explicit endpoint requests. | Synthetic cross-host/downgrade tests and real loopback redirect/ordinary-response checks pass. No second redirected request. No real credential or production-provider probe. |
| **F03 — security/UI** | Candidate basename was interpolated into innerHTML. | Construct static table markup, then assign the dynamic filename using textContent. Preserve layout and workflow. | Unsafe interpolation removed; CSP remains. Actual browser/native display and a malicious-label fixture check remain pending. V1 established markup parsing, not arbitrary JavaScript execution. |
| **F04 — availability/security** | Some provider response reads had no byte cap. | Bound actual text-provider reads to 16 MiB and readiness/catalog reads to 1 MiB, including bodies without Content-Length. Keep sanitized errors and existing timeout behavior. | Exact-limit/oversize checks and normal adapter responses pass. Ordinary socket timeouts are not a proven strict total wall-clock deadline against a deliberately slow peer. Native/client component paths outside this Python adapter set need separate coverage. |
| **F05 — privacy/storage** | Some owned directories/metadata inherited broad POSIX defaults; retained text/audio copies and default log identifiers increased exposure. | Private 0700 owned state defaults, 0600 unpredictable atomic JSON temporary files, private preserved-source containers; remove recording IDs from default worker error logs. Preserve required canonical paths and user-selected output sharing. | POSIX mode/symlink regression passes; no unrelated target overwritten. Existing content-free stack frames remain. Windows ACL/store tests and full egress observation are prepared, not executed. Plaintext files/retention remain explicit tradeoffs. |
| **F06 — deployment boundary** | Loopback API has browser-origin/CSRF controls, not per-OS-user API authentication. | Owner chooses trusted single-user physical-machine scope; no app multi-account service. Retain per-OS-user credential stores. Document limits rather than add an unrelated account/authentication system. | Accepted deployment tradeoff, not a newly implemented isolation control. Untrusted local multi-user service deployment is unsupported; do not expose/forward the GUI port. |
| **F07 — privacy/provider behavior** | No explicit data-collection policy; allow_fallbacks=false did not itself fix a text provider. ASR provider allowlist was assumed enforceable. | Owner chooses deny-only; keep variable-provider ASR with warning. For text, require explicit model-bound provider choice, only/order with no fallback, provenance/resume binding and route-scoped consent. Price all ASR routes conservatively. | Request/consent/cache/metadata tests pass. No paid production validation or independent provider retention verification. Base provider slugs can still cover that provider's multiple variants/regions; select a full tag when needed. |
| **F08 — third-party/supply chain** | Raw scanner count lacked application-specific applicability. | Assess 145 package/primary-ID entries individually, with actual features, prerequisites and code evidence. Inspect production checkpoint and download paths; record incompatible upgrade constraints. | Detailed triage below. Conditional model/download risks remain; no blind pin upgrade and no blanket acceptance. Native dependencies and some transitive call paths remain incompletely assessed. |
| **F09 — development operations** | Git SSH deploy-key channel verified; account-side connector/PAT/helper/VM governance partly unknown. | Add owner-supplied Hyper-V, single-owner and project-isolation facts; preserve the separation of Git SSH, helper, connected-service and CI credentials. | Owner context now documented. No evidence of compromise and no credentials rotated. Service-side grants/retention and backups are not independently verified by that context. |
| **F10 — new privacy/workflow finding** | Not identified in v1: pinned WhisperX alignment can call nltk.download when language data is missing. | Validate prepared English/Polish Punkt resources in the real backend loader before importing/using WhisperX; fail with explicit repair instructions instead of reaching the observed download fallback. | Missing-resource regression passes before backend import/download. Normal complete installed-language-data and real GPU inference need workstation confirmation. No language/model data was downloaded during tests. |

Original findings remain part of the record even after code changes. Functional defects (e.g. a missing resource or unsupported provider response) and privacy/security-only defects have different consequences and validation needs; fixing one does not automatically settle the other.

## 3. Current control/data flow

```mermaid
flowchart TD
  startup[Install or process startup] --> optouts[Supported telemetry opt-outs]
  optouts --> queue[Queue and per-job configuration checks]
  queue --> local[Local media and ML processing]
  queue -->|Explicit cloud ASR consent| asr[OpenRouter ASR: deny, variable provider]
  local --> artifacts[Private work and canonical outputs]
  ui[Settings telemetry check] --> optouts
  text[Correction or translation] --> choice[Exact model and chosen downstream route]
  choice --> consent[Fresh matching consent]
  consent --> transport[No redirects, bounded response]
  transport --> provider[OpenRouter: only/order, no fallback, deny]
  provider --> candidate[Validated non-final candidate and provenance]
  candidate --> review[Human review and explicit export]
```

Third-party model/media/network/native code is an explicit boundary. Reviewing our own adapter, a configuration flag or a successful test cannot establish that its internals are safe, thoroughly tested or free from future network activity. Supported controls and bounded tests improve the boundary without removing it.

## 4. F01 — supported telemetry policy

The pinned [pyannote 4.0.7 README](https://github.com/pyannote/pyannote-audio/blob/4.0.7/README.md#telemetry) explicitly provides disabling metrics using environment/session/global controls. Its [MIT license](https://github.com/pyannote/pyannote-audio/blob/4.0.7/LICENSE) contains no telemetry participation requirement. The [Community-1 model page](https://huggingface.co/pyannote/speaker-diarization-community-1) separately describes account-information gating and its model license. These are distinct from runtime metrics; existing model terms/attribution requirements remain unchanged. No prerequisite requiring runtime telemetry was found in these reviewed sources.

The project therefore uses the documented opt-outs by default, without an opt-in checkbox being needed to obtain the ability to turn them off. It does not modify the dependency's packaged config/license, other applications' global settings or Windows registry environment preferences.

| Known control | EwP process setting | What is verified |
| --- | --- | --- |
| pyannote metrics | PYANNOTE_METRICS_ENABLED=0 | Startup/queue/job/Settings environment policy. |
| Hugging Face / Transformers | HF_HUB_DISABLE_TELEMETRY=1 and DO_NOT_TRACK=1 | Environment policy plus the already-loaded HF constants flag, if present. |
| hf_xet | HF_XET_TELEMETRY_ENABLED=0 and shared HF opt-outs | Supported process settings; native internal state/packets not independently inspected. |
| OpenTelemetry SDK | OTEL_SDK_DISABLED=true | Startup policy setting; not a complete inspection of arbitrary third-party tracer objects. |

[HF environment controls](https://huggingface.co/docs/huggingface_hub/package_reference/environment_variables) and [Xet opt-outs](https://huggingface.co/docs/hub/main/en/xet/telemetry) are official supported mechanisms. Registry coverage must be revisited when dependencies change; it is not a universal scanner for unknown telemetry.

`telemetry.py` performs no ML import or network request. Package startup applies the policy before application imports; standalone installer app_env, Windows setup and Bash model setup pass the same opt-outs to children. Queue start checks again; per-job processing checks before model creation. A changed or removed control is restored. Supported equivalent opt-out spellings do not produce false reactivation warnings.

Unexpected changes produce `TELEMETRY_REACTIVATED_DISABLED`: a fixed, content-free log warning and a warning in a successfully published canonical result, including only fixed control names. A failed run may have no canonical result; its warning log remains relevant. The next processing report also retains repairs detected earlier by startup/Settings/queue checks. A check cannot recall earlier transmissions or guarantee the behavior of code imported before EwP's policy.

The Settings and `transcriber telemetry --json-output` results explicitly state `network_verified=false`. That is an important interpretation limit, not a failed network test. Process-scoped policy also affects other libraries embedded in the same Python process; it does not change a different application's persistent preferences.

## 5. F02–F05 — changed implementation and preservation of workflow

### HTTP and response bounds

`provider_http.py` rejects all redirects rather than allow a credential or explicitly consented request to cross to another location. This applies to both cloud and local text adapters, both correction/translation readiness checks and local translation metadata. Normal 200 JSON paths still work. A moved/misconfigured endpoint now needs an explicit URL correction, which is the intended tradeoff. Authorization headers and response bodies are not included in ordinary error messages.

Loopback HTTP deliberately bypasses inherited HTTP proxy settings so local transcript requests are not sent through a configured proxy. Remote endpoints continue to use the normal host trust/proxy/TLS context. A user-approved remote plain-HTTP API remains a disclosed transport tradeoff; this batch does not silently change it to a different endpoint or promise overlay encryption.

Response caps constrain memory allocation, including absent/incorrect Content-Length. They are deliberately generous relative to existing text chunk limits. A peer can still be slow within ordinary socket timeout semantics; a strict end-to-end deadline was not proven. ASR already had redirect refusal/response bounds and retains its separate transport behavior.

### Rendering and data minimization

Candidate filenames now use textContent after static table construction. No user/provider-derived HTML is needed for that label. Most existing UI already used text nodes; CSP remains as an additional defense. The v1 parser probe is not re-described as a browser execution result. Native/browser layout confirmation is included in the workstation scenarios.

Installer JSON state now uses mkstemp, fsync, atomic replace and cleanup rather than a predictable .tmp path. POSIX new owned state/output defaults and preserved-source containers are private. Existing user-selected shared output directories are not silently converted into a different sharing policy. Default worker logs omit the recording identifier; sanitized type/code/frame diagnostics remain to keep failures diagnosable.

Canonical results, user-requested exports, audits, saved work and durable source copies still contain information needed for source integrity and recovery. No blanket path-redaction or encrypted-workspace feature was added. Deletion/retention guidance remains necessary, especially for .ewp-gui-sources, resume text, failed work, browser profiles and backups. Windows inheritance must be tested on the actual chosen drive/location.

## 6. F06/F09 — owner deployment context and explicit boundaries

Owner supplied on 2026-11-28: one Hyper-V VM per project, running on the owner's workstation; owner alone connects through SSH in Windows Terminal; the Transcripts VM has no unrelated project/service access. These statements provide operational context. They do not turn a previously uninspected connected-service grant or backup policy into an independently observed fact.

The inspected Git channel remains repository-scoped SSH/deploy-key authentication. A configured Git `store` helper does not prove an active PAT is used; the SSH origin does not use that helper. Connected GitHub/API tooling and CI tokens remain separate identity channels. No keys, credential payloads or new account settings were inspected or changed in this follow-up.

The supported application is a trusted single-user machine workflow. No new app-user database/login or multi-account authentication system is requested. Secrets saved in the OS store remain associated with the current OS account; the store's Windows persistence setting is not a grant to every Windows user. Same-account malware/admin compromise is not a boundary the application can fully defeat. Focused protection against unintended data egress, unnecessary disclosure and untrusted input remains necessary even on that machine.

## 7. F07 — routing and provider privacy decisions

Three explicit owner choices are now authoritative:

1. Retain cloud ASR and disclose that its downstream provider can vary.
2. Require `data_collection=deny` on cloud operations; do not require ZDR by default.
3. Require an explicit downstream text-provider choice bound to each model.

The [OpenRouter transcription documentation](https://openrouter.ai/blog/tutorials/transcription-on-openrouter/) says its audio/transcriptions endpoint does not apply provider only/order/fallback selection. The project removed its misleading ASR provider allowlist and now prices all catalog routes rather than assuming a smaller selectable subset. Word times are still requested and validated; an incompatible response fails rather than fabricate timing or automatically pay for another model.

Text correction/translation use the selected route in only/order, with allow_fallbacks=false and deny. No provider is auto-selected. The public provider list is fetched only after an explicit user action, without a key or transcript, through a CSRF-guarded fixed-host endpoint. Model changes invalidate the route; choosing a different route requires fresh confirmation. Workspaces/profiles retain the non-secret binding, and provenance/resume fingerprints include it. Persisted CLI consent has an optional route field: old records remain readable but do not authorize a different route. CLI correction supports a route flag or model-keyed configuration.

The [routing reference](https://openrouter.ai/docs/guides/routing/provider-selection) distinguishes a base provider slug from a full variant/region tag. A base slug can cover multiple endpoints of that same provider; no independent regional processing guarantee follows. A route/policy mismatch fails instead of silently choosing a different company or weakening deny. Custom compatible API operators must actually honor these controls; the app cannot prove a server's internal behavior from a successful response.

Deny is a request/routing policy based on provider declarations. It does not independently verify retention, training or legal terms. ZDR, geographical guarantees and account-specific agreements are not implied. The project does not automatically retry with weaker privacy settings when no suitable route exists. Live paid provider validation was not performed in this batch.

## 8. F08 — what the advisory findings mean for this application

### Actual high-priority paths

The frozen scan has **165 records**, **145 package/primary-ID rows**, **143 connected alias groups**, **13 packages**. These numbers describe inventory/deduplication, not proven attacks. V2 adds the actual feature and application relevance for every unique row below. It does not replace the scan with an unsupported “all safe” conclusion.

Two important production paths were confirmed:

- **Checkpoint loading:** installed pyannote core/model.py calls pl_load with weights_only=False and Klass.load_from_checkpoint. Installed Lightning saving.py processes checkpoint instantiator metadata. A malicious/replaced model can reach this trusted-code boundary. The model must be treated as code, not harmless data. Pins and ownership/hash checks constrain provenance but do not make arbitrary malicious checkpoints safe. Some Torch advisory variants specifically concern weights_only=True, so their exact applicability differs from the broader unsafe-pickle boundary.
- **Downloads/TLS/cache:** explicit HF and NLTK preparation uses HTTP, downloaded indexes/archives, caches and FileLock/SoftFileLock. Certifi, urllib3, downloader and relevant lock issues can matter under malicious upstream, proxy or poisoned/shared-destination conditions. The new stdlib HTTP bounds do not fix vulnerabilities in the separate urllib3 library. Trusted single-user paths reduce some local preconditions; they do not repair library code.

Many remaining findings concern an aiohttp server, NLTK corpus/grammar/native-tool APIs, Python image codecs or Transformers training/other model families that the inspected audio workflow does not expose. Those rows identify the absent feature and why it differs from the used path. “Not reached by inspected workflow” is deliberately narrower than proving every transitive instruction unreachable. Uncertain transitive tensor/data-reader paths remain uncertain.

### Why a Torch patch is not a one-package update

Installed package metadata was read without importing ML:

| Component | Current compatibility fact |
| --- | --- |
| Project | Torch 2.8.0, TorchAudio 2.8.0, TorchVision 0.23.0, TorchCodec 0.7.0 and WhisperX 3.8.6 are directly pinned. |
| WhisperX 3.8.6 | Requires torch~=2.8.0, torchaudio~=2.8.0, torchvision~=0.23.0, torchcodec>=0.6,<0.8 and huggingface-hub<1.0. |
| pyannote-audio 4.0.7 | Requires torch/torchaudio>=2.8, torchcodec>=0.7 and Lightning>=2.4. |
| Torch advisories | Scan lists some fixes at 2.9, 2.9.1, 2.10 or 2.13 and some without a supplied fix. These are different issues, not one universally sufficient target. |

The [official Torch version matrix](https://pytorch.org/get-started/previous-versions/) lists newer families and their matched components. Replacing only Torch would contradict current WhisperX/codec constraints and can alter CUDA/driver/GPU compatibility, loading and inference. Newer versions may help, but availability is not compatibility or local qualification.

**Proposed next dependency work, requiring an explicit scope decision:** first assess smaller HTTP/CA/cache/tokenizer/Lightning fixes in an isolated candidate; separately resolve a compatible WhisperX/Torch/TorchAudio/TorchVision/TorchCodec family for checkpoint/tensor advisories. Evaluate a narrow project adapter where it closes the actual path without changing the entire stack. Preserve existing qualified packages and requalify the selected candidate on available Windows/GPU. No dependency updates or blanket exceptions were applied in this batch.

### Native inventory and coverage gap

| Component | Source inventory | Remaining work |
| --- | --- | --- |
| FFmpeg shared runtime | 7.1.1 / FFmpeg-7 integration | Map bundled codecs/build and vendor advisories; pip-audit does not cover it. |
| Native desktop/setup | .NET 10.0.15 self-contained targets | Check runtime/SDK vendor advisories against final packaged bytes. |
| WebView2 SDK | 1.0.4370.26 in package lock | SDK pin differs from the workstation's installed WebView2 runtime. Inventory actual runtime during Windows verification. |
| NVIDIA stack | Torch 2.8.0+cu128 and existing codec/CUDA stack | Native DLL and driver applicability must accompany any ML update. |
| Experimental AMD overlay | CTranslate2 4.9.1; ROCm SDK 7.2.0.dev0 manifests | Separate native/advisory review; no physical AMD inference qualification available. |

This inventory does not claim a complete native SBOM or a completed native advisory scan. That gap must be resolved or explicitly accepted before finalizing the report.

## 9. New F10 — missing tokenizer can trigger a network fallback

**Type:** privacy plus workflow. **Evidence:** pinned whisperx/alignment.py catches missing punkt_tab data and calls nltk.download. It was not identified in the first review. The call downloads language resources/metadata, not the recording/transcript; no actual unexpected download was observed during a production run here.

**Action:** real backend loading verifies both prepared supported languages before reaching WhisperX. Missing data raises a sanitized explicit repair instruction. Setup still performs deliberate downloads. The fake/model-free regression demonstrates failure before backend import/download. The project did not patch the vendor's source or globally replace NLTK functions. Actual complete installed environments still need the workstation test; this control is tied to the pinned backend and should be revisited on upgrades.

## 10. Explicit tradeoffs and acceptance status

| Tradeoff | Exposure retained / why | Decision and verification status |
| --- | --- | --- |
| Trusted single-user physical host | Another local process may use the loopback API; same-user/admin malware can defeat app safeguards. An app account system would add complexity outside the chosen workflow. | Owner explicitly selects this deployment boundary, 2026-11-28. Browser-origin/CSRF and per-OS-user credential controls remain. Not a multi-user isolation claim. |
| Variable ASR downstream provider | Audio may be routed among eligible OpenRouter providers; the endpoint cannot implement the desired fixed provider. | Owner explicitly chooses to retain ASR with disclosure, 2026-11-28. No fake allowlist claim; deny requested; no live provider proof. |
| Deny without mandatory ZDR | Privacy relies on declared provider policy; no zero-retention/region guarantee. Mandating ZDR may exclude useful supported routes/models. | Owner explicitly chose deny-only, 2026-11-28. No weaker-policy fallback. |
| Exact text route | Losing route/provider availability causes failure; user must choose for each model instead of an automatic fallback. A base slug may still cover that provider's variants. | Owner chose explicit model-bound selection. Request/consent/resume tests pass; native/browser validation pending. |
| Local plaintext and recovery copies | Canonical paths/text, saved work, durable media and failure state remain; useful for reproducibility/recovery. | Existing workflow is retained. Final retention/deletion/Windows-ACL assessment and policy acceptance remain pending; no blanket risk acceptance inferred. |
| Diagnostic context | Type/code/short stack-frame names and needed result/report paths remain; full recording IDs removed from default worker logs. | Bounded hardening authorized. Not an encrypted-log claim or removal of all useful diagnostics. |
| Supported telemetry controls | Known flags checked before work; third-party internals, previously queued traffic and unknown modules cannot be proven silent from configuration. | Owner approved supported default-off. Real-run egress verification pending; this limitation must remain explicit. |
| Unchanged vulnerable/advisory-matched dependencies | Avoids an unqualified major ML/runtime change, but does not fix conditional loading/download risks. | **Not accepted as a release exception.** Owner decision on upgrade scope and qualification is outstanding. |

## 11. Tests performed and tests still needed

| Check | Actual result | Limit |
| --- | --- | --- |
| Final local quality gate | Ruff/format pass; mypy passes 125 source files; **1,298 passed / 20 skipped / 2 fork warnings**. | Model-free tests do not qualify GPU/native inference. |
| Redirect boundary | Seven live loopback adapter/readiness paths refuse redirect; normal JSON paths work. Synthetic 301/302/303/307/308 host/scheme cases pass. | Synthetic keys only; not a live OpenRouter contract test. |
| Response limits | Exact maximum accepted and excess rejected without relying on Content-Length. | Not a strict total-duration proof for slow peers. |
| Telemetry startup/repair | Fresh subprocess checks before ML imports; cached HF flag/removed controls repaired; safe spelling and no-value-disclosure tests pass; canonical warning recorded. | No packet capture/real model execution. |
| Explicit route | Missing/mismatched model choice blocks transport; only/order/deny/no fallback; metadata no-key/no-text; CSRF blocks lookup; route changes invalidate persisted consent. | Actual catalog endpoint was inspected publicly, but no paid inference executed. |
| Persistence | POSIX private modes and predictable-temp symlink regression pass; existing privacy artifact tests pass with route-bound settings. | Windows ACL/store behavior pending. |
| Initial separate integration target | 18 passed, 4 deselected. | Followed by later routing changes; final all-test gate also reran integration against current source. |
| Rendering and new controls | Source path uses safe text node; Settings/provider controls wired in native/browser shared assets. | No real browser/native execution on this VM; workstation check pending. |
| PowerShell helper | Prepared and statically reviewed. | No PowerShell runtime here; parser and execution checks are explicitly pending. |

Content-free source/test evidence: [evidence JSON](../../checkpoints/2026-11-28-security-hardening-evidence.json). [Windows scenarios](../windows-validation-scenarios.md) and [measurement script](../../../tools/security/Measure-EwPPrivacy.ps1) are ready. The script does not retrieve real keys; its optional store check uses a random synthetic entry and deletes it. TCP sampling is bounded and can miss short/UDP/out-of-tree processes. Reports stay private; zero observations alone is not a no-egress proof.

No audio/GPU/paid-provider/Windows-native operation, automatic key rotation, GitHub Actions run, CI permission change, new installer, public report or push occurred in this batch. Provider spend remains USD0.0291461230985028369. Existing deliveries, model/runtime pins, licenses and brand assets remain unchanged.

## 12. Next steps before a final report

1. Owner selects the dependency-update scope described in section 8; no need to re-decide already answered routing/VM/deployment questions.
2. Resolve/test a separate candidate with compatible dependencies or narrow adapters; document each advisory's outcome/remaining exception. Complete native component applicability or obtain explicit owner acceptance of the remaining gap.
3. Prepare a concrete internal Windows test candidate without pushing/publishing. Run the prepared available-workstation scenarios: native/browser UI, credential/ACL behavior, complete local ASR/alignment/diarization and controlled outbound/offline checks. Record unavailable items honestly.
4. Conduct the next review and archive its own version/commit. Preserve v1/v2 IDs, scope, changes, tests and any new findings.
5. Reconcile the draft privacy policy with actual final behavior, obtain explicit residual-risk/policy/report approval, and prepare final EN plus matching PL report directly under docs/security. Only then push as instructed. Attestation/distribution stages still follow acceptance of stages 1–3.

The [policy TXT v1](../privacy-policy-draft-EN-v1.txt) remains a dated draft based on original 0.26.2 behavior. Its F01/F02 draft blockers are historical baseline wording, not a description of these new controls. Final policy text must be updated after qualification; draft-form acceptance is not final release approval.

## 13. Per-advisory assessment register

The following register covers every unique **package + primary advisory ID** in the frozen first scan. Rows are source-based triage, not payload reproduction or automatic risk acceptance. Aliases can join rows; the original raw output is retained privately. “Fixed versions” are the scanner's suggestions and must be checked against vendor metadata/compatibility, not copied blindly into the lockfile. A missing fix means the scan supplied none, not proof no fix exists today. Some affected ranges/descriptions are ambiguous and are flagged accordingly.

Within each package, the code-evidence statement applies to the listed rows. Function-specific row labels distinguish APIs actually used from APIs outside the inspected workflow. The scan includes development/conditional platforms; it is not an exact inventory of every installed EXE component.

### aiohttp 3.14.3

Code evidence: web_server.py uses stdlib HTTPServer; provider_http.py and engines/openrouter.py use urllib; local model paths exclude remote fsspec inputs.

| Advisory / affected feature | Application-specific assessment | Scanner-listed fix versions |
| --- | --- | --- |
| [PYSEC-2026-4366](https://github.com/advisories/GHSA-5wr8-gcqf-gqf3) — Server initial keepalive timeout | **Not reached by inspected workflow.** EwP does not expose an aiohttp web server, WebSocket or multipart parser. This specific feature is absent from the inspected local HTTP workflow; library presence alone does not expose it. | 3.14.4 |
| [PYSEC-2026-4365](https://github.com/advisories/GHSA-494j-54xm-rwp3) — Client Secure-cookie transport scope | **Conditional / transitive HTTP client use unproven.** These are client/cookie/decompression paths. Main providers use urllib, model hub uses its own HTTP stack. An aiohttp consumer elsewhere in transitive downloads is not exhaustively excluded. No app-shared cookie jar observed. | 3.14.4 |
| [PYSEC-2026-4368](https://github.com/advisories/GHSA-9xw5-w5jj-pvcg) — Server multipart descriptor exhaustion | **Not reached by inspected workflow.** EwP does not expose an aiohttp web server, WebSocket or multipart parser. This specific feature is absent from the inspected local HTTP workflow; library presence alone does not expose it. | 3.14.4 |
| [PYSEC-2026-4369](https://github.com/advisories/GHSA-f9xw-jh8m-3mwq) — Server request-target scheme trust | **Not reached by inspected workflow.** EwP does not expose an aiohttp web server, WebSocket or multipart parser. This specific feature is absent from the inspected local HTTP workflow; library presence alone does not expose it. | 3.14.4 |
| [PYSEC-2026-4370](https://github.com/advisories/GHSA-gx76-c99x-2c96) — Client parent-domain cookie scope | **Conditional / transitive HTTP client use unproven.** These are client/cookie/decompression paths. Main providers use urllib, model hub uses its own HTTP stack. An aiohttp consumer elsewhere in transitive downloads is not exhaustively excluded. No app-shared cookie jar observed. | 3.14.4 |
| [PYSEC-2026-4367](https://github.com/advisories/GHSA-6cjc-53gc-5rqm) — HTTP Max-Age connection closure | **Conditional / transitive HTTP client use unproven.** These are client/cookie/decompression paths. Main providers use urllib, model hub uses its own HTTP stack. An aiohttp consumer elsewhere in transitive downloads is not exhaustively excluded. No app-shared cookie jar observed. | 3.14.4 |
| [PYSEC-2026-4371](https://github.com/advisories/GHSA-pqxq-w44r-73xw) — Pure-Python server framing | **Not reached by inspected workflow.** EwP does not expose an aiohttp web server, WebSocket or multipart parser. This specific feature is absent from the inspected local HTTP workflow; library presence alone does not expose it. | 3.14.4 |
| [PYSEC-2026-4389](https://github.com/advisories/GHSA-2g87-pp6c-29x5) — WebSocket incomplete-frame buffering | **Not reached by inspected workflow.** EwP does not expose an aiohttp web server, WebSocket or multipart parser. This specific feature is absent from the inspected local HTTP workflow; library presence alone does not expose it. | 3.14.4 |
| [PYSEC-2026-4394](https://github.com/advisories/GHSA-24c4-3p7v-29cm) — Multipart base64 chunk scanning | **Not reached by inspected workflow.** EwP does not expose an aiohttp web server, WebSocket or multipart parser. This specific feature is absent from the inspected local HTTP workflow; library presence alone does not expose it. | 3.14.4 |
| [PYSEC-2026-4393](https://github.com/advisories/GHSA-xgw8-8ccx-rmqh) — Server URL-encoded form processing | **Not reached by inspected workflow.** EwP does not expose an aiohttp web server, WebSocket or multipart parser. This specific feature is absent from the inspected local HTTP workflow; library presence alone does not expose it. | 3.14.4 |
| [PYSEC-2026-4391](https://github.com/advisories/GHSA-jm3w-gw2p-xjfj) — Server add_domain wildcard matching | **Not reached by inspected workflow.** EwP does not expose an aiohttp web server, WebSocket or multipart parser. This specific feature is absent from the inspected local HTTP workflow; library presence alone does not expose it. | 3.14.4 |
| [PYSEC-2026-4395](https://github.com/advisories/GHSA-3rp8-rxj8-mvjw) — Native WebSocket frame-length arithmetic | **Not reached by inspected workflow.** EwP does not expose an aiohttp web server, WebSocket or multipart parser. This specific feature is absent from the inspected local HTTP workflow; library presence alone does not expose it. | 3.14.4 |
| [PYSEC-2026-4392](https://github.com/advisories/GHSA-5pv8-vvhc-h7jv) — Client Set-Cookie jar growth | **Conditional / transitive HTTP client use unproven.** These are client/cookie/decompression paths. Main providers use urllib, model hub uses its own HTTP stack. An aiohttp consumer elsewhere in transitive downloads is not exhaustively excluded. No app-shared cookie jar observed. | 3.14.4 |
| [PYSEC-2026-4398](https://github.com/advisories/GHSA-28qf-cpwq-vmc2) — Pipelined server queue duplication | **Not reached by inspected workflow.** EwP does not expose an aiohttp web server, WebSocket or multipart parser. This specific feature is absent from the inspected local HTTP workflow; library presence alone does not expose it. | 3.14.4 |
| [PYSEC-2026-4400](https://github.com/advisories/GHSA-5rmc-48h2-hvcm) — WebSocket queue backpressure | **Not reached by inspected workflow.** EwP does not expose an aiohttp web server, WebSocket or multipart parser. This specific feature is absent from the inspected local HTTP workflow; library presence alone does not expose it. | 3.14.4 |
| [PYSEC-2026-4397](https://github.com/advisories/GHSA-pw86-h8fm-j323) — Server upgrade buffering | **Not reached by inspected workflow.** EwP does not expose an aiohttp web server, WebSocket or multipart parser. This specific feature is absent from the inspected local HTTP workflow; library presence alone does not expose it. | 3.14.4 |
| [PYSEC-2026-4399](https://github.com/advisories/GHSA-h4cc-hm5h-fmm9) — HTTP decompression member buffering | **Conditional / transitive HTTP client use unproven.** These are client/cookie/decompression paths. Main providers use urllib, model hub uses its own HTTP stack. An aiohttp consumer elsewhere in transitive downloads is not exhaustively excluded. No app-shared cookie jar observed. | 3.14.4 |

### certifi 2026.7.22

Code evidence: scripts/setup-models.py:snapshot_download; uv.lock certifi; provider_http.py urllib default TLS.

| Advisory / affected feature | Application-specific assessment | Scanner-listed fix versions |
| --- | --- | --- |
| [PYSEC-2026-4320](https://github.com/advisories/GHSA-6q48-6c7w-9gw2) — CA bundle / compromised intermediate chain trust | **Conditional production download/TLS exposure.** HF/package requests may use certifi. An on-path actor plus a compromised CA key is required; stdlib provider urllib normally uses the OS/default SSL store instead. Verify each shipped TLS consumer. A CA bundle patch is a smaller candidate than a full ML upgrade. | 2026.10.18 |

### filelock 3.32.2

Code evidence: huggingface_hub/utils/_fixes.py:WeakFileLock FileLock plus SoftFileLock fallback; installer/manager.py lifecycle locks are separate.

| Advisory / affected feature | Application-specific assessment | Scanner-listed fix versions |
| --- | --- | --- |
| [CVE-2026-112940](https://github.com/advisories/GHSA-v4x8-3wr5-3wq8) — SQLite reader-writer lock journal paths (POSIX) | **Not reached by inspected downloader lock choice.** Observed hub code selects FileLock/SoftFileLock, not the named SQLite/StrictSoft/SoftReadWrite APIs. Generic package imports do not prove these other lock classes run. | 4.2.1 |
| [CVE-2026-112913](https://github.com/advisories/GHSA-9vhv-jxww-xfm5) — SQLite reader-writer lock sidecars (Windows) | **Not reached by inspected downloader lock choice.** Observed hub code selects FileLock/SoftFileLock, not the named SQLite/StrictSoft/SoftReadWrite APIs. Generic package imports do not prove these other lock classes run. | 4.2.1 |
| [CVE-2026-112907](https://github.com/advisories/GHSA-567q-5qvw-pf92) — Windows soft-lock oplock races | **Conditional cache/filesystem exposure.** Hub downloads use FileLock and may fall back to SoftFileLock. Shared/writable cache parents, platform ACLs or malicious local file substitution supply the exploit premise. Trusted single-user host reduces this premise, not the library defect. | 4.2.1 |
| [CVE-2026-112938](https://github.com/advisories/GHSA-m462-7rxw-wvpg) — StrictSoftFileLock directory path race | **Not reached by inspected downloader lock choice.** Observed hub code selects FileLock/SoftFileLock, not the named SQLite/StrictSoft/SoftReadWrite APIs. Generic package imports do not prove these other lock classes run. | 4.2.1 |
| [CVE-2026-112936](https://github.com/advisories/GHSA-j8f7-rjxc-mr56) — SQLite reader-writer lock symlinks | **Not reached by inspected downloader lock choice.** Observed hub code selects FileLock/SoftFileLock, not the named SQLite/StrictSoft/SoftReadWrite APIs. Generic package imports do not prove these other lock classes run. | 4.0.9 |
| [CVE-2026-112910](https://github.com/advisories/GHSA-8mx5-7m5m-r77g) — Windows lock ACL inheritance | **Conditional cache/filesystem exposure.** Hub downloads use FileLock and may fall back to SoftFileLock. Shared/writable cache parents, platform ACLs or malicious local file substitution supply the exploit premise. Trusted single-user host reduces this premise, not the library defect. | 4.2.1 |
| [CVE-2026-112909](https://github.com/advisories/GHSA-69hj-f68j-2879) — UnixFileLock existing-file truncation | **Conditional cache/filesystem exposure.** Hub downloads use FileLock and may fall back to SoftFileLock. Shared/writable cache parents, platform ACLs or malicious local file substitution supply the exploit premise. Trusted single-user host reduces this premise, not the library defect. | 4.2.1 |
| [CVE-2026-112911](https://github.com/advisories/GHSA-9c4x-gm8v-wgc4) — Soft lock ownership-tree adoption | **Not reached by inspected downloader lock choice.** Observed hub code selects FileLock/SoftFileLock, not the named SQLite/StrictSoft/SoftReadWrite APIs. Generic package imports do not prove these other lock classes run. | 4.2.1 |
| [CVE-2026-112939](https://github.com/advisories/GHSA-rfpc-qcw5-3pc4) — Soft-lock stale-owner marker forgery | **Conditional cache/filesystem exposure.** Hub downloads use FileLock and may fall back to SoftFileLock. Shared/writable cache parents, platform ACLs or malicious local file substitution supply the exploit premise. Trusted single-user host reduces this premise, not the library defect. | 4.2.1 |
| [CVE-2026-112915](https://github.com/advisories/GHSA-cwqr-hh33-gh44) — SQLite reader-writer schema loading | **Not reached by inspected downloader lock choice.** Observed hub code selects FileLock/SoftFileLock, not the named SQLite/StrictSoft/SoftReadWrite APIs. Generic package imports do not prove these other lock classes run. | 4.2.1 |
| [CVE-2026-112935](https://github.com/advisories/GHSA-fq56-3cx3-fjxp) — Soft-lock stale-inode/mtime identity | **Conditional cache/filesystem exposure.** Hub downloads use FileLock and may fall back to SoftFileLock. Shared/writable cache parents, platform ACLs or malicious local file substitution supply the exploit premise. Trusted single-user host reduces this premise, not the library defect. | 4.2.1 |
| [CVE-2026-112908](https://github.com/advisories/GHSA-6627-m3xw-93mp) — StrictSoftFileLock claim-directory permissions | **Not reached by inspected downloader lock choice.** Observed hub code selects FileLock/SoftFileLock, not the named SQLite/StrictSoft/SoftReadWrite APIs. Generic package imports do not prove these other lock classes run. | 4.2.1 |

### lightning 2.6.5

Code evidence: pyannote/audio/core/model.py:603,621; lightning/pytorch/core/saving.py:157; engines/pyannote.py:Pipeline.from_pretrained.

| Advisory / affected feature | Application-specific assessment | Scanner-listed fix versions |
| --- | --- | --- |
| [PYSEC-2026-3624](https://github.com/advisories/GHSA-qqmf-gpg7-g8gw) — Checkpoint _load_state / _instantiator execution | **Conditional production model-loading path VERIFIED.** pyannote Model.from_pretrained calls pl_load(weights_only=False) and Klass.load_from_checkpoint. A malicious or replaced checkpoint can reach the loader. Pinned trusted snapshots constrain origin; arbitrary checkpoints are not supported or safe. Patch advisory does not make unrestricted pickle safe. | 2.6.6 |

### multidict 6.7.1

Code evidence: web_server.py JSON models; provider_http.py; source search for multidict/items-view operations.

| Advisory / affected feature | Application-specific assessment | Scanner-listed fix versions |
| --- | --- | --- |
| [PYSEC-2026-4244](https://github.com/advisories/GHSA-54p9-h82j-f925) — items-view reflected union/subtraction reference leak | **Not reached by inspected workflow.** No caller-supplied iterable is exposed to the named MultiDict items-view operators. Transitive HTTP use does not automatically invoke those operators; reassess if an arbitrary mapping API is added. | 6.9.1 |

### nltk 3.10.1

Code evidence: scripts/setup-models.py:prepare_language_data; whisperx/alignment.py uses nltk.data.load; nltk/data.py routes punkt_tab to switch_punkt.

| Advisory / affected feature | Application-specific assessment | Scanner-listed fix versions |
| --- | --- | --- |
| [PYSEC-2026-3726](https://github.com/advisories/GHSA-3hhw-38pf-pxj6) — IPIPAN corpus reader | **Not reached by inspected workflow.** App uses prepared Punkt sentence splitting, not this named corpus/stemmer/grammar/parser/native-tool API. No user-facing arbitrary NLTK API endpoint. Reassess if language features expand. | 3.10.2 |
| [PYSEC-2026-3736](https://github.com/advisories/GHSA-3gq4-3j92-5w49) — Corpus-reader constructors / SQLite roots | **Not reached by inspected workflow.** App uses prepared Punkt sentence splitting, not this named corpus/stemmer/grammar/parser/native-tool API. No user-facing arbitrary NLTK API endpoint. Reassess if language features expand. | 3.10.3 |
| [PYSEC-2026-3739](https://github.com/advisories/GHSA-cw6x-m8jw-qmrh) — FeatStructReader recursive grammar | **Not reached by inspected workflow.** App uses prepared Punkt sentence splitting, not this named corpus/stemmer/grammar/parser/native-tool API. No user-facing arbitrary NLTK API endpoint. Reassess if language features expand. | 3.10.3 |
| [PYSEC-2026-3738](https://github.com/advisories/GHSA-ww6m-cw3f-q94g) — PorterStemmer long-token processing | **Not reached by inspected workflow.** App uses prepared Punkt sentence splitting, not this named corpus/stemmer/grammar/parser/native-tool API. No user-facing arbitrary NLTK API endpoint. Reassess if language features expand. | 3.10.3 |
| [PYSEC-2026-3735](https://github.com/advisories/GHSA-x99w-6fgc-pmfw) — AllowlistUnpickler namespace resolution | **Path-specific / unsafe loader not reached in inspected Punkt branch.** Actual punkt_tab request takes switch_punkt and reads text parameters rather than generic allowlisted pickle. Other resources/custom loaders would need reassessment; do not treat arbitrary NLTK pickles as safe. | 3.10.3 |
| [PYSEC-2026-3737](https://github.com/advisories/GHSA-p4rw-rvv2-7xwr) — Corpus-reader symlink paths | **Not reached by inspected workflow.** App uses prepared Punkt sentence splitting, not this named corpus/stemmer/grammar/parser/native-tool API. No user-facing arbitrary NLTK API endpoint. Reassess if language features expand. | 3.10.3 |
| [PYSEC-2026-3741](https://github.com/advisories/GHSA-f794-5jv7-7672) — Downloader extraction into existing hardlinks | **Conditional setup/download exposure.** Explicit punkt_tab preparation invokes downloader/index/extraction. Malicious index/archive, poisoned destination or inherited proxy is a prerequisite. New F10 guard stops the observed missing-data inference fallback; it does not secure the downloader itself. | 3.10.3 |
| [PYSEC-2026-3740](https://github.com/advisories/GHSA-8mgp-746c-j5xp) — Model artifact path APIs | **Not reached by inspected workflow.** App uses prepared Punkt sentence splitting, not this named corpus/stemmer/grammar/parser/native-tool API. No user-facing arbitrary NLTK API endpoint. Reassess if language features expand. | 3.10.4 |
| [PYSEC-2026-3733](https://github.com/advisories/GHSA-6ww7-3frv-cqxh) — Proxied pathsec HTTP requests | **Conditional setup/download exposure.** Explicit punkt_tab preparation invokes downloader/index/extraction. Malicious index/archive, poisoned destination or inherited proxy is a prerequisite. New F10 guard stops the observed missing-data inference fallback; it does not secure the downloader itself. | 3.10.3 |
| [PYSEC-2026-3749](https://github.com/advisories/GHSA-m4rf-3fr8-xwx3) — Java per-call JVM options | **Not reached by inspected workflow.** App uses prepared Punkt sentence splitting, not this named corpus/stemmer/grammar/parser/native-tool API. No user-facing arbitrary NLTK API endpoint. Reassess if language features expand. | 3.10.3 |
| [PYSEC-2026-3748](https://github.com/advisories/GHSA-97qj-x29f-37w7) — XML internal entity parsing | **Not reached by inspected workflow.** App uses prepared Punkt sentence splitting, not this named corpus/stemmer/grammar/parser/native-tool API. No user-facing arbitrary NLTK API endpoint. Reassess if language features expand. | 3.10.3 |
| [PYSEC-2026-3751](https://github.com/advisories/GHSA-w3v8-gmh9-3wv7) — tgrep caller regex | **Not reached by inspected workflow.** App uses prepared Punkt sentence splitting, not this named corpus/stemmer/grammar/parser/native-tool API. No user-facing arbitrary NLTK API endpoint. Reassess if language features expand. | 3.10.3 |
| [PYSEC-2026-3752](https://github.com/advisories/GHSA-8mpw-7fpc-4gqj) — Pl196x TEI regex parsing | **Not reached by inspected workflow.** App uses prepared Punkt sentence splitting, not this named corpus/stemmer/grammar/parser/native-tool API. No user-facing arbitrary NLTK API endpoint. Reassess if language features expand. | 3.10.3 |
| [PYSEC-2026-3790](https://github.com/advisories/GHSA-cv22-g7mw-8v73) — Crubadan language-table paths | **Not reached by inspected workflow.** App uses prepared Punkt sentence splitting, not this named corpus/stemmer/grammar/parser/native-tool API. No user-facing arbitrary NLTK API endpoint. Reassess if language features expand. | 3.10.3 |
| [PYSEC-2026-3789](https://github.com/advisories/GHSA-f833-7jw8-xwrv) — Framenet frame path traversal | **Not reached by inspected workflow.** App uses prepared Punkt sentence splitting, not this named corpus/stemmer/grammar/parser/native-tool API. No user-facing arbitrary NLTK API endpoint. Reassess if language features expand. | 3.10.2 |
| [PYSEC-2026-3868](https://github.com/advisories/GHSA-6hwm-xvph-95vm) — Graphviz dot program lookup | **Not reached by inspected workflow.** App uses prepared Punkt sentence splitting, not this named corpus/stemmer/grammar/parser/native-tool API. No user-facing arbitrary NLTK API endpoint. Reassess if language features expand. | 3.10.3 |
| [PYSEC-2026-3871](https://github.com/advisories/GHSA-vp2x-qp44-57v7) — XMLCorpusView fragment scanning | **Not reached by inspected workflow.** App uses prepared Punkt sentence splitting, not this named corpus/stemmer/grammar/parser/native-tool API. No user-facing arbitrary NLTK API endpoint. Reassess if language features expand. | 3.10.3 |
| [PYSEC-2026-3867](https://github.com/advisories/GHSA-5gh2-94qg-qppq) — AllowlistUnpickler dotted global traversal | **Path-specific / unsafe loader not reached in inspected Punkt branch.** Actual punkt_tab request takes switch_punkt and reads text parameters rather than generic allowlisted pickle. Other resources/custom loaders would need reassessment; do not treat arbitrary NLTK pickles as safe. | 3.10.3 |
| [PYSEC-2026-3869](https://github.com/advisories/GHSA-ff5c-cp5c-9wjf) — RecursiveDescentParser search | **Not reached by inspected workflow.** App uses prepared Punkt sentence splitting, not this named corpus/stemmer/grammar/parser/native-tool API. No user-facing arbitrary NLTK API endpoint. Reassess if language features expand. | 3.10.3 |
| [CVE-2026-126303](https://github.com/advisories/GHSA-8fx7-8jr8-84rv) — SteppingRecursiveDescentParser search | **Not reached by inspected workflow.** App uses prepared Punkt sentence splitting, not this named corpus/stemmer/grammar/parser/native-tool API. No user-facing arbitrary NLTK API endpoint. Reassess if language features expand. | 3.10.4 |
| [CVE-2026-126304](https://github.com/advisories/GHSA-qg35-44qx-7vrr) — YCOECorpusReader nested roots | **Not reached by inspected workflow.** App uses prepared Punkt sentence splitting, not this named corpus/stemmer/grammar/parser/native-tool API. No user-facing arbitrary NLTK API endpoint. Reassess if language features expand. | 3.10.4 |
| [CVE-2026-126300](https://github.com/advisories/GHSA-ffr9-mgrr-wcvr) — TreebankWordTokenizer span quote restoration | **Not reached by inspected workflow.** App uses prepared Punkt sentence splitting, not this named corpus/stemmer/grammar/parser/native-tool API. No user-facing arbitrary NLTK API endpoint. Reassess if language features expand. | 3.10.4 |
| [CVE-2026-126301](https://github.com/advisories/GHSA-gpwc-27cw-rh9r) — LegalitySyllableTokenizer vowels | **Not reached by inspected workflow.** App uses prepared Punkt sentence splitting, not this named corpus/stemmer/grammar/parser/native-tool API. No user-facing arbitrary NLTK API endpoint. Reassess if language features expand. | 3.10.4 |
| [CVE-2026-126295](https://github.com/advisories/GHSA-fg9w-wfp5-j933) — BllipParser native model paths | **Not reached by inspected workflow.** App uses prepared Punkt sentence splitting, not this named corpus/stemmer/grammar/parser/native-tool API. No user-facing arbitrary NLTK API endpoint. Reassess if language features expand. | 3.10.4 |
| [CVE-2026-126298](https://github.com/advisories/GHSA-r53h-rw34-8h97) — Tree.chomsky_normal_form wide nodes | **Not reached by inspected workflow.** App uses prepared Punkt sentence splitting, not this named corpus/stemmer/grammar/parser/native-tool API. No user-facing arbitrary NLTK API endpoint. Reassess if language features expand. | 3.10.4 |
| [CVE-2026-126299](https://github.com/advisories/GHSA-89p3-fcch-88ph) — CCG lexicon width parsing | **Not reached by inspected workflow.** App uses prepared Punkt sentence splitting, not this named corpus/stemmer/grammar/parser/native-tool API. No user-facing arbitrary NLTK API endpoint. Reassess if language features expand. | 3.10.4 |
| [CVE-2026-126297](https://github.com/advisories/GHSA-v8f3-6phw-6mh9) — CoNLL SRL column scanning | **Not reached by inspected workflow.** App uses prepared Punkt sentence splitting, not this named corpus/stemmer/grammar/parser/native-tool API. No user-facing arbitrary NLTK API endpoint. Reassess if language features expand. | 3.10.4 |
| [CVE-2026-126302](https://github.com/advisories/GHSA-xmfg-f9cm-w86q) — chat80 SQLite query path | **Not reached by inspected workflow.** App uses prepared Punkt sentence splitting, not this named corpus/stemmer/grammar/parser/native-tool API. No user-facing arbitrary NLTK API endpoint. Reassess if language features expand. | 3.10.4 |
| [CVE-2026-126296](https://github.com/advisories/GHSA-59f9-gqg8-mqpj) — MaxEnt parameter load/save paths | **Not reached by inspected workflow.** App uses prepared Punkt sentence splitting, not this named corpus/stemmer/grammar/parser/native-tool API. No user-facing arbitrary NLTK API endpoint. Reassess if language features expand. | 3.10.4 |
| [CVE-2026-128134](https://github.com/advisories/GHSA-7mxv-7h3q-9324) — DependencyGraph Graphviz program lookup | **Not reached by inspected workflow.** App uses prepared Punkt sentence splitting, not this named corpus/stemmer/grammar/parser/native-tool API. No user-facing arbitrary NLTK API endpoint. Reassess if language features expand. | 3.10.4 |
| [CVE-2026-129231](https://github.com/advisories/GHSA-q4c8-9gwf-255x) — SeekableUnicodeStreamReader long lines | **Uncertain transitive data-reader reachability.** The app does not call this reader directly. Punkt text-resource internals and hostile data-line bounds need deeper validation before excluding it; no payload test performed. | 3.10.4 |
| [CVE-2026-129222](https://github.com/advisories/GHSA-rh8m-wqhc-qmrf) — DependencyGraph tree/triples recursion | **Not reached by inspected workflow.** App uses prepared Punkt sentence splitting, not this named corpus/stemmer/grammar/parser/native-tool API. No user-facing arbitrary NLTK API endpoint. Reassess if language features expand. | 3.10.4 |
| [CVE-2026-128140](https://github.com/advisories/GHSA-pcm8-fqjx-rvx8) — Downloader package-index parsing | **Conditional setup/download exposure.** Explicit punkt_tab preparation invokes downloader/index/extraction. Malicious index/archive, poisoned destination or inherited proxy is a prerequisite. New F10 guard stops the observed missing-data inference fallback; it does not secure the downloader itself. | 3.10.4 |
| [CVE-2026-129227](https://github.com/advisories/GHSA-63wh-5r5m-wxr7) — Tree.fromlist recursion | **Not reached by inspected workflow.** App uses prepared Punkt sentence splitting, not this named corpus/stemmer/grammar/parser/native-tool API. No user-facing arbitrary NLTK API endpoint. Reassess if language features expand. | 3.10.4 |
| [CVE-2026-129230](https://github.com/advisories/GHSA-53pg-5qp8-mhvr) — WordNet hypernym walks | **Not reached by inspected workflow.** App uses prepared Punkt sentence splitting, not this named corpus/stemmer/grammar/parser/native-tool API. No user-facing arbitrary NLTK API endpoint. Reassess if language features expand. | 3.10.4 |
| [CVE-2026-129221](https://github.com/advisories/GHSA-9ffx-rrgx-mhgx) — Weka ARFF label encoding | **Not reached by inspected workflow.** App uses prepared Punkt sentence splitting, not this named corpus/stemmer/grammar/parser/native-tool API. No user-facing arbitrary NLTK API endpoint. Reassess if language features expand. | 3.10.4 |
| [CVE-2026-129232](https://github.com/advisories/GHSA-cj8f-5fp3-6m88) — XMLCorpusView nested contexts | **Not reached by inspected workflow.** App uses prepared Punkt sentence splitting, not this named corpus/stemmer/grammar/parser/native-tool API. No user-facing arbitrary NLTK API endpoint. Reassess if language features expand. | 3.10.4 |
| [CVE-2026-128139](https://github.com/advisories/GHSA-j8g8-j4j7-8j54) — XMLCorpusView entity expansion | **Not reached by inspected workflow.** App uses prepared Punkt sentence splitting, not this named corpus/stemmer/grammar/parser/native-tool API. No user-facing arbitrary NLTK API endpoint. Reassess if language features expand. | 3.10.4 |
| [CVE-2026-129224](https://github.com/advisories/GHSA-3h95-x772-4765) — CCG bracket recursion | **Not reached by inspected workflow.** App uses prepared Punkt sentence splitting, not this named corpus/stemmer/grammar/parser/native-tool API. No user-facing arbitrary NLTK API endpoint. Reassess if language features expand. | 3.10.4 |
| [CVE-2026-129234](https://github.com/advisories/GHSA-cc5r-64rf-75hg) — Prover9/Mace program paths | **Not reached by inspected workflow.** App uses prepared Punkt sentence splitting, not this named corpus/stemmer/grammar/parser/native-tool API. No user-facing arbitrary NLTK API endpoint. Reassess if language features expand. | 3.10.4 |
| [CVE-2026-129223](https://github.com/advisories/GHSA-8846-p9w9-5frf) — WordNet Synset tree traversal | **Not reached by inspected workflow.** App uses prepared Punkt sentence splitting, not this named corpus/stemmer/grammar/parser/native-tool API. No user-facing arbitrary NLTK API endpoint. Reassess if language features expand. | 3.10.4 |
| [CVE-2026-129226](https://github.com/advisories/GHSA-w3pv-xfw4-ghr7) — Semantic-logic type recursion | **Not reached by inspected workflow.** App uses prepared Punkt sentence splitting, not this named corpus/stemmer/grammar/parser/native-tool API. No user-facing arbitrary NLTK API endpoint. Reassess if language features expand. | 3.10.4 |
| [CVE-2026-129225](https://github.com/advisories/GHSA-xfcv-m889-fmqg) — DependencyGraph recursion | **Not reached by inspected workflow.** App uses prepared Punkt sentence splitting, not this named corpus/stemmer/grammar/parser/native-tool API. No user-facing arbitrary NLTK API endpoint. Reassess if language features expand. | 3.10.4 |
| [CVE-2026-129229](https://github.com/advisories/GHSA-32p6-cwhc-8r78) — TokenSearcher caller regex | **Not reached by inspected workflow.** App uses prepared Punkt sentence splitting, not this named corpus/stemmer/grammar/parser/native-tool API. No user-facing arbitrary NLTK API endpoint. Reassess if language features expand. | 3.10.4 |
| [CVE-2026-129228](https://github.com/advisories/GHSA-f2h2-f4fc-p978) — Toolbox settings-tree recursion | **Not reached by inspected workflow.** App uses prepared Punkt sentence splitting, not this named corpus/stemmer/grammar/parser/native-tool API. No user-facing arbitrary NLTK API endpoint. Reassess if language features expand. | 3.10.4 |
| [CVE-2026-129233](https://github.com/advisories/GHSA-w674-vqhw-g3pg) — Corpus view metadata path checks | **Not reached by inspected workflow.** App uses prepared Punkt sentence splitting, not this named corpus/stemmer/grammar/parser/native-tool API. No user-facing arbitrary NLTK API endpoint. Reassess if language features expand. | 3.10.4 |
| [CVE-2026-128136](https://github.com/advisories/GHSA-c59x-vh6j-3w8v) — AllowlistUnpickler NumPy global resolution | **Path-specific / unsafe loader not reached in inspected Punkt branch.** Actual punkt_tab request takes switch_punkt and reads text parameters rather than generic allowlisted pickle. Other resources/custom loaders would need reassessment; do not treat arbitrary NLTK pickles as safe. | 3.10.4 |
| [CVE-2026-128137](https://github.com/advisories/GHSA-g58v-j9g9-5gfg) — CorpusReader absolute paths | **Not reached by inspected workflow.** App uses prepared Punkt sentence splitting, not this named corpus/stemmer/grammar/parser/native-tool API. No user-facing arbitrary NLTK API endpoint. Reassess if language features expand. | 3.10.4 |
| [CVE-2026-128135](https://github.com/advisories/GHSA-wr3g-j6qj-xpgh) — Downloader ZIP extraction boundary | **Conditional setup/download exposure.** Explicit punkt_tab preparation invokes downloader/index/extraction. Malicious index/archive, poisoned destination or inherited proxy is a prerequisite. New F10 guard stops the observed missing-data inference fallback; it does not secure the downloader itself. | 3.10.4 |

### opentelemetry-api 1.44.0

Code evidence: web_server.py request handling; telemetry.py process policy; pyannote/audio/telemetry/metrics.py.

| Advisory / affected feature | Application-specific assessment | Scanner-listed fix versions |
| --- | --- | --- |
| [CVE-2026-114603](https://github.com/advisories/GHSA-xcq7-p3pf-p88h) — TraceState.from_header | **Not reached by inspected inbound HTTP path.** GUI does not extract W3C trace context from untrusted request headers. Dependency telemetry is disabled (F01); parsing these headers is separate from an outbound exporter. No instrumented remote tracing API is exposed. | 1.45.1 |
| [CVE-2026-126360](https://github.com/advisories/GHSA-mf5v-w3w3-f6cg) — TraceContextTextMapPropagator.extract | **Not reached by inspected inbound HTTP path.** GUI does not extract W3C trace context from untrusted request headers. Dependency telemetry is disabled (F01); parsing these headers is separate from an outbound exporter. No instrumented remote tracing API is exposed. | 1.45.2 |

### pillow 12.3.0

Code evidence: src/ewp_transcripts/media/ffmpeg.py; exporters/; desktop/windows/DesktopWindow.cs; source search PIL/Image.open.

| Advisory / affected feature | Application-specific assessment | Scanner-listed fix versions |
| --- | --- | --- |
| [PYSEC-2026-4327](https://github.com/advisories/GHSA-4558-3h8r-v8xp) — Raw P;2L/P;4L unpacker bounds | **Not reached by inspected workflow.** No Python PIL image decode/save/render call in app, installer or build tools; GUI art is rendered by browser/WPF. Still a shipped transitive library, not a guarantee about future image features. | 13.0.0 |
| [PYSEC-2026-4328](https://github.com/advisories/GHSA-4rr5-89j8-mwwm) — TIFF error-path use-after-free | **Not reached by inspected workflow.** No Python PIL image decode/save/render call in app, installer or build tools; GUI art is rendered by browser/WPF. Still a shipped transitive library, not a guarantee about future image features. | 13.0.0 |
| [PYSEC-2026-4326](https://github.com/advisories/GHSA-27h8-gf7j-v5hc) — Empty-image rank filter storage | **Not reached by inspected workflow.** No Python PIL image decode/save/render call in app, installer or build tools; GUI art is rendered by browser/WPF. Still a shipped transitive library, not a guarantee about future image features. | 13.0.0 |
| [PYSEC-2026-4339](https://github.com/advisories/GHSA-v9pv-5gc8-w2m6) — Multi-frame storage mode changes | **Not reached by inspected workflow.** No Python PIL image decode/save/render call in app, installer or build tools; GUI art is rendered by browser/WPF. Still a shipped transitive library, not a guarantee about future image features. | 13.0.0 |
| [PYSEC-2026-4340](https://github.com/advisories/GHSA-4rm8-3hmm-39fg) — PILfont signed text-width arithmetic | **Not reached by inspected workflow.** No Python PIL image decode/save/render call in app, installer or build tools; GUI art is rendered by browser/WPF. Still a shipped transitive library, not a guarantee about future image features. | 13.0.0 |
| [PYSEC-2026-4343](https://github.com/advisories/GHSA-9v9v-9qvf-h2hj) — WMF/EMF native dimensions | **Not reached by inspected workflow.** No Python PIL image decode/save/render call in app, installer or build tools; GUI art is rendered by browser/WPF. Still a shipped transitive library, not a guarantee about future image features. | 13.0.0 |
| [PYSEC-2026-4334](https://github.com/advisories/GHSA-pchr-8j38-3x4p) — TIFF palette encoder bounds | **Not reached by inspected workflow.** No Python PIL image decode/save/render call in app, installer or build tools; GUI art is rendered by browser/WPF. Still a shipped transitive library, not a guarantee about future image features. | 13.0.0 |
| [PYSEC-2026-4337](https://github.com/advisories/GHSA-p8hx-v2p6-rp84) — MPO/DCX frame-size checks | **Not reached by inspected workflow.** No Python PIL image decode/save/render call in app, installer or build tools; GUI art is rendered by browser/WPF. Still a shipped transitive library, not a guarantee about future image features. | 13.0.0 |
| [PYSEC-2026-4341](https://github.com/advisories/GHSA-3j72-p6qg-6xp7) — TarIO negative archive sizes | **Not reached by inspected workflow.** No Python PIL image decode/save/render call in app, installer or build tools; GUI art is rendered by browser/WPF. Still a shipped transitive library, not a guarantee about future image features. | 13.0.0 |
| [PYSEC-2026-4330](https://github.com/advisories/GHSA-5x8w-8jj5-q52h) — FlashPix JPEG tile output bounds | **Not reached by inspected workflow.** No Python PIL image decode/save/render call in app, installer or build tools; GUI art is rendered by browser/WPF. Still a shipped transitive library, not a guarantee about future image features. | 13.0.0 |
| [PYSEC-2026-4338](https://github.com/advisories/GHSA-g842-9rc4-69pw) — SPIDER frame-size checks | **Not reached by inspected workflow.** No Python PIL image decode/save/render call in app, installer or build tools; GUI art is rendered by browser/WPF. Still a shipped transitive library, not a guarantee about future image features. | 13.0.0 |
| [PYSEC-2026-4335](https://github.com/advisories/GHSA-xgh8-jp6q-p5x8) — XBM header regex | **Not reached by inspected workflow.** No Python PIL image decode/save/render call in app, installer or build tools; GUI art is rendered by browser/WPF. Still a shipped transitive library, not a guarantee about future image features. | 13.0.0 |
| [PYSEC-2026-4336](https://github.com/advisories/GHSA-654x-cwwv-5j9c) — Arrow image-row alignment | **Not reached by inspected workflow.** No Python PIL image decode/save/render call in app, installer or build tools; GUI art is rendered by browser/WPF. Still a shipped transitive library, not a guarantee about future image features. | 13.0.0 |
| [PYSEC-2026-4331](https://github.com/advisories/GHSA-7mwm-ghpf-9vrm) — Affine-scaling allocation cleanup | **Not reached by inspected workflow.** No Python PIL image decode/save/render call in app, installer or build tools; GUI art is rendered by browser/WPF. Still a shipped transitive library, not a guarantee about future image features. | 13.0.0 |
| [PYSEC-2026-4332](https://github.com/advisories/GHSA-8g5g-8vmr-9782) — JPEG draft decode width | **Not reached by inspected workflow.** No Python PIL image decode/save/render call in app, installer or build tools; GUI art is rendered by browser/WPF. Still a shipped transitive library, not a guarantee about future image features. | 13.0.0 |
| [PYSEC-2026-4329](https://github.com/advisories/GHSA-58r4-6rv3-gfh8) — ImageMorph empty-width input | **Not reached by inspected workflow.** No Python PIL image decode/save/render call in app, installer or build tools; GUI art is rendered by browser/WPF. Still a shipped transitive library, not a guarantee about future image features. | 13.0.0 |
| [PYSEC-2026-4333](https://github.com/advisories/GHSA-cp9v-662q-vvx9) — Image.merge first-band validation | **Not reached by inspected workflow.** No Python PIL image decode/save/render call in app, installer or build tools; GUI art is rendered by browser/WPF. Still a shipped transitive library, not a guarantee about future image features. | 13.0.0 |
| [PYSEC-2026-4342](https://github.com/advisories/GHSA-g4qv-2jxx-769h) — Nested EXIF header copying | **Not reached by inspected workflow.** No Python PIL image decode/save/render call in app, installer or build tools; GUI art is rendered by browser/WPF. Still a shipped transitive library, not a guarantee about future image features. | 13.0.0 |
| [PYSEC-2026-4363](https://github.com/advisories/GHSA-xvh5-g6gv-559v) — TIFF encoder tag argument types | **Not reached by inspected workflow.** No Python PIL image decode/save/render call in app, installer or build tools; GUI art is rendered by browser/WPF. Still a shipped transitive library, not a guarantee about future image features. | 13.0.0 |
| [CVE-2026-112895](https://github.com/advisories/GHSA-p4wg-p73j-c528) — PDF append page-tree recursion | **Not reached by inspected workflow.** No Python PIL image decode/save/render call in app, installer or build tools; GUI art is rendered by browser/WPF. Still a shipped transitive library, not a guarantee about future image features. | 13.0.0 |
| [CVE-2026-112400](https://github.com/advisories/GHSA-65qm-jvmh-6pqg) — GIF rejected frame-size reuse | **Not reached by inspected workflow.** No Python PIL image decode/save/render call in app, installer or build tools; GUI art is rendered by browser/WPF. Still a shipped transitive library, not a guarantee about future image features. | 13.0.0 |
| [CVE-2026-112897](https://github.com/advisories/GHSA-q45j-58j2-45rg) — TIFF truncated-strip memory disclosure | **Not reached by inspected workflow.** No Python PIL image decode/save/render call in app, installer or build tools; GUI art is rendered by browser/WPF. Still a shipped transitive library, not a guarantee about future image features. | 13.0.0 |
| [CVE-2026-112395](https://github.com/advisories/GHSA-462x-pgg6-55fp) — Tiled TIFF decode rows | **Not reached by inspected workflow.** No Python PIL image decode/save/render call in app, installer or build tools; GUI art is rendered by browser/WPF. Still a shipped transitive library, not a guarantee about future image features. | 13.0.0 |
| [CVE-2026-112404](https://github.com/advisories/GHSA-c6hw-5grf-ff96) — TIFF tile/RGBA output bounds | **Not reached by inspected workflow.** No Python PIL image decode/save/render call in app, installer or build tools; GUI art is rendered by browser/WPF. Still a shipped transitive library, not a guarantee about future image features. | 13.0.0 |
| [CVE-2026-112899](https://github.com/advisories/GHSA-vx6w-vv9f-6gvg) — EPS Ghostscript render size | **Not reached by inspected workflow.** No Python PIL image decode/save/render call in app, installer or build tools; GUI art is rendered by browser/WPF. Still a shipped transitive library, not a guarantee about future image features. | 13.0.0 |
| [CVE-2026-112900](https://github.com/advisories/GHSA-w889-685w-c8fh) — EPS Ghostscript filename options | **Not reached by inspected workflow.** No Python PIL image decode/save/render call in app, installer or build tools; GUI art is rendered by browser/WPF. Still a shipped transitive library, not a guarantee about future image features. | 13.0.0 |
| [CVE-2026-112893](https://github.com/advisories/GHSA-j4m9-6w36-pw47) — FreeType stroke cleanup | **Not reached by inspected workflow.** No Python PIL image decode/save/render call in app, installer or build tools; GUI art is rendered by browser/WPF. Still a shipped transitive library, not a guarantee about future image features. | 13.0.0 |
| [CVE-2026-112891](https://github.com/advisories/GHSA-fc9g-5qg7-mf45) — GIF save comment concatenation | **Not reached by inspected workflow.** No Python PIL image decode/save/render call in app, installer or build tools; GUI art is rendered by browser/WPF. Still a shipped transitive library, not a guarantee about future image features. | 13.0.0 |
| [CVE-2026-112390](https://github.com/advisories/GHSA-22hg-r758-rrw9) — MIC frame-count cycles | **Not reached by inspected workflow.** No Python PIL image decode/save/render call in app, installer or build tools; GUI art is rendered by browser/WPF. Still a shipped transitive library, not a guarantee about future image features. | 13.0.0 |
| [CVE-2026-112401](https://github.com/advisories/GHSA-74r2-7ff9-mjj2) — GIF read comment concatenation | **Not reached by inspected workflow.** No Python PIL image decode/save/render call in app, installer or build tools; GUI art is rendered by browser/WPF. Still a shipped transitive library, not a guarantee about future image features. | 13.0.0 |
| [CVE-2026-112391](https://github.com/advisories/GHSA-254f-3936-288h) — PDF append object recursion | **Not reached by inspected workflow.** No Python PIL image decode/save/render call in app, installer or build tools; GUI art is rendered by browser/WPF. Still a shipped transitive library, not a guarantee about future image features. | 13.0.0 |
| [CVE-2026-112894](https://github.com/advisories/GHSA-jg86-v3jv-hrpm) — PDF save_all object ID complexity | **Not reached by inspected workflow.** No Python PIL image decode/save/render call in app, installer or build tools; GUI art is rendered by browser/WPF. Still a shipped transitive library, not a guarantee about future image features. | 13.0.0 |
| [CVE-2026-112406](https://github.com/advisories/GHSA-f2g6-542v-9j58) — PDF page-parent cycles | **Not reached by inspected workflow.** No Python PIL image decode/save/render call in app, installer or build tools; GUI art is rendered by browser/WPF. Still a shipped transitive library, not a guarantee about future image features. | 13.0.0 |
| [CVE-2026-112399](https://github.com/advisories/GHSA-5xm2-6676-qcp9) — APNG disposal allocation | **Not reached by inspected workflow.** No Python PIL image decode/save/render call in app, installer or build tools; GUI art is rendered by browser/WPF. Still a shipped transitive library, not a guarantee about future image features. | 13.0.0 |
| [CVE-2026-112892](https://github.com/advisories/GHSA-gg2r-wvfm-q9rx) — MSP RLE expansion | **Not reached by inspected workflow.** No Python PIL image decode/save/render call in app, installer or build tools; GUI art is rendered by browser/WPF. Still a shipped transitive library, not a guarantee about future image features. | 13.0.0 |
| [CVE-2026-112393](https://github.com/advisories/GHSA-332p-7hrc-92wf) — TIFF in-memory encoder buffer | **Not reached by inspected workflow.** No Python PIL image decode/save/render call in app, installer or build tools; GUI art is rendered by browser/WPF. Still a shipped transitive library, not a guarantee about future image features. | 13.0.0 |
| [CVE-2026-96638](https://github.com/advisories/GHSA-24rc-8hj2-v98c) — BMP RLE expansion | **Not reached by inspected workflow.** No Python PIL image decode/save/render call in app, installer or build tools; GUI art is rendered by browser/WPF. Still a shipped transitive library, not a guarantee about future image features. | 13.0.0 |
| [CVE-2026-96640](https://github.com/advisories/GHSA-mrfp-p49p-3hf2) — PDF append page-tree complexity | **Not reached by inspected workflow.** No Python PIL image decode/save/render call in app, installer or build tools; GUI art is rendered by browser/WPF. Still a shipped transitive library, not a guarantee about future image features. | 13.0.0 |
| [CVE-2026-96778](https://github.com/advisories/GHSA-g7cr-3p24-7wf7) — JPEG comment output bounds | **Not reached by inspected workflow.** No Python PIL image decode/save/render call in app, installer or build tools; GUI art is rendered by browser/WPF. Still a shipped transitive library, not a guarantee about future image features. | 13.0.0 |
| [GHSA-78g4-xqwv-q3g8](https://github.com/advisories/GHSA-78g4-xqwv-q3g8) — Bundled OpenJPEG heap write | **Not reached by inspected workflow.** No Python PIL image decode/save/render call in app, installer or build tools; GUI art is rendered by browser/WPF. Still a shipped transitive library, not a guarantee about future image features. | 13.0.0 |
| [CVE-2026-128067](https://github.com/advisories/GHSA-xcvg-w56q-r89m) — TIFF encoder dimension-tag mismatch | **Not reached by inspected workflow.** No Python PIL image decode/save/render call in app, installer or build tools; GUI art is rendered by browser/WPF. Still a shipped transitive library, not a guarantee about future image features. | 13.0.0 |
| [CVE-2026-128066](https://github.com/advisories/GHSA-wqgw-9xfh-qf2g) — TIFF/EXIF overlapping-tag memory use | **Not reached by inspected workflow.** No Python PIL image decode/save/render call in app, installer or build tools; GUI art is rendered by browser/WPF. Still a shipped transitive library, not a guarantee about future image features. | 13.0.0 |

### pytorch-lightning 2.6.5

Code evidence: pyannote/audio/core/model.py:603,621; lightning/pytorch/core/saving.py:157; engines/pyannote.py:Pipeline.from_pretrained.

| Advisory / affected feature | Application-specific assessment | Scanner-listed fix versions |
| --- | --- | --- |
| [PYSEC-2026-3967](https://github.com/advisories/GHSA-qqmf-gpg7-g8gw) — Checkpoint _load_state / _instantiator execution | **Conditional production model-loading path VERIFIED.** pyannote Model.from_pretrained calls pl_load(weights_only=False) and Klass.load_from_checkpoint. A malicious or replaced checkpoint can reach the loader. Pinned trusted snapshots constrain origin; arbitrary checkpoints are not supported or safe. Patch advisory does not make unrestricted pickle safe. | 2.6.6 |

### setuptools 83.0.0

Code evidence: pyproject.toml build-system; installer/manager.py uv sync --locked; scripts/setup-windows.ps1.

| Advisory / affected feature | Application-specific assessment | Scanner-listed fix versions |
| --- | --- | --- |
| [GHSA-xmj3-9gf7-h52w](https://github.com/advisories/GHSA-xmj3-9gf7-h52w) — Legacy wheel namespace_packages.txt path handling | **Not reached by inspected installation mechanism.** Managed installs use uv sync --locked; source uses hatchling. No setup.py/easy_install legacy wheel.install_as_egg call is exposed. Malicious wheels remain a separate supply-chain threat, not eliminated by this assessment. | 84.1.0 |

### torch 2.8.0

Code evidence: engines/pyannote.py; pyannote/audio/core/model.py:603; whisperx/alignment.py local Wav2Vec model loading.

| Advisory / affected feature | Application-specific assessment | Scanner-listed fix versions |
| --- | --- | --- |
| [PYSEC-2025-206](https://www.cve.org/CVERecord?id=CVE-2025-55554) — nan_to_num integer conversion | **Not directly exposed; transitive tensor use uncertain.** No direct app call to this named tensor API. Numeric/audio tensors reach third-party ML, so full kernel reachability is not proven absent. Not a remote arbitrary-tensor service. GPU/runtime patch qualification is still needed. | 2.9.0 |
| [PYSEC-2025-204](https://www.cve.org/CVERecord?id=CVE-2025-55552) — rot90 / randn_like interaction | **Not directly exposed; transitive tensor use uncertain.** No direct app call to this named tensor API. Numeric/audio tensors reach third-party ML, so full kernel reachability is not proven absent. Not a remote arbitrary-tensor service. GPU/runtime patch qualification is still needed. | 2.9.0 |
| [PYSEC-2026-139](https://www.cve.org/CVERecord?id=CVE-2026-4538) — PT2 archive loading | **Not reached / affected-version ambiguity.** Advisory description names Torch 2.10.0 and PT2 loader; our wheel is 2.8.0+cu128 and does not expose PT2 import. Scan range alone is insufficient; confirm affected-range metadata before declaring this pin affected. | No fixed version supplied by this scan |
| [PYSEC-2025-203](https://www.cve.org/CVERecord?id=CVE-2025-55551) — linalg.lu slicing | **Not directly exposed; transitive tensor use uncertain.** No direct app call to this named tensor API. Numeric/audio tensors reach third-party ML, so full kernel reachability is not proven absent. Not a remote arbitrary-tensor service. GPU/runtime patch qualification is still needed. | 2.9.0 |
| [PYSEC-2025-193](https://github.com/advisories/GHSA-vgrw-7cvw-pwgx) — unpack_sequence | **Not directly exposed; transitive tensor use uncertain.** No direct app call to this named tensor API. Numeric/audio tensors reach third-party ML, so full kernel reachability is not proven absent. Not a remote arbitrary-tensor service. GPU/runtime patch qualification is still needed. | 2.9.1 |
| [PYSEC-2025-194](https://github.com/advisories/GHSA-rrmf-rvhw-rf47) — jit.script | **Not directly exposed; transitive tensor use uncertain.** No direct app call to this named tensor API. Numeric/audio tensors reach third-party ML, so full kernel reachability is not proven absent. Not a remote arbitrary-tensor service. GPU/runtime patch qualification is still needed. | 2.13.0 |
| [PYSEC-2025-195](https://github.com/advisories/GHSA-qfhq-4f3w-5fph) — lstm_cell | **Not directly exposed; transitive tensor use uncertain.** No direct app call to this named tensor API. Numeric/audio tensors reach third-party ML, so full kernel reachability is not proven absent. Not a remote arbitrary-tensor service. GPU/runtime patch qualification is still needed. | 2.10.0 |
| [PYSEC-2026-2286](https://github.com/advisories/GHSA-63cw-57p8-fm3p) — weights_only unpickler memory corruption | **Conditional checkpoint exposure; exact variant needs confirmation.** Production ML loads checkpoints. Some inspected pyannote loads explicitly use weights_only=False, already a broader trusted-code boundary; alignment may use the weights-only branch. Malicious weights required. Review vendor fix and full Torch/torchaudio/codec/CUDA compatibility together. | 2.10.0 |
| [PYSEC-2026-1856](https://github.com/advisories/GHSA-63cw-57p8-fm3p) — weights_only unpickler opcode/storage checks | **Conditional checkpoint exposure; exact variant needs confirmation.** Production ML loads checkpoints. Some inspected pyannote loads explicitly use weights_only=False, already a broader trusted-code boundary; alignment may use the weights-only branch. Malicious weights required. Review vendor fix and full Torch/torchaudio/codec/CUDA compatibility together. | 2.10.0 |

### transformers 4.57.6

Code evidence: engines/whisperx.py:load_align_model local snapshot/model_cache_only; whisperx/alignment.py Wav2Vec2ForCTC.

| Advisory / affected feature | Application-specific assessment | Scanner-listed fix versions |
| --- | --- | --- |
| [PYSEC-2025-217](https://www.cve.org/CVERecord?id=CVE-2025-14929) — X-CLIP checkpoint conversion | **Not reached by inspected alignment workflow.** EwP uses local Wav2Vec2 alignment; it does not train/resume Trainer, load a local causal LLM/LightGlue/X-CLIP, save chat templates or call custom_generate. Some advisory version ranges also need verification. No universal claim that Transformers is safe. | No fixed version supplied by this scan |
| [PYSEC-2026-2288](https://github.com/advisories/GHSA-69w3-r845-3855) — Trainer RNG checkpoint restore | **Not reached by inspected alignment workflow.** EwP uses local Wav2Vec2 alignment; it does not train/resume Trainer, load a local causal LLM/LightGlue/X-CLIP, save chat templates or call custom_generate. Some advisory version ranges also need verification. No universal claim that Transformers is safe. The advisory also requires Torch below 2.6; our pin is 2.8.0. | 5.0.0 |
| [PYSEC-2026-2289](https://github.com/advisories/GHSA-29pf-2h5f-8g72) — AutoModelForCausalLM attention implementation | **Not reached by inspected alignment workflow.** EwP uses local Wav2Vec2 alignment; it does not train/resume Trainer, load a local causal LLM/LightGlue/X-CLIP, save chat templates or call custom_generate. Some advisory version ranges also need verification. No universal claim that Transformers is safe. | 5.3.0 |
| [PYSEC-2026-2290](https://github.com/advisories/GHSA-fgcw-684q-jj6r) — LightGlue trust_remote_code | **Not reached by inspected alignment workflow.** EwP uses local Wav2Vec2 alignment; it does not train/resume Trainer, load a local causal LLM/LightGlue/X-CLIP, save chat templates or call custom_generate. Some advisory version ranges also need verification. No universal claim that Transformers is safe. | 5.5.0 |
| [PYSEC-2026-3929](https://github.com/advisories/GHSA-xrqw-3rrv-vx5w) — Tokenizer/processor save_pretrained chat_template paths | **Not reached by inspected alignment workflow.** EwP uses local Wav2Vec2 alignment; it does not train/resume Trainer, load a local causal LLM/LightGlue/X-CLIP, save chat templates or call custom_generate. Some advisory version ranges also need verification. No universal claim that Transformers is safe. | 5.10.0 |
| [PYSEC-2026-4174](https://github.com/advisories/GHSA-x9r9-c232-4q39) — load_custom_generate pre-consent download | **Not reached by inspected alignment workflow.** EwP uses local Wav2Vec2 alignment; it does not train/resume Trainer, load a local causal LLM/LightGlue/X-CLIP, save chat templates or call custom_generate. Some advisory version ranges also need verification. No universal claim that Transformers is safe. | No fixed version supplied by this scan |

### urllib3 2.7.0

Code evidence: scripts/setup-models.py:snapshot_download; uv.lock requests/urllib3; provider_http.py.

| Advisory / affected feature | Application-specific assessment | Scanner-listed fix versions |
| --- | --- | --- |
| [PYSEC-2026-4177](https://github.com/advisories/GHSA-vxq7-64xx-v4gw) — Chunked-response size-line buffering | **Conditional setup/download HTTP exposure.** Hub requests/downloads may use requests/urllib3. Malicious upstream/response or nondefault proxy TLS configuration supplies the premise. New provider response caps use stdlib urllib, not this different urllib3 package, so they do not fix it. | 2.8.0 |
| [PYSEC-2026-4176](https://github.com/advisories/GHSA-gh4c-6fx4-qh6g) — Compressed chunk streaming loop | **Conditional setup/download HTTP exposure.** Hub requests/downloads may use requests/urllib3. Malicious upstream/response or nondefault proxy TLS configuration supplies the premise. New provider response caps use stdlib urllib, not this different urllib3 package, so they do not fix it. | 2.8.0 |
| [PYSEC-2026-4175](https://github.com/advisories/GHSA-8988-9cw3-xx77) — HTTPS proxy versus origin TLS settings | **Conditional setup/download HTTP exposure.** Hub requests/downloads may use requests/urllib3. Malicious upstream/response or nondefault proxy TLS configuration supplies the premise. New provider response caps use stdlib urllib, not this different urllib3 package, so they do not fix it. | 2.8.0 |
