# Durable dictionaries and profiles — 2026-12-06

## Received 0.29.4 evidence

Both complete owner canonical sources now produce valid Ollama correction candidates: 1983 words,
two substitutions and ten new API replies; 2125 words, four substitutions and twelve new replies.
No insertions/deletions, speaker changes or warnings. `fresh_generation=false` did not imply cache
reuse: both report `saved_responses_only=false` and positive new-reply counters. The owner confirms
saved work/restart PASS. Preserve these functional passes. The owner reports low local correction
usefulness; validity/change count is not quality. Compare the same sources with an explicitly
selected dictionary before changing the faithful prompt or requesting a different model.

## Storage findings and selected fix

The proposal generator inherited the media output root and published `outputs/dictionaries`.
The library and correction/translation pickers instead defaulted to relative `dictionaries` under
the active version's working directory. The reviewed public dictionary catalog in repository
`dictionaries` was not on the distribution's source/document allowlist. Consequently a managed
installation did not reliably include or discover those editions. Earlier statements about result
cleanup causing this owner's loss were a hypothesis: the owner confirms using only the supplied
examples, with no custom dictionaries or custom profile. Restoring those examples requires no
owner backup. These are three distinct defects; do not claim a custom-file loss was observed.

Candidate 0.29.5 stores `profiles/user-profile.json` and the `dictionaries` catalog beside the
managed installation's `outputs`; saved work stays in `work-state`/its selected catalog. Protected
installs use the established per-user installation state root instead. Unmanaged browser use
keeps the equivalent folders in its per-user state directory. Portable profile exports remain
explicit downloads, independently of the local saved snapshot. No new credential/media collection.

Four exact, reviewed repository editions (correction PL v1/v2 and translation PL–EN v1/v2) are
package resources, copied into durable editions by hash. They are project-specific, remain
optional and are never globally enabled. No proposal/evidence corpus or owner canonical is bundled.
Existing editions are never overwritten. Valid legacy profile/dictionary files are copied without
deleting originals or following symlinks/junctions; discovery targets known default catalogs and
old version app dictionaries only, not model/media trees. It is bounded to 1000 JSON files/root,
100 version directories, 1000 inspected legacy files/64 MiB per pass. Malformed/oversized legacy
files remain untouched. Deleted custom files still require an independent backup.

An additional browser regression exposed the old blanket confirmation-checkbox reset disabling
Include dictionaries in profile during workspace recovery. Exclude that export option from consent
reset; actual processing consents still reset. The browser test proves four editions are embedded
and repeat import does not duplicate them.

Correction, translation and library lists load automatically. The generator has its own durable
root, independent of media-output changes; old automatic output defaults are normalized on recovery.
Profile imports reuse exact dictionary editions, preserving immutable bytes without duplicate
catalog entries. Custom explicit library paths remain possible. Normal uninstallation already
preserves unknown user folders; extend its regression and exclude profiles/dictionaries from the
reported installed-program size alongside outputs/work-state. Maintain single-user/OS-profile
trust boundaries, original license bytes and accepted privacy/network limitations.

## Validation and handoff

New filesystem tests cover exact bundled editions, output deletion plus changed version cwd,
profile save/load/import/repeat import, hidden/conflicting legacy editions, original bytes,
custom paths and link rejection. Existing profile rollback/identity and dictionary publication
checks remain. Native request regression proves selected dictionary ID/hash/terms survive every
bounded Ollama subrequest. Prompt/model/context/ML/runtime pins remain unchanged.

Local gate: 1605 PASS, 31 SKIP, two known fork warnings; lint/format/mypy clean. Integration:
20 PASS/four deselected. Browser tests: six new storage/DOM/HTTP scenarios and 16 prior Ollama scenarios PASS, zero
JavaScript errors or external page requests. Native/final-byte provenance and owner ZIP are qualified below. Same-day component baseline is the Dec 6 exact-lock review in
[the previous checkpoint](2026-12-06-ollama-block-map-candidate.md); no dependency was added.

