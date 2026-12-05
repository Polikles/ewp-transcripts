# E05 owner feedback and0.29.1 fixes — 2026-12-05

Owner0.29.0 installed Ollama0.40.21/qwen3:8b and completed standalone GPU generation.
Returned metadata: unavailable PASS, local model metadata PASS, workflow FAIL with
RemoteException at wrapper line131 (native stderr capture). CLI code always emits the
non-final warning to stderr; ErrorActionPreference Stop turned it into a terminating error.
Capture that stream privately with Continue, restore preference, and retain actual exit-code
failure. Add actual Windows stderr-success regression. No privacy/faithfulness guard removed.

The PL consent catalog used keys with leading spaces, whereas lookup trims source strings.
Trim both correction/translation keys and assert visible PL consent in the browser. Shared
local list UI supports LM Studio/Ollama, metadata discovery on explicit provider selection,
first alphabetical selection, preserving valid choices on refresh, inert untranslated IDs,
layout spacing and fresh consent. Programmatic restore uses a scoped counter and performs
no metadata/generation, preserving stored provider/model/address. Remote discovery remains
explicit; automatic discovery is loopback-only. Existing bounded GET transport is reused.

A successful unchanged candidate is not enough to establish a failure or quality. Current
faithful prompt requires preserving uncertain words/style/grammar. New real-loopback unit
check replaces a synthetic spelling error, verifies one changed token in the actual revision
and unchanged canonical source. GUI/docs clearly explain unchanged output; no invented
confidence warning, forced edits, automatic prompt tuning or claim about the owner's audio.
Advanced show-settings/custom prompt/profile/export/reset capability is TODO only.

Source qualification:1518PASS/28SKIP/2known fork warnings, Ruff/format/mypy clean;
integration20PASS/4deselected. Browser12 synthetic scenarios PASS: EN/light and PL/dark,
full/half width, both forms, automatic alphabetic choice, refresh preservation, spacing,
PL disclosures, LM Studio discovery/local label, old defaults and actual workspace reload.
No JS errors/external PAGE requests. Catalog responses synthetic; real metadata HTTP/CSRF
and nonzero correction path tested separately. Windows7-case wrapper/native/artifact/crypto
qualification PENDING. New candidate0.29.1, original0.29.0/public0.28.2 remain immutable.

Same E05 component review2026-12-05 applies; no new dependencies or changed ML/runtime/model
pins. Primary Windows/CLI/FAQ instructions rechecked2026-12-05; owner confirms the reviewed
server version. Owner has now executed the user/current Windows environment settings for
OLLAMA_NO_CLOUD; actual server restart/egress is not asserted. Approved policy/report/site
remain unchanged. Product guides clarify Windows versus Bash and one-shot versus /bye chat.

## Qualified0.29.1 and focused handoff

Sourcefe1173a3e43e775e404712aeeb5092961f7a3601, run47527057226: all4jobs SUCCESS.
Windows5.1 SelfTest+7cases PASS, including successful stderr; wizard52checks/filesystem19/
desktop6phases/AMD import PASS. Nine final subjects independently verified with official
SHA-checked gh2.106.1 against exact source/main/workflow/hosted-runner constraints.512Git
source/control blobs and8upstream license files match. README exact EN-then-PL template,
guides match packaged help, model/runtime pins unchanged. No real model-quality claim.

EXE142467406B/SHA256f73dc40bf588a0e762f38523170cff3eb14129e6b0b9ce2e55fef265cd2df1be.
Owner kit `deliveries/ewp-ollama-0.29.1/EwP-Ollama-0.29.1.zip`,136398996B,
SHA256633b5fc424446df9bfe3ae11f5d03714b0053986412076d13849bca805fbf5dd.
Eleven exact members/CRC/hash checks PASS. Focused TEST-PL reuses existing Ollama/qwen;
no reinstall/pull/ASR/filter/uninstall repeat. Next owner closes GUI for CLI SelfTest/metadata/
workflow, checks automatic local model selection/refresh/PL consent/unchanged-result status,
then actual GUI correction+translation/review and persistence. ONLY metadataZIP+PASS/FAIL to
incoming/0.29.1-ollama. Owner has set NO_CLOUD; actual restart/egress remains unasserted.

Original0.29.0 artifacts/deliveries and public0.28.2/site/release metadata/report/policy
unchanged. No public release/tag/Pages authorization. Runtime/model/library pins unchanged.
Durable candidate/proofs/methods retained under deliveries/ewp-ollama-candidate-0.29.1-fe1173a.
Synthetic server stopped; disposable profile/tool/browser directory cleaned after handoff.
