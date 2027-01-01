# Changelog

All notable changes to EWP-transcripts are documented here.

## Unreleased

## 0.31.6 — 2027-01-01

### Changes since public 0.29.13

This summary includes all internal builds from 0.30.0 through 0.31.5 and subsequent fixes.
**Back up saved work before updating.** Older versions cannot open workspace format 6.

#### Projects and recordings

- Create named projects with their own results folders. Switch saved queues and drafts without starting jobs. Remove unavailable or open projects with confirmation. After removing the open project, continue in a blank project without an extra browser prompt.
- Store saves and intermediate files in application state. Use `asr/` for automatic results including TXT, `exports/` for selected output formats and `audio/` for retained video audio. Existing queues keep their paths. Cleanup removes verified exclusive working files and managed copies, protects originals, ASR results and exports, and explains shared files or unavailable folders.
- Select original Windows files in a DPI-aware picker or drop them anywhere on the recording queue. Avoid duplicate media copies, reuse unchanged fingerprints and lock active sources against changes. Retain support for browser uploads and older copies.
- Start with separate recordings. Confirm which matching tracks belong to one episode, leaving unchecked files separate. Restore pending groups and editable recording IDs even after a plan is rejected. Show one plan row per job, progress and filenames that fit. Allow for Windows path limits, output suffixes and temporary files.
- Queue up to 300 recordings. Pause after the current recording, save the order and resume explicitly after a restart. Hold individual waiting jobs, edit language and speaker count without decoding media again and retry local jobs in a running queue. Cloud work requires renewed consent on resume.

#### Recognition, review and export

- For local single-speaker stereo, use one channel for dual mono and automatic speaker handling for distinct or ambiguous channels. Keep words without a resolved speaker under an editable label and show how many need review.
- Select completed recordings beside their status while ASR continues. Run batch LLM correction, pause after a recording and resume saved work. Reuse an intentionally stored OpenRouter key for connection checks and authorized operations. Keep separate cloud consent and clear-session controls.
- Compare an externally corrected UTF-8 TXT file up to 750 kB with the transcript. Resolve ambiguous edits side by side while preserving speakers and timing. Keep editing focus, undo history and newer edits through autosave. Split text in place and merge adjacent blocks across sections. Show speaker names during translation and turn off browser spellchecking in both editors.
- Listen to the selected block after reopening a project and optionally stop at its last timed word. Keep extracted video audio by default with a per-project opt-out. Improve spacing in the sidebar player, retain its speed menu and align controls and status indicators across window sizes and zoom levels.
- Export selected recordings as raw ASR, LLM drafts or verified revisions. Confirm skipping correction before choosing raw export formats. Before manual review, use each available LLM correction and ASR for the rest. Show eligible counts, check revision type and source, and report files written, skipped or failed per recording.
- Add paragraphs to long TXT turns and speed up subtitle exports for continuous speech. Flag an isolated, unattributed Polish Amara.org closing credit after a long pause in the GUI and CLI. Omit it from raw derivatives while preserving the original text for review.
- Update the English and Polish guides and offline help, including backups, speaker tracks and the difference between automatic TXT and optional queue exports. Expand the README with the podcast workflow, a stage screenshot, terminal download commands and Windows policy guidance.
- Update the locked urllib3 dependency to 2.8.1 for the upstream streaming security fix.

## 0.31.5 — 2027-01-01 (internal CI build)

- Consolidate changes since 0.29.13, document backups before opening workspace format 6 and
  update urllib3 to 2.8.1. The native test still checked the former workspace directory.
  The following candidate updates that test to check the actual managed catalog.

## 0.31.4 — 2026-12-31 (internal Windows test build)

- Identify the open project before removal and open an empty project on dismissal without a spurious unsaved-changes prompt. Report deletion of the save separately from retained working files and unavailable save folders.
- Put the checkbox to the left of the completed status. Click either the box or the status to select a recording.
- Keep LLM actions in Optional correction. Add Select all and Deselect all in correction and review. Show how many selected recordings have the required saved correction before exporting a subset.
- Export a mixed batch from available LLM corrections and remaining ASR results, or export only verified manual revisions. Validate revision type and base for every file and ignore audit files when finding saved revisions.
- Update the English and Polish offline guides, including two speakers sharing one mono track.

## 0.31.3 — 2026-12-31 (internal Windows test build)

- Compare stereo channels for a local single-speaker recording. Use one channel for dual mono and automatic speaker handling for distinct or ambiguous channels. Show the fallback on the completed job.
- Pause waiting jobs and reserve cancellation for running work. Save language and speaker count without decoding the recording again. Keep the final source check under the file lock. Move raw export selection to the Status column.
- Remove projects from the project list even when recordings are missing. Confirm cleanup and protect shared files, originals, ASR results and exports.
- Allow for Windows path length, long Unicode names, output suffixes and temporary files.
- Break long transcript TXT turns into paragraphs. Flag an isolated, unattributed Polish Amara.org closing credit after a long pause and omit it from raw derivatives. Preserve the canonical text, manual review and verified exports.
- Update the English and Polish offline guides for speaker attribution, job settings, exports and project removal.

## 0.31.2 — 2026-12-31 (internal Windows test build)

- Speed up SRT, WebVTT and styled subtitle exports for long, continuous turns. Preserve the existing scoring, speaker labels and timing rules.

## 0.31.1 — 2026-12-31 (internal Windows test build)

- Edit language and speaker count for waiting recordings or after cancellation. Recheck the plan before accepting changes. Retry can rejoin a live local queue. Paused and cloud jobs still require an explicit start or resume.

- Drop recordings on the entire queue. Show the planned sources, output and choices for each job in its own row. Separate queue actions, wrap controls, justify descriptions and use normal weight for the project name.

- Keep words without a resolved speaker in transcript exports, subtitles and review. Use a distinct editable label and show how many words need checking instead of failing after ASR.

## 0.31.0 — 2026-12-30 (internal Windows test build)

- Confirm removal of a save and its exclusive intermediate files and extracted audio. List files kept for other saved projects by name. Preserve originals, ASR results, exports and changed or unrecognized files.

- Keep extracted video audio in the project's `audio/` folder for review after restart. Opt out before planning. Use compatible original WAV files directly and optionally stop playback at the last timed word of a block.

- Store new GUI saves and intermediate work under the application state directory. Keep automatic results in `asr/`, verified exports in `exports/` and raw and unverified batch exports in separate subfolders. Existing queues retain their destinations.

- Center controls in the recording queue, editors and saved work. Wrap navigation and actions to fit the available width after zooming.

- Switch saved projects above the recording queue and create a project with a name and results folder. Save current work before switching, restore the selected queue without starting it and retain the previous queue if restoration fails.

- Merge adjacent transcript blocks across a section boundary. Confirm speaker changes and preserve the original word ranges for undo and redo across draft saves.

- Use the saved OS key for OpenRouter checks and authorized operations when no session or environment key is available. Clearing the session stops automatic reuse until explicit activation or restart. Cloud consent remains separate.

- Keep the edited area visible when splitting or separating text. Space labels away from focus outlines, show read-only speaker labels beside translation sources and turn off browser spellchecking in both editors.
- Keep each connection indicator centered beside its check button as the controls wrap.

- Show a gear and file counter while selecting, probing, planning and staging media. Show activity while listing, saving, switching or removing projects. List selected filenames on separate lines, shortening long names in the middle and keeping full names available on hover.

- Open the Windows file chooser in the DPI-aware desktop window. Drop multiple recordings or saved results onto **Add files** to use the same import and grouping steps.

- Preserve unfinished recording IDs in saved work after a rejected plan. Edit the ID after reopening, then plan again. Closing waits for media inspection and still requires a successful save.

- On Windows, protect each active queue recording against changes during processing. Stop the job if a track is unavailable or has changed.

- Reference original recordings selected in the Windows desktop app. Reuse unchanged file fingerprints during autosave and catalog refresh. Browser uploads and older managed copies remain supported.

- Keep the active text field, selection and undo history during draft autosave. Preserve edits typed while a translation save is in progress.

- Keep recordings separate by default. Confirm matching speaker tracks before planning, select a subset of 2–6 tracks and keep the remaining files separate. Saved work and profiles retain pending groups in workspace format 6. Keep a backup before updating as older versions cannot open format 6 saves.

## 0.30.0 — 2026-12-27 (internal release)

This build will remain internal. The next public changelog will include these changes since **0.29.13**.

- Queue up to 300 recordings. Select completed recordings for LLM correction or export while transcription continues on the remaining files.
- Export raw ASR from stages 1–3 after confirming that correction should be skipped for this export. Export unverified LLM drafts separately. The batch report lists files written, skipped and failed for each recording.
- Pause transcription or batch correction after the active recording finishes. Save the pending order and resume explicitly after restarting EwP or the workstation. Resuming cloud work requires fresh consent.
- Compare one externally corrected UTF-8 TXT file up to 750 kB with the open transcript. Resolve ambiguous changes side by side and save a review draft with the original speaker blocks and time anchors. The original ASR result stays unchanged.
- Update the English and Polish guides and offline help. Document the EwP podcast workflow in the README with a screenshot of the five stages, terminal download commands and a link to the Windows policy check instructions.

## 0.29.13 — 2026-12-17

Changes since public **0.29.9**:

- Add a live OpenRouter model list in translation and check the chosen model and hosting provider against available account and feature metadata. Explain routing rejections and submit each requested translation once.
- Keep an entered OpenRouter key in its masked field after checking it, ready for session use or secure storage.
- Align the recording selection controls and add space between transcription queue actions.
- Fix the Windows transcription picker so large files bypass the WebView2 upload path before planning.
- Add English and Polish workflow diagrams to the user manual and offline help and update the bundled Windows .NET runtime to 10.0.16.

## 0.29.12 — 2026-12-17 (test build)

- Add the OpenRouter translation model list and routing checks, retain a checked key in its masked field, and align transcription controls. The following candidate updates the Windows download test to await WebView2 completion.

## 0.29.11 — 2026-12-17 (test build)

Changes since public **0.29.9**:

- Fix the Windows transcription picker. EwP copies selected recordings directly from disk so large files bypass the WebView2 upload path before planning.
- Add an English and Polish workflow diagram to the user manual and offline help, covering input, queueing, manual verification, exports and recovery.
- Update the bundled Windows .NET runtime to the 10.0.16 security release.

## 0.29.10 — 2026-12-17 (test build)

- First build of the large-file picker fix, bilingual workflow help and .NET 10.0.16 update. The native regression test was refined for the following candidate.

## 0.29.9 — 2026-12-07

Changes since public **0.28.2**:

- Add Ollama as an optional local provider for transcript correction and translation, with explicit model selection, scoped consent and model-digest-bound provenance/resume. Ollama and its models are installed separately; EwP does not silently download a model or fall back to cloud processing.
- Discover local models automatically for Ollama and LM Studio, preserve a valid selection or choose the first alphabetical entry, and refresh a restored provider when its settings are opened. Improve local-provider labels, Polish consent text, connection feedback and the shared Refresh/Start action row.
- Start an installed local Ollama server explicitly from Windows provider settings, with loopback binding and cloud features disabled for the new process. Native EwP closes a server it started; an independently started server is left running.
- Improve faithful Ollama correction for longer, multi-speaker transcripts using required source-turn IDs, compact read-only context and bounded smaller-span retries. Preserve numeric notation, speaker ownership and conservative original-turn limits; reject incomplete or invalid answers rather than presenting empty success.
- Distinguish newly generated and saved correction replies, offer a fresh attempt, retain interrupted-attempt recovery and show per-recording batch failures with content-free diagnostics.
- Save profiles and dictionaries in durable folders outside recording outputs and version directories. Use chosen profile filenames and readable project/language/edition folders, preserve legacy files and reuse exact dictionary editions without duplicate imports.
- Reconcile repeated workspace snapshots during profile export/import, preserve local edits and ambiguous equal-time variants, and make repeated imports stable across restarts without starting queued work.
- Bundle the four reviewed project dictionary examples, populate correction/translation catalogs automatically, preserve the profile dictionary-inclusion option and keep dictionary generation independent of the recording output folder.
- Add English and Polish Ollama installation, standalone usage and GUI/CLI instructions, including cloud opt-out. Add complete backup/transfer instructions for profiles, dictionaries, saved work, recordings and results, with matching offline help.
- Improve Windows Ollama checks and correction diagnostics, including version reporting, inventory paths, successful-command stderr handling and synthetic format/known-typo tests. Keep concise release descriptions compatible with publication checks.

## 0.29.8 — 2026-12-07

- Reconcile snapshots of the same workspace across save catalogs before exporting a profile and when importing older profiles. Use the latest save, preserve differing equal-time copies under stable distinct identities and keep repeated imports idempotent without overwriting local work.
- Add an explicit Start Ollama control for the default local Windows server. Start only an installed executable, with cloud features disabled and loopback binding; refresh model metadata after readiness without installing or loading a model.
- Preserve numeric literals during Ollama correction before caching replies, retry rejected spans within the existing request/time budget and revalidate the combined result. Keep the shared LM Studio/cloud numeric guard and add content-free failure counts and a clearer Polish explanation.

## 0.29.7 — 2026-12-06

- Recheck each original speaker turn after combining native or adaptive correction parts, so individually valid pieces cannot cumulatively exceed the existing token-drift limit. Reject cross-speaker changes and bind this validation policy to resume provenance.

## 0.29.6 — 2026-12-06

- Save and export profiles under their chosen names, keep separate named snapshots and restore the last saved selection. Use safe portable filenames and retain legacy files.
- Organize dictionary editions by readable project/language folders. Preserve older path references while displaying one exact edition per hash.
- Add bilingual offline backup/transfer instructions covering profiles, dictionaries, workspace manifests, results and source media.
- Report correction token-drift failures with the actual provider and content-free counts. Ollama retries rejected spans in smaller parts under the existing call/time budgets and unchanged validation limits; bind the retry policy to resume provenance.

## 0.29.5 — 2026-12-06

- Bundle the four reviewed project dictionary editions and make missing examples available without downloading or overwriting user editions. Keep dictionary use explicit and project-scoped.
- Store GUI profiles and dictionary editions in durable `profiles` and `dictionaries` folders outside outputs and version directories. Copy validated legacy files without overwriting editions; keep user files across maintenance.
- Keep the profile dictionary-inclusion choice when restoring saved work; reusing exact editions avoids duplicate imports.
- Load dictionary lists automatically in correction and translation, preserve valid selections and keep dictionary generation independent of the recording output folder.

## 0.29.4 — 2026-12-06

- Bind Ollama correction responses to required per-turn block IDs, preserving repeated turns of the same speaker. Reject missing, extra or duplicated IDs with content-free diagnostics; retain strict source/speaker validation.

## 0.29.3 — 2026-12-05

- Use a shorter faithful correction instruction for Ollama and compact speaker-labelled context. Divide large requests into bounded parts and retry smaller parts after context-limit rejection or incomplete output; preserve every source word, speaker and correction span without raising context/VRAM settings.
- Bind the changed correction contract and subdivision limits into provenance/resume identity; retain prior responses and fail explicitly when bounded retries cannot finish.
- Add a correction-only Windows check with a deliberate synthetic Polish typo; unchanged output now fails this targeted check instead of being mistaken for correction success.

- Fix Windows backslash path validation in the standalone Ollama diagnostic and cover it in its self-test and real PowerShell regression checks.

- Refresh a restored local provider's model list when its settings are opened, preserving a valid selected model and consent. Keep remote discovery explicit.
- Apply the new-attempt option to every selected correction batch item and retain per-item technical results, including safe Ollama HTTP/incomplete-response failures.

## 0.29.2 — 2026-12-05

- Identify correction results reused from saved Ollama responses and show the number of new validated API responses. Offer an explicit fresh correction attempt while preserving prior replies and interrupted-attempt recovery.
- Show actual/expected CLI versions in the Windows test and document terminal installation plus GUI/PowerShell cloud opt-out for Ollama.

## 0.29.1 — 2026-12-05

- Refresh local model lists when a local provider is selected, select the first alphabetical model when no valid selection exists, and preserve restored model choices without background discovery. Support discovery for LM Studio as well as Ollama.
- Label LM Studio as local, space the refresh control, translate local-server consent, and explain unchanged correction results.
- Capture successful CLI warnings without aborting the Windows Ollama test; clarify standalone versus interactive Ollama usage. Keep faithful prompts and manual-review requirements unchanged.

## 0.29.0 — 2026-12-05

- Add optional local Ollama correction and translation with metadata-only model discovery, exact model selection, scoped consent, local-model checks and digest-bound resume/provenance. Reuse faithful response validation without model downloads or cloud fallback.
- Add bilingual Ollama installation, standalone usage and EwP GUI/CLI instructions. Restore provider selections before dependent model/endpoint fields.

- Fix publication of concise release descriptions without requiring a signing-status keyword; preserve candidate identity, provenance, source-tag and draft readback checks.

## 0.28.2 — 2026-12-04

- At 175% interface scale or higher, let recording/navigation panels scroll away with the page instead of covering the workspace. Restore the existing layout below 175%; keep the zoom control fixed and the audio player in its column.

## 0.28.1 — 2026-12-04

- Keep the interface zoom controls at a constant visible size from 25% to 500% in the native window and browser application scale.
- Shorten computer checks to processor, RAM, system/version, disk space and GPU/driver. Remove trademark/architecture clutter and show RAM in Windows-style binary units. Keep actionable compatibility/dependency warnings.
- Align the reported 25 GB free-space minimum with install/update/model preflight checks.

## 0.28.0 — 2026-12-04

- Add a persistent bottom interface-scale indicator with one-click 100% reset and scale controls.
  Windows reflects actual WebView2 zoom; browser mode controls application scale independently
  of browser-menu zoom. Native and browser 200% regression checks cover reset and localization.
- Offer version-aware Quick update, Repair/reinstall or Download newer installer when an existing
  installation is detected. Other actions retains the full wizard; preflight/consent guards remain.
- Apply shared local-hardware tiers: incompatible runtime or known VRAM below 6 GB unavailable;
  compatible lower-memory/older NVIDIA and AMD experimental; modern compatible NVIDIA with 12 GB+
  recommended. Report CPU-core/RAM recommendations separately; never combine GPU memory.
- Discover directory media by content, including unfamiliar or missing extensions. Report ordinary
  non-media siblings as structured skips and reuse successful probes within an inspection,
  invalidating them when source metadata changes. Existing recursion/symlink/grouping rules remain.
- Add managed Windows/Ubuntu CLI launchers preserving arguments, relative paths, UTF-8 stdio and exit
  codes, using the active installed version and isolated Python imports. Update CLI/pipeline help.

## Website copy — 2026-12-04

- Revise the EN/PL website backup guidance using maintainer-approved wording and remove its
  unsigned-installer sentence. Require prior approval for website content changes; only the
  displayed version and links to new releases may change automatically.

## Website — 2026-12-04

- Update the EN/PL website to the independently verified 0.27.2 release, including download,
  tag and checksum links. Replace the resolved profile-import warning with backup and
  saved-plan format guidance. This website deployment does not change application binaries.

## 0.27.2 — 2026-12-04

- Preserve pre-queue processing plans per episode in saved work and profile transfers. Adding
  an independent recording keeps previous plans; changing grouping/options invalidates affected
  plans. Restore previews without automatically planning, staging, starting jobs or restoring consent.
- Revalidate restored previews locally only after explicit confirmation to add to the queue.
  Changed sources/output decisions require a new reviewed plan. Workspace format4 stores these
  non-secret previews; existing formats remain readable. Keep backups for older-app rollback.


## 0.27.1 — 2026-12-04

- Fix profile import and saved-work persistence: repeated import preserves identity and local
  edits, including snapshots imported by 0.27.0. Distinct same-name records get unique names;
  lowercase palette colors no longer create redundant palettes.
- Keep autosave and save-on-close attached to the active workspace when selecting another
  record, Save as new, or another destination. Coordinate profile operations with saves and
  preserve selection during asynchronous refreshes. Roll back failed import publication.
