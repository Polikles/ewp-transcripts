# E05 owner-model diagnosis and correction fix — 2026-12-05

## Real model evidence

Received `EwP-Ollama-correction-diagnostic-20261205-181326-817-2cf1d8b8.zip`, SHA256
`09f6a6c19b52ea2a610517df7bedab22605478a62dd178863834531e2e656b0d`. Exact one JSON,
CRC/64 KiB bound PASS. Installed0.29.2/external Ollama0.40.21, probe2. No transcript or
raw model response requested/read. Windows inventory/SelfTest fix is confirmed by owner.

| Synthetic case | Result | HTTP | Input/output tokens | Typo repaired | Time |
| --- | --- | --- | --- | --- | --- |
| clean PL | valid/0edits | 200 | 508/66 | n/a | 3313ms |
| PL typo/current | valid/0edits | 200 | 511/69 | no | 703ms |
| PL typo/concise | valid/1edit | 200 | 254/70 | yes | 812ms |
| EN typo/current | valid/0edits | 200 | 494/52 | no | 563ms |
| 600words/160context/50blocks/current | rejected | 400 | unavailable | n/a | 63ms |
| same/concise | rejected | 400 | unavailable | n/a | 109ms |

Both long cases identify context-limit errors; request sizes28177/26817B. The concise prompt
improves one Polish typo under this exact model/server. It does not prove broad correction
quality or English concise quality. The private two-episode failures had only generic codes;
this reproduces a compatible failure mechanism, not their previously unavailable raw errors.

## Implementation0.29.3

Use the exact owner-tested concise system instruction for Ollama correction only. Keep faithful
lexical repair, speakers, repetitions, grammar, punctuation and manual review; no forced edits.
LM Studio/OpenRouter defaults and translation remain unchanged. The shared serializer defaults
are preserved; optional Ollama arguments send read-only context as ordered speaker/text blocks
instead of repeated word IDs/index metadata. Every context word and speaker is retained.

Inside one logical correction call, source is partitioned into at most200word units. A fixed,
content-free HTTP400/413 context-limit classifier reads at most16KiB in memory, never logs the
vendor error body. Context rejection/incomplete output triggers recursive halving. Successful
subresponses are parsed with the existing faithful/speaker/drift validators, reassembled in
order, change offsets adjusted and the entire parent validated. No editable word is discarded;
an impossible single unit, invalid schema, exhausted16-call budget or timeout fails explicitly.
One timeout budget applies to the whole adapter attempt; existing bounded outer retry policy
still applies. No num_ctx8192/num_predict4096 increase, automatic cloud fallback or model pull.

Counters count validated native replies. Usage is summed only when all parts report it. New
system SHA/context contract/source-part/request-budget parameters bind prompt/provenance/resume
identity. Old responses/revisions stay immutable and are not reused under the changed identity.
Existing GUI-only fresh/saved selection and application-level consent remain in force.

Trade-offs: more local calls and repeated read-only context can add latency; this controls input
and output size without increasing VRAM or dropping source. Internal child replies are committed
to resume only after the parent validates; retrying an interrupted parent may repeat its child
calls. This retains the current logical-chunk cache/atomicity instead of adding a second cache
protocol. Third-party server/model behavior and quality remain vendor/operator boundaries.

Prior source fixes included in this candidate: automatic restored loopback model discovery on
settings-open; valid selection/consent retained; batch fresh flag forwarded; per-item technical
JSON survives queue refresh; safe provider failures retained. EN/PL guides/mirrors synchronized.

## Qualification and focused follow-up

Local gate1558PASS/49SKIP/2known fork warnings, Ruff/format/mypy clean; integration20PASS/4deselected.
Skipped count includes18unchanged standalone Windows-inventory tests previously qualified in
run47543950377 and10Windows owner wrapper modes, which are required in distribution CI.
New synthetic tests cover lossless200word splitting, context/truncation fallback, both response
modes, change offsets/speakers, limits/deadline, invalid output, bounded content-free error
projection and actual HTTP400→split→600word result. Real loopback CLI corrects the synthetic PL
fixture1substitution/8words, preserves source and once-consent. Browser16scenarios PASS, zero
JavaScript errors/external PAGE requests. These fixtures are not real model/GPU qualification.

Owner script now supports -CorrectionOnly with the same Polish typo. PASS requires its actual
repair, digest/source preservation and no persisted consent; unchanged output fails the check.
Ten Windows fixture modes include correction-only success and deliberate unchanged-typo FAIL.
Owner0.29.1 real CLI/GUI translation and earlier ASR/privacy/filter/maintenance PASS remain valid.
No broad campaign repeat. Next owner trial: update0.29.3, both restored model lists, targeted
correction-only script, then the two previous failing sources in a fresh GUI batch. Technical
counters/error codes and one metadata ZIP only; no private transcripts/provider bodies.

Distribution/native/crypto/archive qualification COMPLETE for source5f294c00dadcc0b67e5f483100c96b8eaaa72f02
in run47550481869. Exact results and bytes are below. No new public Release/tag/Pages authorization. Public0.28.2,
approved reports/policies, original licenses, old candidates and model/runtime pins untouched.

## Component servicing delta

Fresh public GitHub query still finds Ollama0.40.21 (published2026-12-04). Same-day complete
component/advisory assessment and nine OSV IDs remain applicable; no new library/runtime/model,
SDK, endpoint or privileged operation. All four lock hashes unchanged. The fix is an adapter
and serializer correction, not an unqualified ML-family upgrade. Existing separate-service,
unauthenticated-loopback, vendor logging/forwarding and trusted weight boundaries remain.

## Final candidate receipt

- [CI47550481869](https://github.com/Polikles/ewp-transcripts/actions/runs/47550481869): all four jobs SUCCESS.
  Windows wrapper SelfTest/10modes PASS14.63s; wizard52checks, filesystem19cases40.33s,
  native desktop six phases96.72s and experimental AMD library import42.81s PASS.
  No actual LLM/GPU inference or whole-egress qualification in CI.
- Independently compared514source/control Git blobs across Windows/Ubuntu and8upstream license
  files. README exact EN-then-PL/versioned template; guide mirrors/pins unchanged except reviewed
  user instructions. Eight native evidence JSON reports PASS. Nine final crypto subjects verified
  independently with official SHA-verified GitHub CLI2.106.1, empty config and no PAT.
- EXE142473550B, SHA256`2638aa41e159e7d3c60ddc3cd70cbeed549e71487aba62ea62138c481e1b0f12`.
- Owner ZIP `deliveries/ewp-ollama-0.29.3/EwP-Ollama-0.29.3.zip`,136408506B,
  SHA256`62685ee01c384eedfefea634da0d500c6464bb3c18b5d42d4e3ac96d407cfbe0`.
  Twelve exact EXE/script/two synthetic fixtures/TEST-PL/guides/README/manifest/provenance/checksum
  members; CRC/source/hash/readback PASS. TEST-PL is also next to the ZIP.
- Durable proof/methods under `deliveries/ewp-ollama-candidate-0.29.3-5f294c0`. Fresh OSV recheck
  still returns the same9IDs for0.40.21; full earlier applicability review retained.
- Actual owner model/list/two-source follow-up PENDING. No new public Release/tag/Pages.

Usage and new-response counters cover successful validated child replies; failed/incomplete
native responses are not counted as successful replies or complete token usage. Parent retries
remain bounded by the existing correction execution policy. The candidate does not promise
nonzero edits in an arbitrary real transcript or guaranteed vendor/privacy/offline behavior.
