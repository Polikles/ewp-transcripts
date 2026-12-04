# Local interface contract

This contract covers the shared Windows/browser interface and its loopback API. User controls
are documented in the [user manual](gui/README.md); native process lifetime is described in
[the Windows architecture](NATIVE_WINDOWS_APP.md).

## 1. Scope

The graphical interface is one local web application served locally by EWP Transcriber and opened
in a browser or embedded in the owned native Windows window. The same frontend assets, versioned API contract, application services,
and persisted artifacts MUST be used on native Windows, WSL2 and supported Ubuntu environments. Docker is outside selected scope; any separately authorized future package must reuse the core.
Environment-specific launchers, filesystem roots, and Docker mounts MAY differ; behavior and
appearance MUST NOT fork by deployment environment.

The initial GUI is a single-user local tool. Multi-user hosting, public Internet exposure,
remote administration, and account management are outside the first implementation slice.

## 2. Architectural boundary

The browser talks to a local Python web adapter through a versioned `/api/v1` interface. The
adapter MUST call the existing application services directly. It MUST NOT execute
`transcriber` CLI commands as subprocesses, maintain a second transcript/translation model,
or rewrite immutable artifacts in place.

The web adapter owns only presentation concerns, request validation, job orchestration, and
serialization. Canonical results, revisions, translations, dictionaries, audits, and exports
retain their existing schemas, lineage, allocation, validation, and atomic-publication rules.

The packaged frontend MUST be self-contained. Runtime CDNs, telemetry, remote fonts, and
externally hosted JavaScript or CSS are prohibited. Once models are explicitly installed,
local workflows MUST remain usable without Internet access.

## 3. Deployment parity

All supported environments MUST render the same bundled frontend and report the same
application and API versions:

- WSL2 runs the service inside Linux and opens it from a Windows browser;
- bare-metal Ubuntu runs the same service and assets locally;
- native Windows embeds the same service/assets in an owned WPF/WebView2 window;
- hypothetical future Docker packaging is outside current delivery, not a required acceptance gate.

The server binds to loopback by default. The initial GUI MUST NOT offer an unauthenticated
remote-listen shortcut. Any later non-loopback mode requires a separate threat model,
authentication, transport-security, and deployment decision. Docker instructions MUST bind
published ports to loopback unless the later remote-access contract explicitly supersedes
this rule.

## 4. Filesystem interaction

Media files can be large and already exist on the server-visible filesystem. Direct server-side
path entry therefore remains available. Browser file controls deliberately hide the selected
absolute path, so a native-picker selection creates an explicit, session-only copy on the local
loopback server; it is deleted with the GUI process and is never sent off the machine.

The web adapter MUST:

- reject operating-system trees and symlink resolution, while accepting accessible ordinary
  user-space locations without a launch-time allowlist;
- normalize paths through the existing path policy before applying that denylist;
- show the resolved source and destination before a mutating or expensive operation;
- preserve Unicode and spaces, and normalize Windows drive, WSL-mounted Windows, and native
  Linux path forms before applying the same operating-system-path denial policy;
- require explicit Docker mounts rather than implying that host paths are automatically
  visible inside a container;
- never serve arbitrary source files as static web content.

Browser upload-style directory selection is not used: it returns the directory's files and
relative names, not the server-visible path needed by application services, and browsers warn
that the contents will be shared. `showDirectoryPicker()` instead returns a browser-owned handle;
it does not make that directory a Python/FFmpeg path and is not uniformly available. The frontend
therefore offers direct server-path entry plus an optional deployment adapter: a Windows host
dialog under WSL, Zenity/KDialog/Yad on desktop Linux, and direct paths inside explicit mounts for
headless or Docker operation. Lack of a desktop adapter MUST NOT block typed paths.

## 5. Required workflow coverage

The GUI MUST eventually expose the same supported pipeline as the application core:

1. inspect and dry-run input selection, grouping, streams, warnings, and output plan;
2. transcribe and monitor a deterministic local job queue;
3. optionally create an LLM-assisted correction candidate;
4. manually review, preview, and apply a transcript revision;
5. export raw or verified transcript artifacts without rerunning ASR;
6. create a manual or LLM-assisted translation from an explicitly identified source;
7. manually review, preview, apply, audit, and export translation artifacts.

