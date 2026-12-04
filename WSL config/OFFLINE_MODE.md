# Local cache-only operation

The packaged configuration defaults to `offline = true`, uses exact local snapshots and rejects
known missing resources instead of downloading them during transcription. Prepare models and
language data explicitly with [model setup](MODEL_SETUP.md).

Known supported telemetry opt-outs and cache-only adapters reduce external connections. They
do not guarantee that all native dependencies, helpers or OS services remain offline. See
[offline readiness and limits](../docs/security/LOCAL_OFFLINE_READINESS.md).

## Verify readiness

```bash
cd "$HOME/transkrypcje/ewp-transcripts"
export NLTK_DATA="$HOME/nltk_data"
unset HF_TOKEN
uv run --locked transcriber doctor
```

Optional explicit library guards for a local processing session:

```bash
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
```

Use inspect/dry-run/transcribe normally. A missing pinned snapshot should produce setup guidance.
Do not clear Hugging Face or language-data caches while work is active. These environment guards
are not an OS firewall and do not disable cloud operations that you separately authorize.