- Reorganize the package README into complete English then Polish blocks. Review user/technical
  documentation, synchronize offline help, clarify hardware recommendations and fix stale text.
  Hardware support is unchanged: advice is 8+ CPU cores, 32 GB RAM, NVIDIA RTX 30xx+ with 12+ GB
  VRAM and at least 25 GB SSD space; cloud ASR is recommended below 12 GB VRAM.
- Update the EN/PL project website, local fonts and theme choices. Keep future GitHub Release
  descriptions concise and English-only, linking the full instructions.

## 0.27.0 — 2026-12-03 (first public release)

- Keep release-note drafts in the review index and exclude them from installed files; make
  packaged verification/publication wording valid for both candidates and published assets.

- Drain in-flight polling before the desktop self-test injects artificial busy state, and
  ensure native GUI checks import the actual bundled application rather than a checkout path.
- Include the actual native maintenance host in model-free Windows fixtures so new-version
  cleanup guards are exercised without removing the guard or touching an existing computer filter.
- Prepare the first public release candidate with approved EN/PL security/privacy documents,
  recorded policy publication date, provenance verification and a versioned release record.
  Local/cloud processing behavior and the experimental filter default remain unchanged.

- Require a GitHub CLI version with patched workflow/ref identity checks (minimum2.102.0);
  log the real verifier version and validate each bootstrap against its own platform payload.

- Record the actual first public EN/PL privacy-policy publication on2026-12-03, independently
  of the future application release; approved substantive wording is unchanged.
- Give isolated model-free CI tests the explicit source import path; an installed development
  package no longer masks missing imports in the cloud test environment.

## 0.26.10 — 2026-12-03 (internal provenance candidate)

- Add a separate, least-privilege GitHub attestation stage after successful build and Windows
  startup checks. Bind the eight original files to the build-job fingerprint, attest them plus
  a source/run manifest, and cryptographically verify repository/workflow/source identity before
  preparing an explicitly unpublished version index. No automatic tag or Release publication.
- Add EN/PL download-verification instructions and ship the approved privacy policies, final
  security reports, verification instructions and installation text in the distribution bundles.
  Preserve the application workflow, experimental filter default and model/runtime versions.

- Align the EN review/privacy policy with the maintainer's PL corrections and remove report
  wording that depends on private conversations. Record privacy-policy approval and its effective
  date as first public policy publication, independently of the application release; later changes
  carry revision dates. No application behavior or public publication changes.

- Consolidate the owner-accepted security/privacy review into standalone EN/PL reports; document
  the lack of a full offline guarantee, dependency-network hardening and accepted filter limits.
  Prepare updated EN/PL privacy policy TXT drafts for separate approval. No application change.

- Add a read-only Windows maintenance kit for repair and uninstall with the experimental
  filter enabled, private same-account baseline, strict phase order, owned rule/policy absence
  checks and one cumulative metadata ZIP. Installer operations remain manual and models/work
  are preserved by selection. No new application build or network capture.
- Defer current version-transition/legacy rollback tests at the owner's request; future rollback
  qualification starts from the first public release. Keep existing cleanup guards/tests.

## 0.26.9 — 2026-12-02 (internal Windows candidate)

- Show a centered themed progress window after filter UAC consent, with an indeterminate
  indicator until enable/disable or read-only verification finishes. Restore access to the
  owner window on completion or failure; UAC cancellation keeps the previous setting.
- Shorten EN/PL filter status messages. Detailed scope and verification limits remain in
  the guide and structured diagnostics; the configuration checks themselves are unchanged.
- Record successful owner 0.26.8 initial/embedded test, ordinary local safeguards, explicit
  verification/cancellation and live disable. These do not qualify network enforcement.

## 0.26.8 — 2026-12-02 (internal Windows candidate)

- Handle the observed CiTool policy-inventory E_ACCESSDENIED separately: ordinary startup
  verifies all local rule/profile/compiled-file safeguards and reports that full policy
  verification needs administrator permission. Other errors still fail closed.
- Add an explicit read-only policy verification button with same-account UAC; no automatic
  elevation on startup, new policy/rule changes, or claim of network enforcement.
- Include the themed pre-UAC confirmation prepared after 0.26.7 feedback. Update the private
  Windows test helper to distinguish partial local checks from complete policy verification.

- Record the first Windows 0.26.7 native-filter feedback: elevated enable succeeds,
  ordinary enabled-state verification fails, and disable/restart plus local playback/ASR
  work. Add a read-only per-stage diagnostic usable while the filter stays off; it exports
  fixed metadata and numeric error codes without activating policies or collecting traffic.
- Match EwP's pre-UAC privacy-filter confirmation to the selected application theme and
  language, with keyboard-accessible Cancel/Continue buttons. System UAC remains OS-owned.

- Review completed F11 main-filter v4: all rule/tag/normal cleanup checks pass, owner GUI/player
  works, but four request-handle creations with zero selected responses/TCP samples remain
  finite evidence rather than a kernel-denial verdict. Archive EN review v14 separately.
  Add a read-only, own-process/time-scoped existing Security5157 log check; no audit/firewall
  activation, new capture or product default change. Subsequent owner execution completes with
  no matching records and no reported read/scope error (ENv15); direct denial proof is absent.

- Fix optional F11 filter validation to distinguish a present unassigned Package field
  (null/empty) from a missing/assigned/unknown field. Keep the same created AppId rule,
  mandatory tag, exact remote ranges and disabled-before-enable guard. Add package-category
  metadata without raw values and regression cases for unknown/SID/missing/array inputs.
  Actual v3 stopped only on packageAny before enable; v4 Windows filtering remains pending.

- Correct F11 diagnostic ActiveStore source queries to request TracePolicyStore. Add bounded
  per-stage/per-condition metadata and console failure codes without raw rule fields or
  exception text; retained Local ownership and exact filter checks still fail closed.
  Returned v2 confirms journal/lock tests and normal rule/policy absence, but does not locate
  its precise failed condition or qualify filtering. New Windows behavior remains pending.

- Fix the optional F11 filter diagnostic's pre-rule journal update: pass a true null backup
  path to File.Replace, retain atomic replacement and clean only uncommitted temp files.
  Add actual create/repeated-update/failed-commit tests to SelfTest; prior lifecycle mocks
  missed this IO failure. Apply the same fix to the legacy probe writer in source; immutable
  delivered probes/control remain unchanged. No production application or filter scope change.

- Add a standalone F11 main-browser filter diagnostic after measured partial AppId coverage:
  explicit optional temporary owned firewall rule, native-loopback exclusion, disabled-first
  scope verification, guarded rule-before-policy recovery, bounded metadata-only observation.
  Synthetic lifecycle/privacy checks pass; actual Windows enforcement and GUI compatibility
  remain pending. No installer/application/runtime/model default changes or isolation claim.

- Fix optional AppId trial polling when EwP has not started yet. Normalize empty results,
  exercise real snapshot logic across delayed startup/ambiguity/query failures, reject stale
  browser ancestry and add bounded own-script error locations without private message/path data.

- Fix optional AppId trial target discovery to match the actual desktop launcher's root EXE,
  retaining exact path/instance/user checks. Add installer-contract regression and minimized
  discovery diagnostics. Returned v2 qualifies compilation/update/removal, not effective tagging.

- Fix the optional AppId tag-trial template's missing required Signer.Name. Validate against
  the installed Windows schema before compilation/activation, add the missing-field regression
  and distinguish not-activated cleanup from observed policy removal. No production app changes.

- Review returned Windows AppId draft and add a separate tag-only diagnostic trial with an
  ordinary unrelated WebView control, own-marker-only output, guarded cleanup and watchdog.
  Temporary tag-policy activation requires same-account UAC; no firewall rules or isolation claim.
  Correct metadata projection for the .NET host's PE OriginalFilename; earlier delivery unchanged.

- Add an optional draft-only AppId readiness kit: inspect built-in Windows capabilities and
  generate a local per-app tag-policy candidate, exporting minimized metadata only. No policy/
  firewall activation, app launch or runtime download; Windows generation remains unqualified.

- Add an isolated optional F11 hardening probe comparing regular/InPrivate WebView2 sessions,
  startup identity-request metadata and synthetic browser-storage retention. Ordinary WPF windows,
  same-account elevated PID+event-ID-scoped collector, no app/profile/model changes or header capture
  requested. Research candidate only; actual Windows results and full functionality qualification pending.
- Add a separate optional F11 native WinHTTP/WinINet diagnostic kit: process-filtered ETW for
  one live EwP browser instance, bounded private raw ETL and a three-file metadata-only ZIP.
  Same-account elevated collector leaves the app ordinary-user; no app update, system policy
  change or unfiltered capture fallback. Portable synthetic checks pass; Windows validation pending.
- Add an optional diagnostic-only F11 startup/idle capture kit for the existing Windows app.
  Child-scoped NetLog Default plus attributed TCP metadata; raw logs stay in private local state,
  only an allowlisted metadata summary is packaged. No production flags, TLS trust changes,
  forced termination, transcription/model downloads or installer rebuild. Windows execution pending.
- Record owner confirmation that automatic save-close after clearing outputs now works.

## 0.26.7 — 2026-12-02 (experimental native privacy filter candidate)

- Add a Windows-only experimental main-browser network filter in Settings > Privacy and
  telemetry. The first test package starts OFF; enabling or disabling requires same-account
  UAC and a native confirmation. Save and restart EwP after enabling. Ordinary startup and
  status refresh remain unelevated. This is a main-only boundary, not whole-app isolation.
- Show confirmed configuration, cancellation and unknown/recovery states separately. Keep the
  restart notice after refresh and offer explicit disable when the state cannot be confirmed.
- Keep an administrator-owned machine ledger and exact AppId/firewall identities. Disable
  removes the owned outbound rule first; uninstall removes it before the tag policy and before
  deleting program/models. Rollback to a version without the toggle cleans the filter first.
  Updates and same-version repair preserve the setting; no global audit/firewall-profile change.
- Update bundled uv to0.13.10 for GHSA-vjvj-3m3f-fgmm (conflicting ZIP compressed sizes), with
  upstream archive digests and unchanged verified MIT/Apache licence texts. .NET/WebView2 SDK,
  Python application/ML dependencies, model revisions and Evergreen servicing remain unchanged.
- Local/browser/synthetic checks and cross-builds do not qualify Windows elevation, AppControl,
  firewall enforcement or every workflow. The candidate requires the supplied owner scenarios.
  ENv15 retains the earlier observed reduction/GUI parity and empty existing-log result without
  direct WFP-denial proof or owner residual-risk acceptance.

## 0.26.6 — 2026-12-01 (unprivileged installer self-test correction)

- Run the synthetic same-user installer broker in a private current-user temporary extraction
  directory instead of requiring administrator ownership under CommonProgramFiles without UAC.
  Verify its protected ACL inside the authenticated worker. Real elevated operations retain
  administrator/SYSTEM-only extraction under CommonProgramFiles and peer PID/SID checks.
- Report the failed self-test phase and a fixed bootstrap stage/type/exit code, without logging
  paths, credentials or arbitrary PowerShell error output. A same-user self-test is not UAC qualification.
- Review0.26.5 Windows traffic: process-tree and native browser IDs confirm public HTTPS belongs
  to EwP's embedded WebView2. Purpose and payload remain unknown; installed Office/Slack do not
  explain away this attribution. Supported opt-outs remain set; no zero-egress claim, experimental
  browser switches, global WebView2 policies or system firewall changes.

## 0.26.5 — 2026-12-01 (saved-work recovery and network attribution candidate)

- Automatically recreate a deleted saved-work checkpoint in the selected output/save folder,
  including after restart, instead of leaving recovery/autosave disabled and refusing normal close.
  Preserve existing unavailable/damaged checkpoints and save current work separately. A backend
  presence check distinguishes a deleted file from a record omitted from the visible catalog.
- Apply backend omission of stale file fields during autosave without overwriting newer user edits;
  use millisecond default task datecodes to avoid collisions between rapid recovery restarts.
- Record native host/browser PIDs and content-free sampled process ancestry/birth metadata so the
  next private TCP observation can distinguish the embedded browser. Separate no-connection query
  results from read errors and record sample coverage. No command lines or media are collected.
- Review returned0.26.4 observation:180 seconds/15 processes; public HTTPS endpoints were sampled
  for WebView2, not Python/native host. Microsoft registry ownership does not establish traffic
  purpose, payload or exact instance; no zero-egress conclusion or blanket privacy acceptance.

- Shorten the EN/PL telemetry check message by removing the redundant final Windows-diagnostics
  clause; keep the OS-control notice and documented security boundaries. Clarify which Windows
  checks are automatic and how to observe local-transcription traffic without disconnecting the PC.

- Synchronize the bundled EN/PL installation help with the existing maintenance/retention docs.

- Make wizard self-test model availability synthetic throughout: a populated workstation cache
  must not invalidate the missing-model/HF-token scenario. Exercise both cached/no-token and
  missing/required-token cases, and restore the prior fixture after model-maintenance checks.
  This is a self-test correction; existing0.26.4 product behavior and immutable binaries are unchanged.

## 0.26.4 — 2026-11-29 (internal Windows feedback corrections)

- Fix full GUI initialization: insert provider routing beside the actual model input and create
  translation routing only after its provider control exists. Reset routes on preset/model changes.
  Restore workflow navigation, startup recovery and the native save-before-close bridge.
- Isolate installer self-tests from existing workstation installations; print explicit PASS/FAIL
  in the Windows test terminal. A native-model PASS is not a complete application/GUI test.
- Retain the active runtime plus one genuine previous version, including across same-version repair;
  prune obsolete owned application environments/wizards while preserving user-added files and models.
  Count hard-linked package/model bytes once, exclude outputs/work-state, and refresh Windows' size
  estimate after cleanup. The estimate includes rollback/cache; it is not allocated disk blocks.
- Record returned Windows checks and their limits. Explicit language preparation/model smoke testing
  lengthens setup in exchange for greater offline readiness; real speech/offline/egress retest remains.
  No push, Actions, attestation or public release.

## 0.26.3 — 2026-11-28 (internal Windows security test candidate)

- Inventory native components and vendor trust boundaries; record the owner's assessed ML residuals
  under the general third-party software boundary. Final report/policy approval follows Windows tests.
- Update Windows FFmpeg to verified 7.1.5 shared files, reverify/reuse matching installed files and
  replace older runtimes on update. Restrict media probe/preparation input protocols to local files/pipes.
- Use current security-patched CPython 3.12.16 for managed setup, without global bin/registry registration.
- Disable WebView2 automatic crash uploads and embedded-window reputation requests with supported APIs;
  add a live Settings check and content-free native status. Windows-governed required diagnostics and
  the independently updated Evergreen browser remain explicit boundaries.
- Prepare a local unsigned Windows candidate and focused private test/report scripts, including owned
  WebView2 descendants in TCP sampling. No push, Actions, attestation or public release is performed.

- Prepare sentence-tokenizer data during explicit installation/maintenance, then automatically
  test installed local models offline on synthetic audio. Add `doctor --test-local-workflow`
  and optional `scripts/setup-models.py --test-workflow`; report model-by-model progress and
  failed tests instead of silently downloading dependencies during transcription. Defer managed
  Windows model checks until after model/language preparation; preserve cloud-only installation.
- Enforce Hub/Transformers cache-only controls when local engines load. Diagnostic workers also
  reject Python socket traffic; this is not an OS firewall or a guarantee about arbitrary native code.
- Resolve the whole Linux/Windows dependency graph and update selected advisory-affected support
  libraries, including NLTK, CA/HTTP/cache helpers and Lightning/OpenTelemetry families. Preserve
  the WhisperX/Torch/TorchAudio/TorchVision/TorchCodec/pyannote model family and model revisions;
  newer incompatible ML families and real Windows/GPU qualification remain separate work.

- Apply the owner-approved first security hardening batch: supported default-off dependency telemetry,
  Settings/CLI checks and queue/job rechecks with visible reactivation warnings; redirect refusal,
  bounded HTTP responses and proxy bypass for loopback APIs; literal candidate-filename rendering,
  private atomic installer state and reduced recording identifiers in default worker logs.
- Require explicit model-bound downstream-provider selection for cloud correction/translation,
  with fixed only/order routing, fresh route-scoped consent and route-bound resume/provenance.
- Require OpenRouter data_collection=deny without a weaker-policy retry; preserve cloud ASR with an
  explicit variable-provider warning and conservative all-route pricing. Reject missing local
  tokenizer data before the pinned backend's implicit download fallback. Preserve model/runtime pins.
- Archive versioned internal security review drafts in individual local commits, preserve the first
  findings for before/after comparison, retain policy TXT as draft and prepare Windows validation.
  No new installer build, CI permissions, attestations or publication are implied by these changes.

- Propose a dependency-based before/after-release execution matrix, separating bounded work,
  research and larger changes, with agent autonomy, owner approvals and focused manual-test roles.
  This is planning only; accepted release gates and current binaries/workflow are unchanged.

- Confirm owner release decisions: require verified attestations and approved general security
  report/privacy policy before first release; quick update afterward. Accept Release-assets/index
  storage, model-free cloud-first Store package, shared planned EXE/Store hardware tiers and publisher
  contact. Extend security-review scope to development-VM authentication, permissions and credential
  lifecycle/compromise tradeoffs. This records policy only; runtime, hardware gates and CI are unchanged.

- Revise release policy: permit early unsigned releases, prioritize verifiable artifact provenance,
  formalize per-version documentation/notes/checklist obligations and track large-binary storage.
- Plan local-English-first owner-approved security/privacy reports, framework applicability and a
  complete privacy policy; add quick-update entry, required Pages and independent post-release MSIX/
  Store research. Refine/remove optional scope and add profile-transfer/200% zoom release scenarios.
- These are planning/documentation changes; existing0.26.2 binaries, CI and hardware gates are unchanged.

## 0.26.2 — 2026-11-27 (NVIDIA compatibility and documentation reconciliation)

- Check NVIDIA Compute Capability, driver and per-card VRAM against the locked CUDA12.8 Update1
  library baseline. Explain unsupported/unknown devices and older drivers with cloud-ASR guidance.
  Warn explicitly for compatible cards below the approximate12GB recommendation without forbidding
  a deliberate low-memory local choice. Preserve cloud installation and app-only maintenance.
- State12GB+ VRAM as approximate fully local guidance in README, Settings & About and EN/PL help;
  smaller configurations may work but are untested/unguaranteed and should use cloud ASR.
- Reconcile requirements/current docs and archived planning chronology; retain exact historical
  snapshots. Record owner theme/size acceptance, cancel GTX1070/telemetry and further slimming,
  and keep signing/first-release planning next with optional enhancements after publication.


## 0.26.1 — 2026-11-26 (themed startup and compact packaging)

- Match the initial native shell, empty WebView and shutdown surface to the saved application
  theme; first launch follows Windows. Cache the system/explicit preference separately, set the
  browser background before creation, and reveal the document only when loaded. Resolve browser
  appearance before styles/deferred scripts, preserving light/dark preferences without flashing.
- Compress the self-contained .NET payloads in both Windows executables; retain the bundled
  application, pinned runtime, integrity checks and existing online dependency/model preparation.
- Publish practical NVIDIA/VRAM/RAM recommendations in README, EN/PL manuals and Settings & About,
  distinguishing the tested24GB reference, provisional recommendation and unqualified8GB target.
  Document current PyTorch CUDA12.8/Pascal incompatibility before later GTX1070 hardware tests.


## 0.26.0 — 2026-11-26 (Snap recovery and experimental AMD)

- Remember the actual visible window rectangle after Windows Snap, including half-screen layouts,
  alongside normal position/maximization. Keep screen coordinates distinct from legacy workspace
  coordinates, preserve last geometry while minimized and recover disconnected-monitor positions.
  Allow narrower windows for half-screen layouts; without a saved record use the centered default.
- Detect AMD PCI display adapters during installer host checks, including mixed NVIDIA/AMD PCs.
  Install/Update shows an explicit experimental/untested notice with I understand, continue;
  closing the notice leaves Next blocked. AMD processors alone never trigger it.
