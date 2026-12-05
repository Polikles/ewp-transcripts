# 0.28.2 publisher description check correction — 2026-12-05

## Observed failure and remote state

Owner [run 47505449558](https://github.com/Polikles/ewp-transcripts/actions/runs/47505449558)
used main commit `40328bab1b0ede37353039a18b788731e4c4da6a`. Candidate resolution and
artifact download succeeded; the downloaded artifact digest matched the reviewed candidate.
The publisher stopped with `Reviewed release body required` at `Stage: verify-candidate`.
It did not reach `Stage: create-draft`, upload files or publish anything. Current Release
inventory still contains 0.27.2 and 0.27.0. No automatic deletion, overwrite or retry was used.

The cause was the publisher's obsolete requirement for the literal word `unsigned` in
free-form release notes. The approved concise 0.28.2 description omits that word. Earlier
synthetic fixtures included it and therefore failed to catch the mismatch during preparation.

## Correction and tests

Keep the approved Release body byte-for-byte unchanged. Remove only the signing-keyword
requirement in that prose. The body must still identify the version and be a bounded regular
file. Signing status remains checked in the candidate index, cryptographically verified
manifest and package README. All owner/context, source-tag, asset/hash, signature, draft
readback, no-overwrite and pre-publication verification checks remain in place.

A regression test uses the actual approved Release body in a synthetic publication sequence,
substituting only the fixture version. It first failed with the same error, then passed after
the correction. Tests also reject empty/wrong-version notes before draft creation and reject
unsupported/missing signing metadata. No test uploads files or publishes a real Release.

Full local gate: **1470 PASS, 21 skipped**, two existing multiprocessing fork warnings;
Ruff, formatting and mypy PASS. No app/runtime/model/source-tag change, installer rebuild,
new inference campaign, privacy-policy/report edit or website-content change.
The tested 0.28.2 candidate and its previous Windows/provenance qualification remain intact.
[Evidence](2026-12-05-release-0282-publisher-fix.evidence.json).

## Next execution

The existing publication approval remains valid. Start a **NEW**
[Publish reviewed release](https://github.com/Polikles/ewp-transcripts/actions/workflows/release.yml)
run on the updated **main**, with **version=0.28.2**, **approve_publication=true**.
Do not use **Re-run jobs** on the failed run: it checks out the old publisher commit.
This remains an owner-only manual workflow under [PUBLISHING.md](../PUBLISHING.md);
available tools cannot dispatch it. No API credential or broader permission is needed.

After the owner sends the new run URL, inspect the actual Release/receipt, verify anonymous
public downloads and attestations, then update release metadata and deploy a new Pages run.
Do not start Pages early. Approved website copy/layout stay unchanged.

After the work-record update, all 86 focused publication/artifact/packaging/navigation/Pages
checks PASS. Ten local asset hashes, the staged index, approved body digest and four website
source-file hashes were rechecked unchanged. Diff checks are clean. The tooling-only commit
skips CI; it does not rebuild or retag the accepted application.

## Execution completed

Owner run 47506043220 succeeded; public 0.28.2 and all public bytes/provenance are independently
verified. Do not rerun the publisher. [Publication outcome and remaining Pages action](2026-12-05-release-0282-published.md).