Planning controls SHOULD expose language and speaker count per selected file. Values inferred
or supplied by the GUI rather than explicitly chosen by the operator MUST be labeled as
automatic. Existing automatic diarization/count behavior remains available; additional speaker-count research
is removed from selected scope. It must not create cross-recording biometric identities.

The interface MUST clearly distinguish canonical ASR output, automated non-final candidates,
manually verified revisions, and final/manual translations. Translation from an unreviewed
candidate remains allowed only with the existing warning and exact source provenance.
After an immutable transcript revision is applied, the review surface SHOULD offer a named
next-step action that fills the canonical result, verified revision, shared output root, and
opposite target language in the translation form. It MUST NOT start translation automatically
or overwrite the operator's provider, model, endpoint, or dictionary choices.

Correction controls MUST require exact provider/model/endpoint selection, explicit disclosure
consent, and an optional project dictionary whose embedded ID/version/hash are read and shown
automatically. Credentials stay at the server boundary. A short readiness check MUST reject
missing credentials, unreachable providers,
and unavailable exact models before bounded per-chunk retries. Successful candidates remain
non-final and SHOULD hand off directly into candidate-backed manual review.
Additional standalone LLM punctuation/editorial modes are removed from selected scope. Existing
faithful transcription repair remains; it must not become paraphrasing, summarization or style polishing.
The loopback GUI MAY accept a provider key into server-process memory for one run. Such a field
MUST be password-masked, cleared immediately after submission, protected by the same origin and
CSRF boundary, excluded from browser storage/logs/artifacts/configuration, and erased when the
server closes. Deliberate OS credential save/read/delete is implemented; failure retains a
session-only option with no plaintext fallback. Workspaces/profiles never contain keys or upload
consent. Loading a saved key during an explicit connection check is not audio-upload consent.
Small tested model presets MAY show approximate separately labeled input/output cost evidence,
but MUST retain exact manual-ID entry. Mutable model availability and pricing MUST be fetched
only after an explicit external-request action, labeled with its disclosure, and never inferred
from stale bundled values. Searchable full-catalog browsing and favorites are outside selected scope.
LM Studio controls SHOULD offer the same explicit readiness check and may prefill the exact model
when the backend advertises one unambiguous loaded model. A backend model-load control is outside selected scope; if separately authorized it must
use an explicit operator action and capability detection; discovery or selection must not silently
load, unload, or replace a local model.

Project dictionaries MUST be selectable by project, language, version, and hash. The GUI
MUST display the dictionary provenance recorded by an artifact, including `none`. Dictionary
proposal/review management may arrive after the first vertical slice, but must reuse the
existing project-scoped formats and retained approved/rejected decisions.
The initial correction-dictionary manager MUST compare exact canonical/manual-revision
directories, expose bounded before/after context, preserve mapping identity, retain both
approved and rejected prior decisions, and prevent publication while any candidate remains
pending. Published dictionaries remain immutable and include their exact proposal/corpus
provenance.

Each completed workflow stage SHOULD offer a clearly named next-step action that transfers
known canonical, revision, output-root, language, and project context without asking the user
to re-enter it. Selecting an existing revision SHOULD resolve and prefill its exact canonical
result where lineage and path-safety validation identify one unambiguously; otherwise the GUI
must request the source rather than guess. Common output roots, dictionary locations, and
other non-secret preferences may be persisted in explicit application settings.
Completed transcription jobs SHOULD offer both optional correction and direct manual-review
handoffs. Each fills the exact canonical result and containing output root, scrolls to the
chosen stage, and leaves candidate generation or review preparation under explicit user control.

## 6. Review and media interaction

The transcript editor MUST present human-readable speaker turns while preserving the same
machine-owned anchors and exact lineage used by `EWP-REVIEW 1`. Anchors and metadata may be
hidden visually, but the GUI MUST NOT discard or invent them. Applying changes requires a
preview produced by the existing revision validation/alignment path and an explicit user
action.

The GUI MAY expose editable display names for known speaker IDs and may add a revision-local
speaker ID for manually reassigned text. A changed or added name is stored only in the mutable
review and immutable child revision, is inherited by a review prepared from that revision, and
overrides that revision's exports. It MUST NOT rename canonical speaker IDs,
modify the canonical result, or create a reusable cross-recording identity.

