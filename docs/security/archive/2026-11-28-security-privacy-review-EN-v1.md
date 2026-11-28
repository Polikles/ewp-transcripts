# EwP Transcripts — security and privacy review v1

**Status:** archived internal draft; owner reviewed 2026-11-28. Local commit only; no push until the final report.

**First review:** 2026-11-27. **Archive revision:** v1, 2026-11-28.

This is the project’s own internal review and the baseline for remediation and subsequent reviews.

Product: 0.26.2. Reviewed repository baseline:
33c04231fc7ba46834e2bf268519217494b2b745.
Qualified product/build source: 040e0084fec778f4ee82dbff590b3a38d217fc5b.
Reviewer: project review using Codex-assisted source/configuration inspection and bounded tests.
Publisher and privacy/security contact supplied by the owner:
Damian Szczęch — szczech.dam+transcripts@gmail.com.

Read sections 1, 9 and 13 first. The [privacy-policy draft](../privacy-policy-draft-EN-v1.txt) preserves the policy working text separately. Detailed evidence remains in the private workspace review bundle; private keys, corpus material and raw VM/tool metadata are not committed here. Repository-relative source references are tied to the baseline commit above.

## 1. Executive Assessment

The application has useful privacy and integrity controls: explicit cloud-operation
consent, OS-backed optional OpenRouter credential persistence without a plaintext
fallback, private/atomic writes for many sensitive artifacts, local HTTP host/origin/
CSRF/CSP defenses, source/result identity checks, guarded cleanup, pinned downloads,
and native process ownership. These controls do not establish that all processing
is offline, that every file is encrypted, or that arbitrary local clients are trusted.

The clearest pre-release issues found are:

- F01: installed, pinned pyannote-audio 4.0.7 enables telemetry by default. The app
  does not explicitly disable it. That conflicts with the documented no-telemetry/
  offline contract. Inspected telemetry attributes include duration, speaker-count
  parameters, pipeline/origin/version and a session identifier. No telemetry traffic
  was generated during this review; raw audio/transcript upload through telemetry
  was NOT established.
- F02: correction/translation/readiness HTTP paths use urllib's default redirect
  behavior. A synthetic check demonstrated cross-host and HTTPS-to-HTTP redirection
  retaining a fake Authorization header. Exploitation needs control of a redirecting
  endpoint or equivalent infrastructure compromise; this is not evidence of a
  previously stolen key. The cloud-ASR transport already rejects redirects.
- F08: the lockfile advisory scan returned unresolved matches. The 165 raw advisory
  records are NOT 165 confirmed exploitable defects. They include duplicates, aliases,
  development/conditional packages and library features this app does not use.
  Dependency-specific reachability and vendor-fix compatibility need triage before
  accepting or upgrading the affected pins.

Other findings concern an HTML markup sink, unbounded response sizes, permissions/
retention, the shared-host loopback boundary, cloud-provider privacy limitations,
and development-access governance. These range from bounded defects to deliberate
tradeoffs. They are documented separately below.

RECOMMENDATION, not an owner decision: address F01/F02 before release; perform F08
reachability triage before accepting dependency exceptions. Consider the small F03/
F04 hardening changes in the same approved batch. Agree and disclose F05–F07/F09
tradeoffs. No fixes, pin changes, access changes, attestations or release preparation
were performed by this review. No risk has been marked accepted on the owner's behalf.

## 2. Scope, Method And Limits

Reviewed layers: Windows native shell; browser GUI and loopback Python server; CLI;
ASR/alignment/diarization and optional correction/translation; persistence and cleanup;
credentials/consent; installer/update/repair/uninstall; dependency/download and existing
CI boundaries; development VM and separate Git/GitHub-tool access channels.

Evidence types are distinguished throughout:
OBSERVED = source/configuration or metadata read directly;
PROBED = bounded test with synthetic inputs;
INFERRED = consequence of an observed mechanism under stated conditions;
UNKNOWN = inaccessible or not tested. Severity is qualitative, not a CVSS score.

Performed:
- Existing model-free pytest suite: 1,261 passed, 20 skipped, two fork/multithreading
  deprecation warnings. Native Windows-only checks were not rerun on this Linux VM.
- Synthetic probes: redirect/header behavior; existing ASR redirect guard; filename
  HTML parsing; POSIX storage modes under umask 022; remote-local-API/offline semantics;
  pyannote telemetry configuration and isolated enable/disable function behavior.
- pip-audit 2.10.1 against 152 public name/version pins extracted from uv.lock,
  including development and conditional-platform entries. The scanner ran in a
  disposable separate environment, with --no-deps/--disable-pip. CUDA local version
  suffixes were removed only for public advisory lookup, with originals retained.
  Only public package names/versions were sent to the advisory service.
- Non-secret VM/Git/SSH metadata inspection, an authentication-only GitHub SSH test,
  read-only privilege/listener metadata, and a current-tracked-text secret-pattern scan.

Not performed: production audio or GPU inference; real provider calls with user keys;
packet capture of an actual transcription; Windows Credential Manager/ACL or native
penetration tests on the owner's PC; malicious checkpoint execution; destructive
uninstall tests; full Git-history or whole-home secret scanning; VM/hypervisor/server
administration; account-side permission audits; formal framework/legal assessment.

No credential-store payloads, PAT values, private-key payloads or recordings were read
for this review. The SSH client used its configured key, but the reviewer did not
inspect its private bytes. Public package/advisory lookups and primary documentation
were network operations; synthetic privacy probes sent no audio, transcript or key.

Passing ordinary tests does not certify security. Static call-site coverage does not
prove all third-party native code safe. Framework applicability and mappings will be separate studies after this general review is closed. Delivery of this internal draft does not authorize release.

## 3. Architecture And Trust Boundaries

