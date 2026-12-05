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

## Qualified immutable candidate and owner handoff

Final source55d0f70b0bddeb83837451b1e4f3e0caa0872015/run47519614382: all four jobs SUCCESS.
Actual Windows PowerShell5.1 SelfTest and6 synthetic modes PASS; wizard52checks, filesystem19
cases, desktop6phases(91–95checks), AMD DLL import PASS. No real GPU inference in CI. Native
report does not capture an exact Evergreen version; its SDK/channel review is separate.
Final local gate1514PASS/27SKIP/2existing warnings, Ruff/format/mypy clean; integration20PASS/
4deselected. Browser11scenarios including exact localized help links PASS. Server stopped.

Independent VM qualification: official SHA-verified gh2.106.1 verifies all9final-byte subjects
with exact repository/workflow/main/source/hosted-runner policy. Both platform bundles match
512Git source/control blobs;8upstream licenses unchanged. README is exact EN-then-PL template
with0.29.0; both Ollama guides exactly match packaged help. All model/runtime pins unchanged.
EXE142465870bytes/SHA256cca39d864348fb2316447316ace0b94715f30a0abd64d74ea49ef9b5dc95891f.
Durable candidate/provenance/native/browser/independent receipts retained outside Git:
`deliveries/ewp-ollama-candidate-0.29.0-55d0f70` under the parent workspace.

Owner kit `deliveries/ewp-ollama-0.29.0/EwP-Ollama-0.29.0.zip`,136397781bytes,
SHA256bd8be49dfd872e5101a4b052e11e32b966d3795417b3058ccb3869598e20a01f.
All11members/CRC/exact-source/verified-EXE hashes PASS. Contains installer, TEST-PL.txt,
ASCII Windows5.1-compatible script, synthetic canonical example, EN/PL standalone/EwP guides,
original release README, manifest/checksums and provenance. Relative standalone guide links
point to exact public source commit; no nonexistent release tag is implied.

Owner now follows TEST-PL1–4: closed-GUI CLI baseline; manual first Ollama install/local-only
setup/model pull/standalone chat; synthetic correction+translation; actual GUI generation/review
and provider/model/endpoint save/reopen with fresh confirmation. Return only metadataZIP and
PASS/FAIL to incoming/0.29.0-ollama. No own media/keys/profile/private logs requested, no repeated
ASR/filter/uninstall campaign. Real model inference, first install and quality remain PENDING.

Public0.28.2 website/assets/index/tag, report/policy and original licenses are unchanged. Existing
policy covers separately operated local/remote API; technical controls/setup docs are extended
without rewriting dated approved reports. New public0.29.0 release/tag/Pages approval is absent.
No paid model/provider service, PAT, budget change or signing key. Additional small standard
Windows wrapper job/cost/servicing are documented. Other roadmap topics retain their place.

## Owner0.29.0 trial and authorized follow-up

Owner confirms installed Ollama0.40.21/qwen3:8b, standalone generation on GPU and metadata
PASS. Three single-JSON returned archives reviewed, no private CLI logs/media requested.
Workflow FAIL is RemoteException at native stderr capture; actual CLI deliberately emits a
non-final warning. Fix by capturing stderr with non-terminating native-error handling while
retaining exit-code failure; add a Windows stderr-success regression. Owner initially had
no local-only user setting; supplied explicit Windows PowerShell instructions and restart.

Owner requests local LM Studio label, selection-triggered local-only metadata refresh, safe
first alphabetical selection/preservation, refresh spacing/name and PL consent. Programmatic
profile/workspace restoration must preserve identity without background queries. Add advanced
profile/exportable/resettable prompts to TODO only; do not loosen current faithful prompt.
Zero-change owner candidate is valid-format, not evidence alone of model/pipeline failure.
Verify a nonzero synthetic generated edit traverses the actual adapter/revision pipeline, and
explain unchanged results in GUI/docs without inventing model-quality warnings or edits.
Candidate0.29.1 pending qualification; original0.29.0 bytes and public0.28.2 immutable.
Same E05 dependency batch: review2026-12-05 remains applicable; no added packages/pins,
owner actually confirms reviewed server0.40.21. Existing bounded LM Studio GET transport reused.