- Add a Windows AMD ASR profile using separately SHA-256-pinned official CTranslate2 ROCm4.9.1
  and AMD SDK7.2 runtime wheels. Preserve NVIDIA locked dependencies and all pinned model snapshots.
  Word alignment and diarization use CPU; AMD ASR uses serial float16 decoding without implicit
  CPU/NVIDIA fallback. Mark the profile experimental in the GUI, diagnostics and provenance.
- Preserve the selected profile through managed launch/update/repair, apply its dependency overlay
  after locked installation and diagnose after setup. Verify actual Windows DLL imports separately
  from the unperformed physical AMD inference test. No physical AMD GPU is available for qualification.

## 0.25.1 — 2026-11-26 (window preferences and compact playback)

- Remember native window position, normal size and maximized state; use the centered default
  for missing/invalid preferences and let Windows recover positions from disconnected displays.
- Add Personalization under User profile in Settings & About: theme, language, default palette,
  playback speed, review layouts and ETA. Share these controls with browser mode; native Windows
  additionally offers system/application/custom title-bar colors with contrasting caption text.
  Keep the custom-color swatch readable beside its mode selector.
  Include preferences in portable profiles and remap conflicting imported custom palettes.
- Show saving/shutdown progress in a centered native popup with the opposite application theme.
  Retain the existing durable-save, cancellation and save-failure protection.
- Keep source audio in the left recording sidebar, remove its review-only column expansion and
  bound the player width while retaining its additional-options menu in native and browser modes.
- Document GitHub Actions usage and cost boundaries; restrict CI jobs to public repositories,
  retain new build/evidence artifacts for7 days and cancel superseded runs on the same ref.

## 0.25.0 — 2026-11-26 (Windows desktop application)

- Launch managed Windows installations in their own EwP window with taskbar identity/icon and
  no terminal. Preserve the reviewed transcription/review interface inside a local WebView2 host;
  opening the shortcut again brings the existing window forward. Keep media, diagnostic and picker
  helper subprocesses console-free in desktop sessions as well.
- Canonicalize Windows temporary-directory aliases so selected files are copied to durable storage
  before session cleanup and remain available after a complete restart.
- Save pending media and editor/workspace changes before closing. During active work offer Keep
  working, Wait and close, or Stop and close; a failed save keeps the window open. Recovery never
  starts planning/transcription automatically. Live queue metrics do not prevent a durable close-save.
  Own the backend and worker processes through a
  Windows process job so a terminated host cannot leave processing behind.
- Coordinate update/repair/uninstall with the window's save/close handshake, preserving work-state.
  Treat an HTTP connection closing during the shutdown handshake as normal completion.
  Keep explicit browser/CLI launch and compatibility with retained older versions on rollback.
- Require Microsoft WebView2 Evergreen Runtime for the managed desktop window; show a native
  diagnostic/download link when missing before starting the application backend. Bundle the host's
  .NET runtime and original WebView2 SDK license; no browser runtime/model is downloaded silently.

## 0.24.4 — 2026-11-26 (early existing-installation checks)

- Refuse a new installation at Location step2 when an existing installation is detected, even
  at another path. Show its location/version and direct older/same/newer versions to Update,
  Repair, or Restore previous version/a newer installer respectively.
- Repeat the check before starting installation and in the shared backend before host/model/key/
  dependency work. Preserve the original installation and avoid populating a conflicting new folder.
- Show the same full 25 GB fresh-install requirement beside the folder and in computer-check results,
  including disk-only refreshes. Keep reuse of existing models without an unnecessary HF token.

## 0.24.3 — 2026-11-26 (reviewed installer copy)

- Apply owner-reviewed English/Polish installer copy by comparing original and returned values;
  remove the two explicitly cleared project-notice paragraphs and add Polish project notices.
  Keep diagnostic/log text and original AGPL/vendor licenses unchanged.
- Link every newer-installer instruction to the repository releases folder, show the OpenRouter
  test-spend comment below its instruction in smaller type, and tile the application light pattern
  behind the light installer body while retaining the dark header.

## 0.24.2 — 2026-11-25 (automatic installer checks)

- Start required computer checks automatically on entering Location for Install and Update,
  as well as Repair and Add models, once the selected folder is valid.
- Recheck target-disk free space when the folder changes while retaining CPU/OS/GPU/runtime
  results. Keep Next and the structured disk row consistent with the current folder.


## 0.24.1 — 2026-11-25 (early model checks and active recording markers)

- Reject unavailable selected local ASR models during planning, staging and queue start with
  an install/restart/retry instruction, without model loading or automatic downloads.
- Separate model names from recording settings in the transcription queue.
- Outline the active recording in the sidebar and workflow recording tables in both themes,
  keeping selection synchronized with the open transcript and queue refreshes.


## 0.24.0 — 2026-11-25 (optional local ASR and installer polish)

- Offer unchecked optional local Whisper Large v3 and Large v3 Turbo snapshots, explicit
  per-job selection and model labels in the queue (including imported canonical results); preserve the large-v2 default and existing pins.
- Keep dependency/HF notices in technical details and reuse the application motif in the header.
- Choose first-run interface language from system/browser preferences; retain explicit overrides.
- On an explicit OpenRouter connection check, load a saved OS key if no session/environment/input
  key applies, and confirm its source without uploading audio or granting transcription consent.


## 0.23.2 — 2026-11-24 (managed runtime recovery and guided installer steps)

- Recover interrupted Windows activity locks using an OS mutex and live process creation
  identity. Repeated launch reopens the authenticated running GUI; uninstall closes that
  instance before removal. Label the launcher console EwP Transcripts.
- Default managed output to the installation's outputs folder, with a private user fallback
  for protected locations. Save after file additions/changes, debounce edits and retry at
  most15 seconds later; preserve custom output folders and all outputs on removal.
- Separate first installation into models/HF, optional OpenRouter key and installation steps.
  Highlight missing required acknowledgments on attempted navigation; keep other flows shorter.
- Add linked OpenRouter account/credits/workspace/key-limit guidance and a red token/password
  reminder. Refuse updating to the identical installed version; Repair remains available.
- Reserve progress text/metric space, show an overall stage bar and count completed downloads
  across dependencies and models. Keep per-file byte/rate/ETA progress without invented totals.

## 0.23.1 — 2026-11-24 (workspace recovery and visible maintenance completion)

- Preserve unplanned multi-track selections through automatic/manual saves and restart. Restore
  inputs without planning or starting work; use a localized date-coded default workspace name.
- Show the animated gear beside planning progress. Keep installer technical details open,
  simplify HF help links, and default setup reports to the current user's Desktop.
- Require matching program/installer versions for model addition; protect installed model
  checkboxes until explicit reinstall. Run diagnostics automatically after repair/downloads.
- Retain distinct older runtimes through same-version repairs and select the actual rollback
  version; block rollback when older files are unavailable.
- Complete Windows program/shortcut removal before displaying success, deferring only the
  running maintenance EXE's own deletion. Launch from the wizard without a batch wrapper.
- Remove internal asset-provenance commentary from user-facing notices. Broader notices and
  installer EN/PL copy reviews remain scheduled after functional installer closure.

## 0.23.0 — 2026-11-24 (installer lifecycle and automatic recovery)

- Separate program updates/repairs from explicit selective model verification/downloads; reuse
  unchanged pinned models without HF prompts and show OpenRouter setup only on first install.
- Automatically run repair/add-model host checks; keep the full 20 GB local-install budget
  distinct from incremental disk requirements. Open alternate installation folders immediately.
- Compact location field, active HF information tooltip/focus, larger left-aligned operation
  indicator, phase/activity/elapsed display and measured model-file download progress/rate/ETA.
  Reports include timestamps in entries, headers and collision-resistant filenames.
- Register desktop/program-list EwP icons and measured installed size including models. Add
  uninstall.exe, restrict registered maintenance actions, and make Remove-EwP.ps1 directly usable.
  Deferred removal clears read-only dependency attributes, retries locked files, preserves
  unrelated work and keeps registration until deletion succeeds; elevated helpers stay protected.
- Close idle console launch cleanly without a manager KeyboardInterrupt traceback or nested
  batch-job prompt. Enable automatic workspace/draft saving and last-state recovery at startup,
  with per-install local state, a protected-folder user-state fallback and output-root association.
  Persist queue outcomes while the browser is closed; restored unfinished jobs remain staged.

## 0.22.2 — 2026-11-23 (installer location and operation fixes)

- Accept dedicated Windows folders directly below a drive, including D:\Transcripts-test-01,
  and protected locations such as Program Files. Preserve drive/home roots, unrelated files and
  ownership/link protections. Keep host checks unprivileged; mutations request Windows permission
  only when needed. Use same-user authenticated IPC, no plaintext credential file/argv, protected
  worker/runtime extraction and an external per-user application lock for normal protected-root launch.
- Detect managed installations for every maintenance action. Reset folder defaults, host/log/error
  state, model/key/terms and removal choices on operation changes; ignore stale delayed work.
- Align radio dots with labels, use modern selectable cards/fields/step indication, rename step2
  Location and checks / Lokalizacja i test, and remove the duplicate computer-check caption.
- Show VC download help only after missing/inconclusive checks. Read Windows DisplayVersion and
  show concise older/unknown-version compatibility warnings instead of only a technical build.
- Replace literal (i) with an accessible vector information icon. Reflow the installer credits
  into paragraphs/sentence lines without changing the original attribution text or artwork.
- Add drive/protected-location, reset/discovery, release/VC, alignment/info/credits and permission
  broker regressions and native visual evidence. Full EN/PL copy review remains deferred until
  the installer GUI is finished, as requested.


## 0.22.1 — 2026-11-23 (installer usability correction)

- Replace the rejected long installer form with operation-specific screens, language/radio action
  selection, Back/Next/Cancel, folder checks, models/keys, progress and completion. Add local models
  to an existing matching-version install without an implicit application upgrade.
- Reuse the accepted centered framed EwP vector for the header/window and embed a real seven-size
  ICO in the EXE. Restore the EN/PL subtitle and persistent licenses/artwork link.
- Check the selected install volume automatically and block a fresh install below25GB (20GB plus
  5GB margin). Return structured CPU model/OS/disk/GPU+driver/VC++ data; rerender cached results on
  language change and use OK statuses. Link to Microsoft's download instructions, never directly
  trigger a redistributable download.
- Show the fixed pinned-model list and public pinned-snapshot disk sizes. Mask HF/OR credential
  dialogs with paste-triggered/manual checks, status/error codes and OK confirmation; keep main
  pages credential-free. HF access enables a separate pyannote terms acknowledgment. OR remains
  optional and saves only through the existing OS credential mechanism during installation.
- Keep the licenses/artwork footer available in credential and HF-help windows as well as every
  wizard page.
- Compact the models page and keep folder actions aligned; capture opaque full-client native
  previews, including complete credential dialogs.
- Add concise HF help/full EN/PL access instructions and focused native navigation/gating/token/
  icon/visual checks. Cancel dependency/model work cooperatively, preserving the active app and
  downloaded cache. Keep reports below technical details and Close at the bottom-right.


## 0.22.0 — 2026-11-23 (managed installer acceptance build)

### Added

- Managed Windows/Ubuntu lifecycle: checked version bundles, owned-file inventory, isolated
  versioned environments, verified activation, previous-version rollback and obsolete-runtime
  pruning. Keep user work/models/keys by default; refuse active or unverifiable operations.
- Preview/confirm uninstall, optional exact-model/shared-blob-aware removal and optional OS-key
  removal. Preserve extra project files, even inside a retired app directory. Recover known-dead
  installer locks and partial first installs without adopting an unrelated directory.
- No-checkout terminal ZIP/tar packages with bundled verified uv; generated fixed-release online
  entry scripts include payload hashes and become usable only after release publication.
- Self-contained native Windows WPF wizard with EN/PL copy, original vector logo/framed icon/gear,
  reduced-motion behavior, host tests, local-model/HF terms/token selection, optional OR key check/
  OS-store save, progress, sanitized logs, desktop shortcut and Add/Remove Programs uninstaller.
- Build/verification tooling, pinned SDK/runtime/uv and redistribution notices, source/privacy
  guards and native Windows startup CI. Installer operations share standard-library code rather
  than separate script/GUI dependency versions. No new Python application dependency/model pin.
- Complete EN/PL install/update/rollback/removal instructions and a focused native acceptance
  checklist. Native startup CI is distinct from owner Windows 11/GPU lifecycle acceptance.

### Changed

- Windows checkout setup accepts a private FFmpeg prefix and explicit cloud-only readiness mode.
  Model downloads remain deliberate; cached snapshots/language data are reused and keys are never
  stored in a profile, workspace, config file, command argument or plaintext fallback.


### Fixed

- Native wizard startup clones parsed read-only WPF geometry before applying SVG fill rules.
  Deferred Windows removal reads Unicode plans explicitly as UTF-8 and does not hold GUI worker
  output pipes open. Installed Ubuntu launch/rollback/uninstall reuses its private Python offline.
- Final source bundles read committed Git blobs, avoiding builder-dependent CRLF conversion;
  compiler paths are mapped to stable build roots.


## 0.21.0 — 2026-11-23 (accepted workflow and bilingual manuals)

- Consolidate the accepted changes since 0.20.0 into a distinct MINOR version. Use one version
  source for package metadata and runtime reporting; remove the stale 0.2.0 fallback. Check lock
  and package identity automatically. Prior test evidence keeps its actual original version.


### Added

- Complete English and Polish user manuals: fifteen chapters per language covering installation,
  updates, every mandatory/optional GUI stage, raw versus verified outputs, dictionaries, saved
  work, backups, profiles, credentials, cleanup and actionable troubleshooting. Consolidate stale
  CLI-only/Inspect/native-Windows guidance and preserve the advanced CLI runbook.
- Bundle both full manuals for offline GUI help, including a localized index, real document links,
  readable code/lists and EN/PL switching. Keep fixed resource routes and escaped markup; no new
  runtime dependency or model/provider call. Remove the obsolete English-only help-link qualifier
  while retaining its reviewed language ID.
- Refresh the standalone artist-reference builder for current approved UI copy and bilingual help;
  its in-memory adapter remains synthetic and makes no transcription/provider requests. Preserve
  the original sent archive and create the updated reference under a new filename.


### Fixed

- Fix native-Windows GUI startup after help links acquire a language query: resolve the repair
  link by stable ID, load About metadata and start idempotent queue polling before optional UI
  setup/review restoration. Frontend initialization errors are distinguished from unreachable API
  errors. Running phases/progress/completion and cancel actions now stay synchronized.
- Handle Escape at the document level while the key modal is open and keep Tab focus inside it.
  Put the language information icon beside its associated label, above the per-recording select.
  Update the subtitle to Local-first transcript workflow / Lokalne narzędzie do transkrypcji and
  maintain its stable-ID language reference. Add a reproducible synthetic Windows-session fixture.

- Integrate the owner's 106 reviewed EN/PL copy rows, including 18 English and 105 Polish edits,
  dynamic statuses, error messages, speaker/dictionary labels, tooltips and quick guides. Keep
  reviewed full-message errors ahead of generic code fallbacks and synchronize the dictionary
  quick-step title so late metadata cannot overwrite its reviewed heading.
- Preserve the interface language in offline help navigation. The subsequent documentation stage now supplies full EN/PL manual contents. Add the reviewed workbook,
  stable-ID CSV, integration notes and focused approval instructions as maintained language references.
- Parse actual JavaScript literals in the optional GUI copy scan, avoiding false untranslated
  fragments from apostrophes/regex/template HTML. Existing Playwright tooling also needs
  tree-sitter and tree-sitter-javascript; application dependency pins are unchanged.

- Reject new workspaces with an existing name across known catalogs, with inline name validation
  and explicit EN/PL guidance. Compare names without case/edge whitespace/Unicode ambiguity;
  preserve updating selected records and older duplicate-name saves. Move short two-line key-check
  feedback to the right of the dialog button. Owner requests no further manual retest.
- Add reproducible optional tooling for the local editable ID/EN/PL terminology workbook and
  validation of returned edits, preserving field provenance, placeholders and diagnostic codes.
  The initial workbook stays outside Git until owner corrections; manuals and the next artist
  package follow interface-language approval in the agreed order.

- Recall the last output/workspace directories and recent saved-work catalogs after server/browser
  restart, refreshing the list automatically. Saved JSON filenames now start with the workspace
  name and retain their UUID; old UUID-only files still load and migrate on save. Windows-invalid
  filename characters are sanitized and duplicate display names keep independent identities.
- Check the active shared OpenRouter key and read-only authentication before starting any worker
  in a cloud/mixed queue. Missing/rejected keys leave the queue staged with actionable errors;
  fresh exact-queue upload consent is still required and rechecked after authentication.
- Simplify the key dialog: short session/save/use labels, Save/Use in one row, muted Remove/Clear
  in another, and Close window at the bottom right. Empty-input activation and inline check feedback
  remain consistent in EN/PL, both themes and narrow/full-width layouts.

- Preserve pending media in workspace v3 before staging: durable source copies, hashes, per-file
  options and fresh metadata planning survive restart; repeated same-name/same-content selections
  do not duplicate the list. Versions 1/2 remain readable. Profiles keep references only, and cleanup
  protects all pending tracks. Restore a staged snapshot's later failed/cancelled outcome instead of
  aborting when its reserved output version has changed; preserve failed files and explicit Retry.
- Keep the loaded workspace name and clear stale validation; existing names are readonly until
  Save as new is selected. Background list refresh cannot undo the user's latest selection or
  change the save identity. Display the actual manifest path, including legacy private catalogs.
- Restrict OpenRouter Whisper routes/prices to word-timing-capable DeepInfra/Groq endpoints after
  reproducing Together's text/segment-only response. Preserve real word timing, handle explicit
  empty speech, and retain content-free model/chunk/response-shape diagnostics for failures.
- Draw patterned artwork across the full viewport around bounded content. Disable Set session key
  with empty input, including after Use saved key, which already activates the shared server key.

- Cloud queue starts over HTTP require a fresh, one-use upload-consent grant for the exact staged
  queue. Restoring work revokes it; retries/queue changes invalidate it. Saved profiles/workspaces
  never contain the grant, and stale/programmatically restored checkbox state cannot authorize a start.
- Center the visible favicon artwork inside its frame, bound wide-screen application/editor widths,
  keep planning outside the engine disclosure, shorten cloud hints and put API-check feedback below
  its button. Saved-work controls have correct field labels, inline name validation, automatic list
  refresh and subdued removal actions; a blank catalog stores new GUI saves in the output directory.
- Separate the short update checklist from later fresh-install/uninstall/graphical-installer checks;
  previously qualified model preparation is not repeated after ordinary GUI updates.
- Source workflow progress recognizes subtitle-only exports and the real canonical-version filename
  ordering, without requiring TXT. Translation generation refreshes durable candidate state, blocks
  accidental duplicate generation until explicit reopening, and keeps manual review pending until
  a verified translation is applied. Verified manual translations no longer appear pending merely
  because their earlier candidate still exists.
- Native Windows aborted audio/browser responses close cleanly, including header writes, without
  noisy disconnect tracebacks; unrelated media/I/O failures still propagate. Missing OpenRouter
  session-key guidance now explicitly offers entering or loading a saved key after restart.
- Missing cloud-ASR/correction/translation disclosures highlight and focus their checkbox before
  requests. The key dialog has Close/×/Escape and a read-only API key check, including a typed key
  without activating/saving it. Session-key activation keeps the dialog open for save/check actions.
- Main review action rows match across source/translation, with Apply first and Clear draft below
  aligned right. Plan words keep boundaries, rail says Add files, cloud price refresh has a shorter
  label, optional dictionary pickers stay inside disclosures and export-download guidance names
  actual output locations. EN/PL copy and focused acceptance instructions updated.


- Native Windows job state/revision/translation/subtitle publication no longer opens unsupported
  POSIX directory descriptors. File-content flushes and atomic immutable publication remain;
  unexpected queue failures retain safe exception/OS codes/frame locations and log them locally.
  Each failed job has one expandable error summary rather than duplicate generic guidance.
- One main/rail picker accepts audio, video and saved results. Removed duplicate input-directory
  and episode-selection actions; per-recording language/count stay directly editable. Multi-stream
  choices appear automatically only where needed; identity fields appear for collisions. Dry-run
  has one combined plan/settings table. Updated EN/PL labels and changed-step instructions.
