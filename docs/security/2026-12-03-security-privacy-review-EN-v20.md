# EwP Transcripts — internal cybersecurity and privacy review

**Version 20 — final consolidated EN edition · 2026-12-03**

Review period: 2026-11-27–2026-12-03. Reviewed application: **0.26.9**, source
`c0ea13f937b8464be0f18570b9966bb716088676`. Author: the project maintainer, with automated code
review and owner-executed Windows checks. This is the project's own review, not an independent
audit. The owner accepted EN v19 and the documented remaining limitations on 2026-12-03. This
edition consolidates that accepted substance and adds the requested explicit offline limitation;
it does not claim a new test campaign or change application behavior. The updated privacy policy
is a separate approval item. No public release, push or workflow execution follows automatically.

## 1. Outcome and accepted limits

The review found and hardened concrete application risks in telemetry configuration, HTTP
redirects and response sizes, dynamic UI labels, owned file permissions and cloud-provider policy.
It also identified unexpected native WebView2 traffic and developed an optional narrow filter.
The tested UI, local transcription, save/recovery, filter controls, repair and uninstall paths
now have the qualified Windows results described here. All original findings remain recorded,
including those mitigated or accepted as deployment/vendor boundaries.

**We cannot guarantee fully offline operation or the absence of all outbound connections. We have
taken steps to limit connections by dependencies to external services:** supported telemetry
opt-outs, cache-only local adapters, explicit installation-time preparation, synthetic offline
model checks, WebView2 controls and an optional main-browser network filter. These reduce known
paths; they do not control every native library, helper, OS service or future vendor change.
A full disconnected application workflow was not tested: the owner needed network connectivity.
Successful synthetic workers and disabled telemetry settings do not replace that missing test.

The filter is **experimental, optional and OFF by default**. When enabled with explicit same-account
UAC and a restart, it blocks non-loopback outbound traffic for the tested main-browser selector.
Five measured WebView2 helpers, Python/cloud clients and OS brokers are outside that selector.
It applies to matching EwP copies on the computer, not just one window or installation. Finite
observations support suppression of the previously observed main-browser traffic; direct
rule-specific Windows Filtering Platform (WFP) denial evidence was not obtained. Neither a
configuration PASS nor a quiet sample proves complete network isolation.

On 2026-12-03 the owner accepted these documented limitations. This records a release-planning
risk decision, not proof that the historical traffic never occurred or that it cannot recur.
The manual/OFF default is unchanged. Library/model behavior remains within the agreed third-party
software boundary: reasonable project checks cannot guarantee a vendor's implementation or claims.

## 2. Scope, method and threat model

The first review covered source data, generated files, secrets, loopback/native/browser/CLI
adapters, optional external processing, installation/lifecycle, dependencies and the development
VM. Follow-ups examined the actual affected paths, implemented bounded hardening, compared the
whole dependency graph, built immutable Windows candidates, investigated returned failures and
analyzed owner-authorized metadata and existing private traces. The final follow-up checked
normal filter-enabled repair/removal without changing the product.

The supported deployment is a trusted **single-user physical computer**, with secrets scoped to
the operating-system account. The application is not a shared multi-user or Internet-facing
service. Relevant threats include accidental or dependency-initiated egress, credential redirects,
malicious filenames/media/model downloads, excessive provider responses, retained confidential
copies, inappropriate cloud routing, and development/build compromise. Malware already running
as the same account, administrator compromise and a hostile OS/hypervisor cannot be comprehensively
contained by this application. That boundary does not excuse unnecessary path/text disclosure.

Methods included static source/dependency inspection, synthetic and real loopback tests, private
file/atomic-write checks, actual browser rendering, local regression gates, cross-build/integrity
checks, owner Windows/GPU/store/UI tests, process-attributed TCP/ETW observations and filtered
private NetLog/ETL analysis. Production secrets were not used for attack probes; no credential-store
payloads, private keys or recordings were read by this general review. The owner supplied
functional speech-test observations separately. Private trace authorization allowed filtered
inspection of native request headers; secret values remain private and were never actively used.
Framework applicability and mappings are separate future work.

## 3. Architecture and trust boundaries

CLI, browser GUI and the native Windows window share the application/domain pipeline. The native
host embeds WebView2 and talks to a local Python HTTP server, normally on loopback port 8765.
Local speech adapters read installed snapshots and use media/ML libraries. Optional cloud adapters
send explicitly approved audio or text to a configured service. Results and recovery artifacts
are ordinary local files; optional saved API keys use the OS credential store.

```mermaid
flowchart TD
    U[User: CLI, browser or native Windows window] --> A[Loopback GUI / application API]
    W[Native host and WebView2 runtime] --> A
    A --> L[Local media and speech dependencies]
    A --> F[Local work, results, revisions and recovery files]
    A --> K[Optional OS credential store]
    A --> C[Explicitly approved cloud or compatible API]
    L --> M[Prepared model and language snapshots]
    C --> P[OpenRouter / downstream provider / API operator]
    W -. Native runtime / OS network paths .-> V[Vendor services]
    S[Explicit setup and maintenance] --> D[Software, model and language download hosts]
```

