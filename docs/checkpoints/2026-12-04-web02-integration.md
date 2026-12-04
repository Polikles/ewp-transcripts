# WEB-02 — supplied website revision integrated, 2026-12-04

## Result and remaining action

The maintainer's bilingual website revision is integrated and locally qualified. Deployment
of this revision still requires a NEW owner run of **Publish project website** on **main**.
The previously verified live deployment47191576323 serves the earlier design. Do not rerun an
old workflow to publish new source. Return the new run URL for independent live verification.
WEB-02 remains open for that verification and the owner's final visual review.

Next separate task: DOC-REL-01, release/package README with a complete English block followed
by a complete Polish block, applied to the next package. Existing0.27.0 release assets, tag,
attestations, security reports and policy remain unchanged. No application rebuild or dispatch
is part of this site integration.

## Input and scope

Private input `incoming/web-first-release-fixes/ewp-transcripts-web-02.zip` has SHA-256
`7e1561cdd09cf2ebac949fe41de5139483af18540e746984c9785aa2bc226d95`.
Its10 entries were bounded and checked for traversal/absolute paths/symlinks before extraction.
Reviewed HTML/CSS/JS, builder, tests and Tinos fonts/license were integrated; README-VM.md is
an input handoff, not public website content. No archive code was executed before review.

The shorter EN/PL copy, layout, original logo/pattern presentation, local typography and
system/light/dark selector are retained. The complete claimed brandbook0.4.0/O076 was not
supplied; comparison used the repository's existing brand tokens, font roles and asset rules.
This is not a claim of full verification against that book. Original identity asset bytes and
existing attribution/license stay intact.

Narrow corrections to the supplied revision:

- The owner explicitly confirms hardware copy is **recommendations only**. Eight CPU cores,
  RTX20xx+ and Ubuntu26 are site recommendations, not new support requirements. Application
  support, including existing GTX16xx/Ubuntu24.04 paths, is not removed or requalified.
- Cloud ASR explicitly warns that its underlying OpenRouter provider may change; text
  proofreading/translation uses the selected provider. Existing consent wording is retained.
- Restore a brief warning that the installer is unsigned beside its verified SHA-256.
- Raise the smallest theme label from13px to14px for readability.

## Privacy, licenses and maintenance

The sole first-party script stores only `ewp-transcripts-theme` with system/light/dark values
in localStorage. Storage failures are handled without breaking the page. EN/PL share the
preference; system mode follows the browser's system preference. The footer discloses local
preference storage and local fonts. No project analytics, cookies or external font request is
introduced. GitHub hosting and browser/OS behavior remain separate boundaries.

CSP permits same-origin script/font/style/image resources; default-src remains none. The
builder uploads only rendered static files, keeps verified public release metadata guards and
adds no build-time download, npm dependency, token or application state. There are17 nonhidden
output files plus .nojekyll. The manual two-job Pages workflow and permissions are unchanged.

Tinos Regular/Bold are supplied WOFF2s, embedded version1.340, Copyright2026 The Tinos Project
Authors, SIL OFL1.1. Both contain Polish glyphs. The supplied OFL text matches the official
[Tinos license](https://github.com/googlefonts/tinos/blob/main/OFL.txt) ignoring its missing
final newline; supplied bytes are preserved. Existing Montserrat9.000 and Noto Sans Mono2.014
fonts/licenses are reused unchanged. Font hashes are recorded in the paired evidence.
The five fonts total1,333,748 bytes: explicit tradeoff is larger cacheable static resources for
brand typography without contacting a font service. Installer size/dependencies are unaffected.

Scoped component review2026-12-04: current official latest releases match existing workflow
pins, checkout7.0.1/configure-pages6.0.0/upload-pages-artifact5.0.0/deploy-pages5.0.1; no Action
upgrade was needed. ML/Python/.NET/WebView/FFmpeg/model pins are untouched. This is a scoped
site-component review, not a fresh project-wide advisory scan. Future site changes must review
the script, font notices and Actions under COMPONENT_MAINTENANCE.md.

## Verification

- Local gate: Ruff/format330 files, mypy127 source files; **1424 passed,20 skipped**, two known
  multiprocessing/fork warnings. No new application test qualification is inferred.
- Integration: **19 passed,4 deselected**, with loopback permission outside the sandbox.
- Pages tests: **7 passed**, covering verified-only metadata, local asset/font/license copying
  and existing least-privilege/manual/two-job workflow guards.
- After documentation updates, Pages and documentation-navigation checks: **9 passed**.
  Diff whitespace checking passes with the supplied Tinos OFL notice excluded. That preserved
  upstream text contains one trailing space on line21; it is not application or page code.
- Chromium159.0.8154.6: **16 rendering cases passed**, EN/PL × light/dark ×320/390/768/1440px.
  No horizontal overflow before/after expanded checksum; controls/font loading pass. Theme
  survives reload and language changes; system mode, blocked-storage fallback and keyboard
  skip-to-content work. No JavaScript errors, bad HTTP responses or external page requests.
  Desktop EN/light and PL/dark plus mobile PL/light screenshots were visually inspected.

Browser QA used temporary Playwright1.65.3, FontTools4.69.1 and Brotli1.2.1 outside project
dependencies, an isolated browser profile and a temporary loopback static server. Page-external
requests were blocked and none were attempted. This covers page requests, not all browser/OS
egress, every browser, a full accessibility audit or the application's actual200% zoom scenario.
Content-free browser evidence is retained with this checkpoint. No recordings, transcripts,
credentials or workspaces were used. Live bytes and final editorial acceptance remain pending.