```mermaid
flowchart TD
  input[User media, results and dictionaries] --> ui[Browser or native WebView2]
  ui <-->|Loopback HTTP| server[Python application and domain services]
  server --> local[FFmpeg, local ML and GPU libraries]
  server --> files[Local work, results and saved state]
  server --> store[Optional OS credential store]
  server -->|Explicit audio consent| cloud[OpenRouter and downstream ASR provider]
  server -->|Explicit text consent| api[Cloud or local text API]
  local -.->|Dependency telemetry path F01| telemetry[Third-party telemetry service]
  ui --> profile[Browser or WebView profile]
  installer[Installer] --> downloads[Package, model and tool hosts]
  vm[Development VM] -->|Repository deploy key| git[Git repository]
  vm -->|Separate connected-tool identity| gh[GitHub API functions]
  ci[Existing CI] -->|Ephemeral workflow token| artifacts[Source and temporary artifacts]
```

Trust boundaries are separate: OS user versus other users; local HTTP client versus
backend filesystem privileges; renderer versus native host; app versus model/media
parsers; process versus credential store; project versus download/provider operators;
VM shell credential versus tool-service credentials; build provenance versus actual
artifact safety. A hash is an identity/integrity check, not proof of a benevolent source.

Threat actors considered: accidental user sharing/deletion; malicious local documents,
media or provider outputs; another local account/process; compromised same-user software;
compromised provider/download/dependency/build infrastructure; compromised development
VM or connected-tool access. Administrator/kernel compromise is outside app isolation.

## 4. Data Inventory, Locations And Retention

Unless stated otherwise, application data below is ordinary plaintext. POSIX permissions
and Windows filesystem ACLs are access controls, not application-level encryption.
Disk encryption, backups, cloud-sync copies, antivirus/indexing and removable-media
security depend on the host and were not verified here.

Artifact / location / sensitivity / lifecycle:

4.1 Original media
User-selected paths contain original audio/video; names and paths can identify people
or projects. The pipeline reads originals and records identities/hashes. Ordinary
uninstall does not select user media. Deleting workspaces does not delete originals.

4.2 Browser picker copies and durable source copies
Browser file selection creates session-private copies under the OS temporary root,
ewp-transcripts-gui-selections/<run>/<selection>/. Files are bounded at 16 GiB and written
privately; normal server shutdown cleans the session copies. Crashes may leave files.
When preserving a selected source, storage.py creates durable content-addressed copies
under .ewp-gui-sources/media/ or .ewp-gui-sources/canonical/ beneath the relevant output
directory. These contain real audio or canonical text, not merely references. They
survive picker/session closure and need explicit retention/deletion decisions.

4.3 Managed processing work
Configured temporary-root/run/job directories contain extracted/normalized WAV audio,
cloud chunks, processing intermediates and some diagnostic/usage artifacts. Allocation
uses private directories and identity/owner markers. Default policy removes work after
success and retains it after error; retention can be configured. Cancellation/crash
and cleanup failure may retain content. Marker-validated GUI/CLI cleanup avoids deleting
unknown trees; it is not secure erasure or a universal search for all historical copies.

4.4 Playback cache
web_media.py uses ewp-gui-playback-* temporary directories and private managed workdirs
for verified decoded/mixed preview audio. Replacement/normal closure cleans the active
cache. A crash or external kill may leave data. A random session token gates preview
URLs; this does not authenticate the entire local API (F06).

4.5 Results, reviews, revisions, translations, exports and dictionaries
User output directories contain canonical *_results.json, optional derived segments,
TXT/SRT/VTT/HTML/YTT exports as applicable, manual reviews, correction/translation
candidates, immutable revisions, translation lineage, dictionaries and audit sidecars.
They may contain full words, speakers, timings, source paths/names/hashes, provider/model
identity, metrics and before/after text. A revision audit is NOT content-free logging:
revision_audit.py deliberately stores edited text. Treat candidate/resume/audit files as
sensitive transcript artifacts even if not labelled a final publication.
Many publishers use exclusive/atomic 0600 files on POSIX. Directory/Windows behavior is
not uniform (F05). No automatic expiry for user outputs was found. Keep until deleted
by the user; exports, copied attachments and external backups remain independent.

4.6 Correction/translation resume caches
Operation-specific state directories hold validated responses, provider/model/prompt
identities and usage/cost metrics. They can contain corrected/translated transcript
text. correction_state.py and translation_state.py use 0700 directories, private
temporary files and immutable publication. Reuse reduces repeated paid calls; it also
creates another retained text copy. No global automatic retention period is guaranteed.
The cloud-ASR usage ledger itself is content-free metadata, unlike these text caches.

4.7 Saved work and automatic recovery
Managed writable installs use <install>/work-state/, with gui-workspaces beneath it;
protected Windows installs fall back to %LOCALAPPDATA%/ewp-transcripts/installations/
<installation-hash>/work-state/. Standalone GUI defaults to $XDG_STATE_HOME or
~/.local/state/ewp-transcripts/gui-workspaces/. Users can choose additional storage
locations. Saved work includes paths, media identities, planned/terminal queue state,
workflow progress and references to review/result artifacts. It is not an encrypted
audio archive. Workspace/profile allowlists exclude API keys and upload-consent flags;
restoration is not new cloud-transfer consent. Work-state intentionally survives ordinary
uninstall so work can be recovered. Removing it requires a separate deliberate action.

4.8 Default output location
Managed installs default to <install>/outputs/. Protected Windows locations use an
outputs sibling of per-user work-state. Chosen output directories override defaults.
Root/state/output directories currently inherit some host permissions (F05).

4.9 Browser and native preferences/profiles
Browser localStorage/sessionStorage holds preferences and path/reference records, e.g.
result/review/output paths, chosen language/theme/palette and translation-review context.
The inspected persistence functions do not store whole transcripts or API keys there.
This is still sensitive metadata and is readable by the relevant browser profile.
Native state is beneath %LOCALAPPDATA%/EwPTranscriptsState/desktop/<installation/user-hash>/,
including WebView2 profile, appearance/window-placement files and desktop.log.
Clearing ewp-* browser state does not delete filesystem workspaces, media, exports or
OS-stored keys. Ordinary uninstall is not a complete browser/profile erasure promise.
Portable profile exports include paths/work references and should be reviewed before sharing.

4.10 Consent/configuration
CLI correction/translation consent files default under ~/.config/ewp-transcripts/.
They contain exact provider/endpoint/operation/warning-policy scopes, not
keys or transcript bodies. They can disclose infrastructure identities. Consent stores
use private publication. Application config can contain endpoint/path preferences;
users must not put secrets into arbitrary shareable config fields.

