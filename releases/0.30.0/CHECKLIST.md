# 0.30.0 candidate checklist

Public baseline `v0.29.13` resolves to `9595b41a7adc6060477e168f07b309b2d6e02667`.
Candidate source `1fd6995ba6465f24a7d6b1b33d24046ca242b6b4` was built in
[workflow 52103690112](https://github.com/Polikles/ewp-transcripts/actions/runs/52103690112).

- [x] Reviewed the complete baseline range and prepared the cumulative [changelog](../../CHANGELOG.md)
  and [English release description](RELEASE_BODY.md).
- [x] Reviewed the [component pins and advisory matches](COMPONENT_REVIEW.md) and
  [data handling](DATA_HANDLING_REVIEW.md) for the batch workflow.
- [x] Updated the README and inspected the real workflow screenshot. Both website templates
  passed a local browser preview at 390, 800 and 1440 pixels. The templates use the public
  release metadata and the previous Pages deployment is still live.
- [x] Ruff, formatting and mypy passed. Pytest reported 1,646 passed, 52 skipped and two known
  multiprocessing warnings. Sixteen additional synthetic integration tests passed.
- [x] All four CI jobs and eight native Windows evidence reports passed. The unsigned installer
  is 142,556,270 bytes with SHA-256
  `8954c26e59dc9cf8b6f2c9c958a2866096aebed72b3cd2dcb229a04b078930bd`.
- [x] Independent checks matched archived bytes, nine attestations, Windows and Ubuntu package
  contents, the README screenshot, all 34 guide mirrors and the bilingual package README.
  The desktop bundle's renderer passed checks for raw TXT/SRT export, Polish fallback guidance
  and EN/PL offline help. [Candidate checkpoint](../../docs/checkpoints/2026-12-27-release-0300-ready.md).
- [ ] Maintainer tests the exact packaged candidate on Windows and decides publication.
- [ ] Exact tag, owner workflow, public download verification and Pages deployment completed.
