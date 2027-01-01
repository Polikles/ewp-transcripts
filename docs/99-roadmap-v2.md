# Roadmap and project work

Updated **2027-01-01** after the public 0.31.6 release.
The [task list](../TODO.md#windows-trial-follow-up) tracks individual outcomes.
The [workstation plan](checkpoints/2026-12-29-windows-work-plan.md) records the agreed behavior.
The [implementation checkpoint](checkpoints/2026-12-30-windows-implementation.md) records
the actual tests and remaining gaps. [Earlier plans](../archive/project-status/2026-12-07-plan-review/README.md)
retain their original scope.

## Completed foundation

<a id="13-gui"></a>

The delivered application has local/cloud ASR, mixed-model queues, source/translation review,
dictionaries, verified exports, cancellation/retry, saved-work recovery, personalization,
managed installation and native Windows/browser/CLI interfaces. Experimental AMD ASR is
implemented; physical AMD inference remains unqualified.

| Public delivery | Completed additions |
| --- | --- |
| 0.27.0 | First public release, approved general security report EN/PL v20 and privacy policy EN/PL v2 (effective 2026-12-03), final-byte attestations and managed distribution. Required Pages site subsequently deployed. |
| 0.27.2 | Profile/saved-work fixes and per-episode pre-queue plan recovery; package README EN then PL, public-document/hardware/author-voice review and approved website corrections. |
| 0.28.2 | Zoom indicator/reset and constant-size controls, accepted 200% use, scrolling from 175%, concise hardware checks, Quick update, shared hardware classification, content-aware CLI discovery and installed CLI/help. |
| 0.29.9 | Ollama correction/translation and explicit installed-server start, local-model discovery, long-response/numeric validation and bounded retry, durable/readable profiles/dictionaries, stable repeated imports and EN/PL Ollama/backup/transfer help. |
| 0.29.13 | Large-file selection by Windows path, OpenRouter model selection and routing for translation, checked-key retention, layout changes and DOC-WORKFLOW-01 in the EN/PL guides and offline help. |
| 0.31.6 | Named projects, original recording paths and Explorer drop, durable batch pause and export, text-only external corrections, timed block playback, revised storage and EN/PL backup guidance. |

[Public release and Pages verification](checkpoints/2026-12-17-release-02913-published.md)
covers 0.29.13, 11 anonymous downloads, nine attestations and 17 website resources.
[SEC-02](security/README.md) is published in both languages and covers 0.29.9.
The public privacy policy remains v2.

**0.30.0 will stay internal.** It added the 300-recording queue, batch exports and correction,
pause after the current recording, explicit resume and external TXT review.
Keep the [original build evidence](checkpoints/2026-12-27-release-0300-ready.md) and
[internal changelog](../CHANGELOG.md). The next identifiable build needs a distinct version.
The 0.31.6 changelog and English release description include all changes since public 0.29.13.
The next public comparison starts at `v0.31.6` (`9bf577113373e1bebdcd71604481764025d9351b`).
[Publication verification](checkpoints/2027-01-01-release-0316-published.md).

## Agreed work order

After the 0.31.6 release, use the following order. The remaining items have no assigned date or priority.

| Order | Work | Scope |
| --- | --- | --- |
| 1 | PRIV-LOC-01 | Reconcile the EN/PL privacy policy drafts with current storage, deletion, backups and local processing. Review before publishing. |
| 2 | GUI-ADV-PROMPT-01 | Add advanced local correction and translation prompts with reset and profile transfer. Preserve source, speaker and number checks. |
| 3 | R11-MUSIC-01 + R11 | Investigate unsupported ASR text and sound event detection together. Separate music without speech from speech over music. Test quiet and overlapping voices before making any filtering decision. |
| 4 | DOC-SCREEN-01 | Capture the stable interface with safe examples for README, bilingual guides and offline help. |
| 5 | R07 + R09-A + R09-B | Develop channel handling, crosstalk control and [local audio rescue](#local-audio-rescue) together. |
| 6 | R10 | Add subtitle formats, styling and preview. Choose target formats and players first. |
| 7 | REL-AUTO-01 | Assess gaps and automate suitable remaining release checks. Keep owner approval explicit. |

### Local audio rescue

- Start with local processing. Compare tools by speech intelligibility and transcription accuracy.
  A less natural listening sound can be acceptable when it makes the words easier to recognize.
  Check weak voices, overlapping speakers, leakage between microphones, echoes and long recordings.
  The owner recovered two recordings with heavy crosstalk using NVIDIA Broadcast. Evaluate it as
  a possible aid. Compatibility, licensing and automation remain to be checked.
- Put **Audio rescue** directly below **Dictionaries** in the left column. Offer an automatic
  mode and adjustable settings for loudness normalization, dereverberation, crosstalk and
  other supported processing. Expose the same operations through the CLI where practical.
- Preserve the original and the timing of the recording. Compare the original with processed
  audio and keep the provenance of each transcript. Store processed audio locally alongside
  retained video audio in the project's `audio/` folder, under a distinct filename. Offer a
  retention choice and cover playback after reopening, shared-file protection and cleanup.
- Assess optional cloud tools only if they work without a subscription. Document any per-use
  charges and data transfer before considering an integration. Keep the local path independent.

## Proposed Windows work sequence

The following table records the completed Windows work and the related follow-ups.
The [agreed work order](#agreed-work-order) above sets the current priorities.

The first local changes cover separate recording intake, opt-in track groups, recovery,
projects, media references and locks, review editing, saved keys and responsive layout.
The [0.31.0 internal update](checkpoints/2026-12-30-windows-update.md) adds managed
storage, export routing, retained audio and deletion with shared-file checks.
The [0.31.2 follow-up](checkpoints/2026-12-31-windows-followup.md) covers missing speaker
assignments, long subtitle exports, the full drop area, plan rows, job settings and layout.
The [0.31.3 update](checkpoints/2026-12-31-stereo-queue.md) adds stereo fallback, faster
queue edits, cleanup from the project list, long-path handling and paragraph breaks.
The [0.31.4 update](checkpoints/2026-12-31-stage-exports.md) clarifies active project
removal and provides separate batch exports for unreviewed and verified recordings.
The [0.31.4 trial](checkpoints/2027-01-01-windows-acceptance.md) closed the remaining
Windows checks. The sidebar player spacing fix follows the test build.

| Order | Work | How to check it |
| --- | --- | --- |
| 1. Protect work | WIN-01–03. Require confirmation before grouping tracks, validate generated IDs, fix save and close failures and retain focus during autosave. | Check separate jobs and one confirmed multitrack episode through planning and restart. Pausing mid-edit leaves the caret and later edits intact. |
| 2. Projects and media | WIN-04–09 and WIN-22. Add project creation and switching, organize results, use locked path references and warn before deleting saved work. | Reopen old work, resume a paused queue and play individual blocks. Check custom destinations, disk use, cancellation and deletion with shared files. |
| 3. File intake | WIN-10–13. Fix picker DPI, add drag and drop from Explorer, show progress for blocking steps and list filenames on separate lines. Shorten long names in the middle. | Picker and drop follow the same path-based workflow. Check each outcome with large inputs, including cancellation, duplicates and partial failures. |
| 4. Review | WIN-14–18. Preserve position after both split actions, merge across sections, fix label overlap, show read-only speaker labels in translation and default spellchecking off. | Long drafts remain editable across saves. Joined sentences retain speaker and timing information through playback, preview and export. |
| 5. Providers and layout | WIN-19–21. Reuse saved credentials on demand, center connection indicators and audit alignment across the application. | Check first use after restart with local doubles. Review actual native screens in EN/PL, narrow and wide, through 200% zoom. |
| 6. Training and guides | R11-MUSIC-01, REF-PRIVATE-01 and DOC-SCREEN-01. Investigate music-related ASR errors, retain the private reference option and capture the corrected interface. | Assess speech preservation before large-scale use. Collect publication-safe screenshots after UI acceptance. A private benchmark is optional. |

### Recording selection

Each selected file starts as one recording. For a common prefix such as `s0e01` in
`s0e01-Szymon.wav` and `s0e01-Damian.wav`, show the matching filenames and ask whether they
belong to one episode. Keep them separate unless the user confirms grouping.

With more than two matches, show a checkbox for each file. **Combine into one episode**
groups only the selected tracks on the same timeline. Four checked files can represent four
speakers in one episode. Checking three of four produces a three-track episode and one
separate recording. Keep every unchecked file as an independent job. Apply the same rule
to the picker and drag and drop. Build the processing plan from that choice, then ask the
user to confirm the plan before adding jobs to the queue.

### Project storage and playback

The left-column project selector opens existing work or creates an empty project with
a name and results destination. Reuse the saved-work and recent-project catalogs where possible.
Resolve unsaved changes and active jobs before switching. Keep project names separate from
recording identity. Keep profiles and dictionaries available across projects.

| Location | Contents in new GUI projects |
| --- | --- |
| App-managed project area, `workstate/` | Named saves, autosave, queue order and recovery information. |
| App-managed project area, `intermediate/` | Reviews, immutable revisions, candidates, translation artifacts, audits and other processing state. Keep durable records in backups. |
| Project results, `asr/` | Canonical `*_results.json` and automatic `*_segments.json` and `*_transcript.txt` outputs when enabled. |
| Project results, `exports/` | Explicit transcript and translation exports. Keep source, language and verification status distinguishable, including raw and unreviewed batch exports. |
| Project results, `audio/` | Retain audio extracted from video by default for playback of any selected transcript block, including after reopening. Allow a per-project opt-out. Use original audio inputs directly where possible. |
| Original recording location | Reference the file by path. Validate its identity and hold a read lock during processing. Release the lock on every exit path. |

Use the same three results subfolders with default and custom destinations. Keep temporary
processing audio in the work directory. Document backups across drives. Preserve legacy saved
paths, existing revisions and old managed sources. Cover the missing-drive and moved-file
cases. Browser uploads without a usable local path need a separate fallback. Preserve the
CLI and imported canonical JSON workflows.

### Deleting saved work

WIN-22 adds a confirmation step for deleting a saved state. Identify the save and warn that
the operation also removes intermediate files and extracted audio used only by that save.
Remind users to back up exported transcripts and translations before proceeding. Allow
cancellation without changes.

Keep files referenced by any remaining save. After deletion, show one entry per shared file
with its filename and the names of the saves that still use it. Distinguish intentional
retention from a deletion error. Preserve original media, ASR results, exports and unrelated
files. Switching projects or removing a recent entry does not delete saved work.

### Training audio and screenshots

R11-MUSIC-01 is a focused part of R11. Test for invented words during musical intros,
intermissions and outros while retaining speech that overlaps music. Use suitable unrestricted
examples first. The possible 77-recording private reference set must stay local and outside
Git, CI, provider requests, public examples and screenshots. No broad benchmark is scheduled.

DOC-SCREEN-01 follows the UI fixes. Capture the running app with safe sample projects for
the README and EN/PL manuals. Include project creation, queue intake, review, translation
and locating exports. Verify the packaged help can display the illustrations offline.
Final artist-dependent illustrations remain a separate task.

## Other bounded follow-ups

| Item | Scope | Responsibility / dependency |
| --- | --- | --- |
| PRIV-LOC-01 | EN/PL v3 drafts cover durable profile and dictionary locations, backups, retention and the local API. Recheck storage descriptions after project changes. | Separate owner review and publication decision pending. Keep v2 in effect until publication. |
| GUI-ADV-PROMPT-01 | Advanced-settings toggle; editable local correction/translation prompts, reset to preserved defaults, profile export/import and provenance/resume binding. | Agent designs/implements/tests; owner agrees UI/scope and runs targeted real-model checks. Preserve faithful validation/manual review. |
| REL-AUTO-01 | Identify and automate remaining machine-checkable release-checklist gaps beyond existing build/native/provenance/publisher gates. | Agent assesses gaps first; owner approves material workflow/cost/permission changes. Human decisions stay manual. |

## Independent research tracks

| Item | Deliverable and boundary | Required owner participation |
| --- | --- | --- |
| STORE-01 | MSIX/Microsoft Store feasibility and design for a solo individual developer: signing/updates, executable dependencies, writable state/models, CLI, coexistence/migration and local-model wizard. [Research plan](MSIX_STORE_PLAN.md). | Account/publisher decisions and prototype go/no-go, later Store/Windows tests. No Store package/submission is delivered. |
| SIGN-01 | Free OSS signing eligibility and a possible owner-approved Actions flow. | Service/account/identity decisions, signing approval. No paid-certificate commitment or current release blocker; credentials/private procedures stay outside Git. |

The proposed initial Store package has no speech models: cloud ASR and optional cloud correction,
with existing review/export and an explicit Settings wizard to add local models on qualifying
hardware. EXE remains an independent channel. The existing shared hardware classification can
be reused, but the Store-specific package, wizard and update/migration path are **not implemented**.
DEB is only a possible unselected future format.

## Product changes requiring design

| Item | Retained scope | Dependencies / verification |
| --- | --- | --- |
| E11: alignment/timing | Focused improvements to alignment/timestamps; no manual timing editor. | Define a specific symptom and representative material; targeted owner audio review. |
| R07: advanced channels | Crosstalk/deduplication, explicit channel/speaker topology, surround; preserve legitimate repetitions and sources. | Design identities/channel mapping and suitable material; targeted regression/owner review. |
| R09-A: local audio preparation | Diagnose audio problems and evaluate loudness normalization, dereverberation and other tools for speech recognition. | Test intelligibility and ASR on suitable material in the joint R07/R09 phase. |
| R09-B: audio rescue | Compare original and processed audio, offer local retention, preserve both transcripts and their provenance. | Coordinate with R07 and R09-A. A possible composite export requires timing and edit mapping plus manual review. |
| R10: subtitle extensions | Additional formats, styling/authoring, platform presets and preview beyond delivered TXT/SRT/VTT/YTT/HTML. | Choose actual target formats first; export/compatibility tests. Bilingual HTML is removed. |
| R11: non-speech authoring and optional detection | Assess sound event recognition together with R11-MUSIC-01. Timed-event authoring and styling remain separate unscheduled options. | Measure false positives and missed speech on representative material. |

## Conditional work and unperformed validation

- **ART-DOC-01:** artist package → approved integration → UI regression/owner review → complete
  illustrated EN/PL manuals/screenshots. Only final-asset-dependent illustration waits for this;
  ordinary documentation, workflow diagrams and releases are independent.
- **SEC-02** Revisit applicability if distribution, pricing or AI functionality changes.
  Possible follow-ups include documenting vulnerability intake and release recovery, tracking
  model changes and checking support-channel retention. No follow-up is scheduled.
- Physical AMD and other/lower-VRAM NVIDIA inference tests are unavailable/not currently planned.
  Keep experimental/untested labels. No GTX 1070 campaign or collectors are reinstated.
- English/3+ speaker/timestamp/diarization accuracy and reference-material expansion wait for
  suitable annotated material, without a scheduled benchmark/human-comparison program.
- Full disconnected app use and separate Windows↔WSL/machine-transfer coverage remain unperformed
  where recorded. Local profile and actual 200% zoom checks already passed within their stated
  scopes; repeatable release scenarios do not imply every platform combination passed.
- A dedicated browser runtime is only a possible later isolation fallback, not an active task
  or shipped component. Adoption needs separate evidence/approval and explicit size/security-
  servicing/update/compatibility costs. [Maintenance policy](COMPONENT_MAINTENANCE.md).

## Recurring obligations and responsibility

The agent can prepare scoped analysis, code, documentation and synthetic test tools. The owner
selects the next batch, approves material design/privacy/risk choices and public releases, performs
account/identity actions and runs necessary Windows/real-audio checks. Do not repeat unrelated
accepted tests for planning changes.

Each feature batch/delivery reviews components/advisories/compatibility; each release reconciles
cumulative changelog, concise EN release notes, README/instructions/offline mirrors, hardware,
licenses/notices/privacy and relevant regressions. Retain profile-transfer/actual 200% zoom
scenarios, exact final-byte attestations, immutable downloads/bootstrap URLs, independent public
checks, Pages links and durable evidence. These procedures are ongoing, not missing one-time
features. CLI changes require corresponding installed-CLI/pipeline documentation review.

## Settled distribution and privacy boundaries

Binaries live in GitHub Releases; releases/ holds versioned metadata, hashes and links. Keep at
least 2–3 versions and review archival before breaking older URLs. Publisher/privacy/security
contact: Damian Szczęch, szczech.dam+transcripts@gmail.com; license contacts have their own purpose.

The general review/policy are approved/public. Known telemetry controls and hardening are delivered,
but full offline/zero-egress operation is not guaranteed. The optional default-off AppId filter
covers the measured main browser, not all children/OS/vendor paths; direct universal denial is
not proven. Third-party ML/software/vendor internals remain a boundary. These are accepted limits,
not uncompleted guarantees or an instruction to start an independent runtime project.

Cloud ASR keeps variable providers with data_collection=deny, without mandatory ZDR. Text cloud
operations require explicit per-model provider selection/consent. Local server logging and model
quality remain separate limits; successful correction generation is not a linguistic-quality score.
The deployment boundary is a trusted single-user machine and per-OS-user credential store;
local work/profile/result files are not encrypted by the app.

Website copy/layout requires prior owner knowledge and explicit approval. Only version/new-release
links may change automatically; other metadata needs its specific approval. No website edit is
part of this planning reconciliation.

## Removed / outside scope

Playback word/phrase/whole-block highlighting; separate less-technical-reader tests; broad human-
versus-machine/review-time, translation/public-corpus/universal-dictionary/model/quantization/
hardware benchmark programs; GTX 1070/legacy-runtime tests/collectors; more installer slimming or
minimal downloader; local Scribe/MAI without public weights; Docker; bilingual HTML; extra editorial/
punctuation modes; speaker-count research; full model-catalog/favorites/loading management;
manual timing override; alternate translation chunking; owned input snapshots; unselected
scheduling/automatic maintenance; voice biometrics/cloning, clock-drift correction and distributed/
multi-GPU processing. Do not restore these from historical snapshots.

## Historical identifiers

R01/R03 project/profile conveniences and R02/R08 native stream/picker/content discovery are delivered;
FR-A05/ADR-0017 and its CLI/docs follow-up are complete in 0.28.2. R04 cloud ASR and R12 native Windows
are delivered. R05/R06 are removed. R07/R09/R10/R11 remain the optional product work above.
R13 EXE/distribution/public release is delivered; STORE-01 is separate research. R14 selected
cleanup/aliases are delivered; unselected scheduling stays removed. R15 final artist assets are
conditional; required GH Pages is delivered. E01/E02/E06/E09 are delivered; **E05 Ollama is delivered
in 0.29.9**, not in progress. E03/E04/E07 are outside scope, E08/E10/E12/E13 removed, E11 retained.

## Historical scope records

<a id="current-next-actions--2026-11-26"></a>
<a id="owner-scope-and-current-status--2026-11-20"></a>
<a id="accepted-package-sequence--package-a-authorized"></a>

[Pre-reconciliation snapshots](../archive/project-status/2026-12-07-plan-review/README.md) and
[earlier documentation history](../archive/project-status/documentation-history-2026-12-04/README.md)
preserve original dates/evidence. They do not reopen completed gates or restore cancelled work.