- Cloud ASR now offers explicit shared-key checks and model availability/hourly-price/duration
  estimates without uploading audio. New GUI jobs calculate their safety guard from the actual
  workload; the guessed user-entered cost-cap field is removed. Saved fixed-guard jobs remain compatible.

### Added

- Package B8a optional OpenRouter ASR with the four owner-selected models and the existing shared
  key. Reviewed queue jobs retain their provider/model/cost guard; cloud uploads require fresh
  Start-queue consent, which is excluded from saved work/profiles. Live pricing, bounded WAV
  requests, no automatic retries and content-free charge/provenance records protect the pilot.
  Provider word timestamps feed the existing canonical/review/export pipeline without local ML.
  Whisper supports one speaker or separate synchronized tracks; mixed Scribe/MAI audio uses
  overlapping bounded chunks with conservative speaker continuity checks and review warnings.
- Package B regression/Windows–WSL acceptance checklist and short changed-step instructions;
  full terminology approval and EN/PL manuals remain after owner B acceptance.

- Package B8 explicit per-source audio-stream selection carried through planning, durable staging,
  retry and saved-work recovery, including channel analysis of the chosen stream. Optional recording
  IDs distinguish same-name episodes while preserving original source filenames and fingerprints.
- Content-based GUI media-folder discovery (bounded, non-recursive) and native file/directory
  picker handoffs for remaining path fields, with direct-entry fallback and UTF-8 Windows paths.

- Package B7 recent project/review references, named input/output locations and bounded canonical
  directory scanning with explicit queue selection. Discovery does not start ASR; changed results
  must be scanned again before adding durable canonical copies. Removing references preserves files.
  Portable profiles retain the project catalog and can deliberately omit embedded dictionaries;
  foreign/missing paths remain visible and are validated when used on another computer.

- Package B6 opt-in OS credential save/use/remove with a single OpenRouter key for ASR,
  correction and translation. Use the saved key explicitly after a restart; session-only and
  environment keys remain supported. Only Windows Credential Manager/Secret Service backends
  qualify; unavailable secure storage never falls back to plaintext files.

- Package B5 native Windows x64 lock resolution and repository setup/repair script with a
  SHA-256-pinned private FFmpeg 7 shared runtime and explicit cross-platform model preparation.
  Native launch prepares per-process media/CUDA DLL paths; doctor identifies Windows separately.
  Windows execution/GPU qualification is performed on the owner's machine after delivery.

- Package A: cancel waiting/running GUI transcription tasks at safe stage checkpoints, show
  requested versus completed cancellation, and stage retries as fresh attempts with source hashes
  rechecked. Cancellation stops being available when final publication begins.
- Settings & About temporary-workdir inventory, age/reason filters and expiring explicit cleanup
  previews. Version-2 markers retain allocation time, owner process and terminal retention reason;
  active/referenced/unknown/final artifacts and version-1 workdirs stay protected in bulk cleanup.
- Browser attachment downloads for existing manually reviewed source and translation exports,
  with exact version/name/byte hashes, durable private registration, session links and read-only
  verification of compatible legacy exports. Refreshing never reruns ASR or writes exports.

- Portable single-file user profiles in Settings & About: preferences, current workflow fields,
  default/selected workspace manifests, custom palettes and exact dictionary editions; independent
  dictionary import/export preserves original version, hash and provenance. Imports do not start
  jobs or replace the active editor, and missing external paths stay visibly unavailable.
- Persistent native playback-speed preferences for mixed episodes and individual media, sentence-
  boundary guidance and a red review note when ASR punctuation cannot support reliable sectioning.

- Live transcription phase, elapsed time, approximate percentage and per-machine measured ETA
  ranges. Unknown/slow phases have explicit fallbacks; observer/cache failures cannot fail a job,
  failed work never reaches 100%, and completion follows publication/exports/cleanup.
- An offline artist-reference ZIP builder using the real frontend with synthetic data, clickable
  workflow/editor controls and an inventory of custom, Lucide, generic and native icons/indicators.


- Source-review recording audio in the left rail with grouped-source/channel choice, native
  playback controls and per-block seeking through actual canonical word timestamps. Drafts are
  saved before seeking; ambiguous/inserted text is marked explicitly. Recording positions survive
  stage/recording navigation within the session. Original-source hashes, opaque session URLs,
  private working audio and bounded HTTP ranges protect identity and seeking.
- MP4, MKV, MOV, WebM, AVI and M4V input in discovery and GUI file selection. FFmpeg extracts
  audio through the existing pipeline while canonical provenance retains the original video.
  Missing/multiple audio streams have actionable errors; interactive stream choice is deferred.
- A repository-based percentage/ETA assessment with actual-event, historical-calibration and
  GPU acceptance requirements, followed by the phase-based indicator and optional calibrated ETA.

### Fixed

- Prepare NLTK language data in an isolated child with a private neutral working directory.
  This fixes native Windows model setup rejecting installed regex inside the checkout's .venv
  under NLTK 3.10.1, without disabling import protection or changing locked dependencies.
  Caller-relative NLTK_DATA locations and the model/config working directory are preserved.

- Automatically split long cloud mixed-speaker recordings instead of rejecting them above 24 MiB.
  Bound full JSON/base64 uploads below 24 MB, merge timed context without duplicate boundary words,
  remap speaker IDs from shared words and expose uncertain continuity in source review. Cost
  preflight includes overlap and per-request rounding; cancellation/no-auto-retry behavior remains.

- Subtitle partitioning keeps same-speaker words with overlapping provider time windows inside
  one cue, preserving canonical word timestamps and explicit cross-speaker overlaps.
- Portable staged manifests accept explicit recording IDs; new native picker/discovery buttons
  preserve the input-path hint immediately below the field.

- Remove POSIX-only startup/storage assumptions for Windows: native output locks, guarded
  descriptor permissions, Windows drive paths/system-directory checks and native folder picking.
  Workdir ownership probes never send Windows process-termination signals.

- Close owner-accepted package A with one source-review action panel: Undo, Redo, Save draft and
  Restore saved draft above Apply and Clear current draft. Remove the redundant Prepare text for
  review button while preserving automatic queue/correction-candidate draft preparation.

- Package A acceptance feedback: transcription-first rail labels and distinct ASR/workflow
  completion, blocking saved-work restore progress with real queue counts, immediate save/load
  busy feedback, and valid failed/cancelled history when a retry publishes its former planned path.
- Retry / Ponów replaces its selected terminal row with a fresh attempt. GUI checking/planning
  is one Dry-run step; missing confirmation preserves the reviewed plan while changed settings
  remain invalid. Batch planning uses the owner gear. Starting manual review skips unused optional
  LLM correction, including recovery from existing downstream artifacts.
- Native source-player controls receive sufficient rail width, with the browser overflow/speed
  menu replacing the permanent custom speed list. Native rates persist and remain profile-compatible.
  Half-screen navigation/history controls retain usable alignment.
- Localized cancellation, maintenance and save-omission messages; temporary inventory blocks stale
  rows during refresh and discards outdated selections/previews. Raw ASR file and durable-media
  retention guidance is clarified without starting the final EN/PL documentation rewrite.

- Completed queue history can recover after original audio is moved, while still requiring its
  canonical result/output. Saved reviews, applied/export pointers and new cancelled history are
  restored without repeating ASR or restoring human confirmations.

- Inspect and Dry-run keep distinct language (*) and speaker-count (**) explanations below all
  summary tables, spanning the full width and wrapping normally. Queue confirmation now names
  the reviewed plan and plural jobs, and source-review section counters align with their buttons.
- Reconciled current owner acceptance and podcast-workflow scope across plans: research benchmarks,
  universal dictionaries and hardware presets are optional; precise ETA calibration is no longer
  required. Native Windows remains planned. Complete EN–PL copy approval waits for feature completion,
  Polish manuals follow approval, and screenshots wait for custom GUI/icons. Artist waiting is non-blocking.
- Installation docs distinguish tested RTX 3090 hardware from an unqualified >=8 GB VRAM expectation.

- Inspect, dry-run and staging operate on the same complete pending selection, retaining each
  episode's language/speaker count and exact-plan confirmation. Grouped tracks and video episodes
  enter the queue together; Inspect uses explained starred selection values when metadata is absent.
- Sentence ends near the review word/speaker targets replace fixed mid-sentence cuts, preserving
  canonical timing and edits. Source block actions share a row and use Merge with previous block.
- ETA is hidden by default and enabled in Settings & About after three comparable successful runs;
  elapsed renders each second without increasing API polling. Timing history stays machine-local.
- Framed artwork credit, original-logo framed favicon for dark browser chrome, and localized
  batch-summary headings/processing values.

- Late active phases retain positive remaining time without consuming later-phase estimates;
  ETA is withdrawn on overrun instead of displaying zero before completion.
- Source review plays a synchronized mix of all episode files/channels, so isolated guest tracks
  remain audible. Muted original-source filename hints stay independent of edited speaker labels.
- Single-speaker reviews honor the word limit instead of becoming one unbounded text field.
  Existing drafts have bounded presentation; source timing and saved bytes remain unchanged until
  explicit draft save. Provenance-only updates retain the caret and scroll position.
- Language information closes on outside click/tap and Escape, with keyboard focus restored.
- Documented the specific ONNX/VAD/Wav2Vec2 terminal messages without changing model weights,
  locked dependencies or hiding unrelated warnings.


- Source and translation Save actions now highlight missing human verification and explain it
  next to the checkbox before submitting any publication request. Checking the box clears the
  local error; backend approval requirements remain unchanged.
- Path help appears directly below the server input. Polish selection/review identity wording
  is corrected, and accessible language information explains the observed, unguaranteed EN-on-PL
  behavior without changing transcription or translation engine settings.
- Example default is the first fresh-session color profile and is visibly distinct from the
  owner's EwP Brand® profile. Legacy brand/workspace identities, explicit production settings,
  saved custom colors and earlier exports are preserved.
- The owner-provided animated gear replaces native progress circles across pending request,
  status and running queue/card feedback. Original artwork and reduced-motion behavior are
  retained; its exact SVG CSS is allowed by a pinned policy hash without arbitrary inline styles.

- Start queue recovers after asynchronous success/failure and follows live job state, so later
  staged work can run alongside completed history. Finished ASR jobs are not started again.
- Applied translations export after visiting other stages without regenerating a candidate;
  apply/export resolve their output root from the active saved review rather than a transient
  provider candidate. Source lineage and explicit verification requirements remain unchanged.
- Processing language is retained per selected recording and used by multi-recording Inspect.
  Shared output precedes input paths and the dictionary library loads on session initialization.
- Audited Polish UI copy now includes asynchronous statuses, summaries, decision labels, dialogs,
  hover text and error descriptions while preserving original diagnostic codes and raw technical
  messages. Technical text is smaller; Add speaker spacing and validation controls are corrected.
- Source/translation action names and numbered instructions match the revised Apply / Save and
  prepare for export / Save and export flow. Full Polish documentation is planned after owner
  terminology approval; English remains authoritative in the repository.


- Inspect checks all selected unqueued episodes, staging advances selection and staged inputs
  cannot be inspected/planned again. Recording cards open the current workflow step. Main queue
  removal is per-row; completed-only cleanup preserves unfinished/failed work and saved files.
- Dictionary management now supports blank/example/file creation, viewing, comparison, immutable
  edited editions and reversible removal from lists. Existing corpus proposals remain available.
- YTT profiles come from configuration, including EwP brand, with full preset swatches and separate
  Preview / Apply / Save actions. Custom profiles persist; previews never silently change exports.
- Reduced header space, vertical Quick steps, clearer light artwork, muted diagnostics/hints and
  below-queue legends. Review panels match height and align history/Clear actions responsively.
- Translation direction defaults to the source language, highlights selection and requires inline
  acceptance of changes. Auto-filled source details and optional dictionaries collapse; Skip is
  below the queue, and translation review has secondary Clear and explanatory Apply/export help.


- Workflow stages now have numbered short instructions, matching control-group headings and
  offline per-stage guides. The prototype-aligned shell puts recordings on the left, a numbered
  stage strip over the workspace, and responsive task/speaker context beside it.
- Source review has compact side-by-side validation/history controls below the transcript,
  Preview retains the viewport, and source/target text boxes grow on editing, navigation and resize.
  Cursor splitting preserves real pointer/keyboard caret state and shows adjacent validation;
  edits made during a pending save are retained rather than overwritten.
- Speaker names and colors includes live YTT profile previews and retained custom overrides;
  the action is named Add speaker. Stage queues and optional skip/history actions are quieter
  and more compact while preserving existing state markers and operations.
- Native dependency failures explain possible Ubuntu 24.04-to-26.04 upgrade incompatibility
  and link a bundled recovery guide. Installer regression tests cover automatic native setup.
- Settings & About now contains the optional dependency test, post-test Doctor report and
  terminal dependency-repair instructions. Ubuntu 24.04 and 26.04 are accepted baselines.
- A repair script restores locked speech packages and installs private FFmpeg 7.1.5 audio
  libraries when TorchCodec cannot load Ubuntu 26.04's system FFmpeg ABI. Lazy speech imports
  use the repaired libraries; system FFmpeg and model caches stay intact. Doctor also offers
  an explicit `--test-speech-runtime` check. Fresh installs include the native check/repair.
- Selected audio uses the clearer **Remove from list** label. Transcription queue columns
  have compact spacing and a lower minimum width to avoid unnecessary half-screen scrolling.
- WSL GUI launch instructions identify the separate `ewp-waveform` checkout as a cause
  of `Failed to spawn: transcriber`, with project-name verification and recovery steps.
- GUI header hierarchy, larger logo, local EwP light/dark background patterns and service status
  above the stage navigation. Short Saved work/Settings pages no longer stretch header/context rows.
- Browser audio selection groups shared-prefix speaker tracks into one reviewed episode, preserving
  all source hashes through durable staging, workspace recovery and managed-source cleanup protection.
  Selection now gives visible feedback; staging without an exact plan highlights and focuses Dry-run.
- Failed queue items show diagnostic codes, backend exception details with credential redaction, and
  recovery guidance. An explicit **Test local dependencies** action checks media tools, CUDA/GPU,
  model paths and native speech-library loading in bounded subprocesses without downloading models.
- WSL output-folder picker enables Windows visual styles and DPI awareness; newer dialog runtimes
  request automatic shell upgrading where available. The host still owns the native dialog.

## 0.20.0 — 2026-11-16 (internal GUI preview; untagged)

### Added

- Integrated EwP Transcripts shell with stage navigation, active-recording context, independent
  batch selection, Polish/English UI and persistent system/light/dark preferences.
- Bundled approved identity assets, Montserrat/Noto Sans Mono fonts and Lucide icons with separate
  notices; no runtime CDN. Creator URL remains explicitly unverified pending the owner's real URL.
- Multi-file audio selection through real local copying and per-file inspect/plan/stage/start.
- Separate cursor splitting and selection isolation within protected anchors; dynamic speaker
  names/colors through additional revision-local speakers and explicit brand-palette adoption.
- Optional direct manual translation, visible stale-source context, and separate human-approved
  source/translated exports. Qualified configured-production YTT remains available; color overrides
  create new export versions without rewriting old files.
- Workspace recovery includes exact semantic-review pointers and speaker display/export preferences;
  restoration checkpoints dirty drafts, revalidates paths and never restores credentials/consent.
- WSL GUI quick start and one consolidated owner test plan. The reusable model-free browser check
  now proves restoration from an empty queue/browser state using paths, identities and draft values.

### Verification boundary

- Headless VM checks use synthetic/model-free fixtures. Windows/WSL, actual 200% browser zoom,
  real GPU/provider execution and new-palette YouTube qualification remain owner acceptance work.

## 0.19.0 (previous internal beta; untagged)

### Added

- Translation export provenance v2 records the number of intentional empty units and the
  `omitted_without_placeholder` behavior alongside the exact translation identity.
- Semantic translation review has a default-off **Allow empty translation units** confirmation.
  Translation schema 1.1 records each intentional omission and its aggregate count; preview and
  Apply must use the same setting, audits retain the source-bound omission, and derived TXT,
  HTML, SRT, and VTT exports omit it without blank placeholders. Legacy schema 1.0 translations
  remain readable.
- Saved work state now includes a managed-source inventory for the selected output root. It shows
  current-queue, saved-workspace, and workflow-lineage retention reasons and permits permanent
  deletion only for explicitly selected, freshly re-audited unreferenced copies. Referenced,
  changed, unreadable, and unsafe copies remain protected; publication artifacts are never deleted.
- Completed workflow circles now contain a visible check mark and failed circles a geometrically
  centered CSS-drawn X, so those states remain distinguishable without relying on their green/red
  colors or font-specific symbol alignment.
- The transcription queue has a confirmed **Remove selected queue items** action for staged,
  completed, or failed rows. It forgets only current work-state records, never referenced source,
  review, revision, candidate, or export files, and refuses queued/running jobs.
- The Inspect and plan section now uses a native browser picker for audio. Its explicitly chosen
  file is copied only into an owned, bounded loopback-server work directory for the active GUI
  session, then deleted when the server stops. The picker button displays **Working…** and
  **Done!**. The shared output root accepts direct path entry or a local OS folder dialog;
  browser directory upload and its all-files warning are not used.

- Every GUI workflow-stage queue now has an **Add saved results…** native multi-file picker.
  It copies only explicitly selected canonical JSON files into owned temporary loopback storage,
  validates them strictly, and deletes them when the GUI server stops; it never searches all
  user directories or sends them to the network.
- Selected correction-queue items now run sequentially in one failure-isolated batch. Each item
  uses its chosen output-root candidate and resume directories; completed items are removed from the
  selection and a later item still runs after an earlier error.
- Selected translation-queue items now generate non-final candidates sequentially, with per-item
  results, failure isolation, and a semantic-review handoff for each saved candidate.
- Saved work state has a confirmed **Clear current work state** action that forgets inactive queue
  history and unsaved browser state without deleting workspaces or publication artifacts.
- Workflow progress now distinguishes a non-final **LLM translation** candidate/skip from final
  manual translation and translated export. Skipping provider assistance is blue without blocking
  manual translation, review, application, or export.

- The GUI now exposes always-visible correction, review/export, translation, and semantic-review
  queues for every completed transcription in the active queue. Each item reopens only its exact
  workflow context; correction and translation also provide local checkbox and Select-all
  foundations for later consent-gated batch operations.

- Correction dictionaries can retain explicitly documented `manual_conventions` alongside
  conservative corpus-derived entries. They are immutable, source-bound provider context with a
  human rationale, carry forward through future proposal refreshes, and never become a hidden
  post-processing rewrite. The bundled Ethics in the Loop correction v2 adds the stable quoted
  and capitalized Polish show-title convention while preserving every v1 approved and rejected
  decision.

- Saved GUI workspaces now retain terminal queue history: completed or failed transcription jobs,
  their exact result identity, and non-secret optional-stage skip/error state. Loading validates
  every path before replacing inactive history; active or interrupted GPU jobs are never revived.
  Workspace auto-save detects queue-history changes as well as form-field changes.
- Saved work state now supports removing one selected workspace without touching transcripts,
  reviews, exports, or dictionaries. An optional user-space workspace storage directory allows
  workspace JSON files to be kept with normal backups, and a native file picker can import one
  selected saved-workspace JSON into that catalog.

### Fixed

- GUI-34a keeps the six-column transcription queue locally scrollable and keyboard-accessible,
  wraps stage status markers within their own cells, and stacks speaker/text controls at narrow
  desktop widths. Review, translation, provider, and workspace actions retain accessible wrapping
  and growing feedback space. Existing services, artifacts, palette, and workflow gates are unchanged.

- Saved workspaces with unavailable referenced paths remain selectable for confirmed removal.
  Restore and auto-save stay disabled, and deletion still removes only the workspace JSON.
- The Saved workspaces list now shows both the private default catalog and the currently selected
  custom catalog—the same set audited by managed-source cleanup. Entries identify their origin and
  load, overwrite, delete, import selection, and auto-save remain bound to the correct catalog,
  including duplicate imported IDs stored in different catalogs.