Page-origin/navigation controls constrain the rendered page, not every native runtime connection.
Loopback/CSRF checks do not authenticate every local API caller as an OS user. Provider consent,
OS secret protection, file permissions, upstream integrity pins, native filter state and development
credentials are distinct boundaries; passing one does not prove the others.

## 4. Data inventory, storage and retention

Except for OS-stored credentials, the application does not provide general encryption at rest.
Permissions are access controls; disk encryption, backups, indexing, cloud sync and dumps follow
host configuration, which was not comprehensively audited.

| Data / usual location | Content and lifecycle |
|---|---|
| Original media, user-selected paths | Audio/video plus identifying names/paths. Read for processing and source hashes; ordinary uninstall does not select originals. Deleting a workspace does not erase originals. |
| Browser selection copies, OS temporary `ewp-transcripts-gui-selections` | Actual selected files in private session directories; normal shutdown cleans session copies. Crashes can leave them. |
| Durable `.ewp-gui-sources/media` and `canonical` beneath outputs | Real recordings or canonical text retained for reliable recovery, not just links. They survive a session and need deliberate deletion. |
| Managed processing and playback temporary work | Extracted/mixed/normalized WAV, cloud chunks and previews. Owned markers protect cleanup. Default successful work is removed; failed work is retained; settings, crashes and external termination can leave copies. |
| Selected outputs; managed default `<install>/outputs` | Canonical `*_results.json`, derived segments/subtitles/text and other exports, words/speakers/times, source paths/names/hashes, model/provenance/usage metadata. Retained until deliberately deleted; exported copies are independent. |
| Reviews, candidates, immutable revisions, audits and dictionaries | Full original/edited/translated text, contextual names and before/after changes may be present. Audit sidecars are sensitive transcript artifacts, not content-free diagnostics. |
| Correction/translation resume state | Validated response text and provider/model/prompt/routing/cost metadata. Reuse avoids repeated calls but creates retained text copies. No universal expiry. |
| Saved work, `<install>/work-state` | Queue/planning state, source identities/paths, workflow progress and result references. Autosave/recovery is enabled; restoration does not authorize cloud transfer or intentionally start processing. Ordinary uninstall preserves it. |
| Protected Windows install fallback | `%LOCALAPPDATA%/ewp-transcripts/installations/<installation-hash>/work-state` and sibling `outputs`; custom work/output paths can also exist. |
| Standalone GUI state | `$XDG_STATE_HOME` or `~/.local/state/ewp-transcripts/gui-workspaces`; explicit user choices can override locations. |
| Browser/WebView and native state | Preferences and path references in browser storage; native profile/appearance/window/diagnostic data under `%LOCALAPPDATA%/EwPTranscriptsState/desktop`. Local crash dumps may contain memory data. Normal uninstall is not a complete profile/dump wipe. |
| Consent and configuration | Endpoint/operation/policy/provider scopes and path/preferences, normally under user config/state. They are not API-key storage. Exported profiles/workspaces must be reviewed before sharing. |
| Runtime/management records | PIDs, creation identities, local port and a random local management capability, normally in `%LOCALAPPDATA%/EwPTranscriptsState/locks`. The management token is intentionally persisted privately; it is distinct from HF/OR credentials. Stale files do not themselves prove a live process. |
| Models, language/package caches and native runtime | Model files/IDs/revisions and download metadata, Python/uv/NLTK/FFmpeg and optional AMD files. Some caches are outside the installation. Explicit model removal is scoped, not deletion of every user's shared cache. |
| Operational/setup/support reports | Version/time/device/model/path/error metadata may remain. Default application logs avoid full transcript/audio and keys; arbitrary third-party errors/dumps are not guaranteed sanitized. |

New owned POSIX state uses private directory/file defaults (0700/0600 where applicable), unpredictable
private temporary names and atomic publication. Existing deliberately shared output locations are
not silently rewritten. Windows inheritance and chosen drives still affect local access. Selected
Windows ACL/store assertions passed; that is not an exhaustive audit of every output file.

Ordinary uninstall preserves work and outputs; model and saved-key deletion are separate choices.
The last repair/uninstall series preserved 106 recorded model files and 22 work files by presence
and size. It did not hash their contents, inspect secrets or inventory arbitrary external locations.
Deletion cannot recall exports, remote logs, copies, sync history or backups and is not secure erasure.

## 5. Tokens, keys and local control capabilities

**OpenRouter:** an explicit installer/GUI key is accepted through protected UI and worker stdin or
protected broker exchange, not as a literal command-line argument. The key can remain session-only
or be deliberately saved with Windows Credential Manager / Linux Secret Service. Only the intended
OS keyring backends are selected; there is no app plaintext-file fallback if the store is unavailable.
Keys can also originate from a configured inherited environment. A session without a key may load
the saved account entry during the explicit connection check; that check does not send audio.
The saved entry is OS-account scoped; Windows machine persistence is not permission for all users.

**Hugging Face:** gated setup uses a deliberately supplied read token transiently in setup/worker
memory or environment for the selected download. EwP does not intentionally run a persistent
HF login/token-file feature. Existing HF tooling credentials are a separate state. Process
environments and resident memory are not secret vaults against the same account or an administrator.

