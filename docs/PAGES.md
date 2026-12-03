# Project GitHub Pages site

Application0.27.0 is public and independently verified. Pages **is enabled**. The first
site run failed at artifact lookup after successful upload; the corrected two-job workflow
is ready. The site has not been qualified as deployed. [Failure/correction](checkpoints/2026-12-03-pages-artifact-visibility.md).
Expected address after deployment: https://polikles.github.io/ewp-transcripts/ and `/pl/`.

## Current owner action

Start a **new** [Publish project website](https://github.com/Polikles/ewp-transcripts/actions/workflows/pages.yml)
run on **main**, then send its URL. Keep the existing Pages settings. Do not use Re-run jobs on
run47187803543: that uses the old single-job workflow and may duplicate uploaded artifacts.
After a corrected run, a failed deployment can be inspected/retried separately from successful
build/upload. Unique names per attempt also protect full reruns from same-name ambiguity.

## First activation — already completed for this repository

1. Open [Settings → Pages](https://github.com/Polikles/ewp-transcripts/settings/pages).
2. Under **Build and deployment**, set **Source** to **GitHub Actions**. Save if offered.
3. Open [Publish project website](https://github.com/Polikles/ewp-transcripts/actions/workflows/pages.yml),
   select **Run workflow**, branch **main**, then **Run workflow**.
4. Send the resulting run URL. If it fails, send that URL before retrying or changing permissions.

This selects GitHub's standard project URL; no custom domain, PAT or additional service is needed.
The administration setting cannot be changed through the connected development tools.
`configure-pages` explicitly disables auto-enablement because it would need broader credentials.
The owner is completing a repository setting and deployment action, not reapproving the already
published app or accepted privacy policy.

## Source, publication and maintenance

`site/en.html`, `site/pl.html` and `site/style.css` are the editable source.
`tools/build_pages.py --output <fresh-directory>` renders version/download/hash placeholders from
`releases/latest.json` and the selected published index. It refuses unverified/unpublished/foreign
installer metadata. There are no JS packages or build-time downloads. Original branding assets
and their license are copied byte for byte from the application; credits are retained.

Only rendered static output is uploaded. The owner-only manual workflow uses full-SHA-pinned
Actions and two standard Ubuntu jobs: build5min, deploy10min, one-day artifact retention.
Build has contents-read/pages-read; deploy alone gets pages-write/id-token-write. Deployment
requires successful build and consumes its exact run-and-attempt-specific artifact name. It has no scheduled/push trigger. No app installer,
private evidence, work state, model, token or repository directory is included in the site upload.
No browser scripts/analytics/cookies/external font requests are added by the project; GitHub
hosting itself handles ordinary website requests. Application policy links are labeled as such.

After EVERY public release: independently verify downloads first, update the version index and
`releases/latest.json`, review site text/known issues/hardware/policy links, run the site checks,
then explicitly redeploy. Review current Actions/component advisories under the existing
component-maintenance policy; pins and GitHub services are not a security guarantee.
Visual rendering has not been browser-qualified on this VM; check EN/PL, narrow screens and
system light/dark on the hosted site. This limitation does not convert static checks into a pass.

Official references checked2026-12-03:

- [Custom Pages workflows and required permissions](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages).
- [Configure Pages6.0.0](https://github.com/actions/configure-pages/tree/v6.0.0), including enablement permissions.
- [Upload Pages artifact5.0.0](https://github.com/actions/upload-pages-artifact/tree/v5.0.0).
- [Deploy Pages5.0.1](https://github.com/actions/deploy-pages/tree/v5.0.1).

Actual publication evidence: [first release](checkpoints/2026-12-03-first-public-release.md).
