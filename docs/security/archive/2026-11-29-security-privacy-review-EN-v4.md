# Internal cybersecurity and privacy review — EN v4

**Date:** 2026-11-29 UTC. **Status:** intermediate maintainer review after the first Windows
workstation results; NOT final or owner-approved. This is our own project review, not an independent
auditor's assessment. Framework applicability/mapping is separate later work.

**Reviewed correction source:** `008abd0d537e22aba4296bf04a607d0984eee491`, internal candidate0.26.4.
The owner tested0.26.3 (`4815b6dc50525ce54b575a13c4b3b774f4789a88`), upgrading from0.26.1 and then
installing clean. The accepted0.26.2 delivery and all earlier deliveries/reports remain immutable.
The0.26.3 candidate is **not accepted**: its GUI initialization and installer self-test failed.

This report receives its own LOCAL commit in `docs/security/archive/`. NO PUSH/Actions/public release.
Only after the owner accepts the EN review: corresponding PL report and updated EN/PL privacy policy;
attestations and other public-release preparation follow. The privacy policy remains a draft.

## 1. Outcome and actual qualification

The returned Windows results qualify actual managed Python/native dependencies, synthetic local-model
execution and a synthetic OS credential-store roundtrip on the owner's RTX3090. They also expose a
functional GUI regression that VM syntax/Python/native compilation checks missed. A passing model
probe is not a passing application. Fixes in0.26.4 restore browser startup and save-close readiness,
isolate installer test fixtures from actual installed-program discovery, expose terminal PASS/FAIL,
and bound old-runtime retention/count shared file bytes correctly.

**Still pending:** executing0.26.4 on Windows, repeating the short installer self-test, actual native
GUI/closing/Settings verification, real-speech local processing, a real disconnected workflow and
observed network traffic. The returned sampler ran for **0 seconds** and saw **0 processes**; its
empty connections list provides **no egress evidence**. No paid provider operation was performed.

Assessed ML-family residual risks belong to the same third-party software/vendor trust boundary,
as the owner decided. We checked what is reasonably available to us; neither package versions,
pinned hashes nor successful tests guarantee that third-party software behaves as its vendor claims.
No separate ML-specific acceptance gate is introduced. Report/privacy acceptance remains with the
owner after Windows review/tests.

## 2. Scope and history of the reviews

| Review | Scope and evidence | Outcome / limits |
|---|---|---|
| [V1](2026-11-28-security-privacy-review-EN-v1.md), commit673dc25 | First application/native/browser/CLI/installer/VM data-flow and storage/secret review; synthetic probes and initial dependency lookup | F01–F09;1261 local tests.165 raw advisory records were later consolidated to145 package/primary-ID entries, not145 proven exploits. |
| [V2](2026-11-28-security-privacy-review-EN-v2.md), commit94c3c0c | Authorized telemetry/HTTP/rendering/storage/provider hardening, per-advisory applicability, workstation scenarios |1298 local tests; F10 identifies implicit tokenizer download. No actual Windows/GPU/egress execution. |
| [V3](2026-11-28-security-privacy-review-EN-v3.md), commitbd7e7d0 | Whole graph, coordinated support-library fixes, offline imports/decode, explicit language preparation and synthetic-model orchestration |1315 tests; stable ML/model family retained; Windows/GPU still pending at that time. Full per-ID comparison preserved in Appendix A below. |
| [Native working inventory](2026-11-28-native-component-inventory-EN.md), commit4815b6d | CPython/FFmpeg/.NET/WebView2/CUDA/AMD application relevance, supported browser controls, local0.26.3 packet |1322 local tests on each Python3.12.13/3.12.16;19 integration. Native cross-compilation and configuration, not Windows execution or universal binary safety. |
| This V4 | Read owner-returned Windows0.26.3 reports, correlate functional failures with source, reproduce complete browser startup; fix/test/build0.26.4 |1324 local tests,19 integration, complete served-JS/browser checks. Owner Windows0.26.3 synthetic tests pass but GUI/self-test fail. Corrected native Windows execution remains pending. |

Raw uploaded reports stay private outside Git. The reviewed content-free checkpoint records their
hashes and summaries, not recordings, transcript text, real credentials, SID/user names or browser
profiles. The review does not retrieve real API keys or inspect private recordings. Earlier VM access
observations and owner deployment statements keep their original scope; no new credential/service
inspection or permission expansion was performed in this follow-up.

## 3. Architecture and trust boundaries

