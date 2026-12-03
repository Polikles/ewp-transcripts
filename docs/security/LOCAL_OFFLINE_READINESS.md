# Local processing: explicit preparation and offline readiness

Current review status, 2026-12-03: known controls below are implemented and selected Windows model/
maintenance checks pass. **Fully offline operation cannot be guaranteed.** We have taken steps to
limit dependencies' external connections, but native runtime/helpers/OS services are separate.
The owner accepted this limitation; a complete disconnected app workflow remains unperformed,
not a PASS or a renewed immediate test gate. See the self-contained
[EN review](2026-12-03-security-privacy-review-EN-v20.md) and
[PL review](2026-12-03-security-privacy-review-PL-v20.md).


Status: internal test candidate0.26.3, 2026-11-28; Windows/GPU acceptance pending. This behavior
is not in the immutable0.26.2 installer.

Local transcription is intended to work without external connectivity once its selected models,
language data and native dependencies have been prepared. A missing resource is an explicit repair
condition; the queue is not permission to fetch model files. Cloud ASR/correction/translation remain
separate, consented online operations. These controls do not prevent the user from choosing them.

## Installation and maintenance

Managed local installation, update, repair and model maintenance perform this sequence:

1. Install the locked runtime and verified media dependencies.
2. Explicitly prepare missing selected, pinned model snapshots. Gated downloads still require
   accepted terms and a transient Hugging Face token. Preserved snapshots do not require that token.
3. Prepare/check NLTK `punkt_tab` for English and Polish in an isolated child with a neutral CWD.
   Already-present data is reused without an index request. If missing, the explicit setup process
   downloads it and verifies both resource directories afterward.
4. Run ordinary diagnostics plus `doctor --test-local-workflow`. The installer shows a separate
   offline-test stage and item count. Existing Windows preliminary checks defer model tests until
   after preparation, avoiding a fresh-install failure caused by not-yet-installed tokenizer data.
5. Fail local setup if an executed model smoke test fails. The diagnostic report explains the
   repair/retest action; an untested absent model is not marked ready. Missing unselected models
   remain warnings under the existing maintenance contract. Cloud-only setup skips model execution.

WhisperX 3.8.6 supplies its default pyannote VAD checkpoint in its installed wheel. The supported
workflow does not need an extra unversioned VAD download. ASR and PL/EN alignment use configured
local snapshots; Community-1 resolves its local snapshot components. A missing nested component
must fail under the offline check, not silently repair itself during a recording.

## Explicit test and repair

From a source checkout with the runtime already installed:

```sh
uv run --locked --no-sync transcriber doctor --test-local-workflow --json-output
```

For a managed installation, use its active release's application Python rather than another system
environment: `python -m ewp_transcripts doctor --test-local-workflow --json-output` from that
release's `app` directory. Use `--config PATH` for explicit custom model paths, as with normal doctor.

The test is repeatable and available without downloading anything. An explicit online preparation
followed by the test is also available in the cross-platform setup helper:

```sh
uv run --locked --no-sync python scripts/setup-models.py --yes --test-workflow
```

Without `--yes`, that helper asks before model/language downloads. The flag is permission for those
downloads, not for sending recordings. `--model` limits model preparation; the test checks installed
models. Optional missing models stay untested. Public-only preparation deliberately leaves gated
diarization unavailable; ordinary doctor's required-model checks can therefore return exit code 3.
The WSL full-model setup script and standalone Windows local setup/repair also invoke the offline
test. Windows `-CloudOnly` skips it. `-DeferModelChecks` is the managed installer's internal ordering
switch: its outer manager performs the full test after model preparation.

Use the existing installer repair/model actions for missing snapshots or runtime failures. For a
source installation, follow `WSL config/MODEL_SETUP.md` and the native repair instructions. Complete
preparation while online, rerun the offline test, then retry the queue. There is no queue-time fallback
to downloads or to a weaker telemetry policy.

## What is exercised

