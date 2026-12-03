# First public release verified; Pages prepared — 2026-12-03

## Published application

[EwP Transcripts0.27.0](https://github.com/Polikles/ewp-transcripts/releases/tag/v0.27.0) is
public, non-draft/non-prerelease. GitHub release468223364 was published at
**2026-12-03T19:15:11Z** by the owner-only workflow
[47182537792](https://github.com/Polikles/ewp-transcripts/actions/runs/47182537792), completed SUCCESS.
Actor/triggering actor Polikles; workflow source150ff0b167ffa87570ae295b865c651613c3949f;
attested application source remains a441d46d94b8818de5ae603a239ed2a1748e83b3.
Tag object d8e6af493855804fa4633e16a6d4c93ad2f71845 remains unchanged. This distinction between
publisher source and application source is intentional. No installer was rebuilt or replaced.

The owner-provided ZIP actually resides in incoming/0.27.0-first-release. Its single small
[publication receipt](../../releases/0.27.0/publication-receipt.json) matches the GitHub run,
release ID/date/source and all eleven independently reviewed distribution hashes. The approved
public EN/PL release-body SHA256 remains
fa2f6e11de8a4eef22d5ac344aa56003e1d6cf22500acb9ae73366c4af005992.

## Independent public verification

[Machine record](../../releases/0.27.0/post-publication-verification.json):

- All **11 assets** downloaded directly from their public versioned URLs with no authorization,
  cookie/auth handlers or proxy credentials. Final asset host is allowlisted HTTPS; signed
  redirect queries were not retained. Actual lengths/SHA256 match reviewed metadata and receipt.
- **Nine subjects** independently pass GitHub CLI2.106.0 cryptographic policy checks for exact
  repository/workflow/source/ref and hosted runner, using the public downloaded Sigstore bundle.
- Manifest and archive/member hashes/source identities match; Windows/Ubuntu bootstrap embedded
  URLs and SHA256 point to the exact public archives actually downloaded. Installers were not run;
  these are distribution/content checks, not another installation or Windows/GPU qualification.
- Restricted-network download/verifier attempts failed before validation; the same read-only
  checks passed with permitted network access. No signature mismatch was accepted.

The original staged index is retained byte-for-byte as
[candidate-index.json](../../releases/0.27.0/candidate-index.json). The live
[release index](../../releases/0.27.0/release.json) now records published/approved/verified status;
[latest.json](../../releases/latest.json) selects the public release. The candidate publisher
correctly refuses a published index; do not rerun it to publish the same version again.
Original immutable app deliveries and security reports remain unchanged. Public bytes match
those retained copies, so no second long-lived binary set is needed; retain content-free receipts
and the original package/provenance independently of CI expiry.

Profile personalization remains PASS; saved-work close/reimport remains FAIL, explicitly deferred
by the owner after release (GUI-PROFILE-01/02/03). Zoom works at an unknown percentage; indicator/
100% reset remains GUI-ZOOM-01. No full-browser200%/full-offline/other-GPU claim is inferred.

## Pages preparation and component decision

Next agreed stage WEB-01 is prepared: static English/Polish templates, system light/dark styling,
links to the verified installer/releases/manual/hardware/privacy/security/verification, explicit
unsigned/profile limitations and original unchanged Cyryl/EwP assets/credit. No project browser
scripts, analytics, cookies, external fonts or API calls. Site requests are hosted by GitHub.
Build uses Python stdlib only and reads the verified published index; it rejects unverified,
unpublished or foreign installer targets. Only explicit static outputs are uploaded.

The Sites skill's local/repository design workflow was used; the owner explicitly requires
GitHub Pages, so no separate Sites/Cloudflare registration or hosting was created.
Official current action releases/manifests were checked2026-12-03, rather than copying the
older majors still shown in the generic GitHub Pages guide:

| Action | Selected source | Decision |
| --- | --- | --- |
| configure-pages6.0.0 |45bfe0192ca1faeb007ade9deae92b16b8254a0d |Current Node24 action; enablement=false avoids admin/PAT widening. |
| upload-pages-artifact5.0.0 |fc324d3547104276b827a68afc52ff2a11cc49c9 |Current wrapper, one-day artifact retention; its own pinned upload-artifact7.0.0 retained as upstream code.7.0.2 notes describe retries/package updates, not a stated security fix. |
| deploy-pages5.0.1 |368f82528645a54fb793d4d04e342629a3f51346 |Current Node24 deploy action, Pages/OIDC only in guarded manual job. |

Checkout uses the already reviewed pinned7.0.1. All top-level Actions are full-SHA pinned;
standard public Ubuntu runner, owner/main/public-repo guard, ten-minute timeout, no schedule/
push-trigger, no model downloads or application rebuild. Pages token/OIDC targets deployment;
third-party Actions and GitHub hosting remain trust boundaries. Future functional/release work
must review these component updates and refresh latest links; no maintenance freeze is implied.

Five Pages tests cover actual generated links/asset bytes, published-only metadata/foreign
URL rejection and workflow scope. Local visual-browser qualification is unavailable: no browser,
Playwright installation or user-facing preview tool exists here; do not claim a visual pass.
HTML/resource and responsive-source checks are separate from the owner's eventual hosted review.
Full local quality gate: Ruff/format/mypy clean, **1422 PASS /20 skipped /2 existing fork warnings**.
Integration: **19 PASS /4 deselected** with loopback permission. The initial restricted run had
one PermissionError creating a synthetic127.0.0.1 server; the same tests passed after permission.
No functional test failure was reclassified. Five new Pages tests are included in the full gate.

## Required owner action

GitHub repository metadata reports **has_pages=false**. Enabling this repository feature needs
owner Settings access; the connected tools cannot administer it, and configure-pages documents
that GITHUB_TOKEN cannot auto-enable it. Do not request a PAT or broaden VM credentials.

The [prepared Pages instructions](../PAGES.md) explain Settings → Pages → Source GitHub Actions,
then the owner-only Publish project website workflow on main. This is a concrete ready website,
not a request to approve unfinished work. Expected URL after deployment:
https://polikles.github.io/ewp-transcripts/ (Polish /pl/).
Return the Pages run URL; then verify the actual hosted EN/PL routes/resources/download links,
update README to the live site and close WEB-01. No release reapproval or new app test is needed.

## Pages follow-up

Owner activation completed (has_pages=true). First Pages run47187803543 built/uploaded the site
but failed artifact lookup before deployment. The [visibility correction](2026-12-03-pages-artifact-visibility.md)
separates jobs and disambiguates per-attempt artifacts; it awaits a new owner run on main.
This leaves all successful public application distribution checks unchanged.