```mermaid
flowchart TD
    U[Single user on trusted Windows machine] --> I[Explicit online installer / maintenance]
    I --> R[Pinned runtime / models / prepared language data]
    I --> S[Sequential synthetic offline model checks]
    U --> N[Native WPF / WebView2 shell]
    U --> B[Loopback browser or CLI]
    N --> A[Shared application / Python core]
    B --> A
    R --> A
    A --> L[Local ASR / alignment / diarization]
    A --> C[Explicitly consented cloud operations]
    C --> O[OpenRouter / selected downstream services]
    A --> D[User-selected local results / saved state]
    A --> K[Per-OS-user credential store]
    L --> T[Third-party Python / native libraries / models / drivers]
    N --> W[Evergreen runtime / Windows diagnostic and update services]
```

The GUI regression occurred in the renderer initialization, after the backend served the page. It
was not evidence that GPU/model initialization had failed or that no backend process existed. The
renderer could not finish loading navigation, version/API status, autosave and the lifecycle bridge;
the native host correctly refused an unverified save-close instead of silently discarding work.

The physical single-user machine remains the selected deployment boundary. OS-user credential
stores are used; no new app multi-account/authentication product is introduced. Local files are not
an encrypted vault, and this app does not defend an already compromised OS from resident malware.
Third-party code/models and externally governed services remain boundaries, not guarantees.

## 4. First findings carried forward: before, changes and present evidence

| ID / category | First finding and authorized changes | V4 evidence and remaining limits |
|---|---|---|
| F01 — privacy | Known pyannote telemetry defaulted on. Supported opt-outs now apply before imports/setup children; Settings/CLI and queue/job checks repair unexpected activation and record warnings. | Windows host status reports crash uploads/reputation requests disabled; Python synthetic checks ran. Actual Settings interaction/real-speech traffic remains unverified because GUI failed; configuration is not network proof. Unknown native telemetry, earlier traffic and OS-required diagnostics are not ruled out. |
| F02 — security/privacy | Some urllib calls could follow redirects with Authorization. Shared adapters refuse redirects, bypass inherited proxy for loopback and preserve explicit normal calls. | Synthetic and real loopback redirect/normal-response regressions pass. No real credential or provider probe. Explicit remote endpoints still carry user-authorized trust/transport risks. |
| F03 — security/UI | Candidate basename was interpolated into innerHTML. Static structure plus textContent preserves literal data. | Actual Chromium now renders a hostile synthetic `<img ...>` basename as text, with no injected image; CSP remains restrictive. This is a tested label path, not an exhaustive DOM audit. |
| F04 — availability/security | Some provider response reads lacked caps. Text replies are bounded16MiB; catalog/readiness replies1MiB, including no Content-Length. | Existing exact-limit/oversize and ordinary-response tests pass. Socket timeouts are not a demonstrated strict total wall-clock limit against every slow peer; external components have distinct paths. |
| F05 — privacy/storage | Broad inherited defaults/verbose IDs and retained copies increased exposure. Owned state/private atomic writes and minimized worker identifiers were added, without removing required workflow data. | Windows outputs/work-state ACL snapshots show protected inheritance and no broad-account allow grants; synthetic credential-store write/read/delete passes. Runtime-lock ACL inheritance remains enabled with no broad grant observed; an optional protected-install-state path was absent. These snapshots are not all-profile/OS isolation tests. Plaintext media/text, crash dumps, temporary failure retention and user-chosen sharing remain explicit. |
| F06 — deployment | Loopback CSRF/origin checks do not provide per-OS-user API authentication. | Owner-selected single-user physical-machine tradeoff retained. Do not expose/forward the GUI port or present this as an untrusted multi-user service. No generic new authentication feature. |
| F07 — providers | Data-collection policy/routing were not explicit enough. Owner chose deny-only, variable-provider ASR with warning, explicit model-bound text provider/no fallback and provenance/consent binding. | Backend request/binding/consent tests pass. V4 fixes the broken route UI; complete browser tests cover actual selection, model invalidation and workspace restoration with synthetic metadata. No production routing/retention proof. ASR provider may vary; provider declarations and region/variant tags remain external limits; ZDR is not required. |
| F08 — third-party/supply chain | Raw alerts needed actual application reachability and coordinated compatibility analysis. | All original per-ID entries/remediation are retained in Appendix A. Native inventory supplements Python advisories. Stable ML family retained; Windows synthetic GPU run is new evidence, not a blanket vendor guarantee. No fresh advisory-database query or full binary scan is claimed in V4. |
| F09 — development operations | Different Git/connector/VM identities and permissions carry different compromise/credential risks. | V1/V2 observations and owner-only one-project Hyper-V/SSH deployment statement retained. Git SSH Deploy Key observations do not independently verify every account-side PAT/App/connector grant, retention or backup. No secrets inspected/rotated or new service access added. |
| F10 — offline/privacy/workflow | Missing language data could reach WhisperX nltk.download. Validate before backend import; explicitly prepare known PL/EN data during installation/maintenance; smoke-test available models in isolated workers. | Actual Windows setup prepared language resources, and synthetic ASR/PL+EN alignment/diarization checks pass without an HF token after setup. Real speech/disconnected processing remains pending. Missing resources must fail with repair guidance instead of implicit runtime downloads. |

