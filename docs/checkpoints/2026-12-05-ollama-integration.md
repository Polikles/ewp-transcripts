# E05: Ollama integration — 2026-12-05

## Authorized scope and acceptance

Optional local Ollama correction and translation, native/browser/CLI access, metadata-only
connection/model discovery, explicit local API consent and original review/provenance rules.
EN/PL guide covers first Windows install, model download, local-only settings, standalone CLI
use, EwP setup, troubleshooting, model storage/unloading and Linux/WSL notes. Owner will test
a fresh Ollama installation; no automatic installation or model pull in EwP.

## Implemented design

Use the native API to inspect local model metadata and format structured chat output, reusing
existing faithful prompts/response validation. Loopback default; no cloud credentials or implicit
provider fallback. Reject known remote models before text transfer. Third-party-server behavior
remains outside the application guarantee. Preserve cloud and LM Studio functionality.

Candidate planned 0.29.0; public release approval remains separate. Current public 0.28.2
artifacts/site/copy, approved policy/report and model/runtime pins remain unchanged.

## Qualification boundaries

Official API and component review, normal/failure/security tests, full local gate, browser
interaction, native Windows qualification, exact-byte/provenance verification and owner kit.
No synthetic test will be reported as a real model/hardware/Windows first-install PASS.

## Implementation progress

Native API client/adapters, separate provider IDs/endpoints, config/CLI/GUI wiring and
metadata-only model discovery implemented. No SDK added. Tags and show checks reject remote
aliases/non-text/missing/invalid models. Each text request rechecks advertised digest; provenance
and prompt/resume identity bind it. Consent precedes the provider preparation hook; constructors
make no requests. Thinking/tools, streaming and silent prompt truncation/context shift disabled.
Existing faithful parsers and non-final/manual-review rules are reused.

Core synthetic tests pass; real loopback application rejection/CLI correction/CLI translation/
redirect refusal 4 PASS (outside sandbox because sockets are denied inside). Earlier integration
fixtures exposed consent-scope provenance access before digest binding; metadata can now be
read locally as unknown during scope construction, while prompt identity requires explicit
preparation after authorization. No network request follows rejection. No guard was weakened.
GUI provider fields restore before dependent model/endpoint values; explicit model refresh uses
textContent and excludes translated IDs. Shared correction readiness is moved outside cloud-only
key controls. Browser/native qualification is pending.

Complete EN/PL Ollama guide and existing help/CLI/security/configuration updates are written;
32 packaged guide mirrors synchronized. Documentation/server/model/factory subset190 PASS.
Component review154 exact-lock PyPI entries has no new IDs versus prior approved baseline;
Ollama v0.40.21 separately queried. Nine coarse Go OSV records lack fixed-version ranges;
source GitHub advisory ranges are older (<=0.3.x/0.5.11/0.9.6/0.13.5/0.20.2). Per-case
reachability/residual assessment remains to be finalized, especially unauthenticated service
exposure. Do not equate absence from stated ranges with a proven vendor fix.

Disposable root /tmp/ewp-ollama-g3x58tz5 contains review JSON, isolated Playwright1.56/Chromium141
Ubuntu24 fallback on Ubuntu26, and the synthetic GUI/native-API fixture. Background server
session71248; endpoints.json gives ports. State/output/config/temp roots are isolated there.
No real Ollama/model installed or physical inference qualified. Public0.28.2 site unchanged.
Next: browser/model/restore/locale/error checks, finish advisories, full gate/integration, native
Windows CI and first-install owner kit. Public release approval remains separate.

## Source qualification before Windows build

Final current-source gate: Ruff/format/mypy PASS;1514 tests PASS,26 native/platform skips,
2 existing fork warnings. Integration20PASS/4deselected. Version metadata was refreshed after
bumping0.29.0; initial stale editable0.28.2 and restricted-socket failures are resolved by
synchronization and the normal unrestricted-loopback gate, not by weakening assertions.

Playwright11scenarios PASS: both operations, EN/light and PL/dark, full1920/half960width,
explicit metadata and readiness, fresh consent, provider-first reload and actual workspace
save/reopen, inert untranslated model identifiers, prior-provider defaults. Zero JS errors and
zero external PAGE requests in this synthetic run; not a whole-process traffic verdict.
Browser testing exposed translation readiness nested in cloud-only controls; both shared
readiness areas now remain available to local providers. Paired JSON records scope/results.

All32 EN/PL guide mirrors match. Separate component checkpoint finalizes nine external Go
findings; no added SDK, model, runtime or changed pins. Website/public0.28.2 assets/approved
security report/privacy policy unchanged. No public0.29.0 tag or Release is authorized.

Windows CI will compile/test the native controls and actual Windows PowerShell5.1 wrapper:
SelfTest plus workflow/metadata/unavailable/cloud-rejection/CLI-failure synthetic scenarios.
The wrapper uses only the supplied canonical example and independently verifies candidate
provider/model/digest and once-consent/source preservation. One allowlisted metadata JSON
is exported; synthetic CLI logs/results stay private. It neither installs/pulls nor changes
policy. Real standalone Ollama install/model/generation/quality remains the owner's next trial.
Owner instructions and permanent fixture live in tests/manual/ollama-v1.

## First Windows run47514756525

Build/native wizard52checks/filesystem19cases PASS. Desktop stopped on a new help-link
assertion: locale applies ?lang=pl/en, while the initial test required the raw unlocalized
href. Product route was correct. Assert same-origin exact pathname plus allowed language,
and add exact EN/PL localized href to the browser check. No app guard or help behavior changed.
The wrapper step moves before desktop so independent PowerShell scenarios run even if a later
desktop assertion fails. Attestation was correctly skipped; failed bytes will not be delivered.

## Wrapper qualification refinement

Run47515603797: build/wizard/filesystem PASS; Windows PowerShell5.1 SelfTest rejected
a valid synthetic endpoint with the original Uri guard. The exact failed field was not
recorded; do not infer a production network failure. Replace that test-only syntax guard
with an anchored grammar of three literal HTTP loopback roots and explicit1..65535ports.
Credentials/query/fragment/path/remote/scheme/port0/65536 remain rejected.

Disposable official PowerShell7.6.10 Linux archive SHA256
e261cabc91c78a9afe8d1e5f24731ab0d38204735ab2ec94b0af55102652e10d verified. Core SelfTest
and six actual wrapper branches PASS against a synthetic launcher/local HTTP server. This
revealed a distinct wrapped socket-error shape: absence detection now walks only bounded
exception types/codes, distinguishes connection refusal from timeout/HTTP403/unknown errors,
and has synthetic negative checks. No logs/messages are used to classify absence. This
Core result does not qualify Windows Framework; new Windows CI remains required.
No shipped dependency/tool/runtime pin or application transport changed in these refinements.

Run47516250968: Windows5.1 SelfTest PASS, five wrapper cases PASS; positive synthetic
workflow FAIL with a generic exception. No qualified artifact/attestation issued. Add only
exception type/source line and fixed sub-stage to metadata, never exception messages, and
print the allowlisted report on a synthetic CI failure. Move these small wrapper tests
before build in a five-minute standard public Windows job to avoid repeating costly EXE
builds for a standalone tester failure. Attestation still depends on completed build/native
checks, transitively requiring the wrapper. Four-job flow and cost are documented.

Fast run47519485786 identifies the exact positive-path failure: CommandNotFoundException
at Get-FileHash, before CLI generation. Replace that optional cmdlet dependency with streamed
.NET SHA256, available in Framework/Core, and exercise actual hashing in SelfTest. No source
preservation assertion is removed. Build/native/attestation correctly skipped after failure.
