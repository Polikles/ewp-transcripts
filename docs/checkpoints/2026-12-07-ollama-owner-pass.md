# Ollama owner acceptance and action-row follow-up — 2026-12-07

Current: owner functional workflow0.29.8 PASS; a small action-row presentation follow-up is
Unreleased. No replacement0.29.8 binary, Release/tag or website change is authorized or created.
Owner kit0.29.8/sourcef7be8ef/run47794450254 and its full qualification remain immutable.

## Owner results

Repeated profile import PASS. Installed stopped Ollama starts from EwP; the owner requests
Start Ollama beside Refresh model list in both provider panels. The owner observes increased
RAM/VRAM after start, no tray icon, and lower VRAM on closing native EwP, describing close-time
release as desirable. No per-process memory/model-residency/exit trace is supplied. The observation
must not be converted into a measured peak or a claim that the Start button loads model weights.

Correction without a dictionary completes for S0E08 and S2E6; S0E08 is an owner-reported PASS,
without retained technical JSON. Pasted S2E6 metadata:4085→4085tokens,4078unchanged/7substitutions,
25new API responses, not saved-responses-only; fresh_generation=false. With the reviewed project
PL dictionaryv2:4085→4085tokens,4069unchanged/14substitutions/2punctuation-only changes,29new
API responses, fresh_generation=true. Both have zero merges/splits/insertions/deletions/speaker
changes/alignment warnings and empty warnings; both are nonfinal review candidates. The dictionary
SHA25a336461b39ad05927f23921cb1ded1eaaa34d62bb8e2566c0e8a1d7f2cd117 matches the supplied edition.

Accept functional completion: the earlier numeric/drift/format errors no longer prevent these
actual runs, and the reported output involves new model replies. Raw candidates and transcript
are not supplied here, so no independent semantic-quality/source checksum claim. More edits with
a dictionary are not proof that each edit is useful. Prior low-usefulness assessment of this
particular model is not silently replaced by a quality score. No request for repeated ASR,
translation, profile, filter, maintenance, download or model campaign.

## Presentation and lifecycle clarification

Both controls share one wrapping action container in both forms. Keep one row at normal full/half
window widths; allow wrapping only when space at narrow/zoomed layouts is insufficient, preserving
readability. Existing pending feedback, IDs/labels, consent, model selection and launch semantics
are unchanged. Existing browser checks compare both button rectangles in the same frame in
EN/PL, light/dark and1920/960widths; extended checks require side-by-side placement and separation.

The tray icon is absent because the command is the vendor CLI `ollama.exe serve`, not its desktop
application. EwP startup performs metadata-only calls, without chat/model-load/pull requests.
The native backend starts its process tree in an owned Windows Job with KILL_ON_JOB_CLOSE(0x2000);
new child processes inherit that job, and native close disposes the owned job. The launcher does
not request breakaway. Thus the server started by native EwP is included in its close-time cleanup;
a previously running independent server is only queried and remains outside that owned tree.
This code review explains the reported memory-release behavior; it is not a new process trace.
Browser-tab close does not terminate a backend/server. Correct EN/PL help and packaged mirrors
accordingly; keep independent-server/manual-stop instructions scoped correctly.

Reference checked2026-12-07: [Microsoft Job Objects](https://learn.microsoft.com/en-us/windows/win32/procthread/job-objects),
child inheritance and last-handle close behavior. Product code evidence: desktop/windows/OwnedBackend.cs,
desktop/windows/SuspendedProcess.cs, src/ewp_transcripts/ollama_launcher.py. No lifecycle/ML change.

## Verification and release boundary

Full local gate1649PASS/32platform skips/two known fork warnings; Ruff/format/mypy clean.
Browser row/regression16PASS: both forms, EN/PL light/dark, full1920/half960; same-line and
separation assertions, no JavaScript errors or external page requests. Pending feedback/model
selection/consent/fresh-attempt/batch checks still pass. Proof and methods stay outsideGit in
`deliveries/ewp-ollama-actions-2026-12-07-proof/`; only owned scratch is removed after retention.
Component review reuses the fresh same-day154locked-PyPI/externalOllama0.40.21 assessment from
qualified0.29.8: no new IDs, no dependency/pin/request/context/model/runtime change in this visual
follow-up. No new advisory/compatibility or Windows-runtime verdict is implied. Approved security
reportv20/policyv2 remain unchanged; public0.28.2/site and prior artifacts stay unchanged.

This change remains Unreleased, without version bump or new binary. A future candidate must use
its own version and complete normal delivery checks; do not rebuild/replace delivered0.29.8.
Next: versioned release preparation with the complete cumulative changelog since PUBLIC0.28.2,
including every unpublished0.29.x change, and concise EN Release description/instruction link.
Do not publish without approval. Advanced prompt/profile/reset/export controls and described
workflow visualization remain in the backlog; do not require them for acceptance of this batch.
