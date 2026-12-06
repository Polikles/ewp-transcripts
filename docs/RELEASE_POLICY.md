# Release policy

This policy applies to every public version. Use the [versioning rules](VERSIONING.md),
[per-version checklist](RELEASE_CHECKLIST.md) and [publication procedure](PUBLISHING.md).

## Signing and provenance

Current Windows installers are unsigned. State the actual signing status in the README,
download instructions and release notes. GitHub attestations bind exact file bytes to the
expected repository, workflow and source identity; they are not Windows Authenticode signatures.
An attestation is not a malware verdict or an independent code audit.

Every release requires verified attestations for final distributed bytes. If code signing is
introduced, attest the signed bytes or explicitly verify the transformation and final digest.
Do not treat an attestation for an earlier binary as covering modified bytes. Signing credentials,
private keys and operational signing instructions remain outside the repository. Planned signing
work is tracked in the roadmap rather than becoming an implicit installation requirement.

## Privacy and security review

Public security/privacy statements must match the released source and dependencies. Review
changes against the published general security report and privacy policy. Material changes to
data handling require policy/report review before release. Publish only approved public text;
keep private inputs, credentials, recordings and sensitive diagnostic captures out of Git.

The privacy policy's effective date is its actual public publication date, independently of
application release. Record later revision dates and keep corresponding EN/PL versions aligned.
Preserve earlier reports/policies as dated records. Framework mapping is separate from the
project's own general security review.

## Component maintenance

Review component releases/advisories/compatibility during functional work and before versioned
deliveries. Record dated decisions, tested scope and justified deferrals under
[component maintenance](COMPONENT_MAINTENANCE.md). An independently shipped browser runtime
would require project-owned security servicing and explicit size/update/compatibility costs.
Installed offline processing must not silently become a background dependency-update check.

## Per-version obligations

1. Choose a unique version and clean source commit. Schema/model identities remain separate.
2. Maintain a versioned changelog. For each PUBLIC release, both its changelog and its
   GitHub Release description must cover ALL changes since the last PUBLIC release, including
   changes developed and tested across unpublished candidates. Never use the previous internal
   candidate as the public comparison baseline. Record the baseline public tag and source commit
   in the release checklist, and reconcile the complete commit range plus candidate changelog
   sections before approval. Preserve historical internal-build entries; they are evidence, not
   a substitute for the cumulative public-release summary. Keep the GitHub Release description
   concise and English-only: group the cumulative changes into clear bullets and link the
   instructions. Include only essential migration/signing/privacy caveats. Package README and
   user instructions retain complete EN and PL versions.
3. Verify README, EN/PL instructions and packaged help, hardware advice, licenses and notices
   against actual package contents. Documentation describes available behavior, not development
   conversations; planned features and work assignments belong in TODO/roadmap.
4. Run checks appropriate to the change: quality, integration, dependency/security and native
   packaging tests. Record exact scope, limitations and exceptions. Profile transfer and actual
   200% zoom are repeatable release scenarios; synthetic results do not imply GPU/OS qualification.
5. Build once from the reviewed source with pinned tools. Verify inventories, hashes, versions
   and native startup, and retain previous immutable artifacts.
6. Generate and verify final-byte attestations for the expected repository/workflow/source.
   Retain provenance beyond CI artifact expiry. Do not describe an inventory as an SBOM unless
   the claimed SBOM has actually been produced and checked.
7. Complete the release checklist and obtain the maintainer's explicit publication approval.
   Pushing source changes is not release approval or public artifact publication.
8. Publish the exact approved tag/version/assets. Independently download and verify public
   bytes, checksums, attestations and versioned bootstrap payloads.
9. Update the versioned release index, latest metadata and project website links. Retain at
   least 2–3 versions; review archival before removing old download URLs. Never overwrite assets
   or silently break an existing version's bootstrap scripts.

Website content changes require the maintainer's prior knowledge and explicit approval.
Only the displayed version number and links to new releases may change automatically;
release approval does not grant broader editorial permission. See [website content approval](PAGES.md#content-approval).

## Storage and automation

Versioned metadata, hashes and links live in releases/; binary assets live in GitHub Releases.
The build/Windows/attestation workflow qualifies a candidate. The separate owner-only manual
publisher verifies the candidate and source tag, uploads a draft, reads back and verifies files,
then publishes. It has no push trigger; write permissions are scoped to that job. Pages publication
is a separate manual workflow. [Actions and costs](GITHUB_ACTIONS.md) documents the service boundary.

[First-release evidence](checkpoints/2026-12-03-first-public-release.md) records the actual0.27.0
publication. It is historical evidence, not a pending first-release procedure.