4.11 Runtime control and locks
Lifecycle lock files record PIDs. Managed runtime records beside the lifecycle lock
include PID/creation identity, installation, local port and a random management token.
This token IS persisted locally in a private temporary-file/atomic-write path: it is
a local control capability, separate from HF/OpenRouter account credentials. On Windows
the normal location is %LOCALAPPDATA%/EwPTranscriptsState/locks/. Stale-record recovery
does not resume a job. A local file's existence alone does not prove a live lock.

4.12 Credentials
OpenRouter: session memory, inherited configured environment variable, or opt-in OS
credential entry; see section 5. HF: transient setup memory/child environment, not an
app-managed saved credential. Pre-existing Hugging Face tooling/cache credentials are
outside that promise. Clipboard/history/swap/crash dumps are host concerns.

4.13 Model/package caches and installation
Pinned model snapshots, Hugging Face download/cache metadata, Python/uv caches, NLTK
language data, FFmpeg/runtime files and optional AMD overlay may live outside the app
version directory. Model removal is an explicit uninstall option and ownership checks
limit deletion. It does not erase every unrelated HF/uv cache in the user's account.
Model IDs/download timestamps and environment configuration can be sensitive metadata.

4.14 Logs, reports and support attachments
Default structured operational logs aim to avoid raw audio/full transcript bodies and
secrets. Inspected HTTP transports sanitize common error paths; installer output filters
supplied key values. Paths, versions, diagnostics, process IDs, timing, model and device
metadata can remain in logs/setup reports. Native desktop.log keeps startup diagnostics.
This is not proof every dependency exception is sanitized. Do not attach reports, result
JSON, revisions, consent/config files or workspace/profile exports without reviewing them.
There is no verified automatic project-operated crash-report upload in the inspected app.
Provider/local-server logs are a separate boundary: LM Studio may log full request/response
bodies, and the app does not control its retention.

4.15 Uninstall and deletion limits
Ordinary uninstall removes owned program files/registration/shortcuts while preserving
user media, publications and work-state; model/key deletion is separately selected.
It does not promise wiping retained work, independently exported data, browser profiles,
backups, snapshots or remote provider logs. Filesystem deletion is not cryptographic
erasure. A user data-deletion guide is needed alongside the final policy (F05).

## 5. Credential Lifecycle And Secrets

5.1 OpenRouter
Installer and GUI accept an explicit key. Installer UI uses PasswordBox; secret payloads
are passed to the worker via stdin JSON or protected broker transport, not literal CLI
arguments. Saving is explicit. The Python credential adapter selects only WinVaultKeyring
on Windows or SecretService on Linux; arbitrary keyring plugins/plaintext backends are
not selected. If unavailable, it fails with a sanitized message and offers session-only
use. Entry identity is service ewp-transcripts, account openrouter. The Windows backend
sets persistence to local machine; that setting is not a promise that all local users
can read the entry. Actual store access follows OS/account rules.

GUI sessions can deliberately reuse the saved key, including the intended first-use
fallback. Key presence does not authorize audio/text transfer. Remove-key action deletes
that store entry; uninstall offers explicit removal. Copies in another environment,
clipboard/history or another provider tool are not removed. Memory values are Python/
.NET strings and are not reliably zeroized. An active session may still hold a value
after store deletion until cleared/closed. Same-user malware/admin compromise is outside
credential-store isolation; app-managed transcript files are not encrypted by saving a key.

5.2 Hugging Face
Setup accepts a read token for a gated model download and checks access at the intended
HTTPS endpoint. WPF checks disable redirects; manager.py's HF check also rejects them.
The token passes through worker memory/stdin and HF_TOKEN in a child environment, not
a deliberate app token file or login() call. setup-models.py uses snapshot_download with
the explicit revision and token. Existing complete snapshots need no new token.
No universal absence of persistence in third-party caches/dumps can be guaranteed.
When a public download passes token=None, HF library defaults may use an already existing
HF login; inherited HF configuration is a separate source. Remove/revoke tokens at the
provider if needed, and prefer minimum read permissions.

5.3 Runtime and process inheritance
Managed native control uses a fresh random capability in environment/private runtime
record and a constant-time comparison. Installer elevation uses ACL-protected named
pipes and client/server process checks. Broader process environments are inherited:
app_env copies os.environ; the installer clears selected Python/pip/uv overrides but
not every HF/proxy/provider variable. Same-user process inspection, privileged debugging,
malicious launch environment and host compromise can expose or redirect secrets.
No claim of secure erasure from memory, clipboard or process dumps is made.

5.4 HTTP boundary
Provider requests normally use TLS with default certificate verification. Keys are
Bearer headers, not query parameters. Successful key/connection checks send no audio,
but reveal network/account/request metadata to the intended provider. F02 is an exception
to the intended endpoint boundary for correction/translation/readiness paths. Configurable
OpenRouter-compatible HTTPS endpoints are deliberate trust choices; validating URL shape
does not establish operator identity. Never infer a zero-risk key transport from TLS alone.

## 6. Network Operations And Consent

Local ASR processes recordings locally using installed models; adapters select local
snapshot paths and local-only options. However F01 prevents claiming a general no-network/
no-telemetry guarantee for the current dependency path. A missing snapshot should cause
a diagnostic, not implicit gated-model preparation; this review did not execute all
local inference paths under an outbound network trap.

Installation/update/model preparation contacts package/model/tool hosts and CDNs. Those
operators can observe IP, requested artifact/model/version, timing and an authorized
token where required. NLTK punkt_tab language data is also explicitly prepared. Operating
system/WebView components can have their own service traffic outside application code.

Cloud ASR sends selected/prepared audio chunks and transcription parameters to OpenRouter
and the downstream selected model provider. The app uses a fixed OpenRouter ASR base,
bounded uploads, word-timing route constraints where implemented, cost accounting and
no automatic upload retry in the inspected transport. These do not establish provider
retention/training restrictions or guarantee final billing against all provider behavior.

