# 0.28.2 maintainer publication approval

On **2026-12-05**, repository owner **Polikles** explicitly approved publication of the
reviewed **0.28.2** candidate and the website update. The combined 0.28.0 trial and the
0.28.1/0.28.2 presentation corrections have passed owner testing. No further approval
in conversation is needed.

- Attested application source: `5575e7a43a9be662205bdb28ab05856655875673`.
- Successful build: [47403886771](https://github.com/Polikles/ewp-transcripts/actions/runs/47403886771).
- Approved concise English [Release body](RELEASE_BODY.md), SHA256
  `85f23f4b6167728e30f1f80fca096d186d0d66db1714391229a79b4b1a363b30`.
- Installer SHA256: `ca4fedcc3e9ff8c75defec68a08e71b6c55d52ef150d5e8bc6e8a91e533aee61`.
- Annotated tag `v0.28.2`: `827ab36614bdd916b24f1e32863497b6f3214ed8`, independently
  verified through GitHub to target the exact attested source.

The source tag has been pushed without force or rebuilding. Creating the tag does not
publish the installer. The owner must execute [Publish reviewed release](https://github.com/Polikles/ewp-transcripts/actions/workflows/release.yml)
on **main**, version **0.28.2**, **approve_publication=true**. This is the execution of the
approved decision, not a request for another conversation approval. No new API credential
or workflow permission is introduced.

The staged `release.json` and checksums remain identical to the downloaded CI candidate.
Its `unpublished-candidate`/`publication_approved=false` sentinel is required by the publisher;
this separate approval record captures the actual decision. Publication metadata will be
recorded after the operation and independent public downloads.

After public-byte verification, update latest metadata and deploy a **new** Pages run on
main. Preserve all approved website copy and layout; only release version, links and the
existing generated installer checksum follow the verified release metadata. Do not deploy
before that metadata is updated, or rerun an older Pages revision.

[Publication preparation and evidence](../../docs/checkpoints/2026-12-05-release-0282-publication.md).

## Publisher correction

The first owner run 47505449558 stopped before draft creation because of an obsolete
keyword requirement in the publisher. The approved Release description and all candidate
bytes remain unchanged. [Correction and qualified next execution](../../docs/checkpoints/2026-12-05-release-0282-publisher-fix.md).
Existing approval still applies; start a new workflow on updated main rather than rerunning
the old publisher commit.

## Publication completed

Owner run 47506043220 published Release 470199895 at 2026-12-05T09:49:31Z.
[Receipt](publication-receipt.json) and [independent public verification](post-publication-verification.json)
confirm all eleven downloads and nine attestations. The original build-stage sentinel is
now retained in candidate-index.json; release.json records actual publication. Do not rerun
the publisher. The website update remains approved and awaits a new owner Pages run on main.
[Current handoff](../../docs/checkpoints/2026-12-05-release-0282-published.md).

## Website completed

Owner Pages run 47507104219 succeeded on 2026-12-05. All 17 live resources and both
language routes match the reviewed output, including 0.28.2 version/tag/download/hash.
[Live verification](../../docs/checkpoints/2026-12-05-release-0282-pages-live.md) closes
this publication. No further owner action or approval is required.
