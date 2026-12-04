# Approved 0.27.2 publication and website update — 2026-12-04

## Decision and completed preparation

The maintainer approves publishing the existing reviewed0.27.2 candidate and updating the
website to remove the warning about the now-corrected profile/saved-work problem. No further
approval in conversation or manual app regression is needed. The existing owner-only publisher
still requires the maintainer's manual execution; connected tools cannot dispatch it or upload
the Release assets. SSH source/tag access is not an API token. No credential/permission change.

[Version approval](../../releases/0.27.2/APPROVAL.md) binds the decision to source, Release body
and installer hashes. Original candidate index/payload/provenance and earlier receipts remain
immutable. The local ten-asset hash/index comparison passes, and verified CI artifact15847877007
is unexpired until2026-12-11T13:42:18Z. No repeat build/attestation or model/provider operation.

Created/pushed annotated source tag without force:

`refs/tags/v0.27.2` → `79e04dd35bda0e8860cf472e48a999eaeab446de` →
`9bd5e093aaaf38d1102e65fef2143eb9a0dc1b16` (tagger2026-12-04T14:26:48Z).

Independent GitHub API reads confirm tag type/target. The pre-publication Release inventory
contains0.27.0, no0.27.2. The tag is not treated as binary publication. Restricted SSH initially
failed on a system configuration ownership check; the exact operation succeeded with approved
execution outside the sandbox, without changing SSH configuration.
[Machine-readable evidence](2026-12-04-release-0272-publication.evidence.json).

## Website preparation

EN/PL source replaces the resolved profile-warning card with neutral backup advice, explaining
what a profile omits and workspace format4's older-app compatibility limit. Existing panels,
branding, fonts, hardware advice, security policy and download validation stay intact. No new
browser resource or application behavior. The associated Changelog entry is under Unreleased
because this website revision has not been deployed.

Local static build and publication/artifact/Pages/documentation suites78PASS; diff checks clean.
The preview still resolves0.27.0 from actual current public metadata and is NOT deployed. Source
copy is ready; new download/hash/latest values must come from independently verified0.27.2
publication, not fabricated publication dates/status. No Pages dispatch or public-site change yet.

## Required owner execution

1. Open [Publish reviewed release](https://github.com/Polikles/ewp-transcripts/actions/workflows/release.yml)
   asPolikles, choose **Run workflow**, branch **main**.
2. Set version to **0.27.2** (the workflow's old default is0.27.0), check **approve_publication**
   and start the run. This executes the already-approved decision.
3. Send the run URL/result. Keep the publication-receipt artifact; no need to send media/profile.
   If anything fails, inspect the actual Release/draft state before retrying.

The same Polish steps are saved outside Git in `RELEASE-0.27.2-DLA-WLASCICIELA.txt` in the parent
workspace. The workflow consumes existing build47345372154, verifies the source tag/bytes,
uploads a draft, downloads/checks its assets and publishes only after verification.

## Resume automatically after the run

Inspect actual run/receipt/Release first. Independently download all public assets, compare hashes
and verify nine provenance subjects plus bootstrap URLs. Retain the original candidate index,
record the actual publication and update0.27.2 release/latest metadata and releases README.
Then rebuild the prepared EN/PL site against verified0.27.2 metadata and push source; request
only a NEW owner Pages dispatch on main, without repeating approval. Confirm the live EN/PL
bytes, download version/hash and absence of the old warning. Existing0.27.0 remains available.
Zoom indicator/installer/hardware/CLI backlog follows the release; no feature work started here.

## Execution completed

Owner run47355619666 published0.27.2 at2026-12-04T14:37:46Z. All11 anonymous public downloads,
nine crypto subjects, receipt and bootstrap targets independently pass. Latest metadata/README
and the prepared site now select0.27.2. The [publication follow-up](2026-12-04-release-0272-published.md)
records actual results and the remaining NEW owner Pages dispatch. No publisher retry/reapproval.
