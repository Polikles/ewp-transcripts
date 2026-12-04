# 0.27.2 maintainer publication approval

On **2026-12-04**, repository owner **Polikles** explicitly approved publication of the
reviewed **unsigned 0.27.2** candidate and the accompanying website update. Profile/saved-work
tests1–6 in0.27.1 and plan recovery tests1–3 in0.27.2 passed. The single self-clearing
GUI_API_UNAVAILABLE observation is recorded in the test evidence without an established cause;
no additional diagnosis was requested. No further publication approval is pending.

- Attested application source: `9bd5e093aaaf38d1102e65fef2143eb9a0dc1b16`.
- Successful build: [47345372154](https://github.com/Polikles/ewp-transcripts/actions/runs/47345372154).
- Approved concise English [Release body](RELEASE_BODY.md), SHA256
  `adb3d06b790c031d9ebbc49cf99a25483d5617b6b689cb5c010d1311e4e2533c`.
- Installer SHA256: `0d5f16937f7b9987f72c50fb7451261ced37dda602b5aae328657fc016fc1eb9`.
- Annotated [v0.27.2 tag](https://github.com/Polikles/ewp-transcripts/tree/v0.27.2):
  `79e04dd35bda0e8860cf472e48a999eaeab446de`, independently verified to target the exact source.

The source tag was pushed through existing SSH access without force update or rebuilding.
Recording approval and creating a tag do not upload the installer or publish Release assets.
The maintainer must execute [Publish reviewed release](https://github.com/Polikles/ewp-transcripts/actions/workflows/release.yml)
on **main**, version **0.27.2**, **approve_publication=true**. The execution checkbox remains part
of the owner-controlled workflow; it does not mean another approval in conversation is needed.

The original staged `release.json` and checksums remain byte-identical with the reviewed CI
candidate. Its `unpublished-candidate`/`publication_approved=false` sentinel identifies the
build-stage index required by the publisher. This separate record captures actual approval.
Record publication metadata only after the actual operation and independent public downloads.

After public-byte verification, update latest metadata and deploy the prepared EN/PL website
revision: remove the resolved profile-import warning, retain backup/format compatibility advice
and point downloads/checksums at0.27.2. Do not deploy the site early with stale release metadata.

Evidence: [qualified candidate](../../docs/checkpoints/2026-12-04-plan-recovery.md),
[owner acceptance](../../docs/checkpoints/2026-12-04-plan-owner-acceptance.evidence.json),
[publication handoff](../../docs/checkpoints/2026-12-04-release-0272-publication.md).

## Execution completed

Owner run47355619666 published Release469281434 at2026-12-04T14:37:46Z. All11 public asset
downloads and nine attestations independently verified. [Receipt](publication-receipt.json),
[public verification](post-publication-verification.json) and
[follow-up](../../docs/checkpoints/2026-12-04-release-0272-published.md). The historical staged
sentinel explanation above now applies to candidate-index.json; release.json records actual
publication. The remaining website workflow is separate; no further approval is pending.

Website execution also completed: owner Pages47358351034 succeeded; all17 live resources,
EN/PL0.27.2 links/hash and resolved-warning removal independently verified.
[Live evidence](../../docs/checkpoints/2026-12-04-release-0272-pages-live.md). No remaining
publication action for this version.
