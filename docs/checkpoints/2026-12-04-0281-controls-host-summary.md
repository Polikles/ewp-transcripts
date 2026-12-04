# Zoom controls and hardware summary —0.28.1

Owner0.28.0 steps1–4 PASS, including quick update/same-version repair, native200% full/half
screen and installed CLI. [Returned metadata](2026-12-04-0280-owner-acceptance.evidence.json)
confirms three expected checks PASS. Missing installer report is not grounds for repetition.

Scope: inverse CSS compensation keeps only the floating controls at baseline physical size,
including native ZoomFactor and browser app CSS scale. Fixed percentage-button width avoids
25%/100% label reflow. Verify real geometry/hit targets25/100/200/500%, not just style text.
Host summary has five concise facts; OS-visible RAM uses bytes/2^30 instead of bytes/10^9,
explaining102.8decimal vs95.8binary. No new hardware claim or WMI collection. CPU trademarks/
64-bit and GPU GeForce clutter removed; Windows version separated by comma. Successful
dependency details stay technical; exceptional dependency/GPU warnings remain actionable.
25GB label and actual fresh/update/model preflight agree; optional model space checks retained.

Same-day154-entry component review from2026-12-04-profile-components.evidence.json reconciled
against unchanged shipped pins; no new scan/upgrade/inference/egress qualification. Relevant
references: https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/zoom and
https://learn.microsoft.com/en-us/windows/win32/cimwin32prov/win32-operatingsystem
(TotalVisibleMemorySize). Full local, real browser and native checks precede one focused
0.28.1 test delivery. Public0.27.2/site/latest/security reports/policy unchanged. Ollama later.

Local gate1464PASS/21SKIP/2existing fork warnings. Browser actual geometry is144.375×42px
at25/200/500%, at1280×900 and640×720; all fit the viewport, actual pointer reset PASS.
No JS errors or external requests. Test-only Playwright1.56/Chromium141 Ubuntu24 fallback
on Ubuntu26; not shipped.30guide mirrors exact. Native UI/RAM fixture and six-phase
geometry checks await CI. [Evidence](2026-12-04-0281-controls-host-summary.evidence.json).
