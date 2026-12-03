# Release policy

Review status, 2026-12-03: the report and residual limits are owner-accepted. Final EN/PL v20
reports reflect the maintainer's PL edits. EN/PL privacy policy v2 is also approved. The report/
policy approval prerequisite is COMPLETE. Reports/policy are public; policy effective2026-12-03.
Final0.27.0 attestations and publisher checks are verified; explicit app-publication approval
and the exact-source tag are COMPLETE. Owner manual dispatch and independent public download checks are COMPLETE for0.27.0.
See [actual publication](checkpoints/2026-12-03-first-public-release.md); Pages is deployed and live EN/PL/resource/download-link checks are complete.
Current release implementation and trial status: [checkpoint](checkpoints/2026-12-03-release-provenance.md).


Owner revision: 2026-11-27. Applies to EVERY identifiable public version, not only first release.
See [versioning](VERSIONING.md), [checklist](RELEASE_CHECKLIST.md) and [roadmap](99-roadmap-v2.md).

## Signing and provenance

The first several public releases may be **unsigned**. The former mandatory pre-release signing
rule is withdrawn. State unsigned status plainly in download/release instructions. Do not promise
that Windows trust/reputation prompts disappear or ask users to disable system security.

GitHub artifact attestations with successful final-artifact verification are REQUIRED for the first
public release and subsequent releases. Owner decision2026-11-27 also requires approval of the
general cybersecurity report AND privacy policy before the first release; framework mapping is
a later stage, not an extra gate. Quick update is explicitly AFTER first release.
Latest owner sequencing: complete/review the local general report, choose remediation/risk
exceptions, implement agreed fixes and approve the privacy policy FIRST. Do not start attestation
or distribution implementation (REL-01/REL-02) before owner acceptance of these stages1–3.
An attestation links a digest to build identity; it is not Windows Authenticode, a malware verdict,
or certification. Verification must check the expected repository/workflow/source, not just the
existence of any attestation. Keep the artifact immutable after checksum/provenance generation.
If signing is introduced later, attest final distributed bytes after signing or explicitly link
the transformations and final digests. An attestation for a pre-signing EXE does not cover its
changed signed bytes. Do not publish transcripts, tokens or private report material as provenance.

Later investigate free OSS signing (e.g. SignPath), eligibility of a solo-maintained noncommercial
project, package/license/asset conditions and owner-approved Actions integration. Eligibility is
not guaranteed. Actual signing procedure, owner instructions, keys and credentials stay OUTSIDE Git.
No paid certificate, account application or service authorization follows from this policy alone.

## Privacy policy publication and revision dates

Policy approval and public policy publication are distinct. The first effective date is the
actual first public publication of the privacy policy, independently of any public application
release. Later changes take effect on their stated modification dates. Record the policy's version,
actual publication/revision date, source and public location together; do not substitute the
approval date or an application release date. Keep EN/PL aligned and preserve earlier versions.
Before publication the approved text remains marked as awaiting publication, with no fabricated
calendar effective date. Fill the actual date when the policy is publicly published. This task
does not itself publish the policy or require a new application build to publish a document.

## Component maintenance during feature development

Owner instruction2026-12-02: EACH functional work batch and versioned delivery must review
component updates/advisories/compatibility and record dated decisions/evidence, including any
EwP-owned browser runtime. See [component maintenance and cost](COMPONENT_MAINTENANCE.md).
A successful isolation route must document measured footprint, deployment/compatibility and
continuing maintenance costs. Fixed Version means project-owned security servicing; never
silently freeze that copy. This does not authorize blind upgrades, paid scans, new Actions or
background dependency checks in the installed application's offline workflow.

## Per-version obligations

1. Choose a unique version and source commit; preserve schema/model identities separately.
2. Maintain BOTH changelog and release description, including behavior changes, known limits,
   privacy/security changes, unsigned/signed status and migration notes where needed.
3. Verify README, EN/PL instructions/offline help, hardware requirements, licenses AND notices
   against the actual prepared package, its dependencies and bundled assets. Screenshots awaiting
   artist work may be explicitly deferred; text instructions and accurate notices may not be guessed.
4. Run relevant quality, integration, security/dependency and native packaging checks. Record exact
   evidence/limitations and accepted exceptions. Include profile transfer and real browser200% zoom
   in upcoming-release scenarios; unavailable GPU/annotated-corpus campaigns remain unscheduled.
5. Build once from clean reviewed source with pinned tools/dependencies. Verify manifests, packaged
   source, all digests and native startup. Preserve previous published/qualified artifacts.
6. Generate/verify release attestations (implementation is required before first release); preserve verification instructions and
   retrievable provenance beyond CI artifact expiry. SBOM/dependency inventory evaluation belongs
   in supply-chain work; never claim an SBOM exists until generated and checked.
7. Require an explicit owner release decision with a completed per-version checklist. Prepare a
   concrete reviewable draft before asking to publish. Do not treat a main push as publication.
8. Publish a matching immutable version/tag/assets, then independently download and verify exact
   published bytes, checksums, provenance and Windows/Ubuntu bootstrap URLs.
9. Maintain a versioned releases/ index and, once deployed, Pages latest-download links. Keep at
   least2–3 versions available; agree older archival before removing any public link/asset. Do not
   silently break version-specific bootstrap URLs or overwrite an old release with another build.

## Storage decision

The owner wants releases/ in the repository. Current EXE142200142bytes exceeds ordinary Git's
100 MiB file limit. Owner-ACCEPTED design: releases/<version>/ metadata, hashes and links, with actual
EXE and future approved MSIX/DEB assets in GitHub Releases. GitHub documents a per-release-asset
limit below2 GiB and no total release size/bandwidth limit. LFS is not selected; no LFS setting or
budget is enabled. DEB remains a possible
asset format, not an approved new packaging implementation.

## Enforcement status

This policy and checklist are formalized. Candidate0.27.0 completed the three-job build/native/
attestation workflow (run47139470806). Nine final-byte subjects, independent build fingerprint,
cryptographic identity checks and an unpublished version index were verified in CI and on VM. See [procedure](ATTESTATION_WORKFLOW.md) and
[live qualification checkpoint](checkpoints/2026-12-03-release-provenance.md). Local unit tests
alone do not qualify real issuance/verification. A separate owner-only manual workflow now provides publication; it has no push trigger.
The explicit owner dispatch/confirmation remains the application-publication gate, with scoped
repository write permission only in that job. See [publication](PUBLISHING.md). Short-lived OIDC
permissions belong only to the attestation job, not the separate publisher; public-only standard runners and7-day retention remain.
Release assets and provenance must be retained beyond CI expiry. Signing remains deferred.

The six owner decisions are settled: Release assets/index; required verified attestations and
approved general report/policy; quick update AFTER release; Store initially model-free/cloud-first;
shared EXE/Store tiers with compatible6–8 GB/older NVIDIA experimental; publisher/contact approved.
Required Pages deployment remains immediately after first release. This document does not attest,
approve a report/policy, implement hardware gates or publish anything.

Primary sources checked2026-11-27:

- [GitHub large-file limits](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github)
- [GitHub Release assets](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases)
- [Attestation generation/permissions](https://docs.github.com/en/actions/how-tos/secure-your-work/use-artifact-attestations/use-artifact-attestations)
- [Attestation meaning and verification](https://docs.github.com/en/actions/concepts/security/artifact-attestations)
- [SignPath Foundation eligibility](https://signpath.org/terms)
