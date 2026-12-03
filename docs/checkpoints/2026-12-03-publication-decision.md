# First application release: concrete owner decision — 2026-12-03

## Ready candidate

Version **0.27.0**, unsigned; attested app source `a441d46d94b8818de5ae603a239ed2a1748e83b3`.
The installed package is unchanged after the owner's fresh installation and profile test.
Runtime/source comparison against that commit is empty for src, installer, desktop, config,
uv.lock and pyproject.toml. The later commits update tooling, release text and evidence only.
No installer rebuild, new CI build, app tag, Release or publisher dispatch was performed.

[Release text EN/PL](../../releases/0.27.0/RELEASE_BODY.md), SHA256
`fa2f6e11de8a4eef22d5ac344aa56003e1d6cf22500acb9ae73366c4af005992`; [version checklist](../../releases/0.27.0/CHECKLIST.md).
Existing immutable delivery: `deliveries/ewp-release-candidate-0.27.0-a441d46/` outside Git.

## Final read-only preflight

[Evidence](2026-12-03-publication-decision.evidence.json) records the current GitHub observations
and actual cryptographic check. Successful build47139470806 still targets the exact source;
publisher439870175 is active. The verified candidate artifact15743882063 is present/unexpired,
267803790 bytes, digest `2f8da240116286510c2c90a716c9be9ffe1a29f78f4517c5f8aff9f0669d7abe`,
expires2026-12-10T15:40:03Z. No v0.27.0 tag or Release was returned by the repository reads.
Public report EN/PL v20 and policy EN/PL v2 remain unchanged; policy effective2026-12-03.

The durable ZIP matched the independently read artifact digest before temporary extraction.
`publish_release.py check` reverified all nine cryptographic subjects and eleven asset hashes:
**PASS_CANDIDATE_ONLY**, publication=false. The initial restricted-environment verifier could
not initialize Sigstore; the same read-only check succeeded with permitted network access.
This was a verifier connectivity/environment limitation, not an accepted signature failure.
No public-side mutation or new Actions execution was needed. Reviewed receipts were retained;
disposable extraction is removed after checking.

Focused release artifact/publication/documentation tests: **71 PASS**, no failures.
Existing app-source/full-gate/native/ASR/filter/maintenance evidence is retained without
claiming these document-only checks repeated those functional tests.

## Known scope for this decision

- Profile personalization PASS on Windows0.27.0. Saved-work close/reimport **FAIL**: duplicate-name
  save failure, edited-import conflicts and duplicate records. The owner explicitly puts fixes
  GUI-PROFILE-02/03 AFTER release; GUI-PROFILE-01 palette-case defect remains separately deferred.
  The full profile-transfer requirement is not marked complete. Public EN/PL text discloses this.
- Native zoom PASS at an unspecified percentage; no exact browser200% measurement. A percentage
  indicator and one-click100% reset remain post-release GUI-ZOOM-01 work.
- Existing accepted third-party/offline/filter/AMD/unsigned limitations remain. No new report,
  policy, private-profile collection, disconnected test or unchanged GPU campaign is required.

The active TODO, roadmap, release policy/template and testing strategy now distinguish completed
report/policy/provenance/publisher work from the pending public application decision and actual
public downloads. Historical checkpoints do not supersede this current state.

## Boundary requiring the owner

Under [Owner-controlled publication](../PUBLISHING.md), explicit approval of this concrete
public unsigned0.27.0 Release/tag is required. General instruction to continue preparation does
not itself choose public publication. The owner need not reapprove the accepted security report
or privacy policy or repeat the explicitly deferred profile/zoom cases.

After approval: create/push `v0.27.0` at the attested app source through existing SSH, never at the
later docs/tooling HEAD; verify the remote tag. Then the owner dispatches Publish reviewed release
on main/version0.27.0 with approve_publication=true. That workflow creates a draft, uploads eleven
files, reads/verifies them back, then publishes. The plugin cannot dispatch this workflow or
upload the binary assets, and the VM Deploy Key is not an API token; no PAT is requested.

After actual publication: independently download public assets, verify hashes/provenance and
Windows/Ubuntu bootstrap URLs, retain receipts/update metadata, then implement the required
GitHub Pages site. Quick update, MSIX, framework mapping and features remain post-release.
If CI staging expires, restage the same reviewed bytes; do not rebuild or overwrite this version.

## Decision received and tag completed

The owner explicitly approved publication of this concrete candidate on2026-12-03.
The [approved tag handoff](2026-12-03-release-tag.md) records the source tag pushed and independently
verified. The next step is owner workflow dispatch, not another publication-approval question.