**Runtime capability:** private lifecycle records intentionally persist a local management token
so the launcher can recognize/reopen or stop its own backend. This is not a claim that no token
of any kind is ever written. Privileged native actions use same-account, peer-identity-checked
broker mechanisms; this does not add authentication to every ordinary GUI API endpoint.

Workspaces, portable profiles, canonical outputs and ordinary logs must not serialize provider
keys. Error minimization and synthetic canary regressions cover reviewed paths, not all unknown
vendor exceptions. Clipboard/history, environment, swap, dumps, backup and malicious local software
remain host boundaries. Deleting the saved OS entry does not erase every live memory/environment copy.
No real-key validity or provider-exfiltration probe was performed.

## 6. Findings: first state, remediation, evidence and residual state

Priority refers to the original conditional problem, not an incident-rate estimate. Confidence is
highest for inspected code and returned measurements; vendor internals and universal reachability
are less certain. A fixed version threshold or passing test is not a universal safety guarantee.

| ID / original priority | First finding | Action and result | Remaining boundary accepted by owner |
|---|---|---|---|
| F01 / high privacy-contract | pyannote metrics enabled by default, contrary to local/no-telemetry expectations. Default code tracked pipeline/session/version/duration/speaker parameters; raw media/transcript upload was not established in that mechanism. | Officially supported process opt-outs before imports and setup children; Settings/CLI and startup/queue/job checks restore changed controls and warn `TELEMETRY_REACTIVATED_DISABLED`. Owner Settings checks pass. | Known configuration is verified, not unknown code, prior traffic or all packets. F11 is separate evidence that native traffic can occur. |
| F02 / high, conditional | Reviewed urllib redirect behavior could forward Authorization to another host/scheme. No actual provider exfiltration was observed. | Shared redirect refusal, URL boundaries, loopback proxy bypass and sanitized errors. Synthetic plus real loopback redirect/ordinary-response regressions pass. | A moved endpoint now needs explicit correction. The chosen original server receives its intended key; separate vendor transports are not all covered by this adapter. |
| F03 / low–medium | A candidate basename was inserted into `innerHTML`; parser probe showed markup injection, not proven arbitrary JavaScript. | Static DOM plus `textContent`; hostile-label browser check passes; CSP retained. | Narrow affected path fixed; no exhaustive DOM/renderer safety claim. |
| F04 / medium availability | Some text-provider reads were unbounded. | 16 MiB text and 1 MiB readiness/catalog caps on actual reads, including absent/misleading lengths; exact-limit/oversize/normal regressions pass. | A sufficiently slow peer can still exploit ordinary socket-timeout semantics; no strict total deadline for every transport. |
| F05 / medium privacy/storage | Broad owned-default permissions, predictable metadata writes, retained copies and recording identifiers increased exposure. | Private owned defaults, atomic unpredictable temporary files, fewer default recording IDs, private source-copy containers and redacted synthetic workers; POSIX and selected Windows tests pass. Save-close after deleted outputs is repaired and owner-confirmed. | Plaintext recovery/output/audit/resume copies, intentional sharing, crashes and host backups remain. No workspace encryption or universal redaction/deletion feature. |
| F06 / medium trusted desktop; potentially high hostile shared host | Loopback/CSRF was not per-OS-user API authentication. | Owner explicitly chooses single-user physical-machine scope; OS-account secret stores retained. No unrelated multi-account login product added. | Local hostile clients/malware can cross the ordinary API boundary. Do not forward/expose the GUI as a public or untrusted multi-user service. |
| F07 / medium–high by sensitivity | Cloud policy/routing assumptions could disclose data under unexpected provider terms. | `data_collection=deny`, no weaker-policy fallback; retain variable-provider ASR with warning; require explicit model-bound text provider, no fallback, consent/provenance/resume binding. Browser/backend regressions pass. | Provider retention/training/region are not independently verified; ZDR is not mandatory; ASR provider can vary. A base text-provider slug can cover variants/regions. |
| F08 / per-advisory assessment | Scanner counts lacked concrete applicability; model loading and downloads were meaningful paths. | 145 original per-ID rows assessed; whole compatibility graph resolved; 20 support packages updated and 2 coordinated modules added. Dated scans, real imports/PCM decode and local/Windows results retained. | Trusted checkpoint deserialization, native/media parsing, uncertain transitive paths and upstream compromise remain. No blind latest-ML migration or guarantee about vendor code. |
| F09 / development compromise | VM Git/connector/helper identities and their scopes/lifecycle were insufficiently distinguished. | Non-secret SSH/deploy-key/permissions inspection plus owner Hyper-V/SSH/project-isolation context; channels documented separately in section 10. | Account-side grants, helper contents, lifecycle/backups and service retention are not fully verified. Same-account compromise can affect source/private work/future releases. |
| F10 / offline/privacy, found during follow-up | WhisperX alignment could call an NLTK downloader for missing language data during work. | Reject missing PL/EN resources early; explicit online preparation; cache-only adapters; install-time synthetic workflow diagnostics. Windows synthetic stages and real online large-v2 pass. | Upstream language-index trust, native paths and full disconnected app use remain unproven. Missing resources fail instead of silently downloading during a recording. |
| F11 / confirmed privacy, found during Windows observation | Native WebView2 made external runtime-update and account-profile/image requests despite disabled known telemetry controls. | Filtered attribution, rejected InPrivate, measured AppId scope, developed optional narrow block; configuration/UI/local ASR/player/repair/uninstall checks pass in their scopes. | Historical account-data exchange remains confirmed. Main-only filtering, missing direct WFP-denial evidence, helper/OS/native vendor paths and no complete offline guarantee are explicitly accepted on 2026-12-03. |

