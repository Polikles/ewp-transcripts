# Current tasks and backlog

Reviewed **2026-12-07**, against public **0.29.9**, accepted owner trials, release records and
security report v20. Release publication and the EN/PL website update are complete; there is no
pending publisher/Pages action. [Closure](docs/checkpoints/2026-12-07-release-0299-pages-live.md).

This is the current action list. Earlier status narratives and unchecked historical steps are
[archived exactly](archive/project-status/2026-12-07-plan-review/README.md).
[Review/evidence](docs/checkpoints/2026-12-07-plan-reconciliation.md) explains the reconciliation.
The [roadmap](docs/99-roadmap-v2.md) describes scope/dependencies.

## Selected next sequence — 2026-12-07

1. **DOC-WORKFLOW-01:** workflow documentation EN/PL and matching offline help.
2. **PRIV-LOC-01:** privacy-policy revision after the workflow documentation; prepare reviewed
   EN/PL text, preserve prior approved versions and obtain owner approval before publication.
3. **SEC-02:** applicable-framework review, then separate local EN security mapping/documentation.
   Review project-specific applicability/evidence/gaps first; owner review before publication.

This selects the order, not a new release, website edit or approval of unwritten policy/report
text. Start DOC-WORKFLOW-01 in the fresh session; it is authorized but not implemented yet.
Other backlog items below remain later and have no newly selected relative order.

## Completed

