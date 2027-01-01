# Current tasks and backlog

Updated **2027-01-01** after [publication of 0.31.6](docs/checkpoints/2027-01-01-release-0316-published.md).
All eleven public downloads and nine attestations are verified. EN/PL Pages deployment is pending.
**0.30.0 is an internal release only** and will not be published. Keep its artifacts and
[test record](docs/checkpoints/2026-12-27-release-0300-ready.md) for comparison.

See the [local implementation and checks](docs/checkpoints/2026-12-30-windows-implementation.md).
All 22 Windows items are closed. The [trial record](docs/checkpoints/2027-01-01-windows-acceptance.md)
distinguishes owner tests, automated checks and untested cases.
See the [roadmap](docs/99-roadmap-v2.md) for dependencies and the
[workstation checkpoint](docs/checkpoints/2026-12-29-windows-work-plan.md) for evidence,
test cases and agreed behavior. [Earlier planning history](archive/project-status/2026-12-07-plan-review/README.md).

## Agreed work order after release preparation

1. **PRIV-LOC-01** Review the updated EN/PL v3 drafts for project storage and retention before separate publication.
2. **GUI-ADV-PROMPT-01** Add editable local prompts, defaults and profile support.
3. **R11-MUSIC-01 + R11** Investigate ASR hallucinations together with sound event detection.
4. **DOC-SCREEN-01** Add application screenshots to the README, EN/PL manuals and offline help.
5. **R07 + R09-A + R09-B** Combine channel handling, crosstalk control and local audio preparation and rescue. See the [audio plan](docs/99-roadmap-v2.md#local-audio-rescue).
6. **R10** Extend subtitle formats, styling and preview.
7. **REL-AUTO-01** Identify and automate remaining release checks.

All other work remains unscheduled and unranked. Detailed sections below group tasks by topic.
See the [roadmap](docs/99-roadmap-v2.md#agreed-work-order) for scope and dependencies.

## Windows trial follow-up

The owner accepted [0.31.4](docs/checkpoints/2026-12-31-stage-exports.md) on the workstation.
The playback panel spacing change is included in public 0.31.6.

The [0.31.3 test update](docs/checkpoints/2026-12-31-stereo-queue.md) follows the
[0.31.2 trial](docs/checkpoints/2026-12-31-windows-followup.md). The owner confirmed
an ASR result with unassigned words now exports. The stereo error was a separate case.

- [x] Identify the open project before deleting it and distinguish retained files from the deleted save.
- [x] Arrange selection and batch export actions by stage. Verify mixed and partially approved batches.
- [x] Keep local dual mono on one channel and fall back per job for distinct stereo.
- [x] Pause waiting jobs and change language and speakers without decoding media on save.
  Verify original hashes when dispatching. Keep explicit starts for paused and cloud jobs.
- [x] Move batch selection into Status and allow removal from the saved project list.
  Check missing recordings, shared copies and retained originals.
- [x] Account for long output paths, split long TXT turns and explain unresolved speakers.
  Keep the narrow caption-credit rule separate from the broader music assessment.
- [x] Owner confirmed single-speaker stereo fallback, waiting job edits, active project removal,
  shared-file protection, block playback across restart and TXT paragraphs on three 30–60 minute
  recordings. Multi-hour playback and paragraph quality were not assessed in that trial.

### 1. Unblock saving and editing

- [x] **WIN-01** Treat each file as a separate recording by default. When names share an
  episode prefix, list the matching files and ask whether they are tracks of one episode.
  For more than two matches show a checkbox beside each filename. Group only the checked
  tracks after explicit confirmation. Keep each unchecked file as its own queue entry.
  Confirm the processing plan separately. Test four speakers on four tracks and three of
  four tracks selected. Cover long titles, portable IDs, collisions and `GUI_PATH_REJECTED`.
- [x] **WIN-02** The owner traced the blocked save to a falsely rejected filename pattern.
  Rejected paths and unfinished identifiers remain editable across save and restart.
  Native close and draft protection checks passed. The owner confirmed resolution in 0.31.4.
- [x] **WIN-03** Keep the active field, caret, selection, scroll and pending edits through
  autosave in source and translation review. Test a one-character edit, a pause of about one
  second, continued typing during a slow save and recovery after restart.

### 2. Projects, storage and large recordings

- [x] **WIN-04** Put a clickable **Project: name** above the recording queue in the left
  column. List saved projects and offer **New project** with name and results folder.
  Save or resolve current work before switching. Reopen the right queue and drafts without
  clearing settings, mixing projects or starting jobs automatically.
- [x] **WIN-05** Organize app-managed project files under `workstate/` and `intermediate/`.
  Group saves separately from reviews, revisions, candidates, audits and other processing
  files. Keep older paths readable and document recovery and backup of both layouts.
- [x] **WIN-06** Use sibling folders under the chosen project results directory. Store
  `*_results.json`, `*_segments.json` and `*_transcript.txt` in `asr/`, explicit transcript
  and translation exports in `exports/` and retained audio in `audio/`. Keep intermediates
  app-managed. Distinguish raw, unverified and verified exports, prevent name collisions
  and document both default and custom destinations.
- [x] **WIN-07** Reference original Windows media by path. Eliminate full recording copies
  during selection, staging, autosave, processing and restore. Check disk use with two large
  videos and a 77-item queue. Keep existing saved copies readable.
- [x] **WIN-08** Hold a read lock on each active source during processing. Release on
  completion, cancellation or error. Detect changed, moved, missing or locked files before
  use and offer safe recovery without silently substituting content.
- [x] **WIN-09** Retain audio extracted from video by default in the project's `audio/`
  folder. Allow opting out per project. Play the corresponding interval for any selected
  transcript block, including after reopening. Use original audio inputs directly where
  possible and keep temporary processing files separate.
- [x] **WIN-22** Before deleting saved work, name the selected save, warn that its exclusive
  intermediate files and extracted audio will also be deleted, and remind the user to
  back up exported transcripts and translations first. Offer cancel and explicit deletion.
  Keep shared files. After deletion, report each retained filename and the name of every
  other save that still uses it. Protect originals, ASR results and exports. Switching
  projects, clearing the current view or removing a recent entry must never trigger cleanup.

### 3. File selection and feedback

- [x] **WIN-10** Fix blurred text in the native **Add files** picker. The owner confirmed
  the WPF picker is sharp on the affected display with 0.31.0.
- [x] **WIN-11** Accept Explorer drops across the recording queue from the heading through
  the empty-state message. Owner confirmed the enlarged target in 0.31.4.
- [x] **WIN-12** Show progress during file selection, probing, planning, staging and project
  operations. Owner confirmed the feedback works in 0.31.4.
- [x] **WIN-13** Show one filename per line in the queue and **Selected** summary.
  Shorten long names in the middle with `...`, retain suffixes and extensions, and make the
  full name accessible. Display shortening must never change paths or IDs.

### 4. Review and translation

- [x] **WIN-14** Keep the edited area visible after both **Separate selected text** and
  **Split at cursor**. Put focus on the intended new control without jumping up the page.
- [x] **WIN-15** Allow the first block of a section to merge with the last block of the
  preceding section. Handle single-block sections and speaker conflicts. Verify undo, redo,
  save, reopen, playback, preview and export with original timing and attribution intact.
- [x] **WIN-16** Keep the **Transcript text** label clear of the active field's focus outline.
- [x] **WIN-17** Show **Source (speaker label)** read-only for each translation unit.
  Use the source speaker ID when there is no display name. Check renamed and unknown speakers.
- [x] **WIN-18** Default spellchecking to off in correction and translation text fields,
  including dynamically rebuilt fields. Consider a simple opt-in control.

### 5. Connections and visual consistency

- [x] **WIN-19** Use an intentionally saved OpenRouter key by default when needed after
  restart, including translation **Check connection**. Preserve explicit session choices,
  forget and clear actions, and separate transmission consent. Exercise a mock credential
  store and provider, including absent and inaccessible keys.
- [x] **WIN-20** Vertically center the colored status indicator beside **Check connection**
  in every connection state.
- [x] **WIN-21** Owner accepted the layout after testing two further recordings.
  Automated measurements cover 128 stage layouts and focused editor checks. The subsequent
  sidebar change adds space around the recording player and between its controls.

### 6. Training recordings and documentation

- [ ] **R11-MUSIC-01** Investigate spurious ASR text during musical intros, breaks and
  outros before scaling up. Assess music-only segments separately from speech over music.
  Preserve genuine speech and timestamps. See R11 below.
- [ ] **REF-PRIVATE-01** Consider the 77 recordings as a future private reference set only.
  Keep restricted recordings, text, derivatives and identifying screenshots out of public
  materials, Git, CI and external services. No benchmark run is scheduled.
- [ ] **DOC-SCREEN-01** Once the interface fixes are stable, capture the running application
  for the README and EN/PL instructions. Use safe examples, synchronize packaged help and
  verify screenshots render offline. This task is independent of final artist assets.

## Completed

| Item | Delivered scope and evidence |
| --- | --- |
| Core workflow | Local/cloud ASR, mixed-model queues, source/translation review, dictionaries, verified exports, cancellation/retry and saved-work recovery. Native Windows and browser/CLI share one core. [Product scope](docs/01-product-scope.md). |
| Native window and installer | Window size/position/Snap, personalization, theme-aware startup/close, close/save feedback, left-column player; operation-specific install/update/repair/model/rollback/removal paths. [Windows](docs/NATIVE_WINDOWS_APP.md), [distribution](docs/DISTRIBUTION_PLAN.md). |
| AMD support | Experimental Windows ASR adapter and installer acknowledgement delivered. No physical AMD inference qualification. [AMD](docs/AMD_EXPERIMENTAL.md). |
| SEC-01 / PRIV-01 | General security review EN/PL v20 and corrected privacy policy EN/PL v2 approved/public; policy effective 2026-12-03. [Public documents](docs/security/README.md). |
| F01–F11 remediation/review | Known telemetry opt-outs/checks; HTTP/DOM/storage/cloud hardening; dependency/VM review; explicit language preparation/cache-only diagnostics; optional limited main-browser filter, repair/uninstall checks. Accepted residual limits are listed below, not silently marked fixed. [Final findings](docs/security/2026-12-03-security-privacy-review-EN-v20.md#6-findings-first-state-remediation-evidence-and-residual-state). |
| REL-01–REL-04 / WEB-01 | Public releases, final-byte attestations, immutable GitHub assets, per-version indexes, anonymous download checks and owner-only publication/Pages workflows. Latest public version 0.29.13 verified. [Release records](releases/README.md). |
| GUI-MEDIA-IMPORT-01 / GUI-OPENROUTER-02 / DOC-WORKFLOW-01 | 0.29.13 delivered large-file selection by Windows path, translation model and routing controls, checked-key retention and the EN/PL workflow in the manuals and offline help. WIN-07 and WIN-19 address separate follow-up issues. |
| SEC-02 | Framework applicability and security mapping published in EN/PL for 0.29.9. [Assessment scope](docs/security/README.md). |
| Internal 0.30.0 | Batch export and correction, pause after a recording, explicit resume and external TXT review. [Scope and checks](docs/checkpoints/2026-12-27-batch-workflow.md). |
| DOC-SCOPE-01 / DOC-REL-01 / WEB-02 / WEB-COPY-01 | Public-document scope/hardware/singular-PL review, package README EN then PL, approved website corrections and live verification. Current website copy/layout is frozen unless separately approved. |
| GUI-PROFILE-01–03 / GUI-PLAN-01 | Stable profile imports, palette normalization, active versus selected saved-work identity, save-on-close and per-episode pre-queue plan recovery. Owner Windows trials passed; unavailable cross-machine paths are not inferred. [Profile](docs/checkpoints/2026-12-04-profile-saved-work.md), [plans](docs/checkpoints/2026-12-04-plan-recovery.md). |
| GUI-ZOOM-01–03 / INST-HOST-02 | Zoom indicator/reset with constant-size controls, accepted 200% use, page-flow behavior from 175%, concise computer checks and corrected RAM/disk units. Public 0.28.2, owner PASS. [Release](docs/checkpoints/2026-12-05-release-0282-pages-live.md). |
| INST-01 / HWPOL-01 | Quick update / repair-reinstall / newer-installer entry, full Other actions, shared hardware classification. Delivered EXE behavior; Store-specific package/wizard is still future STORE-01. [Batch](docs/checkpoints/2026-12-04-four-features.md). |
| CLI FR-A05 / ADR-0017 | Content-based directory discovery, safe skips/probe reuse, managed CLI launchers and CLI/pipeline help reconciliation. Public 0.28.2. [Batch](docs/checkpoints/2026-12-04-four-features.md). |
| E05 — Ollama | Optional local correction/translation, model discovery/selection, explicit installed-server start, response validation/retry/provenance and setup instructions. Full owner workflow accepted and public in 0.29.9. [Acceptance](docs/checkpoints/2026-12-07-ollama-owner-pass.md), [release](docs/checkpoints/2026-12-07-release-0299-pages-live.md). |
| Durable profiles/dictionaries | Separate folders outside outputs, named profile files, readable dictionary folders, supplied dictionary editions, stable repeated import and backup/transfer instructions; public 0.29.9. Dictionary-assisted comparison was performed; it is not an independent linguistic-quality benchmark. [Backups](docs/gui/backups.md). |

## Other bounded follow-ups

- [ ] **PRIV-LOC-01:** EN/PL v3 drafts await separate owner approval. Reconcile profile,
  dictionary, backup, retention and local API descriptions with any new project storage.
  Preserve public v2 and record the actual effective date when v3 is published.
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

## Research tracks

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

## Product changes requiring design

- [ ] **E11 — Alignment/timing:** Focused alignment/timestamp refinements; no manual timing editor
  and no scheduled comparative accuracy program. Define a concrete symptom/material before work.
- [ ] **R07 + R09-A + R09-B** Deliver [channel handling and audio rescue](docs/99-roadmap-v2.md#local-audio-rescue) together.
  - **R07** Reduce microphone crosstalk while preserving genuine repetitions, speaker
    identity and synchronization. Assess channel mapping, deduplication and surround.
  - **R09-A** Evaluate local tools for speech intelligibility and ASR, including NVIDIA
    Broadcast as a possible aid. Cover loudness, dereverberation and automatic and manual
    settings. Consider cloud tools only if they work without a subscription.
  - **R09-B** Add an entry below Dictionaries, with CLI equivalents where practical.
    Compare original and prepared audio. Store the processed file locally in `audio/`
    and let the user keep it. Preserve both transcripts and their provenance. A possible
    composite of readable fragments requires a time map and review before merging.
- [ ] **R10 — Subtitle extensions:** Additional formats, styling/authoring, platform presets and
  preview beyond the existing TXT/SRT/VTT/YTT/HTML exports. Select actual requested targets first;
  bilingual HTML remains removed.
- [ ] **R11 — Sound event detection** Assess optional recognition of sounds such as throat
  clearing or animal calls alongside R11-MUSIC-01. Document false positives and missed speech.
  Further event styling and authoring are unscheduled.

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
  last PUBLIC release, now **0.31.6**, including changes in any subsequent internal candidates.
  Keep package README EN then PL.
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