Cloud correction/translation sends transcript units/context and relevant dictionary/
speaker information, prompts and model parameters; it does not need to send original
audio through those text adapters. Corrected/translated text can be more sensitive than
the recording's filename. Consent is operation-specific; checking a key is not consent.
Persistent CLI scopes bind provider, endpoint, operation class and warning-policy version;
GUI restored work resets relevant confirmations/remote opt-ins.

The inspected provider payloads constrain routing/options but do not enforce a general
zdr=true or data_collection=deny policy or geographical processing guarantee. Provider
account settings/contracts may impose other restrictions; they were not inspected.
Do not claim that no third party stores, trains on or transfers content. OpenRouter's
own policy and the chosen downstream provider's terms both matter (F07).

LM Studio/local compatible APIs are separate processes. Loopback is the default; remote
LAN/VPN HTTP(S) needs explicit opt-in and a transfer warning. Plain HTTP supplies no
application TLS; an overlay might protect traffic, but the app cannot verify that.
The current offline switch blocks endpoints classified cloud, but an explicitly approved
remote endpoint classified local can still operate. PROBED without a network request.
Therefore offline is an application mode, not an OS air-gap or firewall policy.

## 7. Browser, Native, File And Ai Controls

Observed protections:
- Default bind 127.0.0.1; allowed Host checks; mutation Origin validation; random session
  CSRF tokens with constant-time comparisons; no broad CORS grant; strict CSP, no-referrer,
  nosniff, frame denial and no-store. They primarily defend browser-origin attacks.
- Most UI text uses textContent; strict data models and bounded JSON/import/picker limits;
  hash-bound review/audio/export references; no arbitrary file URL for playback.
- Native WebView host objects disabled, devtools/autofill/password autosave disabled,
  constrained navigation/resources and user-initiated clipboard permissions. Lifecycle
  management is separately authenticated. Owned Windows Job Object terminates children.
- FFmpeg/ffprobe use subprocess argument lists; no shell interpolation of source names
  in the inspected media adapters. Canonical source identities, immutable publication,
  revision lineage and operation-bound response caches reduce overwrite/mix-up risks.
- Marker/ownership/symlink safeguards protect cleanup and installer transactions.

Limits: ordinary HTTP APIs are not authenticated as a particular OS user (F06). A denylist
of OS directories is an accidental-selection safeguard, not a filesystem sandbox.
Untrusted media still reaches native decoders and model weights reach ML loaders.
Schemas/lineage validation does not make generated text true: prompt injection, omitted
words, hallucinations, dictionary poisoning and speaker errors remain content risks.
Correction candidates are explicitly non-final and manual review is important. No shell/
tool execution from model output was found in reviewed correction/translation adapters.
This does not prove every model or plugin harmless. Review imported dictionaries,
results and profile files as untrusted documents.

## 8. Installer, Dependencies And Existing Ci

Installer bundles have manifest hashes and extraction checks including linked/traversal/
duplicate/reserved members and size limits. Existing-location/version preflight, owned
file lists, rollback snapshots, ownership-aware model removal and process identity
checks limit accidental destructive actions. Elevation uses protected broker boundaries.
Hash verification protects against changes relative to the trusted manifest; replacing
both executable and manifest at the distribution source remains a supply-chain threat.

uv.lock/revision pins make builds/models more reproducible; they also retain vulnerable
versions until intentionally reviewed. ML checkpoints can invoke complex deserialization;
official pinned provenance and manifests reduce but do not remove malicious-model risk.
This review did not load hostile weights. F08 covers advisories; native FFmpeg/CUDA/AMD/
.NET/WebView vulnerabilities need their own inventory/version review beyond pip-audit.

Current .github/workflows/distribution.yml has two public-only standard-runner jobs,
contents:read, SHA-pinned actions, persist-credentials:false, bounded job times and
seven-day temporary artifacts. It builds and performs model-free/native startup tests,
not private-corpus transcription. No new CI run or workflow mutation was requested here.
No production attestations/OIDC permissions or release publishing gates were implemented.
Unsigned early releases are the owner's accepted distribution plan; this is distinct
from accepting all security findings. Provenance will not substitute for Windows signing
or vulnerability review. Stages 4–5 remain blocked by the owner's sequencing instruction.

## 9. Findings And Proposed Response

Likelihood refers to the conditions stated, not measured incident rates. All decisions
below are PENDING OWNER REVIEW. Proposed acceptance is not recorded as acceptance.

### F01 — Default dependency telemetry conflicts with privacy contract
Priority/severity: HIGH privacy/contract issue. Confidence: HIGH for code/default;
actual network transmission in a production run: UNTESTED.
Evidence: installed pyannote/audio/telemetry/config.yaml metrics_enabled:true;
telemetry/metrics.py creates an OTLP exporter to otel.pyannote.ai/v1/traces and tracks
pipeline initialization/application. Pipeline calls include duration and speaker-count
parameters. App source has no explicit PYANNOTE_METRICS_ENABLED opt-out. HF_HUB_OFFLINE
in some diagnostic/AMD paths does not disable pyannote telemetry in all processes.
Sources: src/ewp_transcripts/engines/pyannote.py:106; engines/whisperx.py:114;
installed dependency evidence copies; probe-results.json/pyannote_telemetry.
Threat/impact: local processing can emit undisclosed usage/session metadata contrary to
the documented no-telemetry expectation. Network operator sees connection metadata.
No raw audio/transcript content was established in the inspected telemetry attributes.
Proposal: enforce opt-out before every relevant lazy import in CLI/GUI/native/worker/
diagnostic/setup paths; explicitly disable HF telemetry too; test with a network trap
and qualify actual inference without changing pins unless necessary. Reconcile docs.
Residual: explicit install/provider traffic and OS components remain separate.