## 5. Native remediation and concrete Windows results

The native working annex preserves upstream sources, exact versions and application relevance. It
remains dated evidence, not a claim that every future advisory has been covered. Compared with the
first review: Windows FFmpeg7.1.1 was replaced by digest-pinned7.1.5 shared binaries/license; all
media probe/preparation inputs permit only file/pipe. Exact managed Python3.12.16 is selected without
new global aliases/registry registration. .NET10.0.15 is self-contained and requires future rebuilds
for runtime fixes. WebView2 supported custom-crash/reputation controls apply only to the embedded
view, not all Windows diagnostics or external browsers; Evergreen updates are intentionally retained.

| Owner-returned test on0.26.3 | Observed result | What this establishes |
|---|---|---|
| Packet hashes / actual Windows PowerShell5.1 script parsing | PASS | Delivered checksums and script grammar, not all runtime branches. |
| Installer `--self-test` | **FAIL**, `host result permits next`, exit2 | No full wizard-self-test acceptance. Existing installation discovery contaminated an otherwise synthetic fixture. The terminal failed to show this conspicuously; both are corrected for retest. |
| Update0.26.1→0.26.3 and clean setup | Setup/automatic diagnostics completed; owner reports GUI failed in both | Reinstalling did not fix the renderer defect. Successful installer completion does not qualify interactive GUI behavior. |
| CPython/native identity | Python3.12.16/OpenSSL3.5.9, all11 FFmpeg/license hashes match | Actual installed runtime identity, not universal native-code safety. |
| Synthetic local media | WAV decode PASS; nested HTTP denied PASS | Specific generated media and protocol boundary execute on Windows. |
| RTX3090 / CUDA / speech libraries | Runtime and CUDA availability PASS | Actual GPU compatibility for this reference configuration; no lower-VRAM/AMD claim. |
| Synthetic model workflow | ASR, Polish alignment, English alignment, diarization PASS | Installed model/checkpoint load and smoke paths work. Silence need not exercise every speech decoder/embedding branch or long-recording memory load. |
| Synthetic credential store | Create/read/delete roundtrip PASS | Selected Windows secure backend works with a random test entry. No real key was retrieved/exported; OS encryption implementation was not independently audited. |
| WebView2 host report | Runtime158.0.4370.45; custom crash/reputation flags disabled | Supported host configuration was applied. Interactive recheck/repair and traffic were not verified on that broken page. Required OS diagnostics/updater traffic remain external. |
| Privacy sampler | ObserveSeconds0, processesSeen0, empty connections | **Not performed.** No inference of zero egress, not a packet capture or firewall test. |
| Real recording/disconnected workflow/export/recovery/closing | Blocked by GUI; not completed | Pending corrected candidate and owner results; the smoke PASS cannot stand in for these. |

PyAV's Windows library families are separately recorded (avutil60/avcodec62/avformat62), not the
external FFmpeg7.1.5 libraries. CUDA/cuDNN DLL version metadata is retained privately and summarized
in the checkpoint. Versions alone are not an applicability/exploit verdict. AMD remains experimental
and physically untested; no new hardware campaign is proposed.

## 6. New functional and validation findings, separate from privacy defects

| ID / category | Cause and evidence | Change / residual test |
|---|---|---|
| W01 — functional availability | Actual Chromium reproduced `Cannot read properties of null (reading 'after')`, no navigation, Loading footer. Model input labels were siblings, not ancestors; translation route initialization also ran before its provider existed. | Insert after actual input; create translation routing after provider construction. Preserve model/preset invalidation, account for select input-before-change ordering. Full browser workflow/autorecovery/save-close bridge passes. Actual WPF/Windows closing remains pending. No observed data exfiltration is attributed to this bug. |
| W02 — validation reliability | Self-test used production installation discovery, so the owner's existing registration blocked synthetic Install navigation. Terminal only printed ZIP location despite exit failure. | Stub discovery for the fixture and avoid returning to real discovery between fixture groups. Explicit terminal PASS/FAIL plus overall result. Cross-build succeeds; actual Windows self-test retest is still required. |
| W03 — storage/resource usage and reporting | Removal log lists seven historical runtime directories. Policy kept one full environment per version indefinitely; size calculation counted each hardlink name and registered size before cleanup. | Keep active plus ONE genuine previous version. Same-version repair retains the older pointer. Prune only owned old application files/wizards; preserve unknown user files and shared models. Deduplicate file identities for size; omit outputs/work-state; refresh registry estimate after pruning. Synthetic repeated updates/repair/rollback/unknown-file/hardlink regressions pass; actual Windows size/cleanup still needs observation. |

