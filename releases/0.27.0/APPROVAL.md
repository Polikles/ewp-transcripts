# 0.27.0 maintainer publication approval

On **2026-12-03**, repository owner **Polikles** explicitly approved the first public release
of the existing **unsigned0.27.0** candidate and creation of its source tag. The approval includes
the disclosed test scope and limitations, with saved-work profile corrections deferred until
after the first release. Personalization import passes; close-time save, modified-record reimport
and duplicate saved-work bugs remain known issues. No second conversation approval is pending.

- Attested app source: `a441d46d94b8818de5ae603a239ed2a1748e83b3`.
- Build run: [47139470806](https://github.com/Polikles/ewp-transcripts/actions/runs/47139470806).
- Approved [EN/PL release text](RELEASE_BODY.md), SHA256 `fa2f6e11de8a4eef22d5ac344aa56003e1d6cf22500acb9ae73366c4af005992`.
- Installer SHA256: `13b8bed445bfd68380f128f7116e18a43bd7f0e8aacc0aba0fc14dca3d51c3a5`.
- [Published source tag v0.27.0](https://github.com/Polikles/ewp-transcripts/tree/v0.27.0):
  annotated tag object `d8e6af493855804fa4633e16a6d4c93ad2f71845`, remotely verified to peel to the exact app source.

The tag was created/pushed through the existing SSH access without force update. This did not
rebuild the installer or publish Release assets. Full remote-tag/API evidence is in the
[checkpoint](../../docs/checkpoints/2026-12-03-release-tag.md) and its paired JSON.

**Execution remains pending:** the owner starts [Publish reviewed release](https://github.com/Polikles/ewp-transcripts/actions/workflows/release.yml)
on **main**, version **0.27.0**, **approve_publication=true**. That is the actual Release upload/
readback/publication operation. The workflow retains its explicit execution checkbox; this
record does not bypass its guards or add a new credential. No additional approval in chat is needed.

The original staged `release.json` remains byte-identical with `status=unpublished-candidate`
and `publication_approved=false`: those fields identify the reviewed build-stage index consumed
by the publisher and must still match the downloaded candidate. This separate dated record
captures the owner's actual decision. Do not edit the staged index before dispatch or interpret
its unchanged staging sentinel as an outstanding owner decision. Actual publication metadata and
public download verification will be recorded after the workflow succeeds.

## Execution completed

Owner dispatch47182537792 published Release468223364 at2026-12-03T19:15:11Z.
All11 public downloads and nine attestations were independently verified. The historical
staging-state explanation above applies to candidate-index.json; release.json now records
actual publication. [Receipt](publication-receipt.json) / [public verification](post-publication-verification.json).
