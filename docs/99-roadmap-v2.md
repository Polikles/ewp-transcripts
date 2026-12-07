# Roadmap and project work

Reviewed **2026-12-07** against public **0.29.9**. The [current TODO](../TODO.md) separates
completed work, planned features, recurring procedures and accepted limits. Dated verification
is in [checkpoints](checkpoints/); exact previous planning text is
[archived](../archive/project-status/2026-12-07-plan-review/README.md).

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

Release 0.29.9 and live EN/PL site are fully published/verified: owner publisher 47812979491,
Pages 47815464486, 11 anonymous asset downloads, nine attested subjects and 17 live website
resources. [Closure](checkpoints/2026-12-07-release-0299-pages-live.md).
There is no remaining release/Pages action or requirement to repeat accepted tests. Future
public changelogs compare against **0.29.9**, not the previous unpublished candidate.

## Selected next sequence and other bounded follow-ups

The owner selected this order on 2026-12-07:

1. DOC-WORKFLOW-01: described workflow documentation EN/PL and matching offline help.
2. PRIV-LOC-01: privacy-policy revision, owner review and accurate publication/effective dates.
3. SEC-02: applicable-framework review and separate security mapping/documentation, first local EN.

Start with the workflow documentation. Selection authorizes preparation; it does not approve
unwritten policy/report text or publish a release/site change. Other retained options below
have no newly selected order. [Session handoff](checkpoints/2026-12-07-fresh-session-handoff.md).

| Item | Scope | Responsibility / dependency |
| --- | --- | --- |
| DOC-WORKFLOW-01 | Described EN/PL workflow diagram, including optional local/cloud steps, manual review, exports and persistence; matching offline help. | Agent prepares; owner reviews clarity. Does not wait for final artist screenshots. |
| PRIV-LOC-01 | Explicit durable profile/dictionary locations in the next EN/PL policy revision, preserving previous versions/dates. | Agent drafts; owner approves before publication. Existing categories/limits already apply. |
| GUI-ADV-PROMPT-01 | Advanced-settings toggle; editable local correction/translation prompts, reset to preserved defaults, profile export/import and provenance/resume binding. | Agent designs/implements/tests; owner agrees UI/scope and runs targeted real-model checks. Preserve faithful validation/manual review. |
| REL-AUTO-01 | Identify and automate remaining machine-checkable release-checklist gaps beyond existing build/native/provenance/publisher gates. | Agent assesses gaps first; owner approves material workflow/cost/permission changes. Human decisions stay manual. |

## Independent research tracks

| Item | Deliverable and boundary | Required owner participation |
| --- | --- | --- |
| SEC-02 | Applicable-framework assessment followed by a separate local EN mapping: ISO 27001/42001, GDPR and justified candidates, actual scope/evidence/gaps/tradeoffs. [Review process](SECURITY_REVIEW_PLAN.md). | Review scope and draft before publication. The approved general report is complete; framework mapping is separate. |
| STORE-01 | MSIX/Microsoft Store feasibility and design for a solo individual developer: signing/updates, executable dependencies, writable state/models, CLI, coexistence/migration and local-model wizard. [Research plan](MSIX_STORE_PLAN.md). | Account/publisher decisions and prototype go/no-go, later Store/Windows tests. No Store package/submission is delivered. |
| SIGN-01 | Free OSS signing eligibility and a possible owner-approved Actions flow. | Service/account/identity decisions, signing approval. No paid-certificate commitment or current release blocker; credentials/private procedures stay outside Git. |

The proposed initial Store package has no speech models: cloud ASR and optional cloud correction,
with existing review/export and an explicit Settings wizard to add local models on qualifying
hardware. EXE remains an independent channel. The existing shared hardware classification can
be reused, but the Store-specific package, wizard and update/migration path are **not implemented**.
DEB is only a possible unselected future format.

## Larger optional product changes

| Item | Retained scope | Dependencies / verification |
| --- | --- | --- |
| E11: alignment/timing | Focused improvements to alignment/timestamps; no manual timing editor. | Define a specific symptom and representative material; targeted owner audio review. |
| R07: advanced channels | Crosstalk/deduplication, explicit channel/speaker topology, surround; preserve legitimate repetitions and sources. | Design identities/channel mapping and suitable material; targeted regression/owner review. |
| R09-A: bounded audio preparation | Diagnose likely problems, normalize loudness, investigate useful feasible dereverberation. Keep it simple, outside a general audio-restoration project. | Feasibility/design and suitable owner audio; no promise of repair quality. |
| R09-B: poor-audio attempt mode | Separate button/mode for original/prepared comparison, optional controlled readable-fragment composite and ONE repaired/composite audio export. Retain both canonical results/provenance. | Depends on useful preparation; design timeline/edit mapping and manual review before merging. |
| R10: subtitle extensions | Additional formats, styling/authoring, platform presets and preview beyond delivered TXT/SRT/VTT/YTT/HTML. | Choose actual target formats first; export/compatibility tests. Bilingual HTML is removed. |
| R11: non-speech authoring / optional detection | Extend existing timed-event authoring/styling; separately research opt-in experimental throat-clearing/animal-sound detection. Document uncertainty and false positives. | Model/schema/UI research and relevant examples; no promised high-accuracy Whisper switch. |

## Conditional work and unperformed validation

- **ART-DOC-01:** artist package → approved integration → UI regression/owner review → complete
  illustrated EN/PL manuals/screenshots. Only final-asset-dependent illustration waits for this;
  ordinary documentation, workflow diagrams and releases are independent.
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
