# Native security review and Windows test candidate — 2026-11-28

Status: READY FOR OWNER WINDOWS TESTS. Owner authorizes native-component review and a locally built Windows test
package, scripts and focused instructions. Owner will download it from this VM, run the tests and
return results. No push/Actions/publication/attestation. ML residuals are part of the assessed
third-party software trust boundary, not a separate requested risk gate. Preserve exact findings
and limitations. Delivered0.26.2 and prior report archives remain immutable.

Sequencing: native review/package now → owner Windows tests → fixes and next EN report → owner
accepts that report → corresponding PL report and updated EN/PL privacy policy → attestations and
other public-release work. Do not issue the next formal report before workstation results.

Baseline: source bd7e7d0 (V3 report), implementation7b3fd6f;1315 tests,20 Windows skips,18 separate
integration passes; no GPU/models on this VM. Prior V1/V2/V3 stay archived with their own commits.

Work: inventory exact native assets/toolchain/runtime/system components and updater/telemetry/network
boundaries; inspect official advisories and function-level relevance; apply safe focused controls;
build uniquely versioned candidate locally using digest-pinned .NET/uv; package scripts/instructions
and content-free metadata/checksums in one downloadable archive. Validate available quality/build/
parser/synthetic checks; explicitly leave actual Windows/GPU/egress to the owner.

Findings under investigation: Windows FFmpeg7.1.1 is behind maintained7.1.x; untrusted media parsers
can use external protocols unless restricted. WebView2 defaults include SmartScreen/crash reporting
and Windows-governed diagnostics; app resource filters do not cover every browser-internal request.
.NET SDK10.0.404/runtime10.0.15 match current official10.0 metadata; WebView SDK1.0.4370.26 current.
CUDA/ROCm/driver bulletins require component-specific interpretation, not umbrella-version counts.

## Implemented and checked before packaging

Candidate0.26.3: Windows FFmpeg7.1.1 replaced by digest/per-file-pinned7.1.5 shared LGPL build;
normal updates verify old files and replace mismatches. Probe/preparation/mixing restrict every input
to file,pipe. Managed Python explicitly3.12.16, --no-bin/--no-registry. Stable ML/model pins unchanged.
Supported WebView2 custom crash reporting suppresses automatic uploads; embedded reputation checks
are disabled/rechecked from Settings; content-free native status, local dump/OS-diagnostic limits
recorded. Process-tree TCP sampler now includes owned WebView children and query/no-match counts.
Private test wrapper verifies packet digests and creates allowlisted result ZIPs; no audio/profile/
crash dump/work-state/real-key collection. Manual template and focused Polish guide prepared.

Full gate1322 PASS/20 skips/2 existing fork warnings; Ruff/format/mypy127 source files PASS.
Full same tests on actual isolated CPython3.12.16 also1322 PASS/20 skips/2 existing warnings.
Separate integration19 PASS/4 deselected. Real TorchCodec/PyAV exact synthetic PCM decode and lazy
speech/CTC imports with network audit denied PASS on3.12.16 (OpenSSL3.5.9). No GPU/models here.
V8 syntax checks of changed app.js and desktop_bridge.js PASS. PowerShell7.6.10 grammar parse of
all five relevant scripts PASS; this is not actual Windows/PowerShell5.1 execution. Locked NuGet
restore/audit and native desktop compilation PASS using .NET10.0.404/runtime10.0.15/SDK1.0.4370.26.
Current vendor metadata/relevance/limits are in the separately committed archived native inventory
(working evidence for the next full EN review, not reportV4 before Windows results).

NEXT: freeze source; build complete local installer; verify bundle/source/pins/licenses/digests and
form one downloadable Windows test ZIP. Preserve immutable older deliveries, then hand off to owner.
Record final hashes/build status and exact source below after packaging. Do not start attestations.

## Final local delivery

Frozen build source4815b6dc50525ce54b575a13c4b3b774f4789a88 (implementation8d1b17a;
archived native working inventory4815b6d). Complete local self-contained Windows build PASS.
NuGet installer audit initially lacked sandbox network access; all-mode network-enabled restore
was rerun successfully without advisory warnings. Initial temporary quota failure was cleaned and
the full build completed in a fresh directory; final EXE bytes match the first completed EXE.
No prior delivery was modified; all6 accepted0.26.2 hashes reverified. V1/V2/V3 unchanged.

One downloadable packet:
/home/linuch/project-ewp/deliveries/ewp-0.26.3-windows-security-tests/EwP-Windows-security-tests-0.26.3.zip
136160807 bytes; SHA25646d9a20a35f847ab618a7511246f6aca60015b5437741d55a958971f9f80f5d2.
Contains EXE142220110 bytes, private test scripts/template, PL instructions, working native inventory,
build-info and per-file hashes. EXE SHA256c0c54c90353dfb87cf2658ecd832c3ed1a299c85219ca92b614fd2cacea46702.
Every bundle/packet digest and AMD64 Windows-GUI PE header checked; no models/private media in packet.
Full6 build products retained separately in deliveries/ewp-0.26.3-installers. Not a public release.

Content-free evidence:2026-11-28-native-security-test-candidate-evidence.json. Private reviewed
logs/metadata0700/0600 in private-reviews/2026-11-28-native-components. Owned scratch is removed
following evidence preservation. Working instructions/README are also beside the downloadable ZIP.

NEXT: owner downloads/extracts packet; runs SetupOnly, update and focused installed/native/model/
real-speech/offline/egress checks; returns newest result ZIP and setup report to
/home/linuch/project-ewp/incoming/windows-0.26.3/ (or home VM). Review results/fix first; next full EN
report only afterward. Owner acceptance precedes PL report and updated EN/PL policy. No push/Actions,
attestations or public-release preparation until the agreed later stage. No new product decisions
are required to run the prepared tests. Actual Windows/GPU/OS-store/ACL/egress remain unperformed here.
