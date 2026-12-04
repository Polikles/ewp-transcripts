# Combined post-release feature candidate — 2026-12-04

Status: candidate0.28.0 READY; one combined owner Windows trial pending.

## Accepted scope

1. GUI-ZOOM-01: footer scale percentage/reset100%, native Windows and browser where supported.
2. INST-01: discover existing installation at startup; older→Quick update, same→Repair/reinstall,
   newer→linked newer installer; Other actions preserves full wizard and safe-root/model/consent guards.
3. HWPOL-01: shared hardware classification and clear diagnostics; separate library compatibility
   from recommendations/VRAM, preserve cloud access and experimental warnings, no physical qualification.
4. FR-A05/ADR-0017: content-aware CLI directory discovery, non-media structured skips, safe traversal/
   deterministic ordering and reuse of successful probe results; installed CLI and documentation review.

One combined candidate/instruction after automated/native qualification; public publication requires
later approval. Public0.27.2 bytes/index/site remain unchanged. No website editorial edits authorized.
Ollama and remaining channels/audio/subtitle/timing/security/Store/signing/artwork tasks stay later.
No new ML model or paid-provider test campaign. Dedicated scratch: /tmp/ewp-four-features.8MSGnv.

## Component review and verification

Reconcile unchanged shipped lock/runtime/model inventory with today's existing full review. Review
official WebView2 zoom/event and FFmpeg probing controls for changed interfaces; test using pinned
components, no blind ML upgrades. Record sources/decisions/results as work proceeds. Full local gate,
filesystem/media integration, native Windows installer/window checks, targeted synthetic/browser
cases and one owner combined trial required; unavailable GPU/browser/OS behavior explicitly bounded.

## Implementation and local results

Implemented all four scoped items in candidate0.28.0. The native scale control reads actual
WebView2 ZoomFactor events; browser controls use application CSS scale, independent of browser
menu zoom. The bottom control remains outside the Settings-only footer. Quick entry selects the
existing root and ordinary preflight, without applying changes; maintenance launch stays separate.
One shared GPU classification retains runtime/driver checks, rejects known dedicated memory below
6GB, labels compatible older/lower-memory NVIDIA and AMD experimental, and recommends compatible
modern NVIDIA12GB+. AMD memory uses bounded read-only DXGI enumeration; unavailable/ambiguous
memory is not inferred. Physical-core/RAM advice does not block cloud operation.

Directory inspection probes regular candidates for audio content; non-media is a structured skip.
Direct files and corrupt known-media diagnostics retain their errors. Missing/failed ffprobe remains
an error. Successful probes are cached only inside one inspection, keyed by filesystem identity/
size/mtime/ctime. No traversal/symlink/protocol-whitelist/timeout guards were relaxed. The installed
CLI uses the managed active interpreter with isolated imports and inherited argv/cwd/stdio/exit;
exclusive lifecycle locking remains. New launcher names are marker-owned and collision-checked
before downloads, so personal scripts are neither overwritten nor selected for removal.

Final local gate:1464PASS/21SKIP/2existing multiprocessing fork warnings; Ruff/format/mypy clean.
Real FFmpeg/filesystem integration:20PASS/4deselected.30 EN/PL help mirrors are byte-identical.
The restricted sandbox initially prevented two local socket tests; the authorized unrestricted
rerun passed. Editable metadata was resynchronized after the version bump, resolving an initial
old-version metadata assertion; no test was weakened. Temporary test-only Playwright1.56.0 with
Chromium141/Ubuntu24 fallback on Ubuntu26 exercised the real isolated backend:200% application
scale, visible control, one-click100% reset, keyboard reset and EN/PL labels PASS,0 page errors,
0 external requests. The disposable server is stopped. Early browser attempts exposed/fixed a
locale-observer feedback loop and Settings-only footer placement. A separate optional plan helper
stopped on the expected unavailable-pinned-model gate; it is not counted as a pass and no models
were downloaded or gate bypassed. Accepted saved-plan regression coverage remains in the suite.

The pre-delivery gate required Windows CI to compile/exercise the actual installer, native zoom
and managed CLI argument contract; the completed result is recorded below. The owner helper and combined instruction are source-controlled under
`tests/manual/four-features-v1`; it creates synthetic media, exports statuses only and leaves user
media/profiles/keys untouched. Its source is ASCII for Windows PowerShell5.1 encoding compatibility;
Unicode paths are constructed explicitly. Owner combined steps1–4 remain pending.

## Components and trust boundary

The complete unchanged lock/runtime/model set is reconciled with the same-day154-entry exact-
version PyPI advisory review in [component evidence](2026-12-04-profile-components.evidence.json).
This is reuse of that review, not a second OSV scan. Existing assessed ML/native/vendor residuals
remain. Coordinated ML pins, Python, FFmpeg7.1.5, .NET10 and WebView2SDK1.0.4370.26 remain unchanged.
No observed defect requires a dependency upgrade; avoid mixing incompatible ML/native versions.
Directory content detection adds bounded metadata-parser work per regular file, trading discovery
time for correct recognition independent of suffix; it does not make third-party parsers trusted.

