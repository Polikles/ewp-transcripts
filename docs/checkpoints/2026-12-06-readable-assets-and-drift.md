# Readable user assets and conservative drift retry — 2026-12-06

Current: qualified0.29.7 owner kit READY; source de769b410f5d5fd526320bb3a4180e30c83c1e85,
run47656196173 all four jobs SUCCESS. NEXT OWNER: included TEST-PL1–3 (named profiles/export,
readable dictionary folders/help, real S2E6 correction). Real-model retry acceptance pending;
prior short-source/ASR/storage passes retained. Qualified delivery receipt is below.


## Received 0.29.5 results

Owner accepts the storage changes generally, asks for chosen profile filenames, readable dictionary
folders and complete backup/transfer instructions. Custom name Profil_DS was saved into generic
user-profile.json and export used another generic filename; SHA directory names impeded manual
file handling. Named snapshots/selection and readable grouped editions are the authorized follow-up.

Received dictionary-assisted candidates validate their exact dictionary hash against the reviewed
PL v2 edition. S0E05:1983→1980tokens,7substitutions/3merges/2punctuation-only; S0E04:2125tokens,
10substitutions/4punctuation-only. Both zero insertions/deletions/speaker changes/warnings,10/12new
API responses. Prior no-dictionary baselines:2/4substitutions. All7received resumable logical chunks
match these two short sources (3+4); none are attributable to S2E6. Validity/edit counts are not a
quality verdict; owner still considers this specific local model minimally useful for correction.

S2E6 fresh local ASR canonical is valid:4085effectivewords,252segments,2speakers,7logical correction
chunks, about29m48s of timed transcript. ASR completed with AUDIO_HIGH_SILENCE_RATIO. No S2E6
correction candidate or rejected raw model reply is included. Reported failure is the existing
per-speaker-block token-drift safety rejection, not evidence of memory exhaustion or malformed
canonical input. The supplied canonical may be a newer ASR run than the failed earlier input;
do not infer exact rejected counts/words, omission versus insertion, or failing internal part.
Source/checksum details and model-free replay receipt remain outside Git; no user text is bundled.

Owner Task Manager observations:roughly6GB additional RAM during ASR; dedicated GPU memory around
16/24GB, aggregate around17/101GB/shared around2/76.6GB; local LLM phase around12GB before failure.
These are approximate owner observations, not instrumented isolated peaks. Earlier LLM-before-ASR
ordering and Ollama VRAM retention allow model co-residency; no process/model-residency trace was
provided. Do not revise hardware minimums or claim ASR-only16GB from this session. Keep the existing
ollama ps/stop guidance and qualified hardware limitations. Longer-source translation is not
confirmed by the supplied artifacts; preserve prior short-source translation PASS.

## Selected changes

Profile save/export uses the chosen name, e.g.profiles/Profil_DS.json. Safe portable filename
normalization preserves ordinary Polish characters/underscores; changed/overlong/reserved names
get a short deterministic suffix. Different names keep separate snapshots; an atomic per-user
active-profile selector remembers the last one. Loading/export/import retain existing workspace/
consent boundaries and rollback. Generic legacy files are copied/retained, not silently deleted.

Dictionary copies/imports use project/kind-language/edition-ID names; preserve conflicting valid
editions with a readable prefix plus short hash suffix. Old hash paths remain for prior references;
catalogs show one exact edition per hash and hiding/restoring an edition remains consistent across
compatibility copies. No original dictionary bytes/IDs are changed. Named profile snapshots still
exclude secrets/media and are ordinary plaintext files under the accepted OS-user boundary.

Typed token-drift diagnostics identify the actual provider and numeric block/expected/received/
allowed counts, with no text. Ollama retries only this rejection in smaller spans under the same
16-call/shared-deadline budget, fixed context/VRAM settings, exact block IDs and faithful/numeric/
speaker/parent checks. Exhaustion retains safe last-rejection counts. Other schema/identity/fidelity
failures are not accepted/repaired; LM Studio/OpenRouter do not gain automatic subdivision. Retry
policy is bound into provenance/resume identity; earlier artifacts remain immutable. No prompt
loosening, hidden source filling, model swap or cloud fallback. More local calls/time are an
explicit trade-off; no new model-quality or whole-egress guarantee is implied.

EN/PL Back up and move your work explains profiles, optional embedded dictionaries, workspace
manifests, actual output/custom save catalogs, hidden managed sources, external recordings/results,
full data backup and same-path restore versus cross-machine import limits. Add fixed offline help
route and links; retain original licenses, reports, policy versions and frozen website. Named
profile file alone is not a full data backup. Workflow diagram remains TODO for later delivery.

## Validation and resume

Targeted profile/name/migration/path/rollback and strict adapter tests run locally. Supplied full
S2E6 is replayed in memory with synthetic echo and injected drift only:4085words/speakers preserved;
25validnative replies without drift;65calls/20injected rejections/45validreplies with bounded
subdivision. No real model/network/consent/output/resume write; source bytes unchanged. This tests
mapping/retry/assembly, not qwen behavior or linguistic usefulness.