### Known telemetry controls and their meaning

Reviewed pyannote 4.0.7 documentation expressly supports opting out; no runtime-telemetry obligation
was found in its reviewed license. Gated model terms/account-sharing during HF access are separate.
Known controls are `PYANNOTE_METRICS_ENABLED=0`, `HF_HUB_DISABLE_TELEMETRY=1`, `DO_NOT_TRACK=1`,
`HF_XET_TELEMETRY_ENABLED=0`, and `OTEL_SDK_DISABLED=true`, plus relevant already-loaded HF flags.
Checks do not import ML or send network requests. Supported equivalent disabled values are accepted.
Unexpected changes are repaired and reported through fixed warnings; a failed job may not publish a
canonical result, so logs also matter. This cannot recall transmissions before the check.
WebView2 automatic crash upload and embedded SmartScreen requests are disabled through supported
host controls. Local crash dumps may still exist; OS diagnostics and other applications are separate. The embedded
reputation-check compromise is limited to the restricted loopback view; external links open in
the normal browser with its own protections. No global SmartScreen/OS policy is disabled.

### Explicit cloud/API boundaries

Cloud ASR sends approved prepared audio and parameters; correction/translation sends approved
text/context, including relevant dictionaries or speaker data. Finding/loading a saved key or
workspace does not replace transfer consent. Key checks and public model/provider metadata requests
are distinct online actions. Consent binds operation/endpoint/model/route as applicable; changing
scope invalidates the relevant permission or resume identity. Text routing requires an explicit
provider selected for that model, `only/order`, no provider fallback and deny. ASR's transcription
endpoint does not support those provider-pinning controls; keeping ASR was an explicit owner choice.
Deny can reduce available routes and cause failure; it is not independently verified zero retention,
no training or a fixed geographical region. Cloud operations are not offline.

A local compatible model API is a separate process that may log full text. LAN/VPN APIs are network
transfers even when described as local; explicit opt-in/consent applies. Plain HTTP relies on
separate host/overlay protection, which EwP does not verify. A remote operator's retention/deletion
is outside the app. No paid production-provider probe is claimed in this hardening review.

## 7. Offline readiness and installation-time compromise

Managed local setup explicitly prepares selected model snapshots and missing PL/EN `punkt_tab`
language data before runtime/model diagnostics. Already-present data is reused; missing gated
snapshots need terms acceptance and a transient HF token. The production local adapters use
`HF_HUB_OFFLINE=1` / `TRANSFORMERS_OFFLINE=1` and local snapshots, including already-loaded flags.
The reviewed WhisperX wheel carries its VAD checkpoint; no extra unversioned VAD fetch is needed
for that reviewed path. Missing nested components fail rather than silently repair during work.

Synthetic workers run installed ASR models, PL/EN alignment and diarization sequentially on five
seconds of generated silence/fixed text, in fresh processes. Known secret environment entries are
omitted; third-party output is discarded. Python socket/DNS/datagram audit events are denied before
ML imports in these diagnostic workers. Timeouts/owned temporary cleanup bound them. This is a
Python-level test boundary, not a firewall around all native code, children or the main GUI.
Silence does not prove recognition accuracy, every decoder/embedding branch or long-audio VRAM use.

**Tradeoff:** language/model preparation and these checks lengthen online installation/repair,
but improve the chance of later local use without downloading resources. The final repair report
records all four synthetic stage labels and completed diagnostics. We do not guarantee fully
offline operation; the owner accepted that limit. The complete disconnected real application
scenario remains unperformed, not silently counted as a pass or imposed again as a new gate.

## 8. F11 investigation and the limited filter

Early broad TCP samples could not firmly associate all WebView2 connections with EwP. Subsequent
samples used parent/creation/owner checks; unrelated Office/Slack presence is not proof of ownership.
The following evidence was progressively added without assuming IP addresses identify payloads.

