# Internal cybersecurity and privacy review — EN v5

**Date:** 2026-12-01 UTC. **Status:** intermediate maintainer review; NOT final or owner-approved.
This is our own project review, not an independent auditor's assessment. Applicable-framework
mapping is separate later work. EN acceptance still precedes corresponding PL and EN/PL policy.
Attestations/public release preparation and push remain deferred. Each archived report has its
own local commit. Privacy policy remains a draft.

**Reviewed implementation:** `b1c33fd46eabf2dd4441a4ba0f97d85c5574581e`, internal0.26.5 candidate.
Owner workstation evidence is from0.26.3/0.26.4; actual corrected0.26.5 WPF/Windows execution is
pending. Previous packages and [V1](2026-11-28-security-privacy-review-EN-v1.md),
[V2](2026-11-28-security-privacy-review-EN-v2.md), [V3](2026-11-28-security-privacy-review-EN-v3.md),
[native inventory](2026-11-28-native-component-inventory-EN.md) and
[V4](2026-11-29-security-privacy-review-EN-v4.md) remain immutable.

## 1. Outcome and new findings

The owner confirms that0.26.4 update, Settings telemetry check, real local large-v2 transcription
and native close/reopen work. The returned installation report confirms explicit language-data
preparation and sequential synthetic ASR/Polish alignment/English alignment/diarization diagnostics.
These are actual Windows findings; unnecessary reinstall/model redownload/heavy repeats are not
required. The short wizard self-test separately failed at a bad missing-model assumption: cached
pyannote correctly makes an HF token unnecessary. Its fixture was isolated in Unreleased source;
production runtime checks were not invalidated by that synthetic test failure.

A subsequent180-second TCP sample **does contain public HTTPS observations attributed to
msedgewebview2.exe**. Both destinations are registered to Microsoft, but the original collector
recorded no process ancestry or actual embedded-browser PID. We cannot establish exact instance,
service, purpose or payload from this report. This is **F11**, an open privacy/attribution finding;
configuration opt-outs must not be presented as proof of zero network traffic or no data leakage.
Python and native-host connection rows were loopback only in the collected samples, with the
sampling/coverage limits below. The owner cannot recall whether other WebView2 apps/links were
in use; that answer does not establish that another application caused the connections.

Deleting outputs revealed **W04**, a functional save-close/recovery defect. The renderer remained
usable while startup recovery stayed unready and autosave disabled because its checkpoint had
disappeared. Native close therefore refused the save; explicit Save activated readiness and worked.
The candidate now recreates a missing checkpoint automatically, while preserving existing damaged
or unavailable saves and creating a separate record for current work. Actual save/path errors
still prevent close. This fixes availability/recovery; it does not reconstruct deleted media.

## 2. Scope across the reviews

| Review | Scope / outcome |
|---|---|
| V1 /673dc25 | First application/native/browser/CLI/installer/VM storage/secret/data-flow review; F01–F09;1261 tests.165 raw advisory records later consolidated to145 primary package/ID rows, not145 demonstrated exploits. |
| V2 /94c3c0c | Authorized telemetry/HTTP/rendering/storage/provider hardening and application-specific advisory triage;1298 tests. F10: implicit tokenizer download. |
| V3 /bd7e7d0 | Whole graph/coordinated support-library fixes, explicit language preparation/cache-only loaders, synthetic offline model orchestration;1315 tests. Full per-ID comparison preserved in Appendix A. |
| Native annex /4815b6d | CPython/FFmpeg/.NET/WebView2/GPU relevance and opt-outs;0.26.3 local package.1322 tests on each Python3.12.13/3.12.16;19 integration. Cross-build was not Windows execution. |
| V4 /500ca2c | First Windows0.26.3 native/synthetic GPU/store passes and GUI/self-test failures;0.26.4 corrections for W01–W03,1324 local tests/19 integration and real-browser checks. Corrected Windows execution was then pending. |
| V5 | New owner0.26.4 real workflow/Settings/update reports; cached-model self-test error;180s network report and public-registry attribution; reproduce/fix deleted-workspace close failure; prepare0.26.5 private candidate with better process attribution.1328 local tests,19 integration,17 browser case groups. Actual0.26.5 Windows retest remains pending. |

No new vulnerability-database scan, broad binary audit, paid provider call or private recording
inspection was performed here. Raw reports stay private outside Git; reviewed checkpoints retain
hashes and aggregate findings. Previous per-ID applicability/known conditional vendor risks are
carried forward, with their original assessment dates and scope. No finding disappears merely
because a new version exists.