- Managed-source inventory and cleanup now show adjacent **Working…** and **Done!** feedback.
  Workspace auto-save defaults off and clearly warns that enabling it replaces the saved recovery
  point after queue changes, preventing an explicit workspace reference from disappearing after a
  silent default auto-save.
- Saving a workspace after changing output roots no longer fails because dormant form fields or
  inactive queue records point to files removed outside the GUI. Default workflow roots follow the
  selected shared output directory; unavailable fields/jobs are omitted with visible counts, while
  malformed, changed, or prohibited paths still fail closed.
- Managed-source cleanup now treats hidden latest/per-result transcript-review session pointers as
  durable lineage. A canonical copy required by **Restore saved review** cannot be misclassified as
  unreferenced, and deliberately deleted source paths are cleared from dormant browser forms.
- Workflow progress now includes the canonical result's `_vNNN` identity when discovering
  correction candidates, accepted revisions, and original exports. Successfully applied/exported
  work from a versioned imported result no longer remains pending in the queues.
- LLM-assisted translation now initially selects OpenRouter, matching correction, and immediately
  populates the corresponding Gemini model, cloud endpoint, JSON mode, and consent text. LM Studio
  remains available as an explicit local-provider selection; choosing it replaces the known Gemini
  cloud default with the qualified Bielik local model ID.
- Transcript **Preview** now saves a dirty review draft before validation, and disabled Apply
  guidance consistently asks for Preview rather than the obsolete separate Save-and-Preview
  sequence.
- Transcript review now reports `GUI_REVIEW_FILE_MISSING` when a required durable source was
  removed externally, names the missing path, and directs the operator to re-add the original
  canonical result instead of returning the generic invalid-request error.
- Successful correction, translation, review, and export retries now clear their prior queue-stage
  error. Stage queues also ignore legacy error metadata when durable artifacts already prove that
  the stage completed.
- Output-folder browsing now uses deployment adapters rather than a Windows-only assumption:
  WSL uses its host dialog; bare-metal Linux can use Zenity, KDialog, or Yad; headless/Docker
  operation retains direct server-visible path entry for explicitly mounted volumes.
- WSL browser opening and the output-folder dialog now retry Windows host executables explicitly
  through WSL's `/init` bridge when transparent `.exe` dispatch returns `Exec format error`;
  WSL launch no longer falls through to noisy `gio`.
- Validated browser-picked canonical JSON is preserved in a hidden, content-addressed folder
  under the selected output root before queue import. Browser-picked audio is preserved there
  when staged. Saved work states can therefore restore these hash-bound queue sources after a
  GUI or VM restart; temporary `.tmp` copies are used only during atomic publication.
- Explicit **Save current work state** now saves open dirty transcript and semantic-translation
  drafts to their authoritative review files before writing workspace metadata, so edits do not
  disappear when continuing in another browser. Periodic field-only auto-save remains unchanged.
- Failed WSL Windows-launch attempts now report an actionable diagnostic instead of silently
  opening no browser; folder-dialog startup errors include their actual cause.
- Saving work state ignores expired GUI-owned picker paths and explicitly reports session-picked
  queue items omitted because those temporary source copies cannot survive a GUI restart.
- The transcription queue gives filenames more room and groups completion stages in 2–3–2 rows.
  Selecting saved results before choosing an output root now retains the selection and imports
  it when a root is set. Versioned `_results_vNNN.json` files are accepted, with more precise
  canonical-content validation errors.
- Bulk correction skip updates selected queue items in one operation. Semantic translation
  review keeps each episode's draft bound to its own source when switching or reopening; Preview
  translation first saves dirty target edits, then validates that saved draft.
- Saved work state accepts the current translation provider fields; its button row and all stage
  queue actions align at supported widths.
- Imported results require the user's shared output root for correction, reviews, revisions,
  translation, and exports; temporary picker storage is never used as a publication directory.
  Queue tables show filenames by default and full paths on hover, while failed imports report
  the filename and exact error in their stage queue.
- Reopening skipped correction or assisted translation clears the blue skip and re-enables that
  stage. Previewing a saved transcript review scrolls to **Apply verified revision**.
- Translation progress now exposes the candidate path needed to populate semantic review;
  selecting several translation jobs no longer invokes only the single-file form action. Bulk
  assistance skip updates every selected item without requiring the single-file path fields.
  Batch actions clear stale single-item paths and reject an empty repeat click before any provider
  request, preventing accidental duplicate candidates.
- Dictionary catalog choices show the edition in the dictionary ID once; the separate JSON
  document-format version remains available as a tooltip instead of appearing as a conflicting
  second edition number.

- GUI paths no longer depend on a launch-time allowlist. Ordinary accessible user-space paths
  work across native and mounted Windows locations; symlinks and documented operating-system
  directories remain blocked. The obsolete visible list of “accessible user locations” and all
  recursive picker searches are removed.
- The session-only OpenRouter key panel now has explicit dark-mode foreground, background, and
  border colors, making it readable in Chrome dark mode.

- Review-control rows expand instead of overlapping Restore saved review with Undo and Redo.
- Each stage queue now shows the complete color-coded workflow, with its own stage emphasized and
  other stages subdued without removing their textual labels.
- Opening a translation candidate schedules its semantic-review scroll after editor rendering, so
  restoration of the editor's previous scroll position cannot undo the handoff.
- The OpenRouter key prompt no longer uses a native `dialog` top-layer element, avoiding the known
  Bitwarden inline-menu conflict in current Chromium/Bitwarden versions.
- **Skip LLM-assisted correction** applies to all selected actionable correction items and refreshes
  their blue skipped state in the main and stage queues.
- **Generate correction candidate** now has the same inline **Working…** and **Done!** feedback as
  other state-changing workflow buttons.

- The WSL GUI launcher now falls back to the configured local browser opener when the Windows
  PowerShell bridge fails, restoring automatic browser launch for ordinary `gui` starts.

- **Skip LLM-assisted translation** now opens an editable manual translation review instead of
  marking translation and translated export complete. Manual translation can therefore be saved,
  previewed, verified, applied, and optionally exported without a provider candidate.
- Save and Preview in the transcript-review control layout again display their local
  **Working…** and **Done!** feedback.

- Opening another queued correction or translation now clears the prior item’s consent and
  remote-endpoint confirmations, plus any in-memory translation candidate, before loading the
  new canonical result.

- Loading a saved workspace in an already-running GUI now refreshes terminal history without
  dropping its matching staged queue entries.

- Added result-specific GUI review-session pointers. Switching from one queued recording to
  another automatically saves the active editable review and restores (or prepares) the selected
  recording's own review, preventing one episode's draft from being reopened for another.
- Replaced separate queue handoff controls with one context-aware **Next step** action. It opens
  optional correction, an automatically prepared manual review, verified export, translation, or
  semantic translation review according to the first unfinished stage.
- Added explicit **Skip LLM-assisted correction** and **Skip LLM-assisted translation** controls.
  A queue legend now distinguishes not-started (grey), completed (green), failed (red), and
  explicitly skipped (blue) workflow stages. Skip/error annotations are process-local; immutable
  artifact-derived completion remains durable across GUI restarts.
- Added a visible general GUI **Working…** status while a state-changing browser operation is
  awaiting its local service response.
- Semantic translation review now preserves a separate saved draft for each candidate, switches
  candidates safely, and has a clear-current-review control that does not delete saved work.

- Added durable per-job GUI workflow completion indicators. The queue derives its green states
  from correction candidates, immutable verified revisions, original exports, accepted
  translations, and translated exports that exist on disk; a failed transcription is shown red.
  Completion therefore survives browser and GUI restarts without trusting browser memory.
- After audit/export of a verified translation, the GUI now offers **Proceed with next output**.
  It returns to the transcription queue and changes to **Queue finished** when every completed
  queued output has a verified translated export.

- GUI transcription now recomputes each staged source SHA-256 immediately before starting the
  transcription service. A changed or missing source fails with
  `GUI_SOURCE_FINGERPRINT_MISMATCH` before the decoder opens it; the operator must inspect and
  stage the current file again.

- Added a footer **Clear EWP browser state** troubleshooting control. After confirmation, it
  clears only this GUI origin's `ewp-*` browser-state keys and reloads; it never deletes saved
  reviews, revisions, exports, dictionaries, server-side queued jobs, or other files on disk.

- Translation provider controls now mirror correction controls: they are collapsed by default,
  keep the endpoint input directly below its label, and provide an exact-model **Check
  connection** action that verifies the selected backend without sending transcript text.
- Review preparation now groups five speaker blocks per section by default (with a shorter final
  section when needed). The count is configurable through
  `revision.anchor_target_speaker_blocks`.

- Added explicit OpenRouter cloud translation candidates alongside local LM Studio. The adapter
  requires a session-only API key, authenticated exact-model readiness checks, explicit cloud
  consent, disabled provider fallback, and cloud/parameter provenance without a secret. The GUI
  now selects the provider and exposes the shared session-only key action for OpenRouter.
- Added a recoverable semantic-translation editor in the GUI: one-unit or all-unit display,
  mirrored previous/next navigation above and below the review, bounded local Undo/Redo, and
  restoration of the last saved translation draft after a browser refresh or later GUI process.
  Translation text is persisted only by **Save translation draft** and must be previewed again
  before immutable application.
- Transcript-review text areas now expand to show their full text, with matching section
  navigation below the editor as well as above it.
- Added revision-scoped GUI speaker display names. They are stored in the editable review and
  immutable child revision, inherit into child review preparation, and override only exports
  resolved from that revision; canonical speaker IDs and canonical ASR artifacts stay unchanged.
- Added revision-local GUI speakers for manually separated transcript text. They have stable
  `speaker_NNN` identifiers and labels only in the review/revision lineage, enabling recovery
  from missing diarization speakers or shared channels without changing canonical ASR evidence.
- Added bounded draft-only Undo/Redo history and grouped review-editor controls. Split, merge,
  and revision-local-speaker edits checkpoint any dirty draft before changing block structure.
- Added removal of unused revision-local GUI speakers; speakers still assigned to review text are
  protected until the reviewer reassigns or merges that text.

### Fixed

- Selecting a completed queue item for correction now clears stale correction status. If that
  canonical result already has a correction candidate in its output root, the GUI restores a
  concise candidate summary instead of showing state from a different recording.

- Candidate-backed GUI reviews now retain their exact automated-correction parent through
  Preview, Apply, browser restoration, and saved review sessions. This prevents a valid
  correction candidate in a separate `correction-candidates` directory from failing with
  `REVISION_BASE_HASH_MISMATCH` during manual review.
- GUI filesystem fields now trim accidental leading or trailing paste whitespace while preserving
  whitespace that is part of the actual path.
- Added GUI manual-review selected-text separation and adjacent-block merging. Each resulting
  editable block can be assigned independently to a known speaker while protected anchors and
  the canonical result remain unchanged.
- Added explicit named GUI workspace save/load for allowlisted non-secret fields and current-step
  context in an application-owned user-state catalog. Paths are revalidated, stale work is listed
  unavailable, and credentials, confirmations, transcript text, and unsaved edits are excluded.
- Added optional change-sensitive 60-second auto-save after an explicit workspace save or load;
  unchanged state produces no write.
- Added hash-validated restoration of staged GUI transcription jobs. Only unstarted jobs are
  persisted; restoration re-hashes each source and reproduces its dry-run plan before restaging.
- Saving a manual-review draft now also saves an active named GUI workspace. The filesystem
  browser hides unreadable and temporary desktop/session runtime directories from selection.
- Added a read-only, CSRF-protected local filesystem browser for GUI media, result, revision,
  dictionary, and output path fields. Navigation is constrained to explicit allowed roots, hides
  symlinks, filters expected file types, and retains direct entry for not-yet-created outputs.
- Added explicit transcription language and speaker-count controls to GUI inspection, exact
  dry-run authorization, staged jobs, and execution. A plan produced with different controls can
  no longer authorize queueing with stale settings.
- Added an OpenRouter correction-model chooser with three priced Gemini 2.5 presets, an explicit
  manual-ID mode, and opt-in live availability/list-price checks for only those bounded presets.
  Live checks disclose the external request, run only on button press, and send no transcript.
- Added completed-transcription handoffs for optional LLM correction and direct manual review.
  Each fills the exact canonical result and containing output root, scrolls smoothly, and starts
  no correction provider request or review preparation automatically.
- Added a gated `Proceed to translation` handoff after immutable transcript application. It
  fills canonical source, verified revision, shared output root, and opposite target language,
  then scrolls to translation without starting a provider request or changing provider settings.

### Changed

- Semantic translation review now shows five units at a time by default, matching the transcript
  review's bounded-section workflow; reviewers can still choose the all-units view.
- Transcript-review fields retain a visible scrollbar as a safe fallback while expanding whenever
  their containing review section becomes visible.
- Refined GUI transcript-block editing: a selected sentence may include its immediately leading
  terminal punctuation without moving that punctuation to the new block, and whole-block merge
  now writes any dirty draft as a recoverable checkpoint before changing the visible draft.
  The unnecessary merge confirmation is removed; the merged result remains unsaved until the
  reviewer deliberately saves it again.
- Clarified that GUI-entered API keys are shared only within the active GUI server process and
  disappear when it stops; they are never saved in projects, workspaces, or browsers.
- Clarified the intentional single-user/single-organization credential boundary, aligned the
  auto-save checkbox with its label, and exposed distinct checked/saved/validation-failed status.
- Added immediate `Changes pending for auto-save` feedback for tracked workspace edits and
  visually subordinated the supplementary auto-save status line.

- Recorded successful Chrome/Firefox allowed-root browser qualification and clarified that roots
  are operator-granted capabilities rather than hardcoded work directories. Added roadmap work
  for persistent named roots and start-time source fingerprint revalidation/optional immutable
  snapshots instead of extension-only trust or fragile filesystem blacklists.
- Limited the 1–6 GUI speaker-count field to one typed or pasted character and recorded accepted
  browser evidence that dry-run summaries survive confirmation failures and clear after staging.
- Added roadmap contracts for separate, default-off punctuation-check and basic-editorial LLM
  correction modes with increased-usage/risk disclosure, versioned provenance, and mandatory
  manual review; the conservative lexical default remains unchanged.
- Replaced the fixed speaker-count list with a validated 1–6 number field plus explicit automatic
  detection, documented the expected accuracy tradeoff, and retained the last dry-run summary
  while queue confirmation or exact-plan validation fails.
- Clarified that dry-run already performs inspection, documented EWP Transcriber as part of a
  wider externally sourced model/API ecosystem, and made the current lexical-only LLM correction
  boundary explicit: punctuation and sentence boundaries remain manual-review responsibilities.
- Recorded future LM Studio connection/model discovery and explicit capability-gated loading,
  plus searchable broader OpenRouter model browsing, without expanding the accepted bounded
  preset slice prematurely.
- Require an explicit GUI dry-run output directory and highlight it when absent instead of
  later misreporting a missing matching plan. OpenRouter readiness now validates the key through
  authenticated `/api/v1/key` before checking the exact model catalog; public `/models` success
  can no longer produce a false green state for a fake key.
- Keep the connection light and a labeled `API check` result together below the buttons, allow
  long coded errors to wrap as one unit, and clarify that the informational key status means
  session-only use with no API-key storage.
- Added an explicit correction-provider connection check with a neutral/green/red indicator and
  distinct missing/rejected credential, unavailable connection, rejected HTTP response, and
  exact-model-unavailable errors; it sends no transcript text.
- Match confirmation error codes as well as legacy message wording when highlighting required
  controls, and clarify the OpenRouter spending-limit example as `USD $2`.
- Require an exact matching dry-run before reporting a missing transcription confirmation,
  explain the inspect/dry-run sequence, highlight the required queue checkbox, soften the Clear
  button, and collapse advanced correction provider/model/endpoint/reasoning controls.
- Added a password-masked OpenRouter dialog that transfers a key only to loopback server memory
  for the current process, clears the browser field immediately, exposes only configured/not-
  configured state, and never persists or returns the secret.
- Highlight required confirmation controls after transcript review, correction, translation,
  or semantic translation review rejects an operation for missing explicit confirmation; the
  highlight and accessibility-invalid state clear when the operator checks the control.

### Validated

- Qualified explicit dry-run output validation and coded credential/model readiness failures,
  including correct rejection precedence for fake keys and exact unavailable models.
- The first live readiness retest proved that OpenRouter `/models` accepts an arbitrary bearer
  value: both fake and real keys appeared green while exact fake models were correctly rejected.
  This result invalidated the original credential-check assumption and prompted `/key` validation.
- Qualified the collapsed correction provider settings, lower-emphasis Clear action, and
  password-dialog behavior including empty-on-reopen secret handling. The first queue-checkbox
  retest exposed and did not qualify the red outline because its matcher missed the coded error.
- Qualified shared confirmation highlighting in the browser: a rejected unchecked manual-review
  confirmation received the visible red outline, checking it cleared the outline, and applying
  the verified revision then succeeded normally.
- Qualified the verified-review handoff using an English example and revision 3: the button
  stayed gated until application, then filled exact canonical/revision/root lineage, selected
  Polish, preserved provider fields, scrolled smoothly, and started no translation request.
- Qualified dictionary catalog selection in the browser: correction and translation each
  discovered exactly one compatible Ethics in the Loop dictionary, displayed project/ID/
  version/language identity, reported local counts, and filled the exact selected path.
- Qualified the final dictionary evidence layout: list mode opens the first five examples,
  show-more opens the remainder, sequential mode shows one expanded example, and its inactive
  navigation controls disappear completely in list mode.
- Qualified browser dictionary publication against the 22-case private corpus: the previous
  dictionary restored all 41 decisions, and the GUI published a 4,438-byte immutable test
  dictionary plus its 58,616-byte reviewed proposal under a temporary root.
- Qualified browser semantic review through source/target editing, exact preview, manual child
  translation 3, audit reconstruction, and TXT/SRT/VTT/HTML/provenance export from the
  dictionary-backed 79-unit Bielik candidate.
- Qualified GUI LM Studio translation generation from the manually verified `s0e00` revision
  with the project PL→EN dictionary: 79 units, 867 source tokens, 1,051 target tokens, zero
  warnings, exact model/source/dictionary provenance, and an explicitly non-final candidate.
- Qualified disk-backed review restoration across browsers and confirmed that the bordered,
  labeled review-status surface is readable and correctly placed.
- Qualified the model-free browser review flow through editing, save/preview gating, two
  immutable revisions, and all six revision-backed export formats in WSL2.
- Passed formatting, lint, static typing, and all 640 tests for the current v0.9 GUI slices;
  verified that its bundled HTML/CSS/JavaScript assets are included in the built wheel.
- Built the `0.9.0` wheel and source archive and verified inclusion of the model-free browser
  review controller plus updated bundled review assets/help.
- Qualified the loopback shell on WSL2 with Firefox, LibreWolf, Chrome, and Brave, including
  exact allowed roots, health/about data, and rejection of an untrusted Host header.
- Qualified real WAV inspection, allowed-root rejection, cross-origin rejection, and the
  dry-run no-write invariant from WSL2; moved About into a compact footer and added explicit
  inspect/dry-run summaries plus a collapsible structured result.
- Qualified staged queue construction with two files, refresh and cross-browser persistence,
  staged removal, same-job-ID rejection, explicit execution, and canonical publication on
  WSL2. No GPU work began while items remained staged.
- Qualified the follow-up planning UI fix in the target browser: successful staging has no
  false API error, detail rows remain full-width, and automatic language is labeled clearly.
- Passed formatting, lint, static typing, and all 620 tests; the locked environment contains
  140 mutually compatible packages.
- Built the `0.7.0` wheel and source archive, verified version and `AGPL-3.0-only` metadata,
  confirmed inclusion of `LICENSE` and `LICENSING.md`, and scanned archive names/content for
  runtime/private payloads and credential-shaped values.
- Installed the wheel into an external `/tmp` target and ran it outside the checkout. Version,
  help, coded framework errors, and model-free TXT/SRT/VTT/YTT/HTML/segments export passed.

### Added

- Added bounded allowed-root dictionary catalog discovery and project/ID/version/language
  selectors to correction and translation forms while retaining explicit custom paths.