| Measurement | What was established | What was not established |
|---|---|---|
| Existing Default NetLog, 10,403 events | One linked `edge.microsoft.com/componentupdater/api/v1/update` exchange: POST JSON, 5,592 outbound body bytes, HTTP 200, 435-byte declared response; linked socket/stream evidence supports update checking. | Application JSON body bytes were not recoverable. Generic protocol descriptions do not establish this binary's exact fields. The second main-browser destination was absent textually from this log. |
| PID-scoped native ETW, 121.89 s | 267 owned events, no reported loss/read errors, normal stop; 243 WinINet/24 WinHTTP, 2.098 s startup gap; public TCP ownership and Substrate host reproduced. | Short/earlier/UDP/helper/broker activity and all native API paths were not covered. Repeated socket rows are not counts of uploads. |
| Existing private ETL analysis | Four distinct OneAuth-labelled GETs: two image and two profile paths; actual request headers contained populated opaque Bearer and CID-related account-routing values. All responses HTTP 401 with declared length zero. All 267 event identities/counts and 48 selected full payloads cross-checked. | Vendor trigger, actual account/token origin/validity and retention were not independently determined. 401 still means account/auth metadata was sent; zero response length says nothing about confidentiality of the request. No audio/transcript leak was demonstrated or universally excluded. |
| Supported InPrivate probe, A1/B1/B2/A2 | Target request-event counts 0/4/4/4; both private runs still made the requests and lost the persistent synthetic marker. | Empty first regular run prevents a reliable rate-reduction comparison. Private mode failed both blocking and required persistence; it was rejected. |
| AppId tag trial | Main browser tagged, five measured helpers untagged; separate control tree untagged; all 12 reads succeed. | A main tag is not full process-tree coverage or network enforcement. Earlier failed probes were corrected before this result. |
| Temporary main filter v4 | 54 rule guards pass; finite 74.86 s/13-event observation retains four request handles but zero response records and zero established external main TCP in 24 rounds; owner GUI/player/seek pass. Cleanup confirmed. | Supports suppression, not proof that request creation stopped, a particular kernel denial occurred, all traffic was seen or every helper was isolated. |
| Existing WFP Security-log read | Scoped same-account administrator query completes with zero matching denials and zero reported read/scope errors. | Historical audit state/positive record shape unknown; missing events prove neither no block nor a block. No machine-wide auditing was enabled. |
| Integrated filter through 0.26.9 | Manual enable, cancel, restart, limited ordinary/full privileged status, disable/OFF restart and UI pass in their recorded versions; local ASR/player worked. Final repair/uninstall series passes. | Configuration and functionality are not packet-denial measurements or qualification of all OS versions/managed profiles/failure branches. |

Header values, account identifiers, exact PIDs/addresses, private paths and raw trace files are not
published. Secret-bearing files stayed protected on the project VM; no token was decoded, replayed
or checked for validity. Early sanitized logs omitted Authorization even where native header events
contained it; absence in a minimized export must not be interpreted as absence on the wire.

The integrated filter validates protected ownership/ledger/compiled hash, exact rule shape,
effective stores and profiles. Ordinary startup does not auto-elevate or silently repair policy.
Windows denied ordinary CiTool policy inventory (`0x80070005`): ordinary status now reports its
limit and an explicit same-account UAC action can perform full verification. Enable needs a restart
for new tags. Disable removes the block; retained process tags can last until process exit.
Uninstall removes owned filter state before application deletion and stops on cleanup failure.
It never intentionally removes unrelated rules/policies by wildcard. Exact scope remains main-only
and computer-wide across matching copies; full policy inventory is still not a network test.

Costs are explicit: embedded controller/policy/ledger, UAC/restart/recovery handling and recurring
Windows/runtime compatibility work. The initial integrated installer grew by about 99 KiB versus
0.26.6 (also including a uv patch); the 0.26.9 UI-only installer grew another 1,024 bytes versus
0.26.8. No second browser engine was bundled. A dedicated-runtime fallback would require a large
runtime download and project-owned urgent security servicing, integrity/ACL/deployment and lifecycle
qualification. It was not adopted. Check component updates/advisories/compatibility, selector scope
and cleanup at each functional batch/release; do not freeze Evergreen/security updates to quiet
traffic. Self-contained .NET fixes need rebuilding the executables, not just updating global .NET.

## 9. Dependency applicability, compatibility and remediation

The first dated inventory contained 165 raw records, 145 package/primary-ID rows, 143 alias groups
and 13 packages. These are deduplication/inventory counts, not 145 demonstrated exploits. Appendix A
retains every original row, with the original affected feature and application relevance. “Not
reached by the inspected workflow” is narrower than proving all transitive code unreachable.

Confirmed meaningful paths include trusted pyannote/Lightning checkpoint reconstruction, including
`weights_only=False`, and explicit HF/NLTK downloads, TLS trust, cache locks and extraction. A pinned
model is still trusted code if its loader can deserialize code-bearing state. Many image, server,
training, other-model and corpus-parser alerts concern unused inspected features; uncertain tensor
or data-reader paths stay uncertain. User media still reaches native decoders; audio output does
not make every container/video parser irrelevant.

The whole configured-platform graph was resolved and tested instead of replacing Torch alone.
WhisperX 3.8.6 needs Torch/TorchAudio 2.8.x, TorchVision 0.23.x, TorchCodec >=0.6,<0.8 and Hub <1.0.
The retained family is Torch/Audio 2.8.0, Vision 0.23.0, Codec 0.7.0, pyannote 4.0.7,
Transformers 4.57.6 and Hub 0.36.2 (CUDA 12.8 family). Newer inspected families changed ABI/Hub/model
constraints. No prerelease/fork or one-package migration was silently substituted for qualification.

