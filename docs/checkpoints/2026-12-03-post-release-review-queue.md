# Next work queue: website and release README first — 2026-12-03

## Owner-set immediate order

The owner explicitly makes the website copy/appearance review the nearest step, together with
review of the README attached to the Release. Record these as the first review batch:

1. **WEB-02:** review the live English/Polish website's content and appearance from the owner's
   comments. Check factual scope, user-facing wording, structure, navigation/download visibility,
   readability and mobile/system-theme behavior. Deployment success is already established;
   editorial/visual acceptance is not. Do not invent the owner's specific objections.
2. **DOC-REL-01:** review the actual `README.txt` distributed as a Release asset and in the
   installation package. Arrange **one complete English block first, then one complete Polish
   block**, with the same useful installation/version/unsigned/network/model information in
   each. Remove sentence-by-sentence language alternation. Review user usefulness and links.

The immutable0.27.0 candidate archive was inspected locally: `payload/README.txt` is currently
mixed EN/PL; `tools/build_setup.py` lines124–139 produces it. This is the package README, not a
new instruction about the already EN-then-PL public release description. Implementation belongs
in the packaging source and next version; existing attested published0.27.0 bytes/checksums are
not replaced in place. This task updates planning only, not the site, packaging code or binaries.

## Remaining plan: what was and was not ordered

The previous portable plan grouped work by cost/dependency, explicitly labeling its internal
order and B2+B3 → CLI versus framework/Store path as proposals. It did not establish one fully
approved chronological queue for every post-release feature. Later known profile/zoom tasks
were deferred until after release without an explicit order relative to quick update.
Do not turn those proposals into claimed previous owner approvals.

Suggested implementation sequence after the two immediate reviews:

3. **GUI-PROFILE-01/02/03:** palette case normalization, selected versus active saved-work identity,
   save-on-close and edited-record reimport/conflict/duplication; preserve edited work.
4. **GUI-ZOOM-01:** bottom zoom percentage and one-click100% reset, including applicable browser UI.
5. **INST-01 + HWPOL-01:** previous proposed installer batch: quick update/repair/newer-installer
   entry plus the already agreed shared EXE/Store hardware classification. Narrow Windows check.
6. **CLI FR-A05/ADR-0017**, followed by mandatory CLI/pipeline/installed-distribution documentation
   review; separately selectable **SEC-02** framework mapping and **STORE-01** MSIX/Store/update
   feasibility. These tracks do not require completing all optional product features first.
7. Optional backlog by selected value: Ollama/adapters, alignment, channels/crosstalk, bounded
   diagnostics/normalization and feasible dereverberation, separate poor-audio attempt/composite
   export, extra subtitle formats/styling/non-speech authoring and experimental sound detection.
   No automatic implementation order or broad comparative benchmark campaign is implied.

Artist assets → integration/tests → illustrated documentation remain conditional on delivery;
free OSS signing research/integration is later and not a release blocker. Unavailable hardware/
annotated material keep their existing deferrals. First public app/Pages publication is complete.

## Handoff

Update TODO/roadmap and the existing owner-readable PLAN-EwP-AKTUALNY.txt with the nearest two
owner-selected items and a clear proposal label for the rest. No new build, deploy, publication
or report/policy approval is requested. The next implementation task is the review batch, with
specific website feedback still to be supplied when that review starts. Do not start it merely
because the owner asked to list the queue.

## Verification

Actual package README and producer inspected locally. Documentation-navigation checks: **2 PASS**;
git diff --check clean. This is a plan/status edit; no application/site/packaging code or
released artifact changes, no new Actions/build/deployment and no inferred functional test pass.
