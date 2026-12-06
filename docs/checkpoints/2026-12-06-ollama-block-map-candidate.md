# E05 block-map model PASS and application candidate — 2026-12-06

## Received model evidence

The v3 one-JSON archive passes CRC/member and metadata checks. Its correction-module SHA256
matches the source being integrated in candidate 0.29.4 exactly. Installed application 0.29.3,
external Ollama 0.40.21, contract `owned-block-map-v1`: all four cases VALIDATED. The eight-word
control repairs its known typo in one reply. The 200-word five/six-turn cases return all five/six
required IDs. The 600-word, 50-turn case returns three validated replies with 17/18/17 IDs;
all key sets match. Wall times approximately 3.2/5.6/5.5/21.1 seconds. These results qualify
synthetic real-model formatting, mapping and the control typo; not full-source quality or egress.
The paired evidence retains the received archive hash and exact content-free measurements.

The owner explicitly authorizes using the two supplied canonical JSON files in trials: their own
previously published podcast episodes and intended workflow. They remain outside Git and CI.
Existing in-memory full-source replay preserves all 2125/1983 words and speaker assignments;
no source files are modified. No local Ollama/GPU service is available on this VM, so actual
model correction of those two complete sources remains a focused owner Windows trial.

## Earlier LM Studio safeguards reviewed

Source history bf63578 removes duplicate editable-token serialization and binds the compact
speaker contract to resume identity; 4643ce5 guides plain-JSON output; 06493a0 binds operation
identity locally. Existing tests reject Markdown-wrapped JSON, unexpected fields, wrong speaker
ownership and excessive per-block drift. Ollama reuses source serialization and strict faithful
validation; the new required map adds unambiguous per-turn identity even when speakers repeat.
The shared LM Studio/OpenRouter defaults and translation contract remain unchanged.

Context and format are separate failure paths. The 200-word Ollama parts, compact read-only
context, bounded smaller-part retry, 16-call budget, shared deadline and complete-parent validation
remain. There is no context/VRAM increase, silent missing-block repair, source truncation or cloud
fallback. New contract/prompt provenance separates older saved replies without deleting them.
Strict success can still leave unchanged text; manual linguistic review remains necessary.

## Component delta and compatibility

Fresh 2026-12-06 exact-lock OSV query: 154 PyPI entries, no new IDs versus the Dec 5 review.
The external Ollama module query returns the same nine findings, with individual applicability
retained in [the component review](2026-12-05-ollama-components.md). Current external stable
[Ollama 0.40.21](https://github.com/ollama/ollama/releases/tag/v0.40.21) remains unchanged.
Current PyPI component versions, .NET SDK 10.0.404/runtime 10.0.15, WebView2 SDK 1.0.4370.26
and uv 0.13.13 also match that baseline. The shipped uv 0.13.10 maintenance deferral and its
assessment remain explicit there. Four runtime/model/toolchain/lock hashes are unchanged.
No SDK, model, runtime or Python dependency is added. No splitting of the coordinated ML family
is required by this protocol fix. Existing vendor/weights/server and unauthenticated loopback
service boundaries remain; supported cloud opt-out is not a complete network guarantee.

## Qualification and next action

Local gate: 1598 passed, 31 skipped, two pre-existing fork warnings; lint/format/mypy clean.
Integration: 20 passed, four deselected. Candidate identity is uniquely 0.29.4; source-only v3
PASS does not substitute for full application/native/attestation checks. Those checks and the
owner ZIP receipt must be recorded before delivery. No new public Release/tag/Pages action.
Public 0.28.2, approved reports/policies, prior deliveries and website copy remain unchanged.

After delivery: update to 0.29.4, confirm restored local model lists, fresh-correct the two full
canonical files in GUI, inspect faithful speaker/text preservation, then save/reopen. The focused
TEST-PL is included. Retain prior short-model/translation/ASR/filter/maintenance PASS; no repeated
installation/model-download or unrelated test campaign. Advanced editable prompts/profile/export/
reset and other roadmap items remain later. No subagents.