| Support package | First lock → reviewed V3 lock |
|---|---|
| aiohttp; certifi; filelock | 3.14.3 → 3.14.5; 2026.7.22 → 2026.11.20; 3.32.2 → 4.3.2 |
| lightning / pytorch-lightning; mako; multidict | 2.6.5 → 2.6.6; 1.3.12 → 1.4.3; 6.7.1 → 6.9.1 |
| nltk; pillow; setuptools; urllib3; yarl | 3.10.1 → 3.10.4; 12.3.0 → 13.0.0; 83.0.0 → 84.2.1; 2.7.0 → 2.8.0; 1.24.5 → 1.25.1 |
| Coordinated OpenTelemetry | API/exporter/proto/SDK 1.44.0 → 1.45.2; semantic conventions 0.65b0 → 0.66b2; two split transport/common modules added at 0.66b2; opt-outs retained. |

The V3 OSV query covered 154 named/versioned entries plus the local workspace (155 lock entries):
20 raw entries in Torch/Transformers remained. It reported no entries for the 11 remediated original
packages, and 130 original rows met reported fixed-version thresholds; 15 Torch/Transformers rows
had no claimed version remediation. These are dated scanner/version observations, not current
exhaustive vulnerability counts or universal runtime safety. No fresh broad scan was performed
while consolidating this report; future release/component review remains necessary.

Two additional V3 findings are retained under unambiguous aliases here: **DEP-MAKO** (V3-local F11),
Windows TemplateLookup drive-letter URI traversal, GHSA-5639-2j2p-m4mx / PYSEC-2026-4243; upgraded to
1.4.3 beyond the reported 1.4.2 fix. No user template URI reaches Mako in the inspected EwP route
(Optuna → Alembic → Mako, not the stdlib GUI). **DEP-PILLOW** (V3-local F12), Image.quantize empty
palette memory disclosure, GHSA-rfgq-q3w2-pmv2; upgraded to reported fixed 13.0.0. No matching
untrusted-image call was found in the audio route. These are separate from current network F11.
Both were absent from the final V3 OSV response; imports still passed. No EwP exploitation was shown.

Native review also distinguished external FFmpeg 7.1.5, PyAV 18's separately bundled libraries,
CPython 3.12.16/OpenSSL, .NET SDK 10.0.404/self-contained 10.0.15, WebView2 SDK 1.0.4370.26 and the
last measured Evergreen 158.0.4370.45. SDK and engine versions are different. uv 0.13.9 → 0.13.10
was a later digest-verified parser-security maintenance patch; upstream narrative and structured
fixed-version metadata were inconsistent, so universal remediation was not inferred. NVIDIA driver
compatibility is not security currency. Experimental AMD/native/driver paths were not fully
qualified; neither native annex nor lock scanning is a complete audit of every embedded binary.

## 10. Development VM, repository access and supply-chain risk

The owner states that one Hyper-V VM serves this project, runs on their workstation, is accessible
only by them over SSH through Windows Terminal, and has no access to unrelated project/services.
These are owner-supplied operational facts, not independently verified service-side restrictions.

| Channel | Observed capability / remaining uncertainty |
|---|---|
| Git SSH | Repository-scoped deploy-key greeting and SSH alias/IdentityFile/IdentitiesOnly observed. This Git origin uses SSH, not a PAT. Prior pushes make write capability operationally relevant; the exact current read_only registration and rotation/expiry history were not queried. A deploy key does not itself grant general API/Actions/Pages administration. |
| HTTPS Git helper | `store` was configured; conventional credentials file absent. That is not evidence that an active PAT exists or is used. If used, git-credential-store is plaintext; custom locations/token scopes/contents were deliberately not read. |
| Connected GitHub/API service | Separate tooling exposes API/workflow/artifact operations. Offered tool names do not prove all account permissions. GitHub App/OAuth/PAT identity, actual scopes, storage/refresh/revocation and service retention were not independently verified. VM key scope does not bound that service automatically. |
| Existing CI | Reviewed workflow used contents:read, public-only jobs, pinned actions, non-persisted checkout credentials and bounded retention. Its ephemeral token is distinct from SSH/connector credentials. No OIDC/attestation issuance was implemented in this review; account-side policies were not fully inspected. |
| VM account / inbound access | Account UID 1000, home 0750, SSH directory 0700 and private key/config/authorized_keys 0600; some project directories 0775 behind the home ancestor. Group-write risk is not anonymous world access. No SSH agent/forwarding was observed. Port 22 listened; reachability/firewall/login/hypervisor controls were not fully checked. |

An inspected unsandboxed metadata probe had zero effective capabilities and NoNewPrivs/Seccomp zero
for that invocation; `sudo -n -l` failed. This proves neither permanent lack of privilege nor full
host sandboxing. Managed tool approvals constrain some executions, not all code of the same UID.
The same account can access source, deploy key, private evidence/corpora and future build inputs;
a compromise can propagate into releases. A narrow deploy key reduces account-wide scope but not
repository-write damage. Service grants may be separate/wider. Disk encryption, snapshots/backups,
trusted groups, key lifecycle and full connector governance were not independently audited.