Preview is a non-publishing validation step: it parses the exact saved review, verifies its
base hash and protected anchors, runs alignment, and reports revision statistics and warnings
without writing a revision. The GUI MUST label that state as unpublished and show a readable
summary before offering expandable technical JSON. Preparing another review while one is open
MUST require an explicit clear action so unsaved editor content cannot be replaced. Disabled
Apply and Export actions MUST be visually distinct and explain their prerequisite.
Semantic translation review MUST reject blank targets by default. A distinct, default-off
**Allow empty translation units** confirmation may permit them for an intentional omission; the
preview records the number of such units and Apply is valid only with the same setting. The
control is a per-preview confirmation and MUST NOT be restored from workspace or browser state.
The immutable translation and audit retain each omitted unit's source lineage and explicit
status, while derived TXT, HTML, SRT, and VTT exports omit that unit without a blank placeholder.
The active saved review and its non-secret filesystem identity MUST survive page refresh and
browser restart; restoration reloads content from the authoritative review file rather than
storing transcript text in browser storage. Clearing this pointer requires confirmation and
does not delete artifacts. One project output root SHOULD derive separate `reviews/`,
`revisions/`, and `exports/` directories, with manual paths available as an explicit option.
A small versioned, non-secret pointer file under that root SHOULD allow explicit restoration
across browsers and application restarts. It identifies the last review and applied revision;
it is not a transcript/revision artifact and MUST remain subject to path-safety validation.
A troubleshooting control MAY clear only EWP-owned browser-state keys after a clear warning that
it is not an HTTP-cache purge and does not delete server-side or on-disk artifacts. It MUST not
clear unrelated origin keys or browser-held credentials.
A later full-workspace state MUST allow the operator to deliberately save and restore all
non-secret workflow fields, staged artifact identities, open review identity, and current
step after the browser, GUI process, VM, or workstation has stopped. Restore revalidates every
path-safe artifact path and exact artifact hash; it never serializes API keys, transcript text, or
unsaved editor contents as casual browser preferences.
The first workspace-state slice MAY persist only allowlisted non-secret form fields and the
current step in an application-owned user-state catalog. It must mark entries with unavailable
paths, revalidate every path on save/load, and exclude confirmations as well as credentials.
GUI-owned temporary picker paths are session-only, so they MUST NOT invalidate saving otherwise
durable work state. The GUI clears such form paths and omits jobs whose only source/result is a
temporary picker copy, reporting the omission instead of promising impossible restoration.
Once a user chooses a durable output root and imports a completed canonical result, the GUI MUST
preserve a validated, content-addressed copy under that root before adding it to a resumable queue.
Browser-picked audio MUST likewise be preserved there when the user confirms staging. Source
copies must never overwrite different existing content, and workspace restore must verify their
recorded hashes. Explicit Save current work state MUST save dirty transcript/translation review
drafts to their authoritative output files before saving the non-secret workspace record;
periodic field-only auto-save does not claim to checkpoint unsaved editor text.
Changing the shared output directory updates default workflow output roots. Explicit workspace
save MAY clear unavailable dormant file fields and omit unavailable inactive queue rows rather
than rejecting unrelated recoverable state, but it MUST report both counts. It MUST still reject
malformed, changed, or prohibited paths and MUST NOT reinterpret an unavailable source as valid.
The help surface MUST explain that workspace JSON alone is not a complete backup: the output root,
including dot-directories, and any separate workspace catalog must be backed up together. Session
picker copies are removed when the GUI stops and atomic incoming files after their copy attempt.
Content-addressed sources are durable and MUST NOT be automatically deleted until a future cleanup
operation proves that no active queue, known workspace, or required artifact lineage references
them. In the current slice they remain until the operator archives or removes the whole project.
An active saved workspace MAY be auto-saved. The default GUI interval is 60 seconds and the
client MUST compare the allowlisted state before writing, so unchanged state causes no save
request. Auto-save begins only after an explicit save or load, remains optional, and never
broadens the persisted field set.
Auto-save MUST default off. Its control must explain that enabling it replaces the active saved
recovery point after tracked queue additions or removals; consequently, a removed queue item may
stop protecting its managed source through that workspace. Explicitly saved state remains stable
until the operator saves again or knowingly enables auto-save.
When a custom workspace catalog is selected, the visible workspace list MUST include both that
catalog and the private default catalog because managed-source cleanup audits both. Every entry
identifies its catalog, and load, overwrite, delete, import selection, and auto-save target the
entry's owning catalog. The same imported workspace ID may exist independently in both catalogs.
An unavailable workspace remains selectable for maintenance. The GUI disables restore and
auto-save because its referenced paths cannot be validated, but MUST still allow confirmed
deletion of that workspace JSON without touching any transcript or workflow artifact.
An API key entered through the GUI is scoped to the active GUI server process rather than one
browser. Browsers connected to that process share the in-memory credential. It MUST NOT be
included in workspace state, project files or browser storage. Stopping erases the session copy;
an explicitly saved OS-store entry remains until deliberately removed.
This is an intentional single-user or single-organization pipeline boundary. Multi-user accounts,
tenant isolation, and per-user credentials are outside the current roadmap.
Open-review identity remains incomplete until its exact artifact hashes are included.
The first staged-queue recovery slice stores only jobs still in the `staged` state, with source
SHA-256, resolved planned result path, language, and speaker-count settings. On restoration the
server MUST re-hash the source and reproduce the model-free dry-run plan before restaging it.
Queued, running, completed, and failed work is never replayed automatically.
When a workspace restores an output root with an existing review-session pointer, the GUI MAY
reopen it only through the existing review-session validator. That validator confirms the review's
canonical source lineage before rendering; unsaved browser editor text is never reconstructed.
Saving a review draft SHOULD also update an active named workspace so its disk-backed review
pointer and workspace state do not diverge.
A later recovery surface SHOULD discover a bounded list of recent pointer files without
requiring the operator to remember an output root. Entries SHOULD be sortable/identifiable by
optional project name, job ID, and source filename. Missing temporary roots are shown as stale
or unavailable and never prevent the rest of the GUI from loading.

