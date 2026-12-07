# Roadmap and project work

Current task priorities are in [TODO](../TODO.md), technical results in [WORK_STATUS](../WORK_STATUS.md).
This roadmap records product plans and dependencies, separately from current user instructions.

## Completed foundation

<a id="13-gui"></a>

Public 0.27.0 includes local/cloud ASR, mixed-model queues, source/translation review, dictionaries,
verified exports, saved work/recovery, EN/PL help, managed installation and a native Windows window.
Security report EN/PL v20 and privacy policy v2 are public; policy effective date is 2026-12-03.
Final-byte attestations, immutable GitHub Releases assets and independent download checks are
complete for that release. Pages is deployed. Dated evidence remains in checkpoints/release metadata.

WEB-02 supplied website revisions were deployed/verified; further appearance feedback is possible.
DOC-REL-01 README has complete EN then PL blocks. The completed documentation review reconciles
product scope, hardware advice, author voice and public versus historical records, including
additional README edits. Documentation source changes ship in the next package; released bytes
are not replaced. Site recommendation copy is deployed/verified in
[run47319742647](checkpoints/2026-12-04-docs-site-live.md); no deployment action remains.

A subsequent maintainer-supplied website copy correction is deployed and verified separately:
exact approved backup wording EN/PL and removal of the unsigned sentence. Pages47361144771 and
all17 live resource checks PASS; application0.27.2 publication stays complete. All website content edits require prior
maintainer knowledge/approval, except automatic version-number and new-release-link updates.
[Copy checkpoint](checkpoints/2026-12-04-web-owner-copy-correction.md).

## Current authorized batch and later order

Documentation review is complete. Profile corrections passed the owner Windows trial in0.27.1. A separate pre-queue-plan
persistence exception is corrected in public0.27.2; automated/native/provenance qualification passed.
Owner0.27.2 plan trial steps1–3 passed, including repeated close/reopen/addition with one/two
planned episodes. Release0.27.2 is public and independently verified; latest metadata/README are updated.
Pages47358351034 and all17 live resource/version/tag/download/hash checks passed; the release and
website update are complete. No publication action remains.
Owner authorizes GUI-ZOOM-01, INST-01, HWPOL-01 and CLI FR-A05/ADR-0017 as one combined0.28.0
Windows test candidate, with CLI/pipeline docs. Candidate implementation/local/native/provenance
qualification is complete; owner combined0.28.0 steps1–4 PASS. Two presentation follow-ups
(constant-size zoom controls and concise hardware/RAM units) passed owner0.28.1 steps1–2.
The separate scroll-layout follow-up from 175% passed the owner trial in 0.28.2.
The combined batch and its presentation corrections are accepted. Release 0.28.2 was published
on 2026-12-05; public downloads and attestations passed independent verification. Repository
metadata and the live EN/PL website agree on 0.28.2. Pages 47507104219 and all 17 live
resource/version/link/hash checks passed; this release has no remaining publication action.
Ollama integration is the current authorized batch: optional correction/translation, separate
installation instructions. Owner first installation/standalone/metadata passed in0.29.0;
owner0.29.1 real CLI correction/translation and GUI translation also pass. Qualified0.29.2
confirms fresh API replies; the returned diagnostic identifies prompt sensitivity and HTTP context
limits.0.29.3 passes actual typo repair but full sources expose a multi-turn response mismatch.
The block-ID contract and owner 0.29.4/0.29.5 short-source corrections pass structurally;
owner saved work and durable storage also pass generally. Dictionary-assisted output remains of
limited usefulness according to the owner. The new S2E6 ASR succeeds, but correction is rejected
by the conservative speaker-block drift guard. Qualified test candidate0.29.7 adds readable profile/dictionary
names, backup/transfer help and bounded smaller-span retry without loosening validation, tracked
in [the checkpoint](checkpoints/2026-12-06-readable-assets-and-drift.md). Longer-source acceptance
subsequently passed in0.29.8 (below). DOC-WORKFLOW-01 adds a described EN/PL workflow diagram
to the backlog.
Owner0.29.8 confirms repeat profile import and real installed-server startup. S0E08 and S2E6
corrections complete; S2E6 also completes with dictionaryv2 and new model replies. The functional
integration passes; correction quality remains subject to manual review. The tested action-row
presentation/help follow-up is included in public0.29.9. No broad manual campaign remains.
Release0.29.9 was published at2026-12-07T11:45:48Z by owner workflow47812979491; all11public
downloads, nine final-byte attestations and bootstrap targets pass independent verification.
The cumulative changelog covers all changes since public0.28.2. Published index/latest/README
are updated. Owner Pages47815464486 on source87e9003 also succeeded; all17live EN/PL resources,
version/tag/download links, installer checksum and anonymous installer HEAD pass. Release and website
publication are complete; no further owner workflow action remains.
[Release closure](checkpoints/2026-12-07-release-0299-pages-live.md).
Other retained topics, including advanced local prompts, remain later.
Items 1–4 in the original sequence below are complete in public 0.27.2/0.28.2;
the remaining feature/research choice follows item 5:

1. GUI-PROFILE-01/02/03: palette HEX normalization, selected versus active saved-work identity,
   save-on-close and edited-record repeat-import conflicts/duplicate names. Preserve edited work;
   selecting a record must not silently load/overwrite another. Use focused close/restart/import tests.
2. GUI-ZOOM-01: bottom zoom percentage and one-click reset to 100%, including browser mode where applicable.
3. INST-01 + HWPOL-01: quick entry and consistent public hardware advice/diagnostics.
4. CLI FR-A05/ADR-0017 and mandatory pipeline/installed-CLI documentation reconciliation; alternatively
   choose separate SEC-02 framework mapping or STORE-01 feasibility. These tracks do not require
   implementing every optional feature first.
5. Select optional features by value after their concrete design/research result.

## Installer entry and hardware work

For an existing installation, the first screen should offer:

- Installed version older than installer: Quick update and Other actions.
- Same version: Repair/reinstall and Other actions.
- Installed version newer: Download newer installer link and Other actions.

Other actions preserves the full operation-specific wizard. The quick path must retain safe close,
preflight, preservation and explicit model/key/consent behavior.

Current public hardware recommendations are 8+ CPU cores,32 GB RAM, NVIDIA RTX 30xx+ with 12+ GB VRAM,
SSD25 GB plus material, and cloud guidance below 12 GB. This replaces old-card experimental advice in
product documentation; it does not change current code's architecture/driver/runtime gates.
Public 0.28.2 includes the shared classification, Quick update and installed CLI improvements;
combined owner testing passed. Future Store integration reuses the same policy.

## Remaining feature/research scope

| Topic | Retained scope / boundary |
| --- | --- |
| STORE-01: MSIX / Microsoft Store | Independent distribution in addition to EXE; solo individual account, Store signing/update delivery, optional local-model wizard and separate cloud/local hardware listing. [Research plan](MSIX_STORE_PLAN.md); no Store publication yet. |
| HWPOL-01: shared hardware policy | Reconcile EXE/Store diagnostics with current documented recommendations: 8+ cores, 32 GB RAM, RTX 30xx+ and 12+ GB VRAM. Keep actual architecture/driver/runtime checks distinct from advice; no physical qualification claim. |
| INST-01: quick update | Version-aware quick update / repair-reinstall / newer-installer entry; Other actions opens the full wizard. |
| Ollama/local API adapters | E05 implemented/automatically qualified: native local text API and EN/PL setup. Owner0.29.0 install/standalone/metadata PASS; real0.29.1 CLI/translation PASS; 0.29.3 typo repair PASS/full sources fail turn count; owned-block-map v3 model PASS; 0.29.4 full-source structural PASS; 0.29.5 durable dictionaries/profile follow-up and dictionary-assisted quality comparison next. LM Studio/OpenRouter remain available. |
| Advanced local model settings | Optional advanced-settings toggle; editable/exportable/profile-persisted correction/translation prompts with reset to preserved defaults and provenance/resume binding. |
| Alignment/timing | Focused improvements only; no manual timing override editor. |
| Core CLI directory discovery | FR-A05/ADR-0017: content-based ffprobe discovery, safe non-media skips/probe reuse. Follow with documentation/CLI pipeline review. The installed app must continue to expose CLI usage. |
| Advanced channels | Crosstalk/deduplication, explicit channel/speaker topology and surround; preserve legitimate repetitions and sources. |
| Bounded audio preparation | Diagnose likely problems, normalize loudness, investigate practical useful dereverberation. Simple preparation, not a general restoration project. |
| Poor-audio attempt mode | Separate mode/button for automated original/prepared comparison, optional controlled readable-fragment composite, both canonical results/provenance retained, repaired/composite audio export as ONE file. Design timeline/edit map and review before merging fragments. |
| Extra subtitle formats | Additional formats/styling/authoring/platform presets and preview; existing TXT/SRT/VTT/YTT/HTML remain delivered. No bilingual HTML requirement. |
| Non-speech authoring / optional sound detection | Existing timed-event foundation plus authoring/styling. Research a separate opt-in experimental switch for throat clearing, animal sounds etc.; document uncertain accuracy/false positives. Evaluate detector/models/schema changes rather than promise a high-accuracy Whisper switch. |
| Reference material | Retain later expansion when useful annotated material exists; no scheduled benchmark/human comparison program. |
| Free OSS code signing | Later research into SignPath or other free eligibility, project credibility, solo-owner approval and Actions integration; no signing gate for early releases. |