Development/assistant tools and deliberately shared support attachments are separate data flows;
“the app did not upload audio” says nothing about a file deliberately given to such a tool. No
provider-side assistant-history retention guarantee is asserted. Keep private corpora, raw traces,
keys and authenticated download URLs out of Git/public CI. Revocation must address the server-side
key/app/token registration, not just deleting a local file. No credential rotation or additional
privilege was performed by this review. A stronger account/connector audit is future scoped work,
not an invented verified control.

## 11. Tests and review history: what each stage actually established

| Review stage | Scope, result and correction |
|---|---|
| V1, 2026-11-27/28 | Code/data/secrets/dependencies/VM baseline; F01–F09. Synthetic unsafe redirect/HTML/permission observations did not prove production attacks. |
| V2, 2026-11-28 | Supported opt-outs, HTTP/DOM/private-state/provider controls, 145-row applicability; 1,298 local tests. F10 missing language fallback identified. |
| V3 and native annex, 2026-11-28 | Graph/update work, explicit preparation/offline workers, real CPU imports/PCM decode; 1,315 then 1,322 tests per two Python patch versions, 19 integration. Cross-build/native inventory was not Windows execution. DEP-MAKO/DEP-PILLOW retained. |
| V4–V6, 2026-11-29–12-01 | Owner Windows synthetic GPU/store checks passed, but GUI initially failed after clean/update and installer SelfTests failed in successive fixtures. GUI/CSP startup, cached-model test isolation, broker fixture and save-close logic were corrected; supplied candidates immutable. Local real large-v2 and close/reopen passed; attribution improved. |
| V7–V11, 2026-12-01 | 0.26.6 installer SelfTest passed: exit 0, 50 named groups, actual same-user broker/private-extraction assertions. Deleted-output save-close owner-confirmed. NetLog and native ETW/private review progressively attributed F11; this was new privacy evidence, not merely a functional failure. |
| V12–V15, 2026-12-02 | InPrivate rejected; AppId scope measured after schema/target/empty-poll fixes. Main-filter journal null-backup, store-source tracing and package-null interpretation corrected. Final finite main-only suppression/GUI tests passed; read-only existing denial log inconclusive. |
| V16–V18, 2026-12-02 | Integrated manual filter: enable/cancel/player/local ASR/disable pass. Ordinary policy inventory failure narrowed to CiTool access denied; explicit privileged verification separated from ordinary local guards. Shorter status and applying/checking progress added in 0.26.9. A retired diagnostic SelfTest failure remains unclassified; later tests do not establish its cause. |
| V19, 2026-12-02/03 | Owner 0.26.9 UI steps 1–4 pass; actual read-only 4-stage/19-check repair/uninstall sequence passes; diagnostics/order/preservation corroborated. No new traffic capture or code change. |
| V20, 2026-12-03 | Owner accepts v19/remaining limitations. This standalone EN/PL consolidation and updated draft policy add no test or behavioral claim; archive preserved. |

The most recent relevant code gate before these documentation-only reviews passed **1,348 tests,
20 skipped, 2 existing fork warnings**, Ruff/format and mypy (127 source files). Relevant integration:
**19 passed, 4 deselected**. Initial sandbox loopback denials were rerun with approved permissions
and passed; they are not app failures. Browser hostile-label/CSP/routing/persistence regressions,
real loopback HTTP, actual atomic IO, private-error/archive projection and native cross-build checks
were covered in their dated batches. Repeating unchanged suites during final editing is not claimed.

The final Windows maintenance kit (source `2406bc9e392538507625de3057c31bd8117580dc`) used ordinary
Start and same-account admin continuation, private ACL/atomic session anchors and read-only OS
queries. It did not execute maintenance itself. The owner performed repair/removal manually.

| UTC on 2026-12-03 | Stage | Result |
|---|---|---|
| 08:52:30 | Start | SESSION_READY; 2 candidate/local-filter checks pass. |
| 08:56:28 | BeforeRepair | PASS_BEFORE_REPAIR; 5 baseline/identity/full-configuration/data checks. |
| 09:03:08 | AfterRepair | PASS_AFTER_REPAIR; 7 checks. Fresh same-version runtime; same owned GUID/compiled hash; all baseline other policy IDs remain. |
| 09:06:56 | AfterUninstall | PASS_AFTER_UNINSTALL; 5 checks. Own rule absent in PersistentStore/ActiveStore, own policy absent live, known control/current app artifacts gone, recorded data preserved. |

Both post-operation records show 106 model files, 22 work files and zero missing/changed/refreshed
entries. This is presence/size evidence only, not key-store retention, full policy-content comparison
or arbitrary custom data coverage. The repair report has doctor ready=true/11 pass entries and all
four synthetic model stage labels. The removal report records successful filter removal before
program files. The owner separately confirms deletion finished while the wizard was open and its
last file disappeared on close, leaving outputs and saved work. An unrelated shortcut was preserved
by the safety checks; no claim that every desktop shortcut was removed is made.

The maintenance SelfTest passed on Windows, including actual private-file/locked-target assertions;
its simulated system branches remain simulated. Exact ZIP/JSON stage/check counts, timestamps and
report markers were independently reviewed. A submitted PASS is not a forensic audit of every
private record; PRIVATE-session.json stayed on the owner's machine and was not requested.