Long reviews MUST support both a sequential previous/next-section view and a continuous
all-sections view, with the presentation preference retained locally. A visible speaker block
can be reassigned as a whole. The reviewer can also select complete words or a sentence inside
a visible block, isolate that selected text, and reassign it while retaining the original anchor
lineage. Merging one entire adjacent block into the previous block saves any dirty draft first,
creating a recoverable checkpoint before the visible merge; the merge itself remains editable
and must be saved again before preview. A selected leading `.`, `!`, or `?` immediately before
a new sentence remains with the preceding block when the new sentence is isolated. Empty blocks
and speakers not defined by the canonical result or the revision-local display-name map are
rejected. It supports project/revision-scoped speaker display-name replacement when canonical
speaker labels are absent or wrong, plus manually added revision-local speakers; neither feature
may silently rewrite canonical results.
The GUI MAY remove an unused revision-local speaker from the mutable review. It MUST refuse
removal while any visible block still references that identifier; the reviewer must reassign or
merge those blocks first.
Separating text or adding a revision-local speaker likewise saves a dirty draft before changing
block structure. The current editor maintains a bounded Undo/Redo history that never writes an
artifact; undoing or redoing a change makes the draft dirty and therefore still requires Save and
Preview before Apply.

Equivalent rules apply to translation units: source text remains visible, target text is
editable, source ownership is immutable, and apply uses the existing translation service.
Automated translation generation MUST identify the exact canonical result and optional source
revision, exact provider endpoint/model, target language, compatibility mode, and optional
project dictionary. The candidate summary MUST expose source verification and dictionary
identity/hash. Raw-ASR and automated-candidate sources remain permitted, but MUST be visibly
distinguished from manually verified revisions. Every automated translation is non-final and
requires semantic—not lexical-overlap—manual review before acceptance.
The semantic editor MUST keep source text and ownership immutable, invalidate preview after
every saved target change, and require explicit checks for meaning, omissions, additions,
uncertainty, names, conventions, register, and style. Only the exact-parent manual child may
be presented as final; audit reconstruction and translated export operate on that child.
Opening a different semantic-review queue item MUST save any dirty target edits before changing
the active source, then load or prepare that item's own exact draft. Preview saves dirty target
edits before validating the saved draft; Apply and export remain explicit separate actions.

