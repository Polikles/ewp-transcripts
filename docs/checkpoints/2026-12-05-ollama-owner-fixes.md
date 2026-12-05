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
