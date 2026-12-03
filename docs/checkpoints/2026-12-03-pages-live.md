# Pages public and verified; content/design review deferred — 2026-12-03

## Successful deployment

[Owner run47191576323](https://github.com/Polikles/ewp-transcripts/actions/runs/47191576323)
completed SUCCESS on sourcecc2d134695d07aee97579904747cc1b74d9434a7, attempt1, actor Polikles.
Build job144558223865 completed20:02:39Z; deploy job144558371660 completed20:02:54Z.
Both jobs and all steps passed, exercising the corrected job dependency and artifact-name
handoff. This is one actual successful deployment, not proof of all future GitHub indexing behavior.

- English: https://polikles.github.io/ewp-transcripts/
- Polish: https://polikles.github.io/ewp-transcripts/pl/

The owner confirms it works and reports reservations about the site's text and appearance,
explicitly deferring that work. Do not equate deployment success with full editorial/visual
acceptance. Keep the current site content/styles unchanged during this closure; WEB-02 records
the later owner-led review without inventing specific concerns or redesign requirements.

## Independent live checks

[Evidence](2026-12-03-pages-live.evidence.json) records anonymous HTTPS requests:

- Both EN/PL HTML routes plus all seven public supporting resources (CSS, four SVG assets,
  asset notice and release metadata) return200 and match locally generated source bytes/SHA256.
  The build's hidden .nojekyll marker is intentionally excluded from the upload and live check.
- Both languages include the exact verified0.27.0 installer URL and SHA256.
- The installer link responds to HEAD with200 and exact142416718-byte length. Its bytes and
  nine attestations already passed the independent full public-download check in the
  [first release record](2026-12-03-first-public-release.md); the installer was not executed or
  redundantly downloaded in this website check.
- The web text-extraction tool could not access the site, and the restricted shell lacked DNS.
  Direct permitted HTTPS checks succeeded. No visual browser qualification is inferred: no
  browser was available on the VM. The owner's visual reservations remain open.

README links now point to the actual live English/Polish site. WEB-01 technical deployment,
public site/download linkage and live-resource checks are COMPLETE. Reports/privacy policy,
app0.27.0 source/tag/binaries/release description/provenance remain unchanged. No new deploy,
new Actions run, website redesign, app test or publication approval was requested.

Existing Pages/documentation-navigation checks: **8 PASS**; git diff --check clean. Previous source gates
remain1423PASS/20skips/2existing warnings; this docs-only closure does not repeat those tests.

## Follow-up and resume

- WEB-02: later review of website copy and appearance based on the owner's specific comments;
  both languages, mobile and system themes remain relevant. No new layout/copy decisions here.
- Existing post-release GUI-PROFILE-01/02/03, GUI-ZOOM-01, quick update, framework mapping and
  other backlog stay separate; publication completion does not mark those tasks done.
- No owner action is currently required to finish first app/site publication. Further changes
  follow the next chosen work batch; do not ask for release approval or Pages activation again.