Where source media is available, the GUI SHOULD provide synchronized playback, seeking from
a transcript unit, keyboard operation and persistent light/dark preferences. Word/phrase highlighting
and whole-block automatic following are removed. Minor source timing inaccuracies are evidence for
later timing work, not permission for the GUI to silently alter canonical timing.

## 7. Jobs, diagnostics, and recovery

The initial scheduler runs at most one GPU-intensive job at a time. Queued work has an
explicit state, operation identity, progress summary, cancellation behavior, and recoverable
resume location. Refreshing or closing the browser MUST NOT corrupt an active operation.

Every expected warning and error displayed by the GUI MUST include its stable diagnostic
code, readable message, and an action/help link into the warning and error catalogue. Provider
availability SHOULD be checked before a long operation so an unreachable backend fails within
a short bounded preflight budget rather than exhausting per-unit retries.

## 8. Privacy and security

The GUI MUST preserve the CLI privacy boundary and consent model:

- transcript content crosses a local-API or cloud boundary only after endpoint
  classification and explicit scoped consent;
- audio is never sent to correction or translation providers;
- credentials are accepted as password-like session input or inherited from the server
  process environment, with deliberate optional OS-store save/read/delete and no plaintext fallback;
- credentials MUST NOT enter URLs, browser history, local storage, logs, artifacts, job
  records, or rendered exception details;
- strict-offline mode blocks all provider calls regardless of UI state;
- provider and non-final-candidate warnings are displayed before execution, not only after.

The server MUST validate host/origin for browser requests, protect state-changing requests
against cross-site request forgery, escape all transcript/provider text, use a restrictive
content-security policy, and expose downloads only through validated artifact identities.
The frontend and backend MUST reject incompatible API versions rather than operating
partially.

## 9. Accessibility and presentation

The interface MUST support keyboard navigation, visible focus, semantic labels, sufficient
contrast, browser zoom, and light/dark presentation. Status MUST NOT be conveyed by color
alone. Destructive or irreversible-looking actions require plain-language scope and outcome,
even when the underlying operation is non-destructive.

The interactive GUI may require JavaScript. If scripts are unavailable, the served page MUST
remain safe and readable and explain that the application requires JavaScript; this does not
weaken the separate no-script readability requirement for exported HTML transcripts.

The About surface MUST show application and API versions, license/warranty information, and
the canonical source-code and issue-tracker links.

As workflow coverage grows, top-level workflow sections MUST be collapsible and reachable
through a table-of-contents navigation near the start of the page.
After functional coverage is complete, the primary workflow MUST become numbered, separate
tabs or equivalent routed views—transcribe, optional correction, review/export, translation,
semantic review/export—while dictionary and settings management live in their own clearly
separate views. Navigation must preserve current saved state and must not imply that optional
stages are mandatory.
Result-import queues MUST use the browser's native picker. A selected canonical JSON first enters
the same-machine loopback server's owned temporary work directory and is strictly parsed; the
picker never searches all user filesystems. Import requires an explicit durable shared output
root. The validated JSON is then preserved under that root in a hidden content-addressed source
folder before it enters the queue, and the session copy is deleted when the GUI server stops.
Review, revision, and export files also use the selected root. If the root is missing after file
selection, the browser retains that selection during the current page session and resumes
import when the root is supplied. Validated force-versioned canonical names
(`*_results_vNNN.json`) are accepted alongside `*_results.json`. Inspect and
plan likewise offers a native audio picker that makes an explicit, bounded session copy and shows
its temporary server-side path. When staged after a reviewed dry-run, that audio is copied into
the same durable content-addressed source folder and the queue uses the durable path. The picker
button must show Working and Done feedback. Output
directories allow direct path entry or a server-mediated, deployment-specific operating-system
folder dialog. WSL, desktop Linux, and headless/container adapters may differ without changing
the browser workflow or application API.
Browser directory selection causes an unavoidable browser-controlled sharing warning and is not
offered. Direct server-side result, transcript,
dictionary, and output path fields MAY retain typed entry while their native-picker replacements
are qualified.
Durable `.ewp-gui-sources` cleanup MUST begin with a fresh inventory of the chosen output root.
The GUI may select only copies with no reference from the current queue, the default workspace
catalog, the explicitly selected custom workspace catalog, or review/revision/translation lineage
under that output root. Referenced, hash-mismatched, unreadable, or structurally unsafe copies are
not selectable. Cleanup re-runs the audit immediately before deletion, requires an explicit
per-batch confirmation, removes only the selected exact files and empty managed-source parents,
and never deletes publication artifacts. The interface MUST disclose that custom workspace
catalogs stored elsewhere are unknown and must be audited separately.
The GUI does not use a launch-time filesystem allowlist. It rejects documented operating-system
directories and symlinks to prevent accidental system changes; this is an operator-safety policy,
not a security boundary against the local account that starts the loopback service. Optional
search roots optimize browser-picker lookup and do not grant or remove path access.
Unfamiliar controls, including non-loopback endpoint authorization, SHOULD have a compact
accessible information action with a plain-language explanation and an optional link to the
relevant bundled documentation. The local help surface SHOULD explain the intended stage-by-
stage workflow, not merely individual fields.