## 12. Evidence identity and reproducibility

This report contains the important findings, path/retention descriptions, test results and accepted
tradeoffs. The following references are optional supporting detail, not prerequisites to understand
its conclusions. Raw media, keys, private paths and secret-bearing evidence are not distributed.

| Immutable evidence | Size / SHA-256 |
|---|---|
| 0.26.9 Windows test bundle | 136,252,741 B / `c08e548b1ad6e3f172808a08bbe7aaba1c55b79defdfe29d4b7e272315ac5be5` |
| Maintenance kit v1 | 36,371 B / `810170d6852b75ce1009b0dc32da6c795dfc6ecde094b0f7283fabe262365478` |
| Returned four-stage metadata ZIP | 875 B / `bb9a8729b53ff0236c06b97bcec26beb9e53aa5eb411cc356de4ed303bbc66b1` |
| Repair report | 13,524 B / `aaf8d3b36331040bba6ff7464206c708575787fe21a5e77508a280febaa8f111` |
| Uninstall report | 1,604 B / `0016cd52872f59009263801a12717c9aaf0588c5d4f573c44d27b0c5a0562ea1` |

Source inspection includes `telemetry.py`, `provider_http.py`, `web_server.py`, `storage.py`,
`workdirs.py`, credential/consent/provider adapters, `engines/whisperx.py`, `engines/pyannote.py`,
installer `manager.py`, and native `Program.cs` / `NativeFilter.ps1` plus their regression tests.
These names aid reproduction; important behavior is explained above without requiring code reading.

Optional detail: [accepted EN v19 chronology](archive/2026-12-03-security-privacy-review-EN-v19.md),
[original v1](archive/2026-11-28-security-privacy-review-EN-v1.md),
[per-path v2 analysis](archive/2026-11-28-security-privacy-review-EN-v2.md),
[dependency v3 comparison](archive/2026-11-28-security-privacy-review-EN-v3.md),
[native inventory](archive/2026-11-28-native-component-inventory-EN.md),
[Windows maintenance evidence](../checkpoints/2026-12-03-f11-maintenance-review-evidence.json).
Earlier report versions remain unchanged in `archive`.

Primary references used in the dated reviews, not newly revalidated vendor promises:
[pyannote opt-out](https://github.com/pyannote/pyannote-audio/blob/4.0.7/README.md#telemetry),
[HF controls](https://huggingface.co/docs/huggingface_hub/package_reference/environment_variables),
[WebView2 privacy](https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/data-privacy),
[OpenRouter routing](https://openrouter.ai/docs/guides/routing/provider-selection),
[WhisperX constraints](https://github.com/m-bain/whisperX/blob/v3.8.6/pyproject.toml).
Provider/platform documentation supports configuration choices; observations and tests set this
report's actual assurance limits. No fresh universal dependency scan is implied by these links.

## 13. Accepted compromises, unperformed work and next steps

The owner accepted the report and limitations on 2026-12-03, specifically requiring an explicit
statement that fully offline behavior cannot be guaranteed despite measures limiting external
connections. Accepted compromises are: trusted single-user deployment; local plaintext/recovery
retention; supported rather than universal telemetry controls; vendor/model trust and coordinated
rather than blind ML updates; online preparation cost for later offline readiness; deny-only cloud
policy with variable-provider ASR and explicit text routing; and the limited optional native filter
instead of a dedicated runtime. This is acceptance with disclosed limits, not removal of findings.

Not performed or not proven: a full disconnected real GUI workflow; all hardware/Windows versions
and physical AMD inference; every forced interruption/recovery/failure branch; direct rule-specific
WFP denial; exhaustive child/OS/native/UDP/early-startup egress; provider retention/account/token
validity; all transitive code/embedded binaries; complete VM service-grant/backup governance; content
integrity of preserved work/models and secure erasure. Current update/pre-public rollback tests
were explicitly excluded by the owner; future rollback starts from the first public release.
Excluded/unavailable cases do not become PASS and are not reinstated as new immediate test gates.

Next: deliver this standalone bilingual presentation and obtain separate owner approval of the
updated EN/PL privacy policy. The accepted report/risk decision is retained. Then the agreed attestation and formal release checklist
work may begin. Early releases may be unsigned. Attestations are not implemented by this report.
No push, Actions, paid call, release publication, new installer or default-on filter change was
performed. Framework mapping follows separately. Continue per-release component/licence/notices/
documentation checks and preserve the ability to disable the filter if compatibility changes.

## Appendix A. All 145 original advisory comparisons

The table is the exact dated V3 comparison retained in accepted v19, not a new scan. It is included
here so the reader need not open another file to see each package/ID, affected feature, application
relevance and version action. The 130 threshold-remediated / 15 retained distinction and unsafe
checkpoint path are explained in section 9. Table-local “hardware qualification pending” describes
2026-11-28, not a cancellation of the later selected Windows results in section 11. Unused inspected
features are not universal proofs of unreachability; uncertain paths remain uncertain. DEP-MAKO and
DEP-PILLOW, additional to this original set, are fully described in section 9.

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
