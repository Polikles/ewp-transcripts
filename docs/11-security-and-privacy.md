# Security and Privacy

This is a technical contract, not a complete user-facing privacy policy or a completed security
assessment. The owner-requested [review plan](SECURITY_REVIEW_PLAN.md) requires a general local
English report first, owner approval before publication, then framework applicability/mapping.
PRIV-01 tracks the missing consolidated policy. Requirements below must be checked against code;
they are not blanket assurance that every control works in all environments.

## 1. Threat model

The application may process unpublished podcasts, training recordings, and personal data. Primary risks include:

- accidental upload to an external service;
- exposure of Hugging Face/OpenRouter/API credentials in memory, environment, IPC or OS stores;
- leaving audio in temporary directories;
- overwriting results;
- writing full transcript text to logs;
- following symbolic links outside the intended input directory;
- concurrent writes to the same result.

## 2. Requirements

- the MVP pipeline runs locally;
- transcription performs no network requests in offline mode;
- no telemetry;
- HF model setup accepts a deliberately supplied transient token through the installer/setup
  environment; normal complete offline snapshots require no token. Review all transport/error paths;
- GUI OpenRouter session keys may be deliberately saved/read/deleted in the OS credential store
  (Windows Credential Manager/Linux Secret Service), with no plaintext fallback; inherited
  environment keys remain a separate source. See [current key behavior](gui/settings.md);
- secrets MUST NOT be serialized into workspaces/profiles/results/logs/reports. Transport to the
  intended provider is a separate authorized boundary, not permission to persist the key elsewhere;
- default logs do not contain transcript content;
- the work directory is private to the current user;
- symbolic links are not followed by default;
- final files are never overwritten;
- temporary files preserved after failure are reported to the user and can be removed explicitly.

## 3. Network use

Explicit network operations and modes must be distinguished:

- explicit model downloads;
- installation/runtime dependency downloads and user-triggered connection/provider checks;
- explicitly selected cloud ASR audio transfer, or correction/translation text transfer, with
  separate scoped consent and offline enforcement. A key check is not upload consent;
- future update checks only with consent and outside the MVP.

`transcribe` in offline mode should configure libraries so that missing models cannot be downloaded implicitly.

### Implemented provider boundaries

Cloud LLM/API use is never an offline operation. It must be explicitly selected and must
show a clear data-transfer warning before transcript content leaves the machine. In an
interactive session the choices are: reject and continue without the cloud operation,
accept once, or accept persistently. Persistent consent is scoped to the exact provider,
endpoint, operation class, and warning-policy version; changing any of them prompts
again. Non-interactive correction/translation uses the documented explicit consent mechanism.
GUI audio/text confirmations and restored workspace/profile state have their own scoped behavior;
never infer consent merely from loading work, finding a key or an earlier CLI consent record.

A loopback/local LLM API is preferable for privacy but is still a separate process and
API boundary. The application cannot guarantee what that server logs, retains, or
forwards. Local API use therefore displays a distinct warning with the same reject,
accept-once, and scoped persistent-consent choices. Documentation must not call a local
API bulletproof or equate it with an in-process offline model.

LM Studio's developer log may display complete request and response bodies, including
full transcript chunks. Those logs are private transcript artifacts: do not expose them
on shared infrastructure, do not include them in ordinary benchmark evidence, and apply
an explicit local retention/deletion policy. Hosting the API on the same private machine
reduces exposure but does not change this logging behavior.

Loopback is the default LM Studio boundary. A non-loopback LAN/VPN/Tailscale-like server
requires a dedicated configuration or CLI opt-in and an additional network-transfer
warning. Plain HTTP may rely on protection supplied by the underlying private overlay;
the application does not verify that protection. Persistent consent remains scoped to
the exact endpoint identity, and a changed address prompts again.

Strict offline mode blocks cloud endpoints. Secrets and consent records must never be
written to canonical results, logs, audits, or revision content. Revision provenance may
record provider/model/endpoint kind and a non-secret endpoint identity.

## 4. Paths in JSON

`results.json` stores source paths for reproducibility. Paths may themselves be sensitive, and user documentation must state this clearly.

A future publication/redaction mode may remove or pseudonymize paths from shared copies, but the canonical local MVP result retains them.

## 5. Supply chain

- installation from a lockfile;
- preference for official sources;
- no automatic prerelease use;
- local vulnerability scanning as part of the release gate;
- dependency upgrades in dedicated pull requests with audio-quality regression tests;
- backend versions recorded in every result.