## 10. Playback, progress and saved work

Source playback stays in the left recording rail. Fragment seeking uses real aligned word times;
insertions/ambiguous matches disclose approximate positions rather than invent canonical timing.
Changing stages pauses playback. A dirty draft is saved before seeking. Video input is decoded
as audio; frame playback is not part of this interface.

`POST /api/v1/reviews/playback` validates canonical/source identity and prepares a private mono
preview. Opaque session tokens serve bounded GET/HEAD byte ranges with no-store headers.
Changing source/mix revokes previous tokens. There is no arbitrary filesystem playback URL.
The ordinary UI uses the complete episode mix; canonical per-source metadata stays available.
`POST /api/v1/reviews/playback-position` validates review/source hashes and returns real start_ms
with an approximation flag without publishing a revision.

Queue activity reports the current stage, elapsed time and approximate progress. Optional ETA is
machine-calibrated and off by default; see [progress semantics](30-queue-progress-and-eta.md).
Restored work is staged, never automatically resumed as an active transcription.

Saved work includes pending media before planning and unsaved review fields. Defaults provide an
output directory and workspace name. Change-aware autosave and save-before-close preserve current
work; missing checkpoint files are recreated. Existing damaged/unavailable records are preserved
and current work receives a new identity. Real write failures still prevent successful close.
Selecting a saved-record option is separate from loading its content. Known profile-import
saved-work conflicts are documented in the current release notes and troubleshooting guide.

Portable profiles carry preferences, palettes, path/catalog references and optional dictionary
editions, but exclude media, transcript content, active jobs, credentials, consent and timing
calibration. Import merges rather than deleting existing work and does not start processing.
Private workspace-location metadata remembers validated output/catalog paths, not approvals.

## 11. Exports and cleanup

Existing verified exports can be listed with a CSRF-protected POST and downloaded through opaque
session URLs. Records bind canonical/revision/translation identity, SHA-256 and size. GET/HEAD
rechecks local Host/Origin, bounded regular files, symlink ancestors and hashes. Files are served
as attachments with no-store headers; HTML exports are not executed inline. Download/listing does
not run ASR or regenerate exports. Verified records can be recovered across server restarts.

Temporary cleanup offers configured-root inventory, retention/age filters, preview and explicit
confirmation. Active processes, current queue/workspace references, unknown files, symlinks and
unverifiable legacy directories are protected. Revalidation precedes deletion; partial I/O
failures are reported. This does not delete published results, models or managed source copies.
See [work-directory metadata](09-state-errors-and-logging.md#9-workdir-cleanup-metadata).

## 12. Cloud request boundary

Cloud queue start validates exact staged-job consent and checks the active OpenRouter key before
creating workers or converting media. Failed authentication leaves jobs staged. ASR uses the
endpoint's supported data policy; the underlying provider may change. It does not claim provider
pinning with unsupported routing parameters. Text correction/translation uses an explicit
model-bound downstream provider. See [provider boundaries](11-security-and-privacy.md).
