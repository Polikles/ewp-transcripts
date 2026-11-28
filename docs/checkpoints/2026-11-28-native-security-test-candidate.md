# Native security review and Windows test candidate — 2026-11-28

Status: IN PROGRESS. Owner authorizes native-component review and a locally built Windows test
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