## 3. Architecture and retained trust boundaries

```mermaid
flowchart TD
    U[Trusted single user / physical Windows machine] --> I[Explicit online setup and language/model preparation]
    I --> S[Synthetic isolated offline model checks]
    U --> N[Native host / dedicated WebView2 environment]
    U --> B[Browser / CLI]
    N --> A[Loopback shared application core]
    B --> A
    A --> L[Cache-only local speech adapters]
    A --> C[Explicitly consented cloud adapters]
    C --> O[OpenRouter / selected text provider]
    A --> W[Local work / checkpoint catalogs / OS-user key store]
    N --> R[Vendor-controlled runtime and diagnostic/update behavior]
    L --> T[Third-party Python / native libraries / models / drivers]
```

Assessed ML-family residuals remain under the same general third-party software/vendor boundary,
as the owner decided. Reasonable source/version/configuration/regression checks cannot guarantee
vendor behavior; there is no separate ML-specific acceptance gate. The loopback service retains
CSRF/origin controls but is not an untrusted multi-user authenticated service. Per-OS-user key
stores do not turn plaintext results/reviews/recovery files into an encrypted vault. Existing
owner-only Hyper-V/SSH VM and credential-channel observations keep their original qualified scope;
no credentials/service grants were inspected or changed in this follow-up.

## 4. Every initial finding carried forward

| ID | First finding / action | V5 state and explicit limit |
|---|---|---|
| F01 — privacy | Known pyannote telemetry on by default → supported opt-outs before imports/setup, Settings/CLI and queue/job repair/rechecks. | Owner Settings results confirm known controls and WebView2 flags disabled. New F11 shows this is not a zero-egress claim. Unknown/native/OS behavior and prior traffic remain outside configuration proof. |
| F02 — security/privacy | urllib redirect/Authorization risk → reject redirects, bypass inherited loopback proxies, preserve explicit calls. | Synthetic and real loopback regressions pass. No production-provider credential probe or claim about unrelated native clients. |
| F03 — security/UI | Dynamic basename in innerHTML → static structure and textContent. | Actual hostile-label browser check passes again; restrictive CSP retained. Specific path coverage, not an exhaustive DOM audit. |
| F04 — availability/security | Unbounded provider reads →16MiB text and1MiB readiness/catalog caps. | Exact-limit/oversize/normal-response regressions retained. Ordinary socket timeouts are not strict total deadlines for every slow peer. |
| F05 — privacy/storage | Broad defaults/log IDs/retained copies → private state/atomic writes and reduced recording identifiers. | Prior Windows ACL/store evidence retained. W04 fixes current checkpoint creation without dropping data-path safeguards. Plaintext local copies/dumps/failure retention/user sharing remain explicit tradeoffs. |
| F06 — deployment | Loopback API lacks per-OS-user authentication. | Accepted trusted single-user physical-machine scope retained. No port exposure/forwarding or new account product. OS compromise/resident malware are outside this app's assurance. |
| F07 — provider behavior | Missing explicit data/routing policy → deny-only; variable-provider ASR warning; explicit model-bound text provider/no fallback, consent/provenance binding. | Backend and full browser routing/persistence/reset regressions pass. Provider declarations do not prove actual retention/use. No paid production probe; ASR provider can vary; ZDR is not mandatory. |
| F08 — third-party/supply chain | Raw counts lacked relevance →145 per-ID applicability rows, coordinated compatibility/update work, native annex. | Appendix retained. Stable ML/model family unchanged; selected actual Windows execution improves compatibility evidence, not universal code safety. No blind latest-family migration or fresh scan claimed. |
| F09 — VM/development operations | Distinct Git/connector/VM identities and credential/permission risks. | Prior Deploy Key observations and owner one-project Hyper-V/SSH statements retained. No independent proof of all service-side PAT/App/connector grants/backups; no secret inspection/rotation/permission expansion. |
| F10 — offline/privacy | Missing language data could trigger nltk.download → guard before backend, explicit setup preparation and synthetic offline workers. | Owner installation/synthetic checks and real online local large-v2 pass. Full disconnected application run remains NOT PERFORMED. Workers' Python socket denial is not an OS/native firewall. |
| F11 — new privacy/attribution | Public WebView2 HTTPS samples despite disabled known configuration controls. | OPEN. MSFT registration confirmed; exact instance/purpose/payload unknown. Add native host/browser IDs and content-free process ancestry/coverage for another sample; do not silently call it required diagnostics, another app's traffic or harmless. |