- Added browser correction-dictionary proposal, contextual evidence review, optimistic decision
  saving, retained prior approved/rejected decisions, and immutable project dictionary
  publication with exact proposal/corpus provenance.
- Added browser semantic translation review with immutable source units, editable targets,
  save/preview/manual-verification gating, exact-parent manual apply, audit reconstruction,
  and deterministic TXT/SRT/VTT/HTML plus provenance export.
- Added the first browser translation workflow for explicitly consented LM Studio candidate
  generation from an exact canonical or revision-backed source, with bounded backend/model
  preflight, optional project dictionary provenance, readable source-verification status,
  private resume state, and explicit non-final semantic-review labeling.
- Matched browser Bielik translation to the accepted zero-context compatibility profile;
  adjacent context had caused the model to return both the owned and neighboring unit.
- Added the first browser correction workflow for explicitly consented LM Studio or
  OpenRouter generation, optional project dictionary provenance, private resume state,
  non-final candidate summaries, and direct handoff into candidate-backed manual review.
- Added a three-second provider/model/credential readiness check before correction chunk
  retries and prevented local correction from overlapping active transcription GPU work.
- Added a model-free browser review workspace: prepare structured editable drafts without
  exposing anchors, edit text/speaker attribution, save with optimistic hash conflict
  protection, preview exact saved content, explicitly apply an immutable manually verified
  revision, and export TXT/SRT/VTT/YTT/HTML/segments from that revision.
- Connected read-only GUI inspect and dry-run forms directly to existing application
  services, with structured results, bounded in-process operation history, explicit-root
  containment, symlink rejection, Origin validation, and bounded JSON requests.
- Added a GUI Clear control that resets input/output fields and all visible operation results
  without mutating server-side history or artifacts.
- Added the first state-changing GUI workflow: an explicitly confirmed, CSRF-protected,
  single-worker transcription queue for one allowed-root file, with refresh-safe polling,
  sanitized failures, and existing atomic application publication underneath.
- Split queue staging from execution. Users can collect files from different allowed roots
  into one shared output directory, review/remove staged rows in a table, then explicitly
  start the serialized queue. The readable planning/queue tables expose decisions, warnings,
  logical job IDs, and planned results; duplicate inputs and logical-output collisions stop
  before execution. Added expandable on-page guidance and bundled local help.
- Added the first executable local-browser GUI slice: `transcriber gui` serves a bundled,
  responsive offline shell on loopback with versioned health/about/allowed-root APIs,
  compatibility checking, security headers, Host validation, coded errors, and no ML load.
- Changed automatic browser opening under WSL2 to use the Windows PowerShell bridge quietly;
  launcher failure leaves the printed URL usable instead of emitting a misleading `gio` error.
- Accepted one self-contained local browser GUI architecture for WSL2, bare-metal Ubuntu,
  and the future Docker image, with normative workflow, allowed-root filesystem, security,
  privacy, accessibility, diagnostics, and staged implementation requirements.
- Added a guided, explicitly networked `scripts/setup-models.sh` that downloads exact
  pinned public snapshots and language data, privately reads the gated Hugging Face token,
  verifies every artifact, and runs readiness diagnostics without placing tokens in command
  arguments or files.
- Added a first-time Hugging Face guide covering gated pyannote terms, read-only token
  creation, hidden installer entry, revocation, and placeholders for future screenshots.
- Added candidate-aware manual review preparation. `revise prepare --revision` prefills
  from an exact compatible correction revision and protects its ID/number/hash plus
  automated-versus-manual verification label; preview/apply resolve that parent explicitly
  with `--revisions-dir` and publish an exact-lineage manual child.
- Added a complete warning/error-code catalogue with meaning, likely causes, safety impact,
  and operator actions. Automated coverage rejects undocumented codes emitted by domain,
  provider, batch, and CLI paths.

### Changed

- Fixed dictionary catalog scans aborting on valid proposal JSON encountered before project
  dictionaries; proposals and unrelated JSON are now ignored, and each picker reports local
  loading, empty, or coded failure status.
- Restyled translation review as numbered source/target cards with automatically sized target
  editors, consistent primary handoff actions, and a readable preview validation/publication
  summary instead of exposing only a technical status sentence.
- Reduced semantic-editor label emphasis so unit headings and target labels do not compete
  visually with the source and editable translation.
- Added dictionary candidate filters, a four-count proposal summary, five-example list
  truncation, list/sequential occurrence navigation, required-field highlighting, and
  visible post-publication feedback.
- Made visible dictionary evidence expanded by default and restored reliable hiding of
  inactive controls whose native `hidden` state had been overridden by shared flex styling.

- Strengthened the correction disclosure to state that API use is non-local and provider
  logging/retention/use/forwarding is outside application control; exposed dictionary
  provenance in the readable candidate summary and smoothed the manual-review handoff.
- Derived correction project identity from the selected dictionary's validated metadata,
  labeled the review identity, and retained explicit mismatch rejection for API callers.
- Clarified browser review state with readable validation/publication summaries and expandable
  JSON; protected open drafts from accidental Prepare replacement; visually distinguished
  disabled Apply/Export controls; and added persistent one-section/continuous review layouts.
- Restored the active saved review after refresh from its authoritative disk file, derived
  structured review/revision/export directories from one output root, guarded Clear with a
  confirmation, and disabled repeated publication of the same open review.
- Added an allowed-root-validated disk pointer for explicitly restoring the last review from a
  persistent output root across browsers and GUI restarts, plus a labeled status panel.
- GUI paths now reuse Windows/WSL/POSIX normalization before allowed-root authorization;
  Windows drive paths are convenient aliases, not a bypass around explicitly exposed roots.
- Compacted dry-run summaries to logical jobs, filenames, source decisions, and warning codes.
  Unchanged queue polling no longer replaces the table DOM, preserving text selection.
- Retained the submitted form across asynchronous staging so successful queue additions no
  longer display a false `GUI_API_UNAVAILABLE` message. Plan details now occupy a full-width
  row, and the implicit language is labeled `(auto)`.
- Dry-run and transcription now reject a batch containing separate episodes with the same
  derived job ID. They neither overwrite paths, misuse result versions as source aliases, nor
  silently prefer one format; explicit per-input aliases remain future work.
- Clarified the GUI footer as `EWP Transcriber v0.8.0` and `API v1.0`; license and warranty
  is now a direct link rather than an unhelpful plaintext disclaimer.
- Standardized repository and package licensing on `AGPL-3.0-only`, added the named author
  and licensing contact, and included the detailed licensing notice in distributions.
- Reconciled live status, roadmap, correction, and onboarding documentation with the
  completed fresh Ubuntu 24.04.4 WSL2 cross-workflow qualification and final YouTube YTT
  acceptance; retained intermediate ADR statements as historical test evidence.
- Expected application failures, policy warnings, command validation, batch records, and
  framework-generated usage errors now print stable diagnostic codes. Unexpected defects
  remain tracebacks rather than being mislabeled as expected failures.
- Added canonical public repository and issue-tracker links to package metadata. The separate
  project website remains intentionally unset until it is deployed.
- Clarified that internal beta versions remain untagged during requirements work and that the
  first public release is reserved for the checkpoint immediately before Docker-image work.
- Promoted the automated-correction traceability rows from implemented to verified using the
  already accepted provider, corpus, dictionary, privacy, and manual-review evidence.

- Expanded the primary README quick start, clarified that YTT/HTML are generated by the
  model-free export step, added post-installer uv PATH guidance, and refreshed the clean-WSL
  runbook.
- Changed fresh-transcription defaults to canonical JSON, machine-readable segments, and a
  clearly non-final TXT preview. Raw SRT/VTT remain explicit exports, while reviewed
  revisions are the recommended subtitle and translation source.
- Successful work-directory cleanup now also removes an empty per-run parent while
  preserving the configured work root and any sibling jobs.
- Automated correction now reports a concise canonical-input error when an empty shell
  variable or other mistake resolves to a directory, instead of exposing a Python traceback.
- Sanitized OpenRouter correction failures now retain the numeric HTTP status for diagnosis
  while continuing to discard provider bodies, request content, credentials, and arbitrary
  exception text.

## 0.4.0 - 2026-08-25

### Validated

- Passed the complete locked release gate: formatting, lint, static typing, and all 602
  tests.
- Built the 0.4.0 wheel and source archive, checked their metadata and contents for private
  benchmark or runtime material, and smoke-tested the installed wheel's import, CLI version,
  HTML export, and YouTube srv3 YTT export from an isolated target directory.

### Changed

- Added an explicit LM Studio translation `plain-text` mode for single-unit responses when
  a model translates successfully but emits malformed JSON around dialogue quotes. The
  complete response remains exact-operation-bound and is rejected when empty, fenced, or
  control-character-bearing; mode identity remains part of provenance and resume hashing.
- Added an explicit LM Studio translation `json-text` compatibility mode for models or
  backends that reject JSON Schema channels. It omits `response_format` while retaining a
  strict single-object prompt and local schema validation; mode changes prompt provenance
  and resume identity. Permanent HTTP failures now expose only the safe numeric status.
- Required disposable test and model-pilot outputs to use a dedicated `mktemp -d`
  directory under `/tmp`. Private corpora and repositories retain only reviewed,
  content-free evidence rather than resume state, candidates, exports, or intermediate
  benchmark bundles.

- Replaced the stale mid-v0.3 work status with a concise 2026-08-23 checkpoint: completed
  v0.1-v0.3 work, structurally accepted manual translation, the exact ordered remaining
  v0.4 workstreams, and explicitly deferred later work now have repository-resident resume
  instructions. Reconciled the completed v0.2 revision requirements from `planned` to
  `verified` and the manual translation roadmap from planned to implemented.
- Defined the initial v0.4 translation scope as one bidirectional Polish-English
  pipeline, led by Polish-to-English podcast translation. Source-faithful style is the
  default; optional provenance-recorded register (`preserve`/`formal`/`informal`) and
  discourse (`preserve`/`academic`/`general`) guidance cannot alter facts, intent,
  speaker identity, or sentence lineage.
- Made the latest manually verified transcript revision the preferred translation source.
  Raw ASR and automated-correction sources remain explicit comparison branches, while
  local translation models receive their own no-dictionary benchmark instead of
  inheriting correction-model rankings.
- Added Qwen 2.5 32B Q4, Bielik 11B Q8, Llama 3.3 8B Q8, MADLAD-400, and NLLB-200 as
  unvalidated local translation benchmark candidates. Polish-to-English and
  English-to-Polish will use separate gold sets, reports, and rankings, with `pl -> en`
  as the primary production gate.

### Added

- Added canonical result schema `1.1` timed-segment semantics with the closed `speech`, `music`,
  `laugh`, `cough`, and `note` vocabulary. Legacy results without `kind` load as `speech`;
  revised effective projection, segment JSON `1.1`, and subtitle cue planning retain kinds
  without inferring brackets, italics, colors, or other presentation.
- Added `dictionary correction propose` to derive repeated, consistent Polish correction
  candidates from exact canonical/manual-revision pairs, and `dictionary correction approve`
  to publish only a fully reviewed, project-scoped dictionary. Proposals retain corpus hashes
  and case scope; approved dictionaries retain proposal hash and never activate implicitly.
- Added explicit `revise correct --dictionary` integration for LM Studio and OpenRouter.
  Only source-present entries reach each editable chunk; dictionary ID/hash alter operation
  and resume identity, while immutable LLM revision provenance and audits record the selected
  project dictionary or `null`.
- Versioned Polish correction proposals to `1.1`. Every occurrence now includes marked
  source and corrected neighboring context for human decisions, while leading/trailing
  punctuation and quotation marks are removed from proposed lexical keys. Older context-free
  proposals therefore cannot be approved by the new command.
- Made correction dictionaries durable decision ledgers: approved and rejected mappings are
  both retained, only approved mappings reach providers, and `--previous-dictionary` carries
  exact prior decisions into later proposals instead of reopening them as pending. Added the
  versioned `dictionaries/<project>/<purpose>/<language-or-direction>/` repository catalog.
- Published the reviewed Ethics in the Loop Polish correction proposal and dictionary in that
  catalog: 19 approved and 22 rejected decisions across 22 compatible public podcast cases,
  with exact proposal lineage verified by the automated gate.
- Recorded the first dictionary-assisted Gemini 2.5 Flash correction smoke: four clean
  OpenRouter requests, exact dictionary provenance, no token/speaker drift or warnings, and
  `$0.023449` provider-reported cost. Quality claims remain gated on the matched no-dictionary
  control and manual-gold comparison.
- Reclassified correction dictionary `job_ids` as derivation lineage rather than a runtime
  allowlist, and required explicit matching `revise correct --project-id` selection. This keeps
  dictionaries project-scoped while allowing held-out and future episodes. Recorded the
  in-sample `s0e01` result: dictionary assistance removed 10/72 gold-relative errors versus
  2/72 without it, but no generalization claim is made because the case informed extraction.
- Recorded the held-out `s0e00` Gemini comparison. Dictionary assistance reduced raw WER by
  50% (22 errors to 11) versus 3 errors removed without a dictionary, with comparable runtime
  and cost and no token/speaker drift. Three exact edits unsupported by gold remain explicitly
  pending manual harm/style classification.
- Added `benchmark correction review`, which writes an exact-manifest-bound private `/tmp`
  artifact containing only unsupported edits, bounded normalized source context, and any
  overlapping gold edits for focused human classification. Content-free reports stay clean.
- Added an explicit normalization notice to private correction reviews so punctuation removed
  for lexical scoring is not mistaken for artifact corruption. Recorded owner review of the
  three held-out dictionary edits as supported ASCII domain conventions, with no harmful edit.
- Added strict, explicitly selected project translation dictionaries with direction/job
  scope, deterministic file hashes, request/resume identity, provider context, and immutable
  candidate provenance. Dictionaries remain disabled unless `translate automate --dictionary`
  names an exact JSON file.
- Added first-class dictionary provenance to translation snapshots and manual children,
  explicit dictionary-or-null declarations in audits, and deterministic export provenance
  sidecars so TXT/SRT/VTT remain clean while their dictionary version/hash stays auditable.
- Made semantic benchmark preparation inherit dictionary identity/hash directly from the
  immutable candidate, preventing dictionary-assisted runs from being reported as null.
- Added provider-neutral automated translation requests and responses with one exact owned
  sentence unit, bounded read-only context, deterministic operation identity, strict local
  response binding, and a network-free deterministic mock provider.
- Added bounded automated-translation execution, sanitized retry/permanent failure
  handling, private exact-operation resume entries, content-free operational summaries,
  and immutable LLM-provenance candidate construction without changing source artifacts.
- Added `translate automate` preview/publication for mock and LM Studio providers. The LM
  Studio adapter uses strict structured output, loopback-only endpoints by default, exact
  model/prompt provenance, usage capture, and separate exact-scope translation consent.
  Every CLI outcome warns that automated translation is non-final.
- Extended automated translation to deterministic failure-isolated directories with
  per-result resume state and latest-compatible source-revision selection. Added explicit
  manual acceptance through `translate prepare --parent-translation`: the protected review
  is prefilled only after exact candidate/source/style/unit validation, and apply publishes
  a new manual child with immutable parent ID, filename, number, and SHA-256 lineage.
- Added the first exact-lineage translation benchmark workflow. It stages automated
  candidates with compatible manual references, creates private per-unit human semantic
  assessments, and emits content-free direction-specific reports. Meaning fidelity is
  scored independently of lexical wording; names, explicit dictionary terminology, and
  project conventions use a separate compliance dimension. Pending review, artifact hash
  changes, source/style/unit mismatch, and mixed directions fail closed.

- Added the first strict v0.4 translation domain models for language direction, style,
  exact canonical/revision source identity, source verification status, parent lineage,
  manual/LLM provenance, speaker-safe timed units, statistics, warnings, and immutable
  complete snapshots. Contradictory verification, duplicate source ownership, invalid
  timing, and inconsistent statistics fail validation.
- Added deterministic translation source-unit planning that covers effective transcript
  tokens exactly once, treats speaker changes as hard boundaries, inherits integer
  timing, and reuses established abbreviation/domain non-ending rules.
- Added exact-lineage manual translation review preparation. It resolves raw or compatible
  revised text, records whether the source is raw, automated, or manually verified, and
  emits immutable source context with blank target-language fields as the only intended
  editor input.
- Added deterministic `EWP-TRANSLATION 1` rendering and strict parsing. Compact metadata,
  unit identity, speaker, timing, source hashes, and token ownership are machine-owned;
  only `> ` target lines are editable, and changed source text fails hash validation.
- Added pure manual-translation preview construction. Reviews with any blank target fail;
  complete reviews become unpublished immutable snapshots with normalized target text,
  exact source mappings, manual provenance, direction/style, and verified statistics.
- Added locked, non-destructive translation review publication and atomic language-qualified
  immutable translation numbering. Apply-time source validation reconstructs canonical or
  revised units and rejects changes to metadata, speakers, timing, hashes, or token ownership.
- Added the first model-free `translate prepare`, `translate preview`, and `translate apply`
  CLI workflow for one Polish-English file. It exposes explicit target language and optional
  style guidance, requires the exact canonical/revision source at validation, and publishes
  only complete manual translations; later slices added batch operation and exports.
- Added a Draft 2020-12 translation JSON Schema and a validated English-to-Polish example
  snapshot. Schema validation and strict domain-model validation jointly cover portable
  structure plus cross-field source, direction, ownership, timing, and statistics rules.
- Documented the shipped single-file manual translation workflow in the complete operator
  runbook and CLI contract, including preferred verified input, exact source replay,
  protected review fields, style controls, immutable naming, and explicit pending slices.
- Added deterministic translation-review discovery plus exact batch source resolution.
  Revision-directory selection uses the highest compatible revision validated against the
  canonical SHA-256; applying prepared reviews resolves their recorded filenames, hashes,
  IDs, numbers, and methods rather than guessing from timestamps.
- Extended manual translation prepare, preview, and apply to deterministic directories
  with per-item failure isolation and exit-code-5 partial failure semantics. A revision
  directory selects each result's latest exact compatible revision; prepared reviews
  later resolve their recorded canonical and revision identities independently.
- Updated the complete runbook and CLI specification with copyable batch translation
  commands, the distinct `--revision` prepare and `--revisions-dir` validation roles,
  retry guidance, exact per-result selection, and current audit/export limitations.
- Added deterministic model-free TXT rendering from immutable translation snapshots.
  Multi-speaker output uses stable speaker IDs because display names remain presentation
  data; publication is locked, collision-safe, and idempotently skips identical output.
- Added `transcriber translate export` as the first translated-output command. It accepts
  one immutable translation JSON, normalizes Windows/WSL paths at the application boundary,
  writes deterministic UTF-8 TXT, and reports written versus identical skipped output.
- Added conservative SRT/VTT planning from translated sentence units. Target text is
  wrapped and, only when required, split inside its inherited unit interval; no target-word
  alignment is claimed. Overlapping source intervals remain explicit and render safely.
- Extended translated TXT/SRT/VTT export to directories with deterministic snapshot-only
  discovery, per-file failure isolation, recursive opt-in, idempotent skips, and exit-code-5
  partial failure reporting.
- Documented translated TXT/SRT/VTT single and batch export, including stable-ID speaker
  presentation, inherited sentence timing, the absence of target-word alignment claims,
  collision preflight, idempotent replay, and the remaining audit/provider scope.
- Added exact-source translation audit reconstruction and locked idempotent audit
  publication. Audits reopen the canonical and optional revision source, validate every
  unit's IDs, speaker, timing, token ownership, and hash, then pair reconstructed source
  text with target text for human inspection.
- Updated the complete runbook and CLI contract with translated batch export and exact
  source/revision audit commands, output semantics, non-mutating audit mode, and the
  sentence-timing precision boundary.
- Added the dedicated translation playbook covering corrected-Polish source selection,
  batch prepare/edit/preview/apply/audit/export, VS Code editing, external web-model
  privacy, `[cite: N]` removal, and fail-closed migration from legacy translated reviews.