## Dependencies and responsibility

Routine scoped source edits, analysis, test tooling and documentation can be prepared autonomously.
Material design/risk choices, account credentials and public release approval need maintainer
review. Targeted Windows/audio checks are required where available automated checks cannot
establish the changed workflow; do not repeat unrelated already accepted tests for a prose change.

Artist assets → integration and UI checks → illustrated instructions remains conditional on
asset availability. It does not block unrelated work. Free signing eligibility/approval integration
is later research; actual credentials, procedures and private signing instructions stay outside Git.
Every release follows the release policy: changelog, notes, docs/hardware/licenses/notices consistency,
relevant regressions, final-byte provenance and public-download checks.

## Release regression scenarios and unavailable validation

- Full profile transfer, including Windows/WSL where available, and actual200% browser zoom remain
  repeatable release scenarios. Record precise scope and results; do not invent unavailable passes.
- Physical AMD and other/lower-VRAM NVIDIA tests are not currently available/planned. Keep
  experimental/untested labels rather than adding an unavailable hardware requirement.
- English/3+ speakers/timestamp/DER/JER accuracy work is deferred until suitable annotated material
  exists, without a scheduled benchmark campaign.

## Removed / outside scope

- Optional word/phrase highlighting and whole-block following.
- Separate less-technical-reader testing stage and broad human-versus-machine/review-time,
  translation/public-corpus/dictionary/model/quantization/hardware benchmark programs.
- GTX 1070/legacy-runtime tests/collectors, further installer slimming/minimal downloader and local
  Scribe/MAI without public weights.
- Docker, bilingual HTML, extra editorial/punctuation modes, speaker-count research, full model
  catalog/favorites/loading management, manual timing override, alternate translation chunking,
  owned input snapshots and unselected scheduling/automatic maintenance.
- Voice biometrics/cloning datasets, clock-drift correction and distributed/multi-GPU processing.

## Settled distribution and privacy boundaries

Binaries live in GitHub Releases; releases/ holds versioned metadata, hashes and links. Keep at
least 2–3 versions and review older archival before breaking links. Store research starts model-free,
cloud-first, with an explicit optional local-model wizard, separate requirements and preserved CLI.
The project is solo-maintained. Publisher/security/privacy contact: Damian Szczęch,
szczech.dam+transcripts@gmail.com; separate licensing contacts retain their own purpose.

The general review/policy are approved/public; framework mapping is separate. Variable-provider
cloud ASR is retained with data_collection=deny, without mandatory ZDR. Text correction/translation
requires explicit per-model provider selection and consent. The trusted single-user machine and
per-OS-user credential store are the deployment boundary. The optional main-browser filter stays
manual/default OFF. No new report approval is required merely for an editorial consistency change.

## Historical identifiers

R01/R03 B7 delivered; R02/R08 B8 delivered with FR-A05 deferral; R04 cloud delivered; R05/R06 removed;
R07/R09/R10 retained within bounded channels/audio/subtitle work; R11 authoring optional, HTML base
delivered, bilingual removed; R12 native delivered; R13 distribution and public0.27.0 delivered,
Store research added, Docker removed; R14 selected cleanup/aliases delivered, extra scheduling removed;
R15 artist independent, GH Pages now required. E01/E02/E06/E09 delivered; E03/E04/E07 outside scope;
E05 Ollama implementation/trial in progress; E08/E10 removed; E11 timing retained; E12 separate reader stage removed; E13 highlighting removed.

## Historical scope records

<a id="current-next-actions--2026-11-26"></a>
<a id="owner-scope-and-current-status--2026-11-20"></a>
<a id="accepted-package-sequence--package-a-authorized"></a>

Previous status/decision chronology is [archived with source hashes](../archive/project-status/documentation-history-2026-12-04/README.md).
It records original dates and does not reopen completed release gates or restore cancelled work.
