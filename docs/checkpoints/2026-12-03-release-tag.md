# Approved 0.27.0 source tag ready for owner dispatch — 2026-12-03

## Approval and completed action

The owner explicitly approves the concrete first public unsigned0.27.0 Release/tag with the
reviewed limitations, including saved-work profile bugs deferred after release. The prior
[decision handoff](2026-12-03-publication-decision.md) is resolved; do not ask that question again.
The [version approval record](../../releases/0.27.0/APPROVAL.md) preserves the scope and exact
approved body/artifact/source identities without requiring private conversation context.

Created annotated `v0.27.0` locally at the attested app commit, then pushed only that tag via
the existing SSH access. The restricted-network attempt failed DNS before any push; the same
exact tag push succeeded with permitted network access. No force update, PAT, signing key,
installer rebuild, new CI build or publisher dispatch was used.

Independent GitHub API reads confirm this chain:

`refs/tags/v0.27.0` → annotated tag `d8e6af493855804fa4633e16a6d4c93ad2f71845` →
commit `a441d46d94b8818de5ae603a239ed2a1748e83b3`.

Tagger time: **2026-12-03T18:50:07Z**. The tag targets the app source, not the later main docs/
publisher commit. The repository Release inventory read after the push was empty; binary
Release publication was not inferred from tag creation. [Machine evidence](2026-12-03-release-tag.evidence.json).

The existing candidate artifact15743882063 is unexpired until2026-12-10T15:40:03Z; approved
release-text SHA256 stays `fa2f6e11de8a4eef22d5ac344aa56003e1d6cf22500acb9ae73366c4af005992`. All immutable installer/candidate/provenance handoffs and
approved reports/policies remain unchanged. Current workflows build on main pushes only or
manual dispatch, so tag push is not a request for a new build or automatic publication.

Focused verification of publication/artifact guards and documentation links: **71 PASS**;
`git diff --check` clean. The approved release body and staged candidate index are unchanged.
These checks do not claim that Release upload/publication already ran.

## Owner's remaining action

1. Sign in as **Polikles** and open [Publish reviewed release](https://github.com/Polikles/ewp-transcripts/actions/workflows/release.yml).
2. Select **Run workflow**, branch **main**, version **0.27.0**, and check **approve_publication**.
3. Press **Run workflow**. Wait for that run to finish, then send its run URL/result.

The job consumes the existing build, verifies it and the exact source tag, creates a draft,
uploads eleven files, downloads and verifies them, then makes the Release public. The agent's
connected tools cannot dispatch this workflow/upload the binaries; the SSH Deploy Key is not
an API token. No new credential is needed. General privacy-policy/report approvals are complete.

If the run fails, do not blindly retry/delete a draft or recreate a tag: actual publication can
precede a later receipt error. Send the URL so the agent can inspect the resulting state.
The Polish owner instruction is `../RELEASE-0.27.0-DLA-WLASCICIELA.txt` outside Git.

## Resume after owner run

Inspect the actual run/receipt/Release first. On success, independently verify anonymous
public asset downloads, hashes, attestations and Windows/Ubuntu bootstrap URLs, retain receipts
and update repository publication metadata/date. Then implement the required GitHub Pages site.
Known profile fixes, zoom indicator/reset and other backlog remain post-release. No new owner
Windows installation/ASR/privacy/maintenance campaign is requested by this handoff.

## Owner action completed

Owner publication run47182537792 succeeded. The [first public release checkpoint](2026-12-03-first-public-release.md)
records actual publication, independent anonymous/cryptographic checks and the next required
owner action: initial GitHub Pages Settings activation and deployment. No release reapproval.
