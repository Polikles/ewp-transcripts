# E05 required block-map trial — 2026-12-05

## Owner evidence and scope

Owner0.29.3 SelfTest and -CorrectionOnly PASS. Received one-JSON metadata archive SHA256
`a62741fb1de91187744c91ee2c169be456d315529cf72dad82a3601afec1fc85` confirms installed0.29.3,
server0.40.21, known typo repair, digest/source preservation and once-consent. User NO_CLOUD
setting is configured; this is not process/network proof. Retain the successful short-model
test, earlier translation/ASR/privacy/filter/maintenance qualification and the previous candidate.

Both full-recording correction attempts still fail INVALID_CORRECTION_RESPONSE because the
returned speaker-block count differs. Owner supplied two canonical files for diagnosis.
They validate structurally:2125/1983words, two speakers each, up to6contiguous turns in one
200word request. Repeated speaker IDs occur across distinct turns. No raw model response is
available; do not claim whether it merged turns, included context or made another count error.
Filename/hashes/private replay details stay outside Git. No transcript/answer text is logged
or sent to an external analysis service. No supplied canonical is bundled in a probe or CI.

The legacy shared response schema allowed arbitrary-length arrays and repeated speaker IDs.
It checked shape only after generation; it did not constrain each separate turn. The failing
response was correctly rejected. A short single-turn PASS did not qualify the multi-turn path.

## Unreleased protocol fix

Ollama-only contract `owned-block-map-v1` adds a generated ID to each editable turn. The native
schema requires one `corrected_blocks` object with every ID present exactly once and no extra
keys. The same schema is included in the input to ground both JSON-schema and JSON-text modes.
Each value is nonempty text. Speaker ownership stays local: map each returned ID back to its
original source turn, then pass reconstructed blocks through the existing strict faithful,
drift, numeric, speaker and parent validators. Returned object order may vary; ID bindings cannot.
Missing/extra/duplicate keys, wrong shape/types and malformed JSON fail closed with only fixed
reason/count diagnostics. There is no source-fill repair, dropped-turn acceptance, guessed
speaker reassignment or cloud fallback. Translation/LM Studio/OpenRouter remain unchanged.

Faithful lexical instructions retain the0.29.3 constraints; output instructions now describe
the required keyed map. New contract/system SHA invalidates the old correction resume identity.
The200word parts, context compaction, bounded context/truncation subdivision, timeout/16calls
per attempt, atomic parent validation and immutable earlier revisions remain unchanged.

Trade-off: explicit IDs and a grounded schema add input tokens, especially for dense turn
changes. Existing smaller-part fallback contains that overhead; num_ctx8192/num_predict4096 and
VRAM settings are unchanged. Strict structural success still does not guarantee linguistic
fidelity or overall model/server privacy. Manual review remains mandatory.

Primary design reference: [Ollama structured outputs](https://docs.ollama.com/capabilities/structured-outputs)
documents native `format` schemas, required object properties and schema grounding in the prompt.
No vendor SDK/runtime/model dependency is introduced. Latest external service/advisory baseline
is retained from the same-day component review; refresh before final delivery.

## Model-free checks

- Regression cases exercise five/six distinct turns of two repeated speakers, both output modes,
  exact required IDs, reversed object order, merged-by-speaker rejection, missing/extra/duplicate
  keys, empty/nonstring values, content-free diagnostics and resume-identity changes.
- Both supplied full canonical files were replayed in memory with a local echo transport:
  all2125/1983words preserved, twelve/ten validated subresponses, original checksums unchanged.
  No model/network/output/resume write; consent not persisted. This qualifies local mapping and
  assembly only, not the real model. Content-free private replay receipt stays outside Git.
- v3 helper unit checks validate four synthetic cases, projection/privacy, module SHA guard,
  process-local alias restoration, bad map/error projection and a complete synthetic entrypoint.
- Complete wrapper+helper+HTTP fixture execution PASS on Linux PowerShell7.6.10; one JSON ZIP,
  four validated cases and restored original module alias. Windows wrapper reuses the previously
  qualified inventory guards; v3 adds Python -B and progress labels. Its positive native-process
  test verifies disabled bytecode writes. Windows20case qualification COMPLETE: run47561026226/job145802089628,
  Windows PowerShell5.1.26100.33822/Python3.12.10,20PASS in10.64s.
- Local full gate **1598PASS/31SKIP/2known fork warnings**, Ruff/format/mypy clean;
  integration **20PASS/4deselected**. Record the actual Windows CI result before delivery.

## Owner trial before the next installer

Deliver a small v3 source-only kit for installed0.29.3 and the existing qwen3:8b. After closing
EwP, the wrapper runs a separate isolated Python process with bytecode writes disabled. The
helper verifies the supplied source-module SHA against the manifest and temporarily overrides
only that process's adapter alias. No installed source/configuration/workspace/cache is replaced.
No app update, model install/pull, privileged operation or user-media read.

Four synthetic cases: the known PL typo,5turns,6turns and600words/50turns. Only counts, key-set
matches, validated replies, fixed error codes and the known typo outcome are exported. No prompt,
answer/reasoning, path, model name or secret. Existing separately operated Ollama can still log
its requests/retain VRAM; source-only testing is not a whole-egress/privacy verdict.

NEXT OWNER after qualified ZIP: SelfTest then InstallRoot with app closed/server running, return
only the one-JSON metadata ZIP. No repeated original short-only test, reinstallation or unrelated
ASR/translation/filter/uninstall campaign. NEXT AGENT after real-model PASS: integrate/qualify
unique0.29.4 installer including this same protocol, then the two real-source GUI attempts.
If the map trial fails, inspect safe counts/reasons before another installer or private-log request.

Source remains Unreleased, application identity0.29.3. Source-stage CI skips do not qualify an app
build: full Windows/native/crypto checks remain required before any next installer. A separate
short public standard Windows script-only job qualifies the probe, with no EXE/model/publication.
All prior candidate bytes/pins/report/policy/public0.28.2/site remain unchanged. No Release/tag/
Pages authorization; advanced prompt editing/export/profile/reset remains later. No subagents.

## Qualified source-only owner kit

Source `fac9f9055090140484dc45d93da2cb837228ec1b`; [Windows script run](https://github.com/Polikles/ewp-transcripts/actions/runs/47561026226)
SUCCESS, standard public/read-only/no EXE/model/artifact upload. Twenty cases include a real
isolated v3 Python child with bytecode writes disabled and the preserved inventory guards.

ZIP `deliveries/ewp-ollama-correction-diagnostic-v3/EwP-Ollama-correction-diagnostic-v3.zip`,
24109B, SHA256`ee1156501a5e8895c23ae8a7b8d37f2754f565c7a39ede3b802abc7bcd821257`.
Seven members: wrapper, helper, reviewed correction-module source, PL instruction, unchanged
project LICENSE, manifest and checksums. Every source member matches its exact Git blob;
CRC/hash/readback PASS. Receipt/CI/whole-helper fixture proof retained alongside the ZIP.
No owner canonical/transcript is in the kit or public evidence. Private input hash/replay
receipt stays outside Git under private benchmark/ollama-block-map-v3.

NEXT OWNER: use installed0.29.3, extract full v3 kit separately, close EwP, leave local Ollama
running/cloud-disabled, execute SelfTest then InstallRoot; return only metadata ZIP. Four
synthetic cases must validate and the known typo must be repaired for overall PASS. This is
not a real-transcript quality or whole-network verdict. The next installer0.29.4 remains
pending this model trial and its own full distribution/native/crypto qualification.
