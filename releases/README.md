# Releases index — accepted storage design

This directory exists for the planned versioned distribution index. There is no public product
release or downloadable binary here yet. Do not commit the current ~142 MB EXE as an ordinary Git
blob: it exceeds GitHub's100 MiB limit.

Owner-accepted structure: releases/<version>/ notes/metadata/SHA256 and links
to actual GitHub Release assets. Keep at least2–3 downloadable versions; agree older archival and
retain source/provenance/checksums. Possible later MSIX/DEB assets are not current deliverables.
LFS is not selected and has not been enabled. Actual public release assets have not been uploaded.

See [release policy](../docs/RELEASE_POLICY.md) and [roadmap](../docs/99-roadmap-v2.md).

Candidate 0.26.10 implements index generation after real provenance verification; see
[maintainer procedure](../docs/ATTESTATION_WORKFLOW.md). Generated metadata stays in the CI
candidate until reviewed. It is explicitly `unpublished-candidate`, with publication approval
false. A future Release must preserve the exact nine attested files plus Sigstore bundle and
publish `RELEASE_SHA256SUMS.txt`; the original attested `SHA256SUMS.txt` remains unchanged.
An internal trial version does not choose the first public version or authorize its publication.

The concrete [0.27.0 review record](0.27.0/CHECKLIST.md) and [public EN/PL body](0.27.0/RELEASE_BODY.md)
are prepared. The [owner-only publication workflow](../docs/PUBLISHING.md) requires an explicit
manual action; no public tag/Release has been created by preparation.
