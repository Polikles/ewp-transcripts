# 0.31.6 candidate checklist

- Public baseline `v0.29.13` at `9595b41a7adc6060477e168f07b309b2d6e02667`.
- Source `9bf577113373e1bebdcd71604481764025d9351b`, build run
  [53150160126](https://github.com/Polikles/ewp-transcripts/actions/runs/53150160126).
- Unsigned Windows installer: 142,601,838 bytes, SHA-256
  `5c6cd7516ab807c9cbf87f6a61eb89161c232617e15363cc377d95c6a19ff78a`.

- [x] Reviewed the full public baseline range and all internal changelog entries. Prepared the
  cumulative [changelog](../../CHANGELOG.md) and [English release body](RELEASE_BODY.md).
- [x] Reviewed [data handling](DATA_HANDLING_REVIEW.md), [component applicability](COMPONENT_REVIEW.md)
  and the locked urllib3 update. The public privacy policy remains v2, effective 2026-12-03.
- [x] Validated 273 committed files per bundle, 34 guide pairs, eight upstream license and notice
  entries across the two packages, the README screenshot and the rendered EN/PL package README.
  The guides and package README explain the separate pre-update copy for workspace format 6.
- [x] Ruff, formatting and mypy passed. Pytest reported 1694 passed, 53 skips and two known warnings.
- [x] Four CI jobs and eight Windows reports passed. The managed catalog held the saved project
  and the original media reference. Tests used isolated synthetic inputs with no model inference.
- [x] Independently verified the CI archive digests and nine final-byte attestations. The
  read-only publisher check passed, including the final manifest and index.
- [x] Executed bundled startup and recovery controls, native Chromium playback, 72 sidebar
  layouts, 128 stage layouts, actual 200% zoom and offline EN/PL help. External browser requests
  and script errors were zero. [Evidence summary](../../docs/checkpoints/2027-01-01-release-0316-ready.md).
- [x] Maintainer [approved publication](APPROVAL.md). The approval does not include a separate
  result for the exact packaged sidebar player on the owner's WebView2 installation.
  Profile/storage tests covered fixtures, local views and code paths. Physical cross-machine
  Windows/WSL transfer, real GPU inference and a multi-hour owner trial are outside that result.
- [x] The owner publication workflow finished successfully. All eleven anonymous downloads,
  exact release copy, nine attestations and both versioned bootstrap payloads passed independent
  verification. [Public verification](post-publication-verification.json).
- [x] Pages build and deployment passed. Both language pages and all 17 live resources matched
  the reviewed output. The anonymous installer link returned HTTP 200 and the verified size.
  [Pages verification](../../docs/checkpoints/2027-01-01-release-0316-pages-live.evidence.json).