| Item | Delivered scope and evidence |
| --- | --- |
| Core workflow | Local/cloud ASR, mixed-model queues, source/translation review, dictionaries, verified exports, cancellation/retry and saved-work recovery. Native Windows and browser/CLI share one core. [Product scope](docs/01-product-scope.md). |
| Native window and installer | Window size/position/Snap, personalization, theme-aware startup/close, close/save feedback, left-column player; operation-specific install/update/repair/model/rollback/removal paths. [Windows](docs/NATIVE_WINDOWS_APP.md), [distribution](docs/DISTRIBUTION_PLAN.md). |
| AMD support | Experimental Windows ASR adapter and installer acknowledgement delivered. No physical AMD inference qualification. [AMD](docs/AMD_EXPERIMENTAL.md). |
| SEC-01 / PRIV-01 | General security review EN/PL v20 and corrected privacy policy EN/PL v2 approved/public; policy effective 2026-12-03. [Public documents](docs/security/README.md). |
| F01–F11 remediation/review | Known telemetry opt-outs/checks; HTTP/DOM/storage/cloud hardening; dependency/VM review; explicit language preparation/cache-only diagnostics; optional limited main-browser filter, repair/uninstall checks. Accepted residual limits are listed below, not silently marked fixed. [Final findings](docs/security/2026-12-03-security-privacy-review-EN-v20.md#6-findings-first-state-remediation-evidence-and-residual-state). |
| REL-01–REL-04 / WEB-01 | Public releases, final-byte attestations, immutable GitHub assets, per-version indexes, actual anonymous download checks and owner-only publication/Pages workflows. Latest 0.29.9 is fully verified/live. [Release records](releases/README.md). |
| DOC-SCOPE-01 / DOC-REL-01 / WEB-02 / WEB-COPY-01 | Public-document scope/hardware/singular-PL review, package README EN then PL, approved website corrections and live verification. Current website copy/layout is frozen unless separately approved. |
| GUI-PROFILE-01–03 / GUI-PLAN-01 | Stable profile imports, palette normalization, active versus selected saved-work identity, save-on-close and per-episode pre-queue plan recovery. Owner Windows trials passed; unavailable cross-machine paths are not inferred. [Profile](docs/checkpoints/2026-12-04-profile-saved-work.md), [plans](docs/checkpoints/2026-12-04-plan-recovery.md). |
| GUI-ZOOM-01–03 / INST-HOST-02 | Zoom indicator/reset with constant-size controls, accepted 200% use, page-flow behavior from 175%, concise computer checks and corrected RAM/disk units. Public 0.28.2, owner PASS. [Release](docs/checkpoints/2026-12-05-release-0282-pages-live.md). |
| INST-01 / HWPOL-01 | Quick update / repair-reinstall / newer-installer entry, full Other actions, shared hardware classification. Delivered EXE behavior; Store-specific package/wizard is still future STORE-01. [Batch](docs/checkpoints/2026-12-04-four-features.md). |
| CLI FR-A05 / ADR-0017 | Content-based directory discovery, safe skips/probe reuse, managed CLI launchers and CLI/pipeline help reconciliation. Public 0.28.2. [Batch](docs/checkpoints/2026-12-04-four-features.md). |
| E05 — Ollama | Optional local correction/translation, model discovery/selection, explicit installed-server start, response validation/retry/provenance and setup instructions. Full owner workflow accepted and public in 0.29.9. [Acceptance](docs/checkpoints/2026-12-07-ollama-owner-pass.md), [release](docs/checkpoints/2026-12-07-release-0299-pages-live.md). |
| Durable profiles/dictionaries | Separate folders outside outputs, named profile files, readable dictionary folders, supplied dictionary editions, stable repeated import and backup/transfer instructions; public 0.29.9. Dictionary-assisted comparison was performed; it is not an independent linguistic-quality benchmark. [Backups](docs/gui/backups.md). |

## Documentation/policy sequence and other bounded follow-ups

- [ ] **DOC-WORKFLOW-01:** Add a described workflow diagram to EN/PL user instructions and matching
  bundled help. Show local/cloud ASR, optional correction/translation, mandatory human review,
  verified exports and saved work; distinguish profiles/dictionaries from recordings/results.
- [ ] **PRIV-LOC-01:** At the next policy revision, explicitly name durable profiles/dictionaries
  locations. Existing policy categories still apply; prepare aligned EN/PL changes for owner
  review and record the actual modification/effective date. Preserve approved v2/report bytes.
  [Recorded delta review](releases/0.29.9/DATA_HANDLING_REVIEW.md).
- [ ] **GUI-ADV-PROMPT-01:** Add a profile-persisted Show advanced settings toggle, local-model
  correction/translation prompt editors and reset to preserved defaults. Export/import custom
  prompts with the profile; bind them to provenance/resume identity. Keep faithful numeric/
  speaker/source validation, consent and manual review. Other advanced controls require concrete
  scope; this is not permission to expose arbitrary internals. Owner UI/model testing is needed.
- [ ] **REL-AUTO-01 — remaining release automation:** Inventory which machine-checkable checklist
  items still need CI enforcement and automate justified gaps. Build/native/hash/attestation/
  publisher gates already exist; do not describe them as missing. Broader renderer/documentation
  and cumulative-changelog reviews still use retained evidence/manual assessment. Human acceptance
  stays explicit. Any workflow/cost/permission change requires a concrete reviewed proposal.

## Research tracks — SEC-02 follows the selected documentation/policy sequence

- [ ] **SEC-02:** Assess applicable frameworks, then prepare a separate local EN mapping
  (ISO 27001/42001, GDPR and justified additional candidates). Use project-specific applicability,
  evidence, gaps and tradeoffs. Owner review precedes publication; no framework assertion is
  inferred from the approved general security report. [Process](docs/SECURITY_REVIEW_PLAN.md).
- [ ] **STORE-01:** Feasibility/design for independent MSIX/Microsoft Store distribution by a solo
  individual developer: package identity, Microsoft signing, Store-managed updates, executable/
  GPU dependencies, state/model paths, permissions, CLI aliases and EXE↔Store coexistence/migration.
  Start without bundled speech models: cloud ASR/optional cloud correction, review/export, then
  an explicit Settings model-install wizard on qualifying hardware. Reuse shared hardware advice,
  with separate cloud/local listing requirements. Prototype only after feasibility/owner go-ahead.
  [Research plan](docs/MSIX_STORE_PLAN.md).
- [ ] **SIGN-01:** Free OSS signing eligibility (for example SignPath), approval flow and possible
  Actions integration. No paid-certificate commitment or current release blocker. Credentials,
  private procedures and owner instructions stay outside Git; service/account actions need owner.

## Larger optional product changes — scope/design first

- [ ] **E11 — Alignment/timing:** Focused alignment/timestamp refinements; no manual timing editor
  and no scheduled comparative accuracy program. Define a concrete symptom/material before work.
- [ ] **R07 — Advanced channels:** Crosstalk/deduplication, explicit channel/speaker topology and
  surround, preserving sources, speaker ownership and legitimate repetitions.
- [ ] **R09-A — Bounded audio preparation:** Diagnose probable audio problems, normalize loudness
  and research useful feasible dereverberation. Keep it simple, outside a general audio-rescue project.
- [ ] **R09-B — Poor-audio attempt mode:** Separate mode/button for an automated original/prepared
  comparison, optional controlled readable-fragment composite and ONE repaired/composite audio
  export. Retain both canonical results/provenance; design the timeline/edit map and review before
  merging fragments. Depends on suitable audio-preparation support.
- [ ] **R10 — Subtitle extensions:** Additional formats, styling/authoring, platform presets and
  preview beyond the existing TXT/SRT/VTT/YTT/HTML exports. Select actual requested targets first;
  bilingual HTML remains removed.
- [ ] **R11 — Non-speech authoring / optional detection:** Extend timed-event authoring/styling;
  separately research an opt-in experimental sound detector (throat clearing, animal sounds, etc.).
  Document uncertain accuracy/false positives; do not promise a high-accuracy Whisper switch.

## Conditional work and explicitly unperformed validation

- [ ] **ART-DOC-01:** When the artist package arrives: integrate approved assets, UI regression and
  owner review, then complete illustrated EN/PL manuals/screenshots. Only the final-asset-dependent
  illustration work waits on the artist; unrelated tasks/releases are not blocked.
- Reference-material expansion and English/3+ speaker/timestamp/diarization accuracy checks are
  deferred until useful annotated material exists, without a scheduled benchmark campaign.
- Physical AMD and other/lower-VRAM NVIDIA inference tests are unavailable/not currently planned.
  Keep experimental/untested labels; no GTX 1070 test/collector work is reinstated.
- A full disconnected application workflow and separate Windows↔WSL/machine-transfer coverage
  remain unperformed where recorded. These are limitations, not failures of already accepted
  local profile/zoom/workflow tests or newly imposed release blockers. New targeted testing needs
  a defined purpose and available workstation/time.
- Dedicated-runtime/network-isolation work is only a possible fallback if a future requirement
  justifies it. No separate runtime is shipped or active next task. Its footprint, servicing,
  security updates and compatibility costs require explicit design/approval.

## Accepted limits — not unfinished promises

- Known telemetry settings are off/checked, but full offline/zero-egress operation is not guaranteed.
  The optional default-off AppId filter covers the measured main browser, not all children/OS
  brokers/Python. Configuration and functional checks do not prove every packet was denied.
- Third-party ML/software/vendor internals, provider retention and cloud ASR's variable provider
  remain trust boundaries. Cloud requests require deny; mandatory ZDR was not selected.
- Local profiles/work/results/resume files remain plaintext; credentials use the OS-user store
  when deliberately saved. This is a trusted single-user machine, not a multi-account hosted API.
- Ollama correction quality depends on model/material; few edits or more dictionary edits do not
  establish linguistic usefulness. Earlier invalid-response blockers were repaired and owner
  workflow tests passed. No automatic broad model benchmark or prompt loosening follows.

## Recurring obligations for every scoped change/release

These are procedures, not one-off unfinished features. Use [release policy](docs/RELEASE_POLICY.md)
and [the per-release checklist](docs/RELEASE_CHECKLIST.md).

- Review relevant component advisories/releases/whole-set compatibility during functional work
  and before delivery; include any future owned runtime. Pure planning edits do not rerun ML scans.
- Keep cumulative public changelog and concise EN Release description for ALL changes since the
  last PUBLIC release, now **0.29.9**, including unpublished candidates. Keep package README EN then PL.
- Reconcile actual package, instructions/offline mirrors, hardware, licenses/notices and privacy;
  record relevant automated/native checks and owner approval/exceptions.
- Preserve repeatable profile transfer and actual 200% zoom scenarios, credentials/consent
  exclusion, paused recovery and the left-column player. Record precise available test scope.
- Verify final-byte attestations, public downloads, immutable bootstrap URLs/hashes and actual
  Pages latest links; retain evidence beyond CI expiry and at least 2–3 released versions.
- Never change website copy/layout without prior owner knowledge and explicit approval. Version
  and new-release links may update automatically; other metadata needs its specific approval.
- Preserve installed CLI functionality and review its documentation after future CLI changes.

## Removed / outside the selected plan

Playback word/phrase or whole-block highlighting; separate less-technical-reader test stage;
human-versus-machine/review-time, PL↔EN quality, public-corpus/universal-dictionary and broad
model/quantization/hardware benchmark programs; GTX 1070/legacy-runtime tests/collectors; further
installer slimming/minimal downloader; local Scribe/MAI without public weights; Docker; bilingual
HTML; extra editorial/punctuation modes; speaker-count research; full model-catalog/favorites/
loading management; manual timing override; alternate translation chunking; owned input snapshots;
unselected scheduling/automatic maintenance; voice biometrics/cloning, clock-drift correction
and distributed/multi-GPU processing. DEB is a possible unselected future format, not a promised
pending deliverable. The retained sound-detection, Store and bounded-audio research above remain distinct.