Interface references reviewed: [ffprobe](https://ffmpeg.org/ffprobe.html),
[protocol controls](https://ffmpeg.org/ffmpeg-protocols.html),
[CSS zoom](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/zoom),
[WebView2 zoom events](https://learn.microsoft.com/en-us/dotnet/api/microsoft.web.webview2.wpf.webview2.zoomfactorchanged),
[DXGI enumeration](https://learn.microsoft.com/en-us/windows/win32/api/dxgi/nf-dxgi-idxgifactory1-enumadapters1),
[DXGI description](https://learn.microsoft.com/en-us/windows/win32/api/dxgi/nf-dxgi-idxgiadapter1-getdesc1).
The exact pinned WebView2 SDK is qualified by compilation/native checks, not by assuming an online
API documentation version exists. No physical AMD/NVIDIA inference, full offline, egress, browser-
menu zoom/OS DPI or broader migration qualification is claimed. [Machine-readable evidence](2026-12-04-four-features.evidence.json).

## Windows pre-delivery correction history

Source3d4121b/run47374895182 built and passed51 installer checks, then was superseded/cancelled
by the final instruction/fixture correction build. Source708ad83/run47375404017 passed51 wizard
checks and18 filesystem cases but failed the new Unicode managed-CLI case. Its captured error
was obscured by the test's strict UTF-8 stderr decoder. Source840a6d4/run47376434160 changes only
test failure diagnostics; it reproduces the same CLI failure and exposes a Python UnicodeEncodeError
under a legacy Windows character map. Isolation (`-I`) ignores PYTHONIOENCODING, so setting that
environment variable was insufficient. The fix explicitly selects `-X utf8` while retaining `-I`
in both the CLI bootstrap and child; no isolation weakening or replacement-character acceptance
is used for successful JSON. Unit argv expectations and real Windows regression retain exact
Unicode/cwd/child flags/exit7 assertions. Local1464PASS/21SKIP/2warnings after the correction.
Both failed native reports are retained alongside final delivery; no failed package is offered to
the owner. This is a new feature caught before delivery, not a defect observed in public0.27.2.

Sourcefaaa22a/run47377479328 resolves the exact Windows Unicode/cwd/argv/JSON/exit case:19
filesystem tests PASS. The next newly added desktop assertion exposed a harness assumption:
setting ZoomFactor programmatically zooms the page but does not raise the user-zoom event.
The failure screenshot shows the page at200% with the old100% label; this artificial property
change bypassed the production button/bridge path. The correction tests ten real footer+bridge
increments, waiting for each response, and independently asserts actual WebView2 factor2 and
one-click factor1. User zoom events still update the label via the existing event; successful
programmatic button requests already send explicit state. No production guard or test assertion
is bypassed. The failed desktop report/screenshot is retained. API semantics reference:
https://learn.microsoft.com/en-us/microsoft-edge/webview2/reference/win32/icorewebview2controller?view=webview2-1.0.2849.39

## Final candidate and delivery

Source `21001b67a856bc5a2de3a2256d7e68a8b3356edb` in [run47378814727](https://github.com/Polikles/ewp-transcripts/actions/runs/47378814727)
passes build/native/attestation. Actual installer51 checks, filesystem19 cases, six desktop phases
including actual native200%/reset and AMD library import PASS. No physical inference is implied.
Independently verified nine attested final-byte subjects with official hashed gh2.106.1 and isolated
configuration/no PAT; source/control blobs and eight unchanged license files match. Full candidate,
native/failed evidence, crypto report, browser proof and logs retained outside Git.
Owner ZIP `/home/linuch/project-ewp/deliveries/ewp-0.28.0-four-features/EwP-cztery-zmiany-0.28.0.zip`: 136351673B, SHA256`38420fa36a720219615a97ca0a7193e09be1dfb65345e42d8dd97c9d20ec1e9a`.
Six exact members/CRC/EXE identity PASS. One instruction1–4, synthetic model-free CLI helper,
source/manifest/checksums; no user media/profile/key. [Receipt](2026-12-04-four-features-delivery.evidence.json).
Public0.27.2/latest/site/assets remain unchanged;0.28.0 publication NOT approved. Ollama/all other
retained roadmap topics remain later. Disposable server stopped; owned scratch cleaned only after
required evidence was persisted. Next owner combined test, not a new unrelated ASR/privacy campaign.

Final release/documentation/CLI navigation checks:73PASS. Exact package README matches the
committed UTF-8 template with EN before PL.502 source/control blobs and8 upstream license files
verified. Native test logs confirm19 filesystem,1 six-phase desktop and1 AMD-import test PASS.