The owner's64GB folder and73GB Apps estimate are observed logical/user-reported sizes, **not a
forensic measurement of unique allocated disk blocks**. Shared hardlinks can make directory totals
look much larger. The new estimate still includes retained rollback, caches and selected model
bytes; compression, filesystem allocation, external/shared model ownership and preserved unknown
files make it an estimate. Shared package/model caches are not indiscriminately erased. A fresh16GB
installation and a two-runtime installation need not have equal size.

## 7. Explicit compromises and why they are retained

- **Longer setup versus offline readiness:** prepare known language/tokenizer files explicitly online,
  then run sequential synthetic model checks. This lengthens installation/maintenance but increases
  the chance of complete offline operation later. It moves known downloads out of normal processing;
  it does not prove every vendor path. The owner explicitly requested this tradeoff in the report.
- **One rollback versus disk use:** retain one genuine older version, including through repair, rather
  than every historical multi-GB environment. Rollback choices are narrower; user work/models are
  preserved and publication remains atomic. Older unknown user-added files can legitimately remain.
- **Stable compatible ML family versus new versions:** preserve assessed coordinated pins/model
  snapshots and working workflow; apply supported opt-outs, cache-only adapters and targeted fixes.
  Known conditional checkpoint/native/download risks and limits are explicit. Package migration is
  not hidden inside a security patch or treated as proof of safety. This is the general third-party
  boundary, not a separate ML exception or new acceptance gate.
- **Telemetry configuration versus complete traffic proof:** supported known opt-outs are default-off
  with rechecks; OS-required diagnostics, Evergreen updates and unknown vendor/native behavior cannot
  all be controlled by this app. No network conclusion is drawn from the0-second Windows run.
- **Private state versus local functionality:** results/review drafts/media needed for recovery are
  retained locally, often as plaintext under private defaults. This protects against unnecessary
  disclosure, not malware with the user's privileges, administrator access or every external backup.
- **Cloud functionality versus external control:** keep ASR despite variable provider routing; require
  data_collection=deny but not mandatory ZDR, and explicit no-fallback text routing. Declarations do
  not prove actual provider retention/use. No silent weaker-policy fallback is introduced.
- **Early unsigned candidate:** local EXE is unsigned, as agreed; verified hashes identify delivered
  bytes but do not provide Authenticode identity/SmartScreen reputation. Attestations are later work
  after EN approval/PL/policy, not silently enabled by this report.

## 8. Local correction validation and what to do next

Local gate on correction source: **1324 passed,20 skipped,2 existing multiprocessing fork warnings**;
Ruff/format and mypy127 source files PASS. Separate integration: **19 passed,4 deselected**. New checks
exercise repeated updates/repair/rollback, preserved user files/wizards, hardlink/model-link counting
and size refresh after publication/pruning. Loopback/network-denial tests were rerun outside the
sandbox after its socket restrictions; stale editable metadata was rebuilt to0.26.4 before success.
The package/model graph and stable ML family are unchanged from0.26.3; there is no new GPU rerun here.

The real complete served-JavaScript regression covers10 case groups: navigation/version/autorecovery;
EN/PL × light/dark stage visibility/sidebar; both provider controls, model reset and saved route
restoration; hostile basename as literal text; native JS save-close readiness; reload without queue
execution. Metadata/provider replies are synthetic and browser external requests blocked; no page
errors or external browser requests occur. This JS bridge test is not native WPF/Win32 execution.
The same test is run against application files extracted from the final Windows ZIP, not only the
editable source. Final bundle SHA and every member digest are verified; AMD64 GUI PE headers and
native cross-compilation pass. Actual Windows0.26.4 execution remains pending.

**Candidate0.26.4 installer SHA256:**
`126b9a0cb1f6ad8552d2f4e5158027d645e4fd8ef9e9dad28424400a9b02a9d4`.
Source, test evidence and incoming digests: [checkpoint](../../checkpoints/2026-11-29-windows-security-feedback.md)
and its content-free evidence JSON. Prior artifact hashes are checked without modifying them.

Next owner step: short installer test, update existing0.26.3 to0.26.4 without uninstall/redownload,
check navigation/version/telemetry/normal save-close, then complete real-speech/egress/disconnected
scenarios only after GUI works. Do not repeat the heavy synthetic model smoke merely to re-prove an
unchanged stack. Return content-free result ZIP and setup report; no real keys/media/profile/dumps.
After results: inspect/fix and finalize the next EN review as warranted. Owner EN acceptance precedes
PL and updated EN/PL policy; attestations/public-release preparation follow. No push occurs now.

## Appendix A. Preserved per-advisory comparison from V3

The following original per-ID tables are retained verbatim as a frozen comparison, not a new scan.
Their references to pending hardware apply to V3's date; sections4–5 above add the narrower actual
Windows synthetic evidence and its limits. Conditional vendor/model risks stay under the general
third-party boundary. No original finding is removed because a new report/version exists.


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