### F02 — Bearer header may cross redirect trust boundary
Priority/severity: HIGH conditional credential disclosure. Confidence: HIGH for
stdlib mechanism and application call sites; actual provider redirect/exfiltration:
NOT OBSERVED. Likelihood depends on malicious/misconfigured/compromised endpoint.
Sources: openrouter_adapter.py:193,210; translation_openrouter.py:194;
web_corrections.py:260,299; contrast engines/openrouter.py:57 and installer checks.
PROBED: a fake Authorization header survived a redirect from an HTTPS host to a different
HTTP host. No actual HTTP request was sent. POST 302 behavior can become GET; the test
does not establish forwarding an entire transcript/audio body to the new host.
Proposal: shared no-redirect or strict same-origin HTTPS transport for every credentialed
provider/readiness request, with status/host/scheme and no-secret-error regressions.
Residual: the deliberately configured original endpoint still receives the key.

### F03 — Filename interpolated into innerHTML
Priority/severity: LOW–MEDIUM UI markup injection; no confirmed arbitrary JavaScript.
Confidence: HIGH for unsafe sink, MEDIUM for complete user-assisted path. Exploitability
depends on a controllable candidate basename, more plausible with POSIX/imported data.
Source: web_assets/app.js:168 clearCorrectionForResult uses shortName(candidatePath)
inside table.innerHTML. shortName at line 72 does not HTML-escape. Candidate identities
are paths/workflow data, not hardcoded labels. Strict CSP limits script/resource use.
PROBED: synthetic episode<img src=x>.json parses as an img element. This parser-only
test did not execute JavaScript or demonstrate exfiltration/DOM-clobbering exploitation.
Proposal: construct DOM cells and assign filename with textContent; add a targeted
malicious-label test. Confirm the full supported workflow reachability while fixing.

### F04 — Provider response reads are not uniformly size-bounded
Priority/severity: MEDIUM availability issue under malicious/misconfigured provider.
Confidence: HIGH static; resource-exhaustion attack not run.
Sources: openrouter_adapter.py:210; translation_openrouter.py:194;
lm_studio_adapter.py:443; translation_lm_studio.py:383,407 use unbounded read().
Readiness has a 1 MiB cap; cloud ASR has 16 MiB cap, so not all transports are affected.
Impact: excessive response allocation/JSON parsing can freeze or terminate a session;
timeouts do not cap bytes. Trusted local servers reduce probability, not maximum size.
Proposal: bounded reads and clear sanitized oversize errors in shared HTTP adapters;
test slow/oversize and ordinary responses without paid calls.

### F05 — Plaintext persistence, host-dependent permissions and retained copies
Priority/severity: MEDIUM privacy exposure on shared/synced storage; some aspects are
deliberate recovery tradeoffs. Confidence: HIGH for source/probe, host ACLs UNKNOWN.
Sources: state.py:53; storage.py:31; workdirs.py:94; web_workspaces.py:198;
revision_audit.py:28; correction_state.py:50; translation_state.py:48;
installer/manager.py:82,1844,1878. Many sensitive files are already 0600/dirs 0700.
PROBED under synthetic umask 022: managed state/output directory 0755, manager metadata
0644, workspace file 0600. Test used a private parent: no real user's data was exposed.
Do not infer world-readable transcripts or secrets from that metadata-file mode alone.
Impact depends on ancestors, group membership, Windows ACLs and chosen output location.
Recovery media, audit/resume text, failed work, backups and retained work-state increase
the number/lifetime of copies. Store-backed keys do not encrypt these files.
Proposal: inventory and document deletion/retention; use private defaults for app-owned
state/capability directories; inspect Windows per-user/shared-install ACL behavior;
avoid silently changing deliberate shared output directories. No blanket encryption
feature is proposed without a separate design. Accept recoverability knowingly.

### F06 — Loopback is reachable by other local clients, not per-user authenticated
Priority/severity: MEDIUM for trusted single-user desktop; potentially HIGH confidentiality/
integrity on an untrusted multi-user host. Confidence: HIGH architectural/static.
Sources: web_server.py:322,664,694,875; web_workflows.py:52. /api/v1/session supplies
the CSRF token to clients with an allowed Host. A non-browser process can set Host/Origin
and obtain/use that token. This is not a remote unauthenticated internet listener claim.
Impact: another reachable local client can use ordinary API actions in the backend user's
filesystem/provider session. Browser CSRF protections and runtime-control authentication
do not supply OS-user authentication to every API endpoint. Same-user malware already
has broad access; another local OS user is a separate consideration.
Proposal: explicitly support only trusted single-user loopback deployments, or design a
per-launch capability handshake/authentication for all API/bootstrap access and native
renderer binding. Owner chooses whether that larger hardening is in release scope.
Never expose this server through a port forward/reverse proxy as a multi-user service.

### F07 — Cloud privacy and offline semantics need accurate, limited claims
Priority/severity: MEDIUM–HIGH depending on recording sensitivity; external-provider
processing is an intentional opt-in tradeoff. Confidence: HIGH for requests/options,
provider-account-specific policy UNKNOWN.
Sources: engines/openrouter.py; openrouter_adapter.py:136;
translation_openrouter.py:145; correction_consent.py:83; translation_consent.py:46.
No general ZDR/data-collection/region enforcement found. Third-party logs and onward
provider processing are outside the app's deletion control. Explicitly approved remote
LM Studio can still communicate in application offline mode (synthetic probe).
Proposal: factual policy/consent text; distinguish local model, loopback API, remote API
and cloud; evaluate optional stricter routing later if needed, without promising provider
behavior. User chooses data and lawful authority to upload; this report assigns no
unverified legal controller/processor role and claims no legal compliance.

### F08 — Advisory matches require reachability and compatibility triage
Priority/severity: UNRESOLVED; individual items can differ greatly. Do not assign a
single Critical score from a count. Confidence: HIGH that scanner returned matches;
correctness/app exploitability/installed platform applicability NOT fully established.
Observed output: 165 raw records / 13 packages / 145 package-plus-primary-ID entries /
143 global connected alias groups. Alias grouping is bookkeeping, not independent
vulnerability validation. Some aliases overlap across lightning package names.
See section 10 and full machine-readable evidence.
Proposal: prioritize actual production imports, checkpoint loading and downloader/file
handling; match advisory affected functions and versions to the shipped platform; verify
vendor patches; upgrade in bounded compatible batches or record a reasoned owner-approved
exception. Requalify model/runtime/GPU behavior if pins change. A lockfile scan alone
does not cover .NET/WebView/FFmpeg/CUDA/AMD native libraries or the complete EXE contents.