- Reclassified the grammar-edited Polish private corpus as correction/translation source,
  not ASR ground truth, and the artistically translated English corpus as pipeline-only
  validation until a narrower translation-quality reference contract exists.
- Fixed English sentence boundaries ending in closing quotation marks while preserving
  both English `."` and Polish `”.` punctuation in sentence planning and exports.
- Prevented legal case names such as `Battle v. Microsoft` from splitting translation
  units after `v.`. Documented that sentence units improve subtitle timing, audit locality,
  and bounded retries without asserting one-to-one Polish-English syntax; bounded
  speaker-chunk unitization remains a versioned fallback if corpus evidence requires it.
- Added the v0.4 manual-first translation contract: exact source lineage, deterministic
  speaker-safe sentence units, immutable complete artifacts, staged batch review and
  export, and a shared validation boundary for future instruction and specialist models.

### Validated

- Prepared 24 English translation reviews from the private canonical corpus and each
  result's latest exact compatible corrected Polish revision: 24 prepared, 0 failed.
- Applied and exported the operator-mapped English corpus without errors; generated SRT
  and VTT were reported readable. This is structural pipeline evidence, not an accuracy
  score for artistically translated text.
- English sentence boundaries ending in closing quotation marks, Polish punctuation with
  a period after the closing quote, and preservation through translated TXT/SRT output.

## 0.3.0 - 2026-08-21

### Changed

- Promoted the provider-neutral local/cloud automated-correction, benchmarking, and
  fresh-install onboarding work to internal beta version 0.3.0. Automated output remains
  a non-final candidate requiring manual review.

- Accepted the fresh v0.2.1-era benchmark instance as sufficient current installation
  evidence and deferred redundant installation-only testing. Full clean-machine testing
  from installation through all functional workflows will run manually once those
  workflows exist, then become automated.
- Deferred private manual-gold errata publication until translation-pipeline testing,
  when the private benchmark will also gain manually approved translation examples and
  correction/translation manifests will be rebuilt together.
- Refined the v0.4 platform-export roadmap with a conservative YouTube-oriented TTML
  1.0-compatible profile, stable speaker styles and configurable ordered color defaults;
  made synchronized HTML explicitly a CSS/JavaScript-free embeddable fragment; and added
  a versioned canonical timed-event `kind` design task for speech and non-speech events.
  The reviewed agent-pack RSS material remains publishing policy rather than current
  exporter scope.

### Added

- Added opt-in raw, manually revised, and translated embeddable HTML transcript fragments with
  sentence-level seek buttons, explicit speaker turns, stable timing/speaker/kind data,
  escaped untrusted text, language metadata, and no embedded styling or behavior.
- Added a separate consuming-site HTML audio-player example with site-owned CSS/JavaScript,
  click and keyboard seeking, playback highlighting/following, accessible focus,
  reduced-motion handling, explicit theme and auto-follow controls, light/dark
  presentation, and readable unenhanced markup. Cross-browser seeking waits for media
  metadata and seek completion before playback, and the example includes a range-capable
  local server for Chromium media seeking. Real-media qualification passed Firefox,
  LibreWolf, Chrome, and Brave, including theme/auto-follow controls and a readable
  no-script fallback. Minor sentence-boundary acoustic spill remains an explicitly
  accepted inherited word-alignment limitation.

- Added an opt-in deterministic YouTube srv3 YTT export with one existing planned cue per
  paragraph, preserved planned line wrapping, millisecond timing, configurable stable
  speaker pens, bottom-center placement, structured non-speech italics, and parser-backed
  validation. This replaces the standards-based TTML profile after two accepted uploads
  discarded its wrapping, alignment, and colors. After a subsequent srv3 upload flattened
  `<br/>` elements, the renderer adopted the owner-supplied corrected template's literal
  in-paragraph newlines and near-white `#FEFEFE` default pen. The resulting bytes passed an
  unlisted YouTube upload with correct two-line wrapping, distinct speaker colors,
  centering, timing, turn labels, and Polish diacritics.

- Correction benchmark report v5 now derives exact normalized source-relative edit sets
  for candidate and manual gold, reporting per-case and aggregate true-positive,
  unsupported, and missed edits with precision, recall, and F1. Unsupported means absent
  from the exact hashed gold and still requires manual style/harm review.
- Added `benchmark correction operations` and persisted sanitized per-chunk execution
  metrics so private resume state can report attempts, retries, provider elapsed time,
  request/token volume, provider-reported cost, and legacy entries lacking those fields.
- Added `transcriber revise correct --revision PATH` so automated correction can start
  from an exact compatible immutable revision. The result is a complete standalone child
  snapshot that retains prior edits and records the parent's ID, number, filename, and
  SHA-256; incompatible lineage is rejected before provider execution.
- Added an explicit OpenRouter cloud-correction adapter with HTTPS-only uncredentialed
  endpoints, environment-only lazy bearer-key loading, structured-output capability
  requirements, disabled route fallback, sanitized retry handling, reported token and
  micro-USD cost capture, and network-isolated tests.
- Extended `transcriber revise correct` with explicit provider selection, `--allow-cloud`,
  and configurable API-key environment naming. Strict offline and reject consent stop
  before key lookup or request creation; cloud output remains a non-final candidate.
- LLM revision provenance now records effective non-secret adapter parameters while
  excluding credentials.
- Added explicit OpenRouter reasoning-token budgets, including `0` to disable supported
  model thinking. The setting affects request/resume identity and provenance so default,
  disabled, and enabled reasoning runs cannot be silently conflated.

### Fixed

- Required an exact-parent manual child to receive a translation number greater than its
  parent even when candidates and accepted translations use separate output directories.
- Restricted dictionary context to entries whose source form occurs in the owned unit. The
  first exploratory dictionary pilot sent every entry to every request and caused an
  invented speaker label, so that run is rejected as benchmark evidence.
- Tightened applicable dictionary matching to Unicode word/phrase boundaries. Entries are
  selected from source text only—`Szymon` never rewrites a source `Simon`—and are not
  post-translation substitutions.
  The versioned selection contract participates in operation/resume identity and candidate
  provenance so matcher changes cannot silently reuse older provider responses.
- Removed a contradictory JSON instruction from LM Studio `plain-text` translation mode.
  Raw prose is accepted directly; Bielik's valid one-field `target_text` or
  `translated_text` compatibility envelope is strictly parsed and unwrapped locally.
  Its observed optional string `translator_notes` or `translation_notes` field is discarded
  with a content-free per-unit artifact warning; malformed JSON, unknown fields, and
  non-string values fail. The versioned compatibility-envelope contract participates in
  prompt hashing, provenance, and resume identity.
- Unwrapped Bielik's observed valid JSON-string serialization in `plain-text` mode so
  transport quotation marks cannot become transcript punctuation. Strengthened the
  source-faithful prompt to copy personal names exactly without anglicizing or normalizing
  them; both changes participate in prompt/resume identity.
- Recorded the corrected 79-unit Bielik baseline: 79 requests, zero retries, 26,833 ms
  provider time, 1,051 target tokens, no provider warnings, and no remaining transport or
  ownership defects. Manual review still found semantic errors and three personal-name
  convention failures, so the candidate remains non-final pending exact-parent correction.
- Qualified the corrected Bielik candidate through exact-parent manual publication as
  translation 2, a successful 79-unit audit, and deterministic TXT/SRT/VTT export. The
  automated artifact remains non-final and distinct from its accepted manual child.
- Completed the first human semantic translation report for the no-dictionary Bielik
  `pl -> en` baseline: 71/79 faithful units, 6 minor errors, 2 major errors, semantic pass
  rate `0.89873418`, and 6 separately reported convention violations.
- Completed the paired general project-dictionary report. Semantic results were unchanged
  at 71/79 faithful, while convention violations fell from 6 to 2 without harmful insertion;
  remaining name failures confirm dictionary context is not an enforcement mechanism.
- Documented the planned production order: Gemini 2.5 Flash dictionary-assisted Polish review
  candidate, manual Polish acceptance, export, then translation from the accepted revision.
  Correction and translation dictionaries remain separate auditable artifacts.
- Warned whenever a single-file translation uses an unreviewed automated transcript
  revision. This remains supported, but artifacts retain exact `automated_candidate`
  verification rather than claiming manual source verification.
- Added explicit `--context-units` control and fixed Polish unit planning so a numeric
  period followed by a lowercase continuation, such as `6. rano`, does not create a false
  sentence boundary. This supports a zero-context rerun after the Bielik pilot showed
  adjacent-unit repetition and omission caused by context leakage.

- Automated correction alignment now treats canonical speaker boundaries as hard mapping
  constraints. Repeated or ambiguous text can no longer be mapped across speakers after a
  provider has returned the required immutable speaker blocks; manual review retains its
  explicit speaker-reassignment capability.
- Structured correction responses are now bound to the active synchronous request locally
  instead of trusting the model to echo an opaque operation hash exactly. Resume identity,
  text reconstruction, speaker blocks, and all safety gates remain strict.
- Invalid structured-response errors now include only content-free provider finish reason
  and response character count, allowing truncation to be distinguished from malformed
  stopped output without logging transcript or model-response text.
- Provider responses with `finish_reason=error` are now classified as sanitized retryable
  generation failures and use the existing bounded retry policy. Malformed content that
  finishes with `stop` or `length` remains a hard validation failure.

- Added the normative v0.3 automated-correction contract: provider-neutral adapters,
  faithful-repair policy, deterministic single-owner chunks with read-only overlap,
  locally derived change validation, scoped API consent, retry/resume/batch behavior, immutable
  revision provenance, private-corpus benchmark requirements, and acceptance checklist.
- Added the first provider-neutral correction primitives: strict request/response/change
  models, deterministic gap-free editable chunking with bounded read-only context, stable
  operation/content hashes, and a network-free deterministic mock provider.
- Added local provider-response verification that rejects wrong operation identities and
  deterministically derives exact insert/delete/replace changes from corrected editable
  text before revision construction.
- Connected validated mock responses to ordinary review anchors and the existing
  deterministic revision aligner, producing immutable LLM-provenance snapshots without
  letting providers construct mappings or artifacts. Added explicit `mock` endpoint
  provenance for network-free test revisions.
- Added strict `[correction]` configuration for target, maximum editable, and read-only
  context token counts, including packaged/example defaults and invalid-order rejection.
- Added application-facing mock correction preview and atomic apply operations that use
  resolved configuration, preserve the canonical result, and publish through the existing
  locked revision allocator.
- Added deterministic non-recursive mock correction batches with natural result ordering,
  preview/apply modes, per-result failure isolation, aggregate counts, and the existing
  continue-or-stop batch policy.
- Hardened resumable correction operation identities with provider, model, prompt,
  language, editable/context bounds, chunk index, and content hash.
- Added private, mode-restricted, immutable per-chunk resume entries. Only fully validated
  responses with an exact provider/model/prompt/operation identity are reused; corrupt or
  stale entries fail before another provider call.
- Added strict hash-bound automated-correction benchmark manifests and lexical reports
  for canonical-to-gold and earlier-revision-to-gold tasks, with exact base-lineage
  validation and no transcript text in reports.
- Wired an explicit resume directory into single and batch correction operations so
  validated chunk responses can be reused without repeating provider calls; preview
  remains write-free when no resume directory is supplied.
- Added a provider-independent correction API consent policy with distinct local/cloud
  warnings, strict-offline cloud blocking, reject/accept-once/persist choices, exact-scope
  reuse, mock bypass, and non-interactive denial by default.
- Added an atomic private consent store containing only exact non-secret scopes, with
  missing-store denial semantics, strict corruption handling, and duplicate suppression.
- Added bounded provider execution with adapter-enforced per-attempt timeouts, explicit
  retryable/permanent failure classes, retry counts, and sanitized latency metrics.
- Provider execution now replaces adapter exception details with stable sanitized errors,
  preventing request text, endpoint details, or credentials from escaping through failures.
- The provider-neutral response contract now carries optional token and micro-USD usage;
  execution outcomes combine it with request, retry, and latency measurements.
- Added the first real provider adapter for LM Studio's OpenAI-compatible loopback API,
  with a faithful-transcript structured prompt, strict JSON parsing, usage capture,
  injectable network-free tests, and rejection of remote or credential-bearing URLs.
- Added disabled-by-default LM Studio correction configuration for exact model/endpoint,
  prompt, chunking, timeout/retry policy, temperature, and private consent-store location.
- Added the production correction application boundary: exact-scope consent is resolved
  and optionally persisted before request construction, configured timeout/retry policy
  is applied, and local/mock provenance records the provider's actual endpoint kind.
- Added `transcriber revise correct` for single-result LM Studio correction with exact
  model/endpoint selection, warning and reject/once/persist consent, preview/apply modes,
  private resumable chunk state, and zero-call rejection behavior.
- Prompt provenance and resume identity now hash the adapter's actual system prompt and
  structured-response schema, preventing stale response reuse after prompt-contract edits.
- Added `transcriber benchmark correction build|report` to create private exact-hash
  bundles, select the latest compatible manual gold, and report separate
  canonical-to-gold, canonical-to-LLM, and gold-to-LLM lexical comparisons without
  transcript text.
- Added correction-specific lexical normalization that excludes balanced parenthetical
  and square-bracket review annotations, preventing manual speaker notes from being
  counted as ASR or LLM errors.
- Tightened the LM Studio correction prompt to v11 after the Qwen 14B v10 pilot scored
  worse than raw ASR against manual gold. Copying is now the default; grammar repair,
  stylistic rewriting, ambiguous edits, and dictionary-free terminology normalization
  are explicitly forbidden.
- Added a provider-independent numeric-literal safety gate: automated correction must
  preserve recognized digit-based values exactly, preventing factual mutations such as
  `5.2` to `4.0` while allowing punctuation changes around the same value.
- Added a short/long fixture matrix covering repeated words, punctuation, speaker changes,
  chunk boundaries, gap-free ownership, and bounded read-only overlap. Updated acceptance
  status for the already-tested exact-scope consent matrix without closing the remaining
  revision-child or comprehensive artifact-scan work.
- Added an explicit fresh-Ubuntu installer/verifier. Read-only verification is the default;
  `--install` confirms before Ubuntu package changes and locked-environment setup. The
  script never clones/pulls Git, installs an NVIDIA display driver, or downloads gated
  models. Root README onboarding now has concise installation and usage examples.
- Added a network-isolated full-path cloud privacy test covering consent persistence,
  private resume state, immutable revision, reconstructable audit, exact-hash benchmark,
  and content-free report. The bearer credential must appear only in the captured request
  header, never in any persisted artifact; consent, manifest, and report also reject
  transcript payload exposure.
- Added an explicit LM Studio `json-text` compatibility mode for model/chat-template
  combinations that fail grammar-constrained structured output. JSON Schema remains the
  default; the fallback omits only `response_format`, retains strict whole-response schema
  parsing and all correction safety gates, and has a distinct prompt/resume identity.
- Plain-JSON compatibility requests now include an initialized response template and
  explicitly distinguish immutable task input from the only allowed response keys. This
  prevents unconstrained models from echoing request fields as their response contract.
- Removed the redundant opaque operation ID from the synchronous plain-JSON fallback
  response after Bielik copied it with a one-character mutation. The application binds the
  response locally while retaining exact block count, order, speaker, text, and drift gates.
- Added the correction `output_mode` setting to the editable example configuration and a
  parity regression test; it was already present in packaged defaults and the CLI.
- Removed obsolete per-token metadata from LM Studio requests after a 120-token Qwen 32B
  chunk exhausted an 8K context before completing its JSON response. Speaker-block text and
  bounded context remain provider-visible; exact token identity stays local. The versioned
  wire contract now participates in prompt/resume identity.

### Validation

- Completed the reasoning-disabled Gemini 2.5 Flash baseline on the full 24-episode,
  77,607-word private corpus. All 24 revisions and audits were produced; WER against manual
  gold improved from `0.01077914` to `0.00889891` (17.44% relative reduction), with
  canonical-to-candidate WER `0.00338242`, zero speaker changes, and 19 retained alignment
  warnings. Report v3 measured 146 net lexical errors removed across 21 improved, 2
  unchanged, and 1 regressed episode. The 395 audited operations remain review candidates
  rather than final edits.
- Targeted review of the nominally regressed `S2E1` case found two genuine corrections
  (`postanowiamy` to `postanawiamy` and `króciczkami` to `króliczkami`) that exposed errors
  remaining in manual gold, plus one newly wrong numeric change. The hashed report remains
  reproducible but its quality interpretation is provisional until a later corrected gold
  revision is benchmarked. Recurring `na biało` and spoken-email forms were recorded as
  project-dictionary candidates.
- Review of nominally unchanged `S0E08` found another manual-gold error (`urodzin` rather
  than `rodzin`). `S0E10` exposed a valid Latinized/diacritic proper-name equivalence that
  exact WER cannot represent. Project-dictionary alias equivalence is now planned without
  unsafe global diacritic folding.
- Recorded a six-item pending private-gold errata table after high-improvement sample
  review found three further missed manual corrections in `S2E4v2_part2`. The sampled
  Gemini output was predominantly useful but retained near-corrections such as `Oba`
  instead of `obaj` and `IDEAS` instead of the project name `AIDEAS`; automatic
  finalization remains rejected.
- Deferred the corrected-gold Gemini rerun on the roadmap; the current 24-case report is
  the settled provisional baseline for near-term implementation work.
- Recorded about 25m21s operator wall time for the complete run including retries. Validated
  resume state accounted for 651 requests and `$1.218604`; the provider dashboard showed
  about `$1.34`, correctly remaining authoritative for billed malformed/rejected responses.
- Correction benchmark report v3 now records net and relative lexical error reduction,
  candidate edit distance, net correction efficiency, and improved/unchanged/regressed
  case counts without exposing transcript content.
- Correction benchmark report v4 adds content-free per-case and aggregate immutable
  revision statistics, total change activity, warning/alignment-warning counts, and
  speaker changes. Gold-relative edit-quality and provider runtime/usage aggregates remain
  explicitly open rather than being inferred from WER.

- Completed the authorized three-case OpenRouter pilot under prompt v11 and 120/160/30
  chunks. DeepSeek V3 0324 reduced 76 raw word errors to 67 (`0.00659124` WER) in about
  19m31s for `$0.088462`; manual review retained deletion/context caveats.
- Gemini 2.5 Flash with reasoning explicitly disabled reduced 76 raw errors to 63
  (`0.00619774` WER) in about 3m01s for `$0.155583`. Gold-context review accepted all
  audited edits. It is the leading pilot but remains a non-final review candidate.
- Stopped the preliminary OpenRouter Qwen 2.5 72B run after its short case deleted a spoken
  token. The rejected larger-chunk smoke cost `$0.004423`; no longer paid cases were run.
- Stopped the Gemini 2.5 Flash 1,024-token reasoning branch after its short case delivered
  the same lexical repairs as reasoning-disabled Gemini while taking 2.34 times longer and
  costing 1.84 times more. Disabled reasoning remains the cloud baseline.

- The three-case private Bielik 3.0 11B Q8_0 pilot passed the explicit plain-JSON adapter
  contract with no speaker changes. It remained deliberately conservative but scored
  `0.00767339` WER against manual gold versus `0.00747664` for raw ASR, so it does not yet
  pass the correction-quality gate. Private transcript text and artifacts remain outside
  the repository.
- Manual audit classified Bielik's five affected tokens: one correct repair, one still-wrong
  plausible repair, one newly wrong substitution, and a harmful two-word deletion. The
  resulting net two additional word errors exactly account for the measured regression.
- The compact-contract Qwen 2.5 32B three-case pilot completed without warnings and
  improved lexical WER by 1.3% over raw ASR, but took about 36 minutes 41 seconds. Manual
  audit found five useful repairs, two harmful changes, and two context-dependent
  punctuation edits, so a larger-chunk performance/quality pilot is required before any
  full-corpus run.
- Clarified that correction scoring excludes complete balanced round/square editorial
  annotations, whereas quotation marks alone are normalized away and all quoted words
  remain scored. Manual review accepted both Qwen 32B punctuation-only edits.
- Automated correction is now explicitly labelled in CLI output, help, requirements, and
  operator instructions as a non-final review candidate. Manual acceptance must verify
  wording, speakers, punctuation, quotation marks, and sentence boundaries before final
  publication or benchmark-gold use.