The implementation-stage0.29.6 was superseded before delivery. NEXT OWNER for qualified0.29.7
is TEST-PL1–3: named snapshot/export/selection, readable dictionary folders without catalog
duplicates, fresh S2E6 correction with the same model/dictionary. No repeat ASR/short-model/
translation/filter/uninstall/model install, no deletion of comparison outputs. Record actual
checks and qualified kit below before delivery. Fresh component review required; no ML/runtime/
model dependencies change. Public0.28.2 stays baseline; future public changelog covers all0.29.x,
not just the latest candidate. No Release/tag/Pages approval. No subagents; scratch only.

Local qualification: full gate1629PASS/31SKIP/two known fork warnings, lint/format/mypy clean;
integration20PASS/four deselected. Browser10new asset/download/offline-guide cases +16priorOllama
+8profile merge/save-close cases PASS, zero JavaScript errors/external page requests. The existing
profile test requires its generated synthetic WAV and a fresh service; a partial earlier fixture
is not a valid repeat precondition. Final candidate/native/crypto checks remain pending.

## Final review: retain original-turn limits after subdivision

Stage0.29.6/source48c0166 was built only as an unpublished preparation and was not delivered.
A final review found that individually valid small blocks could cumulatively exceed an original
speaker turn's drift limit because combination checked reconstruction, not that original turn's
count. This could also occur at a normal200word native boundary. Candidate0.29.7 now calls the
same max(4,ceil(10%)) validator for every original turn after every combination. Reject ambiguous
boundary insertions and cross-turn changes. A combined-turn rejection is not subdivided to evade
that limit. Two regressions cover adaptive and ordinary native boundaries; full S2E6 echo/injected-
drift replay still preserves4085words. No limit/prompt/model/context increase. Retry/provenance
policy v3 binds the stronger aggregate check. Qualify this new unique candidate, not0.29.6.

Final0.29.7 local gate1631PASS/31SKIP/two known warnings, lint/format/mypy clean.
The added tests reproduce both cumulative-block cases and reject them with original numeric
limits. Previously qualified browser34/integration20 and same-input full replay retain their scope.

## Qualified final delivery

[Run47656196173](https://github.com/Polikles/ewp-transcripts/actions/runs/47656196173), source
`de769b410f5d5fd526320bb3a4180e30c83c1e85`: all four standard public jobs SUCCESS. Windows
owner wrapper SelfTest/ten synthetic modes (12.29s); embedded wizard52 checks, filesystem19
cases (32.60s), desktop6phases (88.32s), AMD library import (44.76s). Native checks are model-free,
not physical GPU inference or whole-egress qualification. Local gate1631PASS/31SKIP/two known
fork warnings; lint/format/mypy clean; integration20PASS/four deselected. Browser10new asset/
export/help scenarios +16Ollama +8profile/save-close scenarios PASS, zeroJS/externalpage requests.

Independently checked530Git source/control blobs, eight original upstream license files, eight
native JSON PASS reports, all17EN/PL guide pairs and four exact reviewed dictionary editions.
Official verified GitHub CLI2.106.1 with empty isolated config verifies all nine final cryptographic
subjects and expected repository/workflow/source/ref/hosted runner. An initial download403 was
resolved with fresh artifact URLs; final archives match the independent Actions SHA256 digests.
No provenance or model-quality verdict is inferred from an inventory alone.

EXE142492494bytes SHA256 `50f794d3361be37c0d00357885fb447cf426ffeb8615b2d4f84cf682ebc5c631`.
Owner ZIP `deliveries/ewp-ollama-0.29.7/EwP-Ollama-0.29.7.zip`,136432348bytes,
SHA256 `ae4c29963f1d6af484c9087c5cafb42fe9a76aeeda89829395c992d99323ab70`.
Fourteen exact-source/verified-EXE members; CRC/hash/readback PASS. Includes TEST-PL and separate
Backups-EN/PL Markdown documents, also present beside the ZIP. Original owner input is not bundled.
Proof/methods retained outside Git in `deliveries/ewp-ollama-candidate-0.29.7-de769b4`. Raw input/
private hashes stay outside Git. Disposable synthetic servers, media, profile/workspace outputs,
resume state and extracted test tools are removed after durable proof.

NEXT OWNER: TEST-PL1–3 on existing data/model, preserving prior outputs for comparison. No ASR,
short-model, translation, filter, uninstall or model-download repeat. Report safe numeric failure
metadata if S2E6 is still rejected; stronger limits deliberately do not accept every model output.
Language usefulness/manual fidelity and actual qwen long-source success remain owner evaluation.
Public0.28.2/site, approved reports/policies, pins and previous deliveries unchanged; no Release/
tag/Pages publication. The eventual public changelog includes all changes since public0.28.2.