### F09 — Development access has concentrated same-user trust and incomplete governance
Priority/severity: MEDIUM operational risk; HIGH impact if a write-capable development
identity or release-relevant account is compromised. No compromise was detected/proven.
Confidence: HIGH for local metadata and SSH identity, LOW for inaccessible service policy.
The repository SSH channel authenticates as a repo-scoped deploy key. A Git credential
helper of type store is also configured for possible HTTPS use; its presence is not
proof of an active PAT. Separate tool-service identity/scopes/retention remain unknown.
Workspace/private-corpus/.git/.codex dirs were group-writable; home 0750 limits traversal
but group membership/trust and VM backup/SSH ingress policy were not fully established.
Proposal: owner confirms service-side permissions, trusted VM/group access, credential
rotation/revocation/recovery and backups; prefer narrowly scoped credentials, maintain
a separate deliberate release approval and review helper configuration before HTTPS use.
No keys were rotated or access revoked. Details and unknowns are in section 11.

## 10. Dependency Advisory Triage Inventory

All counts below are raw scanner records; the full evidence preserves IDs, aliases,
descriptions and suggested fix versions. These are scanner/vendor claims to investigate,
not automatically approved upgrades or proof of executable attack paths.

Package                Lookup pin    Raw  Initial relevance / next verification
aiohttp                3.14.3         17  Library client use; Python GUI is not its HTTP
                                         server. Separate server advisories from client.
certifi                2026.7.22       2  CA-bundle changes can affect HTTPS dependencies;
                                         verify actual TLS trust store on each platform.
filelock               3.32.2         12  Downloader/cache locking relevant; app lifecycle
                                         locks differ. Check shared-dir/symlink premises.
lightning              2.6.5           2  Diarization ML dependency; checkpoint loading
                                         differs from training/restore APIs.
multidict              6.7.1           1  Transitive HTTP dependency; identify affected
                                         operations rather than assume network reachability.
nltk                   3.10.1         64  Tokenizer data is used; many corpus readers /
                                         other parsing features may not be reachable.
opentelemetry-api      1.44.0          2  Dependency telemetry exists (F01); trace-header
                                         parsing reachability needs separate assessment.
pillow                 12.3.0         42  Numerous image-codec paths; no ordinary audio
                                         workflow decoding every affected image format.
pytorch-lightning      2.6.5           1  Check overlaps with lightning advisory aliases.
setuptools             83.0.0          1  Build/install surface; distinguish runtime from
                                         installation of a hostile wheel.
torch                  2.8.0           9  Actual CUDA pin 2.8.0+cu128; model loading and
                                         tensor APIs relevant; not all operations exposed.
transformers           4.57.6          9  Runtime alignment/model path versus training/
                                         conversion/checkpoint APIs; major upgrade risk.
urllib3                2.7.0           3  Downloader/HTTP dependency; proxy and streaming
                                         options must match actual call paths.

Result normalization: certifi/lightning/nltk/transformers include repeated primary IDs;
aliases can join records across names. dependency-summary.json has both counts. No
package was silently skipped by the scanner, but conditional/dev entries are a superset
of any installed platform. The requirements lookup intentionally omitted hashes; it
queries names/versions rather than installing these dependencies. Existing uv.lock hashes
were NOT removed or changed. A scanner warning about unhashed lookup requirements does
not mean the production lockfile is unhashed.

No update, remediation, download of ML models or requalification was performed. A next
approved triage should produce per-advisory applicable/not-applicable/uncertain decisions
with references; do not accept or reject all 143 groups as a single undifferentiated risk.
Native bundled component and .NET dependency advisories remain an explicit coverage gap.

## 11. Development Vm: Identity, Capabilities And Compromise Tradeoffs

11.1 Observed local context
Linux review context, UID/EUID 1000, not root. Home 0750; workspace/repository/.git/
private-corpus-root/.codex observed 0775. The home ancestor restricts traversal, so those
0775 modes do not prove anonymous world access to the corpus. Trusted-group membership
and group-write consequences still matter. Sandbox group IDs included mapped values;
do not infer a complete real host group roster from that output.
~/.ssh is 0700; SSH config/private key/authorized_keys are 0600. Public key 0644.
Known-host verification was enabled for the authentication test. No SSH_AUTH_SOCK was
present in the inspected shell environment; no active forwarding/agent was inferred.
No conventional gh hosts.yml or ~/.git-credentials file was found. That does not exclude
tokens in other locations, another process, a custom helper file or a tool service.

Read-only unsandboxed metadata probe: effective capabilities zero; NoNewPrivs=0 and
Seccomp=0 for THAT execution. sudo -n -l failed. This establishes neither passwordless
root availability nor its permanent impossibility; password-required/config-dependent
privilege paths were not tested. Managed execution sandbox/approval rules are an added
tool boundary, not full isolation of a Linux account or evidence about every process.
TCP listeners included wildcard port 22 and several loopback services; no GUI port 8765
was listed at that instant. Firewall reachability, SSH login policy, key owners, backups,
snapshot retention, disk encryption and hypervisor/provider access were not verified.
The observed mount was ext4 with nosuid,nodev; these flags do not prove encrypted storage.

11.2 Authentication/capability matrix

CHANNEL: shell Git origin
Observed: git@ewp-transcripts:Polikles/ewp-transcripts.git. SSH alias points to github.com,
User git, IdentityFile ~/.ssh/ewp-transcripts, IdentitiesOnly yes. Authentication greeting
was repository-scoped: Hi Polikles/ewp-transcripts! Authentication succeeded; GitHub's
normal no-shell exit code was 1. This is evidence for a repository deploy-key identity,
not a personal PAT used by this SSH channel. No repository mutation in the test.
Scope/limits: deploy keys are repository-scoped; read/write registration and account-side
policies were not queried. Prior workflow records show successful pushes, so development
push capability is operationally relevant; this read-only test did not independently
verify the current read_only setting. Git SSH does not itself supply general REST/API,
Actions admin, Pages, account or release-administration permissions.
Lifecycle: private key is VM-resident. Passphrase/expiry/rotation/revocation history is
UNKNOWN. Revoke the corresponding deploy-key registration and replace the local key
if needed; do not merely delete a local file and assume GitHub access is revoked.