## 5. Returned Windows evidence and network interpretation

Owner0.26.4 installation: language preparation10:03:34.608–10:03:49.922, followed by synthetic
asr_configured/alignment_pl/alignment_en/diarization. Automatic diagnostics completed10:05:09.989;
installation ready10:05:24.157. FFmpeg reuse validates pinned file hashes; the prior0.26.3 probe
also independently matched all11 files at7.1.5. Latest0.26.4 installed probe returns PASS. The
owner reports normal large-v2 operation and close/reopen; exact timing/exports/embedding quality
were not separately independently inspected, and recordings/transcripts were not requested.

| TCP report field / observation | Interpretation |
|---|---|
| Requested observation180s;15 attributed processes | Real sampling occurred, unlike the earlier0-second run. This does not independently timestamp the complete transcription job. |
|140 rows:53 loopback,87 public | Repeated socket samples, not140 connections/87 separate data transfers. |
| Public rows all labelled msedgewebview2.exe;2 endpoints/TCP443/Established | External HTTPS socket state was observed for selected WebView processes; exact app instance/purpose/content unproven. |
| Python/native host rows loopback only | No public address among those sampled rows. Short-lived sockets, UDP, native/child paths and detached services can escape sampling. |
|304 tcpQueriesWithNoMatchOrError | Old script combined ordinary no-socket results with read errors; it cannot quantify failures separately. Do not equate this to304 security failures or ignore it as perfect coverage. |
| No process ancestry or embedded-browser PID in old report | Selection algorithm used install paths/descendants/birth checks; its attribution cannot be independently traced from exported metadata alone. |
| Owner cannot recall other WebView2 apps/links | Responsibility is not assigned to Outlook/Teams or ruled out solely from memory. |
| Native settings report crash/reputation controls disabled | Confirms configured supported controls; does not identify these connections or guarantee all runtime/OS traffic disabled. |

