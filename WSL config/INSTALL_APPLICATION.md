# Install from a source checkout

For the current guided setup and normal updates, use [Installation and updates](../docs/gui/installation.md) ([PL](../docs/gui/pl/installation.md)). The manual locked-environment equivalent below remains available.

This procedure creates a source checkout synchronized from the committed
`uv.lock`. Installation does not download transcription models.

## 1. Clone into the Linux filesystem

```bash
mkdir -p "$HOME/transkrypcje"
cd "$HOME/transkrypcje"
git clone https://github.com/Polikles/ewp-transcripts.git ewp-transcripts
cd ewp-transcripts
```

Use a reviewed release tag for a fixed published version, or main for current development.
Published installer packages are available separately in GitHub Releases.

## 2. Install the locked environment

```bash
uv sync --locked
uv pip check
uv run --locked transcriber --version
uv run --locked transcriber --help
```

The printed version must match the selected source/tag. Help lists `gui`, `doctor`, `inspect`, `dry-run`,
`transcribe`, `export`, `revise`, `translate`, `dictionary`, `benchmark`, and `clean`.

## 3. Check the machine before model setup

```bash
test -z "${HF_TOKEN:-}" && echo "HF_TOKEN: absent"
uv run --locked transcriber doctor
```

On a fresh machine, `doctor` should pass Python, WSL, Ubuntu, FFmpeg, GPU, and CUDA but
exit with code 3 because pinned model snapshots are not present. Continue with
[`MODEL_SETUP.md`](MODEL_SETUP.md); transcription never downloads a missing model.

## 4. Update an existing checkout

```bash
cd "$HOME/transkrypcje/ewp-transcripts"
git pull --ff-only
uv sync --locked
uv pip check
```

Review `CHANGELOG.md` before using a newer commit on irreplaceable archive material.