CHANNEL: shell HTTPS credential helper
Observed: helper type store configured; helper arguments not emitted. Origin is SSH,
so helper configuration does not show that origin currently uses a PAT. Conventional
~/.git-credentials absent. Custom/XDG locations and payloads were not opened.
Tradeoff: git-credential-store is a plaintext credential storage mechanism if used;
its actual contents, PAT type/scopes/expiry and use remain UNKNOWN. Do not call it an
active leak or an encrypted vault. Decide whether this convenience is needed before
future HTTPS operations. A PAT used there would be independent of the SSH deploy key.

CHANNEL: connected GitHub/API tool service
Observed: a separate connected tool interface exposes repository/workflow/artifact and
other GitHub functions. Tool names are capabilities offered by the interface, not proof
that every operation is authorized on this repository/account. Prior workflow operations
are distinct from a Git push. Current review did not use a mutation via this service.
UNKNOWN: whether the underlying identity is GitHub App/OAuth/PAT, actual granted scopes,
where the service holds tokens, refresh/expiry/revocation and provider-side retention.
No VM filesystem inventory can prove these service-held credentials absent or safe.
Owner should inspect the connection and GitHub authorized-app/token settings, not paste
tokens into this report. Revocation may require both tool-service and GitHub-side action.

CHANNEL: existing GitHub Actions
Observed source: workflow declares contents:read, no OIDC/attestation issuance, public-only
jobs and non-persisted checkout credentials. Ephemeral workflow token differs from both
VM SSH key and tool-service identity. Actual repository/organization default policies,
environment protection, billing and all service-side branch restrictions were not read.
No current API-access success was used as proof of owner-admin or workflow-write scope.

CHANNEL: local shell/Codex execution and inbound VM access
Observed: same UID owns repo/corpus/key/report paths. Managed sandbox allows narrower
workspace writes and controls escalated operations, but approved execution and ordinary
account software can access a much larger trust domain. SSH port 22 listening does not
show internet exposure or weak authentication; server/firewall configuration remains
unknown. authorized_keys existence is not a complete inbound-access audit.
Tradeoff: same-user malicious code can alter source, read accessible recordings/reports,
invoke an SSH key and affect future builds. A write-capable repo credential can amplify
that into supply-chain compromise. A tool connector may have a different/wider scope.
Narrow deploy keys reduce account-wide scope but do not remove repository-write impact.

11.3 Developer/assistant data handling
Private corpora, test outputs, reports and tool histories must remain outside Git and
public CI. Files supplied to an assistant/tool can leave the VM through that tool even
without an app transcription upload. This review avoided recording/key payloads but
does not certify provider-side assistant conversation/history retention or local .codex
auth/history contents; those were deliberately not opened. OS permissions do not protect
against the same account, VM administrator, backups or authorized external tooling.
Temporary authenticated artifact download URLs can themselves be sensitive capabilities;
do not log or persist their query credentials in public evidence.

11.4 Proposed owner-confirmable controls, not changes already made
Confirm: who can log into/administer/snapshot the VM; trusted group members; disk/backup
encryption/retention; deploy-key write flag and rotation/revocation owner; HTTPS helper
need; tool identity/scopes/revocation; branch protection and release approval boundaries.
Consider separating development/private corpus from release credentials and limiting
connector scopes. Keep recovery instructions offline. No additional paid service or
automatic credential rotation is proposed as an implicit requirement.

## 12. Evidence And Reproducibility

Original private bundle directory modes: parent/review/evidence 0700, report/evidence files 0600.
These permissions cover this VM's local files, not copies downloaded/shared by the owner.

Evidence files:
- source-manifest.json: hashes of cited source and inspected installed pyannote files;
  source commit and the reviewed-source inventory.
- pyannote-telemetry-config.yaml, pyannote-telemetry-metrics.py,
  pyannote-core-pipeline.py: pinned installed implementation supporting F01.
- probe-results.json and probes.py: synthetic checks, no provider/recording payloads.
- pytest.log: complete model-free test result and warnings.
- audit-requirements.txt, dependency-pins.json, dependency-audit.json/log and
  dependency-summary.json: exact advisory lookup inventory/output/normalization.
- vm-inventory.json, vm-extended.json and ssh-identity.json: sanitized metadata.
- tracked-secret-pattern-scan.json: 802 current tracked text files ≤2 MiB inspected
  for selected HF/OR/GitHub/private-key-header patterns, zero matches. Heuristics do
  not cover all secret forms, Git history, large/binary/untracked files or validity.
- SHA256SUMS.txt: integrity inventory for this review bundle, not a digital signature.

Source references above are repository-relative and tied to the baseline; resolve with
git show <baseline>:<path>. Line numbers are navigation aids, not current-HEAD guarantees.
Synthetic inputs are deliberately disposable. To repeat probes, copy probes.py to a
fresh private scratch directory and inspect it first; it uses the fixed repository path
and its own script directory for synthetic state/results. Run with the app environment.
Do not run it directly inside this retained evidence directory or target a real install.
The retained probe script is evidence, not an app test change.

