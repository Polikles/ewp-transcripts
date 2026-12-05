# E05 correction cache and installation follow-up — 2026-12-05

Owner0.29.1 confirms local selector/PL consent PASS and actual GUI translation83units/1010target
tokens. Repeated correction returns same source855tokens/zero edits within about1second.
Two failed metadataZIPs are WRONG_CANDIDATE_VERSION at cli-version, not inference failures;
read-only version-byte output decodes to0.29.0. Owner now reports CLI/GUI0.29.1 and rerun
20261205-152850 completes all5checks PASS (real correction+translation, once-consent/source
preservation), Ollama0.40.21, user NO_CLOUD configured. No transcript/private log requested.

Code confirms repeated identical requests reuse validated responses automatically, including
successful zero-edit responses, and publish another revision. Model/inputs/prompt did not change
between0.29.0/1, so a fast repeat can legitimately skip generation. The original owner cache was
not read: do not claim its exact contents or the linguistic quality of the owner's source.

0.29.2 shows new validated API response counts and an explicit saved-only status. An Ollama-only
one-shot checkbox starts a fresh attempt, preserving previous immutable replies/revisions. A
private, source/model/endpoint/prompt/dictionary/chunking-scoped atomic pointer remembers the
selected attempt; normal retry/restart resumes its partial chunks rather than old responses.
Marker contains only schema/generated namespace. Bound4096B strict JSON, path syntax,
symlink/junction checks and private atomic publication; malformed markers fail closed and can
be superseded by explicit fresh action. Other providers/CLI resume and faithful prompt unchanged.
Fresh request/confirmation never persist in profile/workspace. API response count is not proof
of vendor-internal GPU computation, quality or whole-network behavior.

Live loopback tests verify cached zero -> fresh one edit -> restart reuses the fresh response,
old files unchanged, immutable revisions and interrupted fresh retry reuses completed chunks.
Negative marker tests cover bad schema/bool/path/oversize and symlink; no blind cache deletion.
Full gate1525PASS/29SKIP/2known fork warnings, Ruff/format/mypy clean; integration20PASS/4deselected.
Browser13PASS including exact PL saved/fresh statuses and one-shot flag serialization/reset,
in addition to previous automatic catalog/labels/spacing/consent/persistence checks. Synthetic
form responses and real controller HTTP tests are separate, no claim of real model quality.
Native/build/crypto/owner fresh-generation trial PENDING; candidate0.29.2 planned.

Guide EN/PL now starts with official terminal installer and includes tray right-click Settings
→Cloud opt-out or PowerShell variables/restart. Download/FAQ sources checked2026-12-05; GUI
path supplied/confirmed by owner. No vendor script run on devVM. Old-version tester regression
now reports expected/detected numeric versions instead of opaque mismatch alone.
Same E05 component review2026-12-05 applies, no dependencies/runtime/model pin changes. Existing
bounded transport/private atomic writer reused. Public0.28.2, original0.29.0/1 bytes and approved
report/policy/site untouched. No public release/tag/Pages authorization. Prompt editor/advanced
toggle remains TODO only. Owner CLI/translation PASS retained; next trial should focus only on
fresh versus saved GUI correction, not repeat the successful installation/model/CLI campaign.

## Qualified0.29.2 and owner handoff

Source5e273e06c1acee16ae2f8d98e9e055c5a84ae8e7/run47534760889 all4jobs SUCCESS.
Windows5.1 SelfTest+8cases PASS; wizard52checks/filesystem19/desktop6phases/AMD import PASS.
Nine final subjects independently verified with official SHA-checked gh2.106.1;512Git blobs/
8upstream licenses match. Source-scoped guide mirror/README identity and unchanged model/runtime
pins checked. Exact Evergreen version not captured by standard native report. Component delivery
recheck: latest Ollama remains0.40.21; OSV same9IDs as individually assessed earlier. No new
packages or update requirement; prior full-family locked review retained, no safety guarantee.

EXE142469454B/SHA2560c4474f994121a9f92d333c6b2a80efd81491752b522255c2e09846078980f8a.
Owner kit `deliveries/ewp-ollama-0.29.2/EwP-Ollama-0.29.2.zip`,136401810B,
SHA25641b2b6f8b389ccc838c19b813ff1b213f80e0a70c0c335d9cc49094d4f9d9f9e.
Eleven exact members/CRC/hashes PASS. Standalone guides link exact source and normalize two
API-version spacing typos; matching source/help wording correction is queued for the next build.
The attested executable/bundles remain original bytes. Methods/proofs retained outside Git under
`deliveries/ewp-ollama-candidate-0.29.2-5e273e0`. Disposable server/browser state stopped/cleaned.

Focused TEST-PL1–3: update/reopen, observe saved-only result/new API responses0 when applicable;
select a fresh correction and require >0new responses; preserve previous revisions and settings
on restart. Zero edits remain a possible real model result, not automatically a failure. No CLI,
translation, install/pull, ASR/filter/uninstall repeat. Actual owner cache was not read; private
content still not requested. Owner can share technical counters/JSON only. New public release/
tag/Pages still needs separate approval; public0.28.2, old0.29.0/1 assets and report/policy unchanged.