NEXT: qualify 0.29.5 and deliver its focused TEST-PL. Owner checks automatic catalogs, local
profile in profiles, repeated export/import and restart, then dictionary-assisted correction of
the same two sources using `ethics-in-the-loop-pl-v2`. Preserve original 2/4-change baselines and
manual quality review; no repeated ASR/translation/filter/uninstall/model-install campaign.
DOC-WORKFLOW-01 (described EN/PL workflow diagram plus bundled help) is TODO, not part of this
storage patch. Advanced prompt editor/reset/profile/export remains later. Public 0.28.2/site and
approved reports/policies unchanged; no public Release/tag/Pages authorization. No subagents.

## Public changelog scope rule

Owner requires every public changelog and concise EN Release description to cover the full range
since the last public release, including unpublished candidates. This is now mandatory in AGENTS,
WORK_POLICY and RELEASE_POLICY/CHECKLIST, with the public baseline tag/source recorded and its
complete commit range reconciled against all intervening candidate sections. Current baseline is
public 0.28.2. The next public summary must cover the entire 0.29.x Ollama integration plus fixes,
not just the latest storage patch. Internal dated sections stay as evidence; no release approval
or website edit follows from this rule.

## Qualified 0.29.5 owner kit

Source `70f31834a8110813529ddb012d6bae7f3b0e3f02`;
[run 47643550577](https://github.com/Polikles/ewp-transcripts/actions/runs/47643550577) all four
standard public jobs SUCCESS. Actual Windows wrapper SelfTest/ten synthetic modes (18.47s),
52 embedded wizard checks, 19 filesystem cases (29.41s), six desktop phases (79.07s), AMD library
import (37.60s). Native checks are model-free; they do not qualify physical GPU inference or
whole-process egress. Exact committed-source gate 1605 PASS/31 SKIP/two known warnings,
lint/format/mypy clean; integration 20 PASS/four deselected. Browser storage six scenarios and
prior Ollama 16 scenarios PASS, zero JavaScript errors/external page requests.

Independently checked 524 Git source/control blobs, eight original upstream license files,
eight native JSON PASS reports, all affected EN/PL guide mirrors, and four packaged dictionary
editions against original reviewed bytes. Corpus proposal/evidence is excluded. Official verified
GitHub CLI 2.106.1 with empty isolated config verifies all nine final cryptographic subjects,
expected repository/workflow/source/ref/hosted runner. This provenance is not model-quality proof.

EXE: 142482254 bytes, SHA256 `9d8b7c51397a39ae67b5c01595c60eb6c2f5beef53edf389847f3eca0a3fbde3`.
Owner ZIP: `deliveries/ewp-ollama-0.29.5/EwP-Ollama-0.29.5.zip`, 136416593 bytes,
SHA256 `c7f5a8561a1607ab46c662464d08fa1a178e9798598607e55f2c662bc51be613`.
Twelve exact-source/verified-EXE members; CRC/hash/readback PASS. TEST-PL is inside and alongside.
Proof/methods retained in `deliveries/ewp-ollama-candidate-0.29.5-70f3183` outside Git. Disposable
browser/server/outputs/profile/resume/tool extraction lives only in owned temporary scratch and
is removed after durable proof. Existing packages remain immutable.

NEXT OWNER: use TEST-PL1–3, preserving existing comparison outputs. Confirm automatic catalogs,
profiles/user-profile.json, repeated profile import without dictionary duplicates and restart;
then new correction of the same two sources with ethics-in-the-loop-pl-v2, comparing actual
usefulness with the accepted no-dictionary baseline (S0E04 four changes, S0E05 two). Return safe
technical JSON/counters and PASS/FAIL. No repeated ASR/translation/filter/maintenance/model install
or forced deletion of owner outputs. Functional storage and comparative quality acceptance are
pending. Current public baseline remains0.28.2; no Release/tag/Pages action is authorized.