Early public releases may be unsigned under [release policy](RELEASE_POLICY.md). Production build
attestations are prioritized but not implemented by this documentation task; they establish
verifiable provenance, not a Windows trusted signature or an absence of vulnerabilities.

## 6. Policy and review gaps

The consolidated user policy must explain actual data locations/content, retention/deletion after
success/failure/crash/uninstall, local plaintext files and OS protections, source-path metadata,
optional external transfers/provider responsibility, installation traffic, consent/credential
controls and project contact. Do not invent encryption, deletion guarantees or third-party retention.
SEC-01 verifies these mechanisms at code/process/OS/network/supply-chain levels and records threats,
tradeoffs and residual risk. Reports remain LOCAL/EN until the owner approves publication.

## 7. Internal review and current hardening

Owner-reviewed baseline [v1](security/archive/2026-11-28-security-privacy-review-EN-v1.md) is archived. Intermediate reports each get a separate local commit; no push until the final report. Final EN and corresponding PL reports will retain the first findings and compare subsequent scope, fixes, tests, new findings and explicit residual-risk decisions. Framework studies follow closure of the general review. The [policy TXT](security/privacy-policy-draft-EN-v1.txt) remains a draft.

Known dependency telemetry is disabled through supported process-scoped opt-outs at package startup and in installer/setup children. Settings/CLI can verify and restore controls without ML imports or network I/O; queue/job checks record unexpected reactivation as `TELEMETRY_REACTIVATED_DISABLED`. This validates known configuration, not all third-party behavior or prior packets. pyannote documents opting out explicitly, including in the [pinned 4.0.7 README](https://github.com/pyannote/pyannote-audio/blob/4.0.7/README.md#telemetry); [HF](https://huggingface.co/docs/huggingface_hub/package_reference/environment_variables) and [Xet](https://huggingface.co/docs/hub/main/en/xet/telemetry) support the corresponding opt-outs. No global OS preferences or other applications' telemetry settings are changed.

Provider correction/translation/readiness transports reject redirects and cap actual response reads. Loopback text APIs bypass inherited proxies. Local is a trust boundary, not permission to disclose paths or text unnecessarily; dynamic filenames use text nodes, default worker logs avoid recording identifiers, and owned state uses private atomic files. [Windows scenarios](security/windows-validation-scenarios.md) cover remaining host/egress verification.

Owner deployment scope is a trusted single-user physical machine; no app multi-account service or broader API-authentication feature is requested. OS credentials remain per OS user. Loopback is not per-user API authentication; do not expose the GUI publicly. This tradeoff preserves the desktop workflow and does not claim resistance to malware already executing on the trusted host.

All OpenRouter payloads now request `data_collection=deny` with no weaker-policy fallback. Owner chose deny-only, not mandatory ZDR. The ASR endpoint does not support per-request provider pinning: variable routing remains explicitly accepted to preserve cloud ASR, with a warning. Costs are bounded against all catalog routes rather than a falsely assumed provider allowlist. Provider declarations/retention remain outside independently verifiable app control. Text correction/translation now require an explicit model-bound downstream provider selection. The request uses only/order with that slug, no provider fallback, and deny. Changing model invalidates the selection; route changes invalidate exact persisted consent and resume fingerprints. Provider lists are fetched only by an explicit unauthenticated metadata action. `allow_fallbacks=false` alone never constituted a provider selection.

Third-party media/ML/network/native code is an explicit boundary. Our code/configuration/tests cannot establish its implementation quality or universal safety. Checkpoints are trusted-code inputs: inspected pyannote loading uses `weights_only=False` and Lightning loading. Dependency advisory relevance must name the actual function/path, not equate a scan count with confirmed exploits. Pins remain unchanged in this batch; compatible updates need separate runtime qualification.

For CLI correction, choose `--openrouter-provider <slug>` with `--model <model>` or configure:

```toml
[correction.openrouter_routes]
"google/gemini-2.5-flash" = "google-ai-studio"
```

The route is bound to that exact model. Old persisted consent without a matching route does not
authorize the new scope; review and grant consent again. This consent format adds an optional
route field while preserving readability of older records. A base provider slug can match several
variants/regions of that provider; choose a full variant/region tag when that distinction matters.
Neither selection nor deny independently verifies the provider's actual storage behavior.
