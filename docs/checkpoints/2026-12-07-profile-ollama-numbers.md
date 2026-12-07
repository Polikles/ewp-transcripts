# Profile reconciliation, explicit Ollama start and numeric preservation — 2026-12-07

Status: qualified0.29.8 owner kit READY. Final sourcef7be8ef138d44259c3513eca3f265b178cde32fd,
run47794450254 all four jobs SUCCESS. NEXT OWNER: TEST-PL1–3 only; actual installed-server
and S2E6 model/fidelity acceptance remain pending. Public0.28.2/site/prior kits unchanged.

## Received results and retained acceptance

The owner confirms chosen profile filenames and readable dictionary folders in0.29.7. Reimport of
the program's own profile fails with conflicting snapshots of one workspace, also after saved work
is removed. Ollama is installed but stopped: metadata discovery correctly reports unavailability,
but there is no explicit start control. After manual server start, S2E6 with dictionaryv2 advances
past prior drift handling and fails the recognized-numeric-literal guard. No raw rejected reply
is supplied: the exact number, changed notation/value and failing span are unknown. This is not
proof of damaged canonical input, memory exhaustion or an installed dependency incompatibility.
Preserve previous ASR, translation, short-source correction, storage and filter passes. The owner's
personal lack of need for old hash references does not authorize removal of unrelated user files.

## Profile cause, behavior and tradeoff

The save API concatenated default/selected/recent workspace catalogs without reconciling identity.
A recovery/catalog copy can have the same UUID as a later save. Capture exported both; restore
explicitly rejected differing snapshots with one UUID. Removing local catalog files cannot repair
an already exported conflicting JSON. Tests reproduce the complete HTTP export from two real catalogs.

Capture now validates all supplied copies, removes runtime data and exports the latest timestamp
for each identity. Older profiles use the same reconciliation during import. Exact repeats collapse.
Different equal-time content cannot be ordered reliably: keep both, with a deterministic derived
identity/readable suffix for the extra copy, so repeated or reordered import does not proliferate
records. Existing local records still win over imported replacements, imported plans are inactive,
and transactional staging/rollback and path/hash/secret checks remain. No source catalog is deleted.
Tradeoff: a profile holds the latest snapshot per workspace, not a backup history of every catalog
copy. Ambiguous equal-time versions remain visible instead of being silently discarded.

## Explicit local Windows server start

Each Ollama provider panel has Start Ollama and pending feedback, followed by metadata refresh.
The CSRF/origin-guarded operation accepts only the default HTTP loopback address/port. It probes
metadata first, then uses a regular, nonlinked ollama.exe in the standard user Programs/Ollama
or Program Files/Ollama folder. It never uses PATH/current-directory lookup or request-supplied
commands. Custom/remote installations remain manually started. Launch is an argument list, fixed
working directory, closed handles and no console/UAC. A process-local lock and20s bounded readiness
prevent overlapping starts; an already responsive server is untouched. No install/pull/load/chat
or transcript operation is part of startup. Child environment sets OLLAMA_NO_CLOUD=1 and loopback
OLLAMA_HOST, preserving model location; EWP/HF/API/GitHub credentials are excluded. It does not
rewrite global environment or the settings of an existing server. External Ollama remains an
owner-managed third-party process, not a new whole-egress/privacy guarantee; manual stop/update
instructions and known vendor findings remain. The CLI server has no tray application, and EwP
does not explicitly terminate it on close. A real Windows synthetic executable test checks actual
creation flags, environment, metadata readiness and idempotence; real installed Ollama still needs
owner acceptance. Official references: https://docs.ollama.com/windows and https://docs.ollama.com/cli
(checked2026-12-07; default install folder/serve command). No native runtime is added or bundled.

## Why the numeric rejection also applies to LM Studio/cloud

The numeric guard was introduced in commitd54031c before this integration. The common build_correction_revision path validates ordered numeric literals with the same regex
and exact notation for all providers. LM Studio/cloud success means those particular answers passed;
it does not mean they have a weaker guard. A value change, insertion/deletion/reordering or conversion
from digits to words can fail; different decimal notation can fail too. Without the rejected reply
none is established as this incident's exact cause. No guard is disabled and no numeric value is
printed in a new diagnostic. Typed failure retains INVALID_CORRECTION_RESPONSE and gives only source/
received counts plus first differing ordinal. Polish feedback now describes a model-number rejection
rather than implying broken saved work.

Ollama now explicitly instructs literal preservation, validates each response before saving/reuse,
and retries rejected spans in smaller halves within the existing16-call/shared-deadline budget.
Combined results again pass the unchanged whole-parent numeric, original-speaker and drift checks.
Persistent smallest-span/budget failures remain failures, with no silent original-text substitution.
The system hash and retryv4 provenance distinguish old saved replies without deleting them. Previously
numeric validation occurred after generic resume publication; a rejected response could be replayed.
The changed Ollama contract prevents new numeric-invalid responses from entering that cache.
LM Studio/cloud request behavior, budgets and successful historical responses are unchanged.
Tradeoff: extra local model calls/time, still bounded; a model which keeps altering numbers may
remain unusable for faithful correction. Structural correctness does not demonstrate useful quality.