Both endpoints are within ARIN networks registered as MSFT. Primary registry references:
[40.74.0.0–40.125.127.255](https://rdap.arin.net/registry/ip/40.74.0.0),
[150.171.0.0/16](https://rdap.arin.net/registry/ip/150.171.0.0). Exact sampled addresses, PIDs and
private report rows remain outside Git. Registration is not DNS/SNI, service attribution, payload
inspection or provider retention proof. Microsoft documents separate
[WebView2 diagnostic/privacy controls](https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/data-privacy);
that general statement does not classify the observed sockets.

The0.26.5 native status adds host_process_id and browser_process_id from the actual
[BrowserProcessId API](https://learn.microsoft.com/en-us/dotnet/api/microsoft.web.webview2.core.corewebview2.browserprocessid).
The sampler adds owned PID/parent PID/birth time/install-root boolean, rounds/query totals,
actual elapsed time and separate no-match/read-error counters. No command lines, usernames/SIDs,
full executable paths, browser profiles, dump contents, audio, transcript text or real keys enter
these reports. Correlation is a diagnostic improvement, not a traffic-blocking mitigation or a
proof until the owner runs the new native host/sampler. Do not apply a global WebView firewall rule
that could disrupt unrelated applications merely to make this report look clean.

## 6. Functional/validation issues and fixes

| ID | Before / diagnosis | Current correction and evidence |
|---|---|---|
| W01 — GUI availability |0.26.3 script stopped before navigation/version/recovery: wrong label ancestor and translation provider initialization order. |0.26.4 fixes DOM/order/select-event/model reset. Owner now reports normal GUI/real local processing/closing; full browser regression still passes. |
| W02 — validation reliability | Self-test used real installation discovery; after that fix it used real cached model availability, contradicting a missing-model HF assertion. | Unreleased fixture now explicitly simulates cached and missing snapshots and restores the synthetic probe;0.26.5 includes it. Actual new WPF self-test remains pending. Known0.26.4 fixture failure did not invalidate completed production model/runtime tests. |
| W03 — resource/reporting | Seven retained historical environments; hardlink names overcounted; size registered before cleanup. |0.26.4 bounds active+one genuine previous version, keeps unknown user files/models, deduplicates file IDs/excludes work-state/outputs and refreshes size after cleanup. Synthetic transaction tests retained; no forensic unique-block measurement claimed. |
| W04 — save-close/recovery | Deleted checkpoint made automaticRecoveryReady=false/autosaveDisabled=true after reload, despite usable UI. Native close waited for readiness and failed; manual Save activated it. Stale normalized file fields also differed between manual/automatic save. | Check validated file presence, recreate missing checkpoint in chosen catalog; preserve existing unavailable/damaged/omitted records and use new identity. Normalize only stale fields unchanged since the request; use millisecond default names. Seven actual-browser cases pass, including separate save folder and refusing a real write error. Actual0.26.5 native retest pending. |

An additional local gate after V4 discovered that its last EN/PL documentation append had not
been mirrored into bundled help after the earlier successful gate. The mirrors were synchronized
in source; the historical timing limitation is retained rather than rewriting V4. Current final
checks include mirrored saved-work documentation and pass. Old binaries are not modified in place.

The missing-file response is additive to the loopback recovery API; all catalog resolution still
uses the normal path/link boundary. An absent list option does not imply deletion: it might be
an older, damaged or unavailable record. Existing record bytes are preserved. Missing recording
or canonical-result bytes cannot be reconstructed by saving a workspace. Actual permission,
unsafe-path and save failures still keep the native window open; no generic success fallback.

## 7. Verification actually performed for0.26.5

- Full gate **1328 passed,20 skipped,2 existing fork warnings**; Ruff/format and mypy127 files PASS.
- Separate integration **19 passed,4 deselected**. New recovery tests distinguish deleted/damaged/
  unavailable files and reject links without changing target contents.
- Real Chromium159:7 deletion/recovery/save-error scenarios plus10 full GUI/routing/literal-label/
  save-close/reload groups pass, with synthetic fixtures and no external browser/provider requests.
- Actual PowerShell7.6.10 parser reports no syntax errors for wrapper/sampler. Parsing does not
  execute CIM/Get-NetTCPConnection or qualify Windows5.1 runtime behavior.
- Local self-contained WPF/installer cross-build and AMD64 GUI PE/manifest verification; exact
  native Windows execution remains pending. First build hit task-temp quota while copying EXE;
  verified disposable tools/output were cleaned and a new output completed. Final EXE hash matches
  the first compiled EXE, not its incomplete copy. No prior delivery was replaced.
- Stable ML/model/runtime pins are unchanged from0.26.4. No duplicate VM model/GPU campaign or paid
  provider test is claimed. Owner RTX3090 evidence remains bounded to actual supplied results.

Both browser suites also pass against the exact application files extracted from the final Windows
bundle. Every bundle member digest/source version and AMD64 GUI PE header verifies. Installer SHA256:
`b6db5a53d52e412422618c9e2db6f913b280c27b80b5bc03cd3934db0a1ad043` (142223694 bytes).
This does not execute WPF on Linux or qualify the new metadata collection on Windows.

Full disconnected application workflow is still **NOT PERFORMED**, deferred because the owner
needs workstation connectivity. No firewall/network change is imposed. There is no inferred PASS,
cancellation or owner risk acceptance from that deferral.

## 8. Explicit tradeoffs and next steps

Longer explicit online language/model preparation and sequential synthetic checks increase the
chance of later offline operation. They do not prove every speech-dependent/native/vendor branch;
known missing resources must fail with repair guidance instead of silent queue-time downloads.
One genuine rollback runtime trades historical-version choice for bounded disk use; shared caches,
models and user-added files are retained. Results/reviews/recovery remain local plaintext under
private defaults; unknown vendor behavior and an already compromised OS remain trust boundaries.

The new diagnostic packet adds process metadata for attribution. It is private and should use an
unsynced report directory when needed; no broader user activity/content collection is requested.
Known opt-outs remain default-off, while mandatory/unknown runtime behavior is not guaranteed away.
F11 stays open pending stronger instance correlation; purpose or payload cannot be manufactured
from IP registration. Cloud ASR remains variable-provider with deny-only policy; text routing stays
explicit and model-bound. Vendor declarations do not independently guarantee retention/privacy.

Next owner step: update0.26.4→0.26.5 in the existing location, preserve models, test save-close using
an isolated empty test output folder rather than deleting real work, then repeat the short TCP
sample with the new native PID/process metadata. Retain the actual wizard self-test result if run.
No extra heavy synthetic model run is needed merely to repeat an unchanged stack. Return the
named result ZIP/setup report, not recordings/transcripts/credentials/profile/dumps.

After results, update the EN review as warranted and obtain owner acceptance; only then prepare
corresponding PL and updated EN/PL privacy policy. Attestations/public-release preparation follow.
No signing/paid campaign/Actions/push/publication occurs here. Framework mapping remains separate.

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