Selected primary references, checked 2026-11-27:
- pyannote telemetry mechanism/opt-out: https://github.com/pyannote/pyannote-audio
  (The copied installed 4.0.7 source, not a moving README, establishes the pin's default.)
- HF telemetry/offline/implicit-token controls:
  https://huggingface.co/docs/huggingface_hub/package_reference/environment_variables
- CPython redirect implementation:
  https://github.com/python/cpython/blob/v3.12.13/Lib/urllib/request.py
- pip-audit methodology/limits: https://github.com/pypa/pip-audit
- GitHub deploy-key scope/management:
  https://docs.github.com/en/authentication/connecting-to-github-with-ssh/managing-deploy-keys
- Plaintext store helper: https://git-scm.com/docs/git-credential-store
- Provider policy: https://openrouter.ai/privacy
- Provider ZDR routing feature:
  https://github.com/OpenRouterTeam/docs/blob/main/guides/features/zdr.mdx

External documentation is context, not proof of the user's account configuration or
observed network behavior. Statements about app behavior rely primarily on code/probes.

## 13. Owner Decision Register And Next Sequence

The entries below are the proposals delivered with the first review. Owner responses received 2026-11-28 are recorded after them. No implemented fix or successful second review is implied by an approved proposal.

D1 / F01: propose fix before release. Approve disabling dependency telemetry across
all application paths and reconcile the no-telemetry/offline claim. After changes,
require model-free import/worker regressions and an available real-run network check.
D2 / F02: propose fix before release. Approve a consistent redirect policy for
credentialed HTTP, with synthetic redirect/status/no-secret tests and no paid traffic.
D3 / F03–F04: propose bounded hardening batch: safe DOM filename rendering and response
caps. Relevant UI/transport regressions; no new model/hardware campaign just for these.
D4 / F08: propose advisory reachability triage first, then select compatible upgrades
or explicit exceptions. Do not approve blind major ML upgrades from this inventory.
Native dependency advisory coverage also needs a bounded follow-up inventory decision.
D5 / F05: decide private app-state defaults/data-deletion guidance and accept the
necessary plaintext/recoverability/backups limits. Windows ACL verification requires
available Windows checks; broader encrypted-workspace design is a separate scope.
D6 / F06: choose documented trusted single-user deployment for now, or approve broader
API capability authentication before release. The latter is a more substantial change.
D7 / F07: accept explicit provider processing under accurate warnings/policy, or request
stricter provider-routing controls. Confirm whether any required provider/account policy
can actually be guaranteed; do not infer it from this app's settings.
D8 / F09: confirm inaccessible VM/account/tool settings and choose any access hardening;
do not send secret values. Existing SSH evidence is sufficient to identify that Git
channel, but not every GitHub/tool channel's credential type or scope.
D9 / PRIV-01: review Appendix A as a factual starting point. Approve final policy only
after selected fixes and factual gaps are resolved. No need to accept a policy that
still describes a privacy defect as if it were the intended final product.

Order agreed by owner:
1. Read this general report and discuss factual corrections.
2. Owner chooses fixes, scope and explicit risk exceptions; implement only that agreed
   batch, validate it and update this report's evidence/residual risks.
3. Reconcile and approve the privacy policy; EN first, then the agreed PL/docs treatment.
4. ONLY AFTER acceptance of 1–3: start production attestations/release enforcement.
5. Then prepare distribution/index and the concrete release candidate/checklist.
No publication of this report/policy, public release, CI permission changes or release
work may be inferred from delivery of this review. Framework applicability/mapping is
a separate later report. Signing is deferred under the existing owner release policy.


## 14. Owner decisions and review contract — 2026-11-28

These responses authorize remediation and investigation. They do not record acceptance of every unresolved risk. First-review findings F01–F09 above remain the baseline, even after fixes.

| Decision | Authorized work / boundary | Status at v1 archival |
| --- | --- | --- |
| D1 / F01 | Verify official telemetry terms. Prefer automatic default-off when permitted; otherwise provide user control. Check all identified telemetry modules from Settings and before processing. Repair unexpected reactivation and emit a conspicuous, content-free warning in the processing report. | Research/implementation authorized, not yet verified. |
| D2 / F02 | Review and harden all applicable HTTP paths, including local paths, preserving workflow. Protect credentials and endpoint boundaries. | Authorized. |
| D3 / F03–F04 | Apply safe rendering and transport bounds. Record what changed, how, why, and before/after test evidence. | Authorized. |
| D4 / F08 | Per-advisory assessment against this application: known issue, actual affected feature, why applicable/not applicable/uncertain, available fixes and compatibility. Bring material decisions back to owner. | Authorized; raw counts are insufficient. |
| D5 / F05 | Minimize unnecessary path/text disclosure and harden owned state. Prepare Windows scenarios/scripts for the owner’s workstation where required. | Authorized; workstation execution remains pending. |
| D6 / F06 | Trusted single-user physical machine; no application multi-account system. API keys/secrets belong to the Windows/OS user account. Other local software/malware is not a boundary the app can fully defend. Prioritize unintended egress. | Deployment scope clarified; no broader multi-user auth feature requested. |
| D7 / F07 | Research provider privacy controls and stable/fixed routing for the chosen model. Disclose unverifiable provider retention/training promises and other limits explicitly. | Research/hardening authorized; any remaining routing-policy choice must be explicit. |
| D8 / F09 | Owner states: one VM per project; this project VM has no unrelated project/service access. Hyper-V VM runs on the owner’s workstation; owner alone connects via SSH using Windows Terminal. | Owner-supplied facts, distinct from independently inspected service-side grants. |
| D9 / PRIV-01 | Preserve current policy form as TXT in docs, marked draft. Reconcile with implemented changes before final approval. | Draft form accepted; final release policy not yet approved. |

Third-party code is a security boundary: reviewing our adapters and configuration cannot guarantee its implementation, tests or behavior. Consider supported newer versions and project-owned adapters where they solve the actual issue without breaking the workflow; no blind major dependency upgrade.

Every tradeoff in subsequent reports must state what exposure remains, why a narrower implementation was chosen, who accepted it and what evidence/limits apply. Distinguish functional/workflow defects from security/privacy-only defects. “Local” does not authorize unnecessary disclosure of filenames or transcript text.

### Report versioning and completion

- Each report revision is a separate commit. This v1 preserves the first-review scope, findings and performed/not-performed evidence.
- Intermediate reports belong in `docs/security/archive/`. Only the final general report belongs directly in `docs/security/`; the final EN report must have a corresponding PL version.
- No push until the final report. No attestation/distribution work before acceptance of stages 1–3.
- Final report must compare first and subsequent reviews: scope of each review, original findings, remedial steps and rationale, exact tests/results, new findings, residual risks, explicit acceptance and unresolved items. Preserve F01–F09 IDs throughout; do not erase a finding because it was fixed.
- Windows/outbound-network checks may run on the owner’s workstation using prepared scripts. Pending tests must remain pending, rather than become an assumed pass.
- Framework-specific studies follow closure of this general report.