## Verification and component assessment

Local Ruff/format/mypy and1649 tests PASS,32 platform skips and two known concurrent-fork warnings.
Integration20PASS/4deselected. Initial sandbox socket errors and stale editable package metadata were
resolved by permitted loopback execution and uv sync; final gate is recorded separately. Regression
coverage includes repeated legacy/profile exports, real two-catalog HTTP capture, equal-time/reordered
imports, existing-work preservation, launch scope/environment/no-shell/absence/concurrency/failure/
timeout, CSRF-before-launch and numeric rejection/no-cache/retry. All later tool changes are browser
checks only; repeat the gate only if product code or unit coverage changes.

Full S2E6 in-memory synthetic replay preserves4085 words and source checksum:25 echo replies; with
seven injected numeric changes,39calls/32validated replies. No real model, network, consent, resume,
candidate or source write occurred. Content-free proof/methods stay in delivery local-proof; no
transcript enters Git/CI/kits. Storage11+Ollama16+profile8 browser scenarios PASS, including localized Start controls. Final native/
build/crypto receipts are recorded below; model quality remains outside this qualification.

Fresh Dec7 review queries154 exact locked PyPI versions and external Ollama0.40.21 OSV findings:
no new advisory IDs versus the assessed baseline. Same existing Torch/Transformers and nine Go
vendor findings retain their previous reachability/trust-boundary assessments. No ML/model/runtime/
toolchain pin change or new production dependency. Latest .NETSDK10.0.404/runtime10.0.15 and
WebView2SDK1.0.4370.26 match the prior review. uv0.13.13 remains a separately assessed future
maintenance candidate versus bundled0.13.10. Preserve approved reportv20/policyv2; record this new
explicit process-start boundary at the next planned privacy/security revision (PRIV-LOC-01).

## Next

Initial source eaded0b/run47794029994 stopped during Windows test collection because the
pytest-only runner had no installed package/PYTHONPATH. No application was built or exercised;
this is not an installed-product failure. The wrapper step now explicitly points PYTHONPATH
at the checked-out src directory. The isolated check also identified the domain package's
existing Pydantic import: the runner installs the exact locked2.13.4 alongside pytest; no ML
dependency or production pin changes. Source f997e1d was superseded before delivery. The next run must
qualify real Windows process creation before delivery; do not treat the first run as a pass.

Finish GUI regression, source commit, standard public CI Windows synthetic launcher/wrapper/native
checks, build and nine final-byte attestations. Independently compare packaged source/docs/licenses
and assemble0.29.8 TEST-PL1–3. Owner only: repeat self-import of old/new profile across restart,
start installed stopped Ollama, then fresh S2E6 same-model/dictionary correction and manual fidelity.
No repeated ASR/translation/filter/uninstall/download campaign. Public baseline remains0.28.2;
future public changelog aggregates all changes since that release. Website content is unchanged.

## Qualified final delivery

Final sourcef7be8ef138d44259c3513eca3f265b178cde32fd; [run47794450254](https://github.com/Polikles/ewp-transcripts/actions/runs/47794450254)
all4jobs SUCCESS. Windows wrapper SelfTest and21actual Windows cases passed in14.91s, including
the owned background synthetic server (Pydantic2.13.4+pytest9.1.1; no model). Installer wizard52,
filesystem19, six native desktop phases and AMD library import pass. All eight native JSON PASS.
Earlier prep runs never yielded a delivered installer. Only this final source is qualified.

Independent comparison:532exact packaged Git blobs,8unchanged upstream licenses, README EN-then-PL,
17ENPLguide pairs and4exact dictionary editions. Four pins unchanged versus1eb2b8d. Nine final-byte
subjects independently verified with hash-checked GitHub CLI2.106.1, empty config and credential
environment removed. No Release/tag/Pages or paid provider call. Content-free proof and methods:
`deliveries/ewp-ollama-candidate-0.29.8-f7be8ef/` outsideGit; raw source stays private.

EXE142497614B SHA2568f8faf3b2727ee62f8dbe0daf58881c41e4a5c0072ce383c608e949e27cebc1e.
Verified archive268064458B SHA2567ad5ad0623ca458f280470a23de59ff07cf7bb93bdc65441b0168141ff23ae64.
Native evidence18088108B SHA256a437fa3d74d17e45d710542c7c6fef940c771af19f304b0fd82ec402bf9c1f74.
Owner kit `deliveries/ewp-ollama-0.29.8/EwP-Ollama-0.29.8.zip`,136439811B,
SHA2569878a603c214afab6136e76ab94ae9341b5f2ba8fc999aa23ce25302bbe4dada. All14members, CRC, source bytes,
verified EXE and checksum manifest readback PASS. TEST-PL/BackupsENPL also beside ZIP. No owner
transcript/media/profile/secrets are included; two canonical fixtures are synthetic public examples.

Only pending: owner repeated old/new profile import across restart, explicit installed stopped-server
start and fresh S2E6 same model/dictionary correction plus fidelity review. Intentional persistent
numeric rejection remains possible. No repeat ASR/translation/short synthetic/filter/uninstall/
model download campaign. Previous passes retained. Own scratch is removed after durable proof.