Each available configured/optional ASR model, PL and EN alignment, and diarization runs sequentially
in a fresh process, freeing resources between stages. The test creates five seconds of 16 kHz mono
PCM silence and uses the fixed text `Test.` for alignment. No user media, transcript, outputs or
application credential store is used. Model configuration is sent through private stdin; secret-like
environment variables are omitted. Third-party stdout/stderr is discarded rather than copied into
setup reports; reports retain fixed stage/status/repair messages. This limits detail disclosure at
the cost of requiring the existing dependency diagnostics to investigate a model-stage failure.

The worker limit is 600 seconds per model. Generated audio uses owner-marked work directories within
the parent's temporary directory; normal completion/failure cleans them, and the parent cleans its
directory after a timeout. AMD ASR exercises the production HIP worker implementation directly in
its already-isolated test process, avoiding a second long-running inference child.

Silence can exercise initialization/VAD and alignment inference but cannot establish recognition
accuracy, guarantee the speech decoder/embedding path ran, or test long-recording VRAM use. Absent
models are explicitly untested. A successful synthetic run is not a substitute for the existing
authorized real-speech GPU regression or workstation egress check.

## Network and telemetry boundaries

Local engine initialization enforces `HF_HUB_OFFLINE=1` and `TRANSFORMERS_OFFLINE=1`, including
relevant already-imported cached flags, alongside the project's default-off telemetry controls.
Explicit online preparation runs separately. Missing English/Polish tokenizer data is rejected
before WhisperX's observed NLTK download fallback can execute.

Diagnostic workers additionally reject Python socket connection, DNS and datagram-send audit events,
before ML imports. This hook stays out of the GUI/server process, so it does not disable loopback UI
traffic or cloud functions. It also applies to the diagnostic AMD worker. These are supported
cache-only controls and a Python-level test boundary, **not an OS firewall**: native code, subprocesses,
unknown telemetry implementations, already-compromised dependencies or future library changes are
not universally constrained or certified by them. A full disconnected workstation scenario remains
unperformed and deferred by the owner; selected bounded egress observations do not establish
comprehensive isolation. Third-party code remains a security boundary.

NLTK language data uses upstream's explicit downloader and data index, not an immutable project
snapshot with a project-maintained content manifest. This is a supply-chain tradeoff, retained to
preserve supported preparation; its network access is confined to explicit setup. Model revisions
and the locked Python/native package controls remain separate integrity mechanisms.

## Compatibility decision

The current stable WhisperX requires Torch/TorchAudio 2.8.x, TorchVision 0.23.x, TorchCodec
0.6–0.7 and Hub <1.0. The latest Transformers family requires a newer Hub; newer TorchCodec families
target newer Torch ABIs. Therefore neither a Torch-only nor a blanket latest-version replacement is
a compatible security patch. The entire supported-platform dependency graph was resolved; selected
advisory-affected support libraries were updated without changing that ML family or model revisions.
Declared compatibility, installed-environment checks, real CPU imports/native decoding and application
tests are separate evidence from pending Windows/GPU inference qualification. The versioned review
records exact versions, advisory comparisons, remaining checkpoint-loading exposure and tradeoffs.

Sources: [WhisperX metadata](https://github.com/m-bain/whisperX/blob/v3.8.6/pyproject.toml),
[TorchCodec compatibility](https://github.com/meta-pytorch/torchcodec#installing-torchcodec),
[supported Hub offline controls](https://huggingface.co/docs/huggingface_hub/package_reference/environment_variables),
[NLTK data preparation](https://www.nltk.org/data.html).

## Installation-time tradeoff

Explicit language/tokenizer preparation and sequential synthetic model smoke tests lengthen local
installation/maintenance, but increase the chance that normal processing works fully offline.
This cost is accepted to move known downloads into explicit setup rather than queue execution.
The smoke test does not exercise every speech-dependent/native branch or guarantee vendor behavior;
actual offline speech processing remains a separate workstation test. Missing resources fail with
repair guidance instead of silently granting download permission during transcription.