- Added planned unattended local benchmark orchestration through verified model
  load/readiness and optional unload APIs, with exact model/quant/backend/prompt/chunk/sampling/hardware
  matrix identity and no automatic paid-cloud authorization.
- Recorded the Qwen 32B 400/500/60 preview timing: 33 minutes 19 seconds across the same
  three cases, only 9.1% faster than 120/160/30. Quality remains pending publication and
  manual audit because the medium case lost one token.
- Rejected the Qwen 32B 400/500/60 optimization after publication and audit: it matched raw
  ASR WER, made 11 rather than nine changes, deleted a source token, repeated an incorrect
  proper-name edit, and introduced unsupported grammatical-form changes for only a 9.1%
  runtime reduction.
- Rejected the Bielik 11B F16 control: at 21.7 GB VRAM it took about 56 minutes 29 seconds,
  exactly matched the earlier Q8 lexical scores and harmful substantive edits, and added
  only unscored capitalization changes. It demonstrated no quality benefit over Q8.
- Completed the fair current-contract Bielik Q8 control at about 20.9 GB VRAM: 12 minutes
  15 seconds, roughly 4.6 times faster than F16, but one correct lexical repair was offset
  by a harmful two-word deletion and the result remained 1.3% worse than raw ASR.
- Added the consolidated local three-case comparison with exact prompt/contract identity,
  WER, runtime, manual audit outcome, and observed provider/runtime failures. No local
  candidate currently justifies an unattended full-corpus correction run.

### Documentation

- Updated v0.3 traceability and acceptance status to distinguish implemented neutral
  infrastructure from provider-dependent prompt, CLI, benchmark, and review work.

- Documented exact LM Studio model discovery, explicit local consent, safe preview/apply
  and resume paths, initial local benchmark candidates, and the deferred OpenRouter stage.
- Updated implementation status after completing LM Studio CLI/consent wiring and exact
  prompt-content provenance; the first real local smoke run remains an operator gate.
- Added benchmark-gated correction preset targets: GTX 1070 as the lowest planned GPU
  validation floor, optional CPU-only operation with 16 GB recommended RAM, and a later
  separate Apple Silicon build with 16 GB unified memory. Recorded candidate model and
  quantization matrices plus rented MacinCloud/Scaleway CLI/GUI validation provenance.
- Made non-loopback LM Studio endpoints explicitly configurable for LAN/VPN/Tailscale-like
  use while retaining loopback by default, exact-scope consent, and an additional network
  warning. Recorded the Qwen 14B Q8_0 32K/18.5 GB VRAM observation and planned Bielik
  Q8_0 versus CPU-offloaded F16 comparison as configuration-specific evidence.
- Added the post-functional public benchmark plan: BIGOS, FLEURS, Common Voice, and
  Multilingual LibriSpeech for lexical evaluation; VoxConverse and AMI for diarization;
  strict split/license/provenance rules; an optional separate general Polish dictionary;
  and a later licensed three-or-more-speaker public-podcast evaluation tier.
- Revised the LM Studio faithful-correction prompt to v2 after the first synthetic smoke
  response failed strict validation. The prompt now defines zero-based half-open token
  spans, verbatim `before` text, exact reconstruction, sorted changes, context exclusion,
  and the required no-change response without weakening local validation.
- Revised the prompt to v3 after Qwen returned a contradictory lexical edit and unchanged
  corrected text. Added deterministic category semantics, explicit final reconstruction,
  and conservative uncertainty rules; punctuation/capitalization/sentence-boundary labels
  can no longer conceal lexical changes.
- Recorded the successful public synthetic LM Studio preview under
  `faithful-correction-v3`: 8 revision tokens, zero warnings, and no publication. Cached
  response reuse and immutable apply subsequently passed without another provider request;
  all generated state and revision artifacts were mode `0600`.
- Added the operator runbook for the local Qwen correction benchmark: private path setup,
  exact input evidence, a short/medium/long pilot, resume-backed immutable publication,
  manual faithfulness review, and gated sequential full-corpus candidate generation.
  Final scoring remains blocked on the operator-facing manifest/report slice.
- Added content-free correction-span mismatch diagnostics (span, token counts, and
  character counts, alternate source positions, and truncated hashes) so private provider
  failures can be investigated without logging transcript text. Documented that Bash
  requires WSL paths even though the application
  accepts Windows paths, and that LM Studio developer logs expose full transcript payloads.
- Recorded the safely rejected three-case Qwen pilot and its observed RTX 3090 load of
  approximately 23.3 GB VRAM at 95%+ utilization; full-corpus execution remains blocked.
- Made both pilot loops stop at the first failed preview or apply instead of proceeding to
  later private-corpus cases.
- Replaced model-counted numeric spans in the LM Studio wire contract with copied stable
  first/last editable token IDs after the private pilot proved a six-position indexing
  error. Prompt v4 maps IDs deterministically back to core half-open spans and still rejects
  unknown/context/reversed IDs, non-verbatim before text, and inconsistent reconstruction.
- Replaced the ambiguous inclusive start/end token-ID pair with an explicit ordered list of
  every changed token ID after Qwen treated the end ID as exclusive. Prompt v5 requires
  non-empty, unique, contiguous editable IDs before the adapter derives a core span.
- Added content-free LM Studio schema diagnostics that report only failing field paths and
  validation error types, never raw response values or transcript payloads.
- Clarified in prompt v6 that every proposed-change object represents one contiguous source
  replacement and that non-adjacent corrections require separate objects. Content-free
  failures now include only the referenced numeric positions and count.
- Added prompt-v7 minimal-span and copy-only-before rules with a concrete generic example
  after Qwen removed punctuation from otherwise correctly addressed source evidence. Exact
  local before-text validation remains unchanged.
- Simplified prompt v8 to one stable start token ID plus verbatim `before` after Qwen copied
  an exact 11-token span but listed only four IDs. The adapter derives one unique contiguous
  end locally and rejects unknown/context starts or unmatched source text.
- Redesigned prompt v9 after both default and 120/160-token pilots proved redundant model
  patch metadata unreliable. LM Studio now returns corrected editable text; the application
  deterministically derives exact insert/delete/replace spans, before/after text, categories,
  speaker mapping, alignment, and audit. Optional provider annotations are advisory only.
- Added prompt-v10 speaker-block round-tripping after a text-only local diff crossed a
  speaker boundary. Block count/order/IDs are immutable and correction changes are derived
  independently inside each block.
- Clarified that review of the official `uv` installer is optional unless local policy
  requires it, replaced the clone placeholder with the public repository URL, and added
  current dependency/model download and free-space estimates to installation guidance.
- Added a root Requirements section covering the validated WSL2/Ubuntu/RTX 3090 baseline,
  expected but unvalidated Ubuntu deployment shapes, and future per-preset requirements.
- Added a v0.3 backlog item for a reviewable installation and verification script.
- Scoped the v0.3 installer to fresh installations, kept existing-installation updates
  separate, and specified future README Prerequisites, How to install, and How to use
  sections. Standardized storage guidance at a recommended 20 GB minimum (preferably
  SSD) while deferring RAM/VRAM qualification to preset validation.
- Recorded acceptance of the second model-free fresh-WSL installation and postponed
  redundant full model/runtime revalidation until later functional changes require it.
- Assigned automated local/cloud correction and fresh-install onboarding to v0.3; moved
  translation, synchronized HTML export and its acceptance tests, and optional
  project-scoped dictionaries to v0.4. Kept advanced 3+ channel handling in the later
  roadmap without assigning a release.

### Fixed

- Added model-independent automated-correction safety gates: LM Studio speaker blocks
  cannot exceed conservative token-count drift, and revision alignment cannot publish
  any automated speaker reassignment.
- Replaced the quadratic pure-Python lexical scorer with RapidFuzz's exact optimized
  Levenshtein edit operations, allowing long podcast transcripts to produce WER/CER
  correction reports in seconds rather than stalling on character-level comparison.

## 0.2.0 — internal release candidate — 2026-08-19

### Added

- Expanded the future GUI backlog with explicit About, License, and Source Code sections,
  including a direct link to the public repository.
- Included the full GNU AGPL v3 license in source
  and distribution artifacts, and documented contribution and warranty terms.
- Added the first v0.2.0 implementation slice: strict immutable transcript-revision
  domain models, artifact loading, and exact canonical-base compatibility validation.
- Added locked revision-number allocation and atomic, no-overwrite publication with
  base-result-version-aware filenames.
- Added strict `EWP-REVIEW 1` parsing and deterministic rendering with directive escaping,
  extension-header preservation, and stable base/anchor/speaker validation errors.
- Added model-free review preparation from completed canonical results, with complete
  segment-boundary anchors and speaker-turn preservation.
- Added locked, non-destructive review-file publication and an application-facing
  single-file review preparation operation.
- Added deterministic non-recursive result discovery and isolated batch review
  preparation with the configured continue/stop policy.
- Added strict transcript-revision configuration and the model-free `revise prepare`
  CLI for single canonical results and deterministic directory batches.
- Added deterministic per-anchor review alignment with merge, split, insertion, deletion,
  punctuation, speaker-reassignment, ambiguity, statistics, and provenance handling.
- Added non-mutating `revise preview` and atomic single-file `revise apply`, with
  `apply --no-apply` using the same validation and alignment path as preview.
- Added deterministic directory preview/apply, recursive opt-in, per-review failure
  isolation, and runtime-configured continue/stop behavior.
- Added safe external-editor review workflow with config/`VISUAL`/`EDITOR` resolution,
  automatic apply after a successful close, and a revision-free `--no-apply` path that
  retains the edited review.
- Added the shared effective-transcript resolver and revision-aware TXT/SRT/VTT/segments
  export through `--revision none|latest|PATH`, with inherited timing, corrected speakers,
  distinct filenames, and revision provenance in segments JSON.
- Added reconstructable base-relative revision audits, standalone `revise audit`, and
  optional `revise apply --audit` publication without making audit data authoritative.
- Added exact parent-revision identity verification, standalone child snapshots, and
  sibling revision behavior that shares a base without implying false lineage.
- Added deterministic revision-aware directory export with compatible revision
  selection, natural result ordering, per-result failure isolation, recursive opt-in,
  safe duplicate replay, aggregate/JSON reporting, and mixed-batch exit code 5.
- Defined future LLM correction as conservative transcription repair rather than prose
  editing, with mandatory proposed-change lists and independently reconstructed audits.
- Defined explicit multichannel topology handling, scoped cloud/local API privacy
  consent, and the complete future `Instructions/` operator-runbook release requirement.
- Defined the input preference order: synchronized mono files per speaker first,
  split-speaker stereo second, and reviewed diarization for mixed program audio. The
  future 3+ channel fallback is automatic only for recognized layouts and uses a
  dedicated topology confirmation—not `--force`—when layout evidence is insufficient.
- Recorded that advanced 3+ channel implementation is deferred to V2 or later. The
  completed 24-episode audio/corrected-transcript corpus remains a private benchmark
  outside Git until all episodes are public and a separate publication review passes.
- Expanded post-0.2 goals for local/cloud correction benchmarks, manual review of model
  revisions, manual/automatic translation lineage, approved project-dictionary candidate
  mining, and synchronized accessible HTML player testing. Added an explicit v0.2.0
  release-closure checklist without importing those later features into its scope.
- Defined private-corpus gold selection: the highest compatible revision is accepted
  gold, while earlier revisions remain intermediate inputs for raw-to-gold and
  revision-to-gold correction benchmarks.
- Closed the v0.2.0 manual-revision acceptance checklist against automated and private
  24-episode operator evidence. Added explicit regression coverage for proper-name and
  sentence-boundary edits, ambiguous alignment, long-gap insertion warnings, repeated
  words, anchor integrity, base immutability, and concurrent revision allocation.
- Added the top-level `Instructions/` operator entry point covering installation links
  and every shipped CLI workflow. Clarified root/revision help discovery and corrected
  batch-capable `export`, `revise preview`, and `revise apply` argument help.
- Added a concise WSL operator runbook for preparing, editing, previewing, applying,
  auditing, exporting, retaining, and recovering transcript revisions.
- Added optional audit publication to the automatic `revise edit` apply path.
- Clarified editor setup with exact project/user configuration paths, a copy-pasteable
  nano workflow, and errors that distinguish editor commands from environment variables.
- Prevented automatic revision creation when an external editor exits without changing
  the review, and documented staged Windows-editor review for long transcripts.
- Clarified that revisions intentionally store corrected token mappings, while corrected
  phrase/speaker segments are materialized as revision-aware derived exports.
- Made staged prepare, manual Windows Notepad editing, apply, and export the primary
  correction runbook; retained `revise edit --editor nano` as an optional shortcut.
- Documented the complete bulk correction workflow: directory preparation, manual
  editing, batch preview/apply with audits, partial-failure handling, safe targeted
  retries, and the current one-result-at-a-time export limitation.
- Made Windows VS Code the preferred manual review editor because its search and
  change-all-occurrences tools accelerate repeated corrections; retained Notepad as a
  small-edit fallback and documented why GUI editors must be opened outside `revise
  edit`.
- Recorded archive-review evidence for incorrect generated-review speaker boundaries
  and a missing review sentence, while distinguishing a log-only alignment hallucination
  from canonical transcript content.
- Accepted the planned v0.2.0 manual transcript-revision contract, including immutable
  full snapshots, `EWP-REVIEW 1`, revision-aware export, schema/example artifacts, and
  the implementation acceptance plan, with automated contract-artifact validation.
- Prioritized the 24-episode corrected corpus, later local/cloud LLM correction, separate
  manual/automated translation pipeline, synchronized HTML export, and optional
  project-scoped dictionaries in the post-0.1 roadmap.

### Validated

- Built the internal 0.2.0 wheel and sdist with synchronized metadata, console entry
  point, packaged defaults, AGPL license, and current source instructions. An isolated
  wheel-provenance smoke test passed prepare, preview, apply, audit, and revised
  TXT/SRT/VTT/segments export without audio or models.
- Passed the first real-episode staged revision pilot using Windows Notepad: review
  preparation, validation, immutable apply, audit, and corrected export completed
  without modifying the canonical result.
- Passed revision-aware bulk export on 24 manually corrected podcast results: all TXT,
  SRT, VTT, and segments outputs were generated (96 artifacts), and duplicate replay
  skipped all 96 without creating new versions.

### Changed

- Export failures now identify the failing format and a fixed allowlist of safe renderer
  invariants while continuing to suppress arbitrary internal or transcript details.
- Invalid review-body directives and text placement now report the exact review-file line
  number, making isolated batch failures directly repairable without reapplying
  successful reviews.
- Source filenames containing whitespace now emit a structured warning and remain
  accepted unchanged when their complete CLI paths are quoted.

### Fixed

- Preserved canonical and timing-derived overlap metadata while projecting corrected
  revision tokens, sorted reconstructed overlapping speaker groups chronologically, and
  interpolated consecutive inserted tokens across bounded canonical gaps. This prevents
  revised subtitle overlap and line-limit failures without changing accepted text or
  canonical timing anchors.
- Restored chronological ordering after final subtitle repartitioning so explicitly
  overlapping speaker cues cannot make SRT/VTT export fail after long silent intervals
  or fallback alignment.
- Prevented plain-text sentence splitting after common abbreviations including `m.in.`,
  `np.`, `tzw.`, and `vs.`.
- Prevented plain-text sentence splitting after `tys.` and address tokens ending in
  `.pl`, `.eu`, `.com`, or `.edu`, including the project domains `etykawpetli.pl` and
  `ethicsintheloop.eu`.

## 0.1.1 — internal release candidate — 2026-08-14

Backward-compatible operator and transcription fixes found during the fresh-WSL archive
pilot.

### Changed

- Replaced the implementation-era work status with the current internal-candidate
  status and V2 agenda.
- Consolidated live WSL documentation around fresh installation, current MVP operation,
  and actionable V2 feedback; historical validation material now lives under
  `archive/`.
- Top-level CLI help now points users to `transcriber COMMAND --help` for
  command-specific options.
- Standardized commit and pull-request titles as `<type>(<scope>): <summary>`.

### Fixed

- Missing-model diagnostics now point directly to `WSL config/MODEL_SETUP.md`.
- Windows drive paths are normalized before CLI file/directory dispatch and output-path
  planning, so directory transcription correctly uses the batch workflow.
- An omitted `--speaker-count` now preserves the configured `auto` default instead of
  silently forcing one speaker; `--speaker-count 1` remains the explicit fast path.
- Accepted Lightning checkpoint-migration, pyannote TF32-reproducibility, and pyannote
  short-window pooling notices are narrowly suppressed across the operations that emit
  them; unrelated backend warnings remain visible.

### Validated

- 289 automated formatting, linting, typing, unit, integration, schema, documentation,
  and traceability checks.
- Windows-path directory batch dispatch and output placement.
- Automatic and exact-count speaker selection, including a real two-speaker mono rerun.

## 0.1.0 — internal release candidate — 2026-08-05

Initial functional MVP release candidate.

### Added

- Local-first `doctor`, `inspect`, `dry-run`, `transcribe`, `export`, and `clean`
  commands with a CLI-independent application boundary.
- Deterministic single-file, natural-order directory, filename-derived, and explicit
  collision-safe group discovery.
- Conservative mono, dual-mono, split-speaker, mixed-stereo, and ambiguous-channel
  classification with explicit overrides and warning-only audio diagnostics.
- Offline pinned WhisperX large-v2 ASR, Polish/English alignment selection, pyannote
  diarization, chronological speaker normalization, and overlap provenance.
- Schema-versioned canonical JSON with integer-millisecond timestamps, timestamp-source
  provenance, source hashes, model revisions, effective configuration, stage timing,
  VRAM metrics, structured warnings, and sanitized failures.
- Regeneratable TXT, sentence-level segments JSON, and readability-balanced SRT/VTT.
- Atomic partial/failed/final state transitions, signature-based duplicate skipping,
  versioned forced reruns, output locking, interruption recovery, sequential batch
  isolation, and marker-verified privacy cleanup with age filtering.
- Manifest-driven WER/CER reports and error-only review diffs.
- Reproducible locked CUDA 12.8 dependency graph and Python 3.12 wheel/sdist packaging.

### Validated

- 279 automated formatting, linting, typing, unit, integration, schema, documentation,
  and traceability checks.
- WAV at 44.1/48 kHz, MP3, FLAC, M4A/AAC, Ogg/Opus, dual mono, split speakers,
  separate mono sources, mixed overlap, clipping, imbalance, long silence, fast speech,
  light recorder noise, and repeated intro/outro material.
- Polish recordings from 95 seconds through 151 minutes on an RTX 3090 under Ubuntu
  24.04 WSL2, including ten-job batch stability and real SIGINT restart.
- Short and complete 34.7-minute YouTube SRT/VTT readability and timing reviews.
- Offline installed-wheel transcription and locked installation in a fresh Ubuntu
  24.04.4 WSL2 distribution.

### Known limitations and deferrals

- Quantitative English, Polish/English code-switch, and three-speaker quality remains
  deferred until representative archive-derived references exist. The `pl`, `en`, and
  `auto` execution modes are implemented.
- Timestamp accuracy and DER/JER lack manually annotated reference data; provenance and
  structural behavior are covered, but quantitative thresholds are deferred.
- The lexical corpus contains only three manually verified Polish cases and is not yet
  statistically representative.
- Arbitrary FFmpeg-decodable extensions work as direct files; content-aware discovery of
  arbitrary-extension files inside directories is deferred to V2.
- Transcription correction, synchronized HTML, speaker-colored web presentation, and
  source-aware subtitle editing are V2 workflow items.
- The accurate preset is validated only on the reference RTX 3090; lower-memory GPUs do
  not yet have supported presets or performance claims.

### Distribution note

This version is for internal use and is not a public release. No public license is
declared in this release candidate. The private
`LICENSE_SKETCH.TXT` draft is deliberately excluded from both wheel and source
distribution artifacts. Do not create or push a public version tag, publish a hosted
release, or distribute artifacts for third-party use until the owner decides the
application is ready and chooses and commits the intended license terms.
