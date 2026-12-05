# E05 fresh-response and batch-failure follow-up — 2026-12-05

## Evidence and limits

The 0.29.2 owner GUI result reports two new validated native API responses, fresh_generation=true,
855 unchanged source tokens, zero edits and zero warnings. This observation cannot be attributed
solely to saved-response reuse. Another source also returned no edits. A subsequent two-source
batch failed with CORRECTION_PROVIDER_PERMANENT and an empty technical panel. No private source,
model reply or server error body from those operations is available; do not infer a confirmed
context-limit, truncation or linguistic-quality cause. Retain the prior 0.29.1 real CLI/translation
PASS and prior Windows/native/privacy results; do not repeat installation/model download/ASR/
translation/filter/uninstall campaigns. E05 correction acceptance remains OPEN.

## Confirmed defects and source fixes

- Discovery previously ran on provider changes, not when opening restored provider settings.
  Both forms now read loopback model metadata on opening their settings. A valid saved selection
  and existing consent are preserved. Restoration alone still makes no metadata request; remote
  discovery remains explicit. Loading/generation guards avoid stale or duplicate requests.
- The selected-queue correction handler omitted fresh_generation even when the visible checkbox
  was checked. Each batch item now receives the captured flag; the checkbox is consumed once.
- Batch outcomes were never written into the technical JSON panel. Per-item success payloads and
  failure code/message now persist, including after the final queue refresh clears the old panel.
- The correction executor removed fixed Ollama HTTP rejection/incomplete-response details. Exactly
  those two known static message forms now survive; arbitrary suffixes/vendor bodies remain
  redacted. Other providers, retries, source validation and default faithful prompts stay intact.

These are Unreleased source changes, not a new installer. Packaged EN/PL guide mirrors are aligned
for the next candidate. The existing immutable 0.29.2 installer/test ZIP is unchanged. Do not label
the new source as Windows-qualified or tell the owner it is already installed.

## Focused owner probe

Deliver tests/manual/ollama-diagnostic-v1 as one small ZIP, requiring the installed 0.29.2 adapter
and an existing local text model. The wrapper validates managed inventory and invokes its Python
in isolated UTF-8 mode. No manager/GUI/workspace/credential/configuration/media loading, package
installation or model management. Six deterministic requests: clean Polish; Polish typo with
current and concise experimental instructions; English typo; 600-word Polish/two-speaker cases
with 160 context words using current and concise instructions. One 120-second deadline per case,
no retries/resume. The concise prompt is test-only and does not change application defaults.

Only a one-JSON metadata ZIP is exported: numeric app/server versions, fixed case names, counts,
HTTP status, bounded known stop/error codes, coarse server-error category and typo-repair flags.
No prompt, answer/reasoning, raw vendor error, path, model name or secret. Server errors are read
in memory with a 16 KiB bound and classified; the raw body is not written. Metadata/chat response
bounds, redirect refusal, proxy bypass and pre-transfer local-model checks reuse installed controls.
Ollama itself remains a separately operated third-party service with its own logs/VRAM lifecycle.

The owner should close EwP, leave Ollama running/cloud-disabled, run SelfTest then the probe and
return only its metadata ZIP. No reinstall or user transcript request. Results distinguish valid
unchanged output, synthetic typo repair, request-size/HTTP failure, incomplete output and schema
failure. They are not a whole-egress/privacy verdict or quality guarantee for real recordings.

## Verification

- Ruff/format/mypy clean; full gate **1544 PASS / 29 SKIP / 2 known fork warnings**.
- Integration **20 PASS / 4 deselected**. New Python probe suite **17 PASS**, including full six-case
  entrypoint, HTTP context-error projection, truncation, invalid schema, unchanged output and
  privacy checks. Executor tests reject arbitrary text appended to safe failure messages.
- Browser **16 scenarios PASS**: EN/PL/light/dark/full/half widths; restored settings discover the
  saved model in both forms without revoking consent; batch captures fresh for both items,
  continues after failure and preserves both technical outcomes across a clearing queue refresh.
  Zero JavaScript errors or external page requests. Generation is synthetic, not an actual LLM.
- Verified PowerShell 7.6.10 archive SHA256 before use. Linux PowerShell SelfTest and actual wrapper
  invocation against managed synthetic inventory/native HTTP fixture PASS; all six responses and
  numeric server version recorded, exactly one JSON ZIP, no path/model/text leak. This does not
  substitute for Windows 5.1 execution or owner GPU/model behavior; both await the owner.
- ZIP **9022 bytes**, five exact source/manifest/checksum members, CRC/readback/hash PASS;
  SHA256 **2590d8be6a9f723aa2cb131ee69eda1806d5cb9b98528bca3bc17b39a0f0f5c8**.
  Delivery: ../deliveries/ewp-ollama-correction-diagnostic-v1, outside Git. Content-free browser,
  wrapper, component and delivery evidence retained there; paired JSON indexes the evidence.

## Component/servicing review

Same-day [complete component review](2026-12-05-ollama-components.md) remains the baseline: all four
ML/tool/model/AMD lock hashes match, no dependency/binary/model addition. Public GitHub latest
release still Ollama v0.40.21 (published 2026-12-04). Fresh OSV query for that exact Go-module
version returns the same nine IDs, with no additions: GO-2025-3557/3558/3559/3582/3689/3695/3824/
4251 and GO-2026-5750. Prior per-finding applicability and unauthenticated-server/third-party
boundaries remain. No automatic external-service update or coordinated ML pin change.

Reviewed pinned vendor server/routes.go and server/prompt.go to distinguish request rejection,
disabled truncation and generation completion. They support diagnostic hypotheses, not a claim
about the missing owner error. Primary sources:
[stable release](https://github.com/ollama/ollama/releases/tag/v0.40.21),
[native route](https://github.com/ollama/ollama/blob/v0.40.21/server/routes.go),
[prompt preparation](https://github.com/ollama/ollama/blob/v0.40.21/server/prompt.go),
[OSV API](https://google.github.io/osv.dev/api/).

## Resume

Review only the returned synthetic diagnostic metadata. Determine whether concise faithful
instructions improve typo repair, and whether longer input fails at HTTP, completion or schema
validation. Then implement the smallest evidence-supported Ollama fix, bind any wire/prompt
change into provenance/resume identity, test and build a unique next candidate (0.29.3 if still
unused). Include the already tested list/batch fixes in that candidate. Do not silently enlarge
context/VRAM requirements, permit source truncation, force linguistic edits, weaken fidelity
validation, reuse/overwrite old candidate bytes or repeat unrelated owner campaigns.

Public 0.28.2, approved reports/policies, website copy and old deliveries remain unchanged.
No new installer, app Release/tag, publisher/Pages run or paid service. Advanced prompt editing/
profile/export/reset and the remaining post-release roadmap stay pending; no subagents.
