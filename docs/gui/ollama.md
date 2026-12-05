# Ollama: install, run and use local text models

Ollama is a separate application for running language models. EwP 0.29 and later can use it
for optional transcript correction and translation. Speech recognition still uses the ASR
engine selected in EwP. You can also use Ollama independently as a chat application or from
a terminal. Installing EwP does not install Ollama or download its language models.

## First installation on Windows

1. Download the installer from [Ollama for Windows](https://ollama.com/download/windows).
   Use the stable version. The integration was developed against the native API of 0.40.21.
2. Before supplying any text, disable Ollama cloud features. In PowerShell on the Windows computer running Ollama (not Bash or a separate VM), set the user
   environment variable and the current terminal variable:

```powershell
[Environment]::SetEnvironmentVariable("OLLAMA_NO_CLOUD", "1", "User")
$env:OLLAMA_NO_CLOUD = "1"
```

3. Run the downloaded installer. Open Ollama from Start. If it was already running when you
   changed the variable, quit its tray application and start it again. A local model does
   not require an Ollama account or an OpenRouter key.
4. Open a new PowerShell window and check the installation:

```powershell
ollama --version
Invoke-RestMethod -Uri http://127.0.0.1:11434/api/version
```

If the API is unavailable, start Ollama. With the standalone CLI, `ollama serve` runs the
server in the current terminal. An address-in-use error normally means another instance is
already running; do not start a second server on another port just to bypass that message.
See the official [Windows instructions](https://docs.ollama.com/windows) and
[local configuration FAQ](https://docs.ollama.com/faq).

## Download a model and try it outside EwP

For a first functional test, use the local tag `qwen3:8b`. It is an example, not a guarantee
of faithful correction or translation quality. Check its current size and licence in the
[model library](https://ollama.com/library/qwen3:8b). Downloading requires internet access
and extra disk space; model/context memory is separate from the ASR requirements.

```powershell
ollama pull qwen3:8b
ollama list
ollama run qwen3:8b "Reply with one short sentence about testing a local application."
```

Wait for the download to finish. Do not select a `:cloud` tag or a remote-model alias for
this integration. `ollama run qwen3:8b` without a question starts interactive chat; `/bye`
leaves the conversation. Ollama can fetch a missing model when you request it through its
own CLI. After a one-shot question the terminal returns directly to PowerShell; do not enter
`/bye` there. EwP never performs a pull or silently switches to another model.

Useful standalone commands:

```powershell
ollama ps
ollama stop qwen3:8b
```

`ps` shows loaded models; `stop` unloads a model from memory without deleting the download.
`ollama rm qwen3:8b` deletes that downloaded model, so use it only deliberately.
See the [Ollama CLI reference](https://docs.ollama.com/cli).

To put models on another drive, set the user variable `OLLAMA_MODELS` to a writable folder
before downloading, then restart Ollama. This storage is independent of EwP's ASR model
folder and is not removed by EwP's uninstaller.

## Connect EwP

1. Open optional correction or translation and expand **Provider settings**.
2. Select **Ollama (local)**. Keep the default server address `http://127.0.0.1:11434` for
   a server on the same computer. No API key is needed.
3. Selecting the local provider automatically refreshes its model list. If no valid model is
   selected, the first alphabetical entry is selected. **Refresh model list** repeats discovery
   while preserving a valid choice. Select the intended tag, then **Check connection**.
   These actions read metadata; they do not send a transcript, generate text or pull a model.
4. Choose the source recording, read and tick the API disclosure, then generate the candidate.
   EwP sends transcript text and selected dictionary/context data, never source audio in this stage.
5. Review the result in [source review](source-review.md) or
   [translation review](translation-review.md). A successful response is not manual verification.

The model must support text generation. JSON schema is the default output mode. A model that
cannot follow the requested format may fail validation; there is no automatic cloud fallback.
Saved work keeps the provider, endpoint and model, while transfer confirmations are reset.
Model changes during an operation stop it. A changed advertised model digest also changes
the operation's resume identity; do not mix old resumable state with updated weights.

## Use the installed EwP CLI

From the EwP installation folder, substitute your canonical result filename:

```powershell
.\transcriber.ps1 revise correct .\episode_results.json --provider ollama --model qwen3:8b --consent once --output-dir .\correction-candidates --resume-dir .\correction-state
.\transcriber.ps1 translate automate .\episode_results.json --target-language en --provider ollama --model qwen3:8b --consent once --output-dir .\translation-candidates --resume-dir .\translation-state
```

The translation direction must differ from the source language. Use `--endpoint` only to
override the default address. These commands create non-final candidates and do not replace
manual review. Ubuntu uses `./transcriber` with the same arguments; source checkouts can use
`uv run --locked transcriber`. See [CLI instructions](cli.md).

## Memory, first-load delays and errors

- The first request may need time to load the model. Try the short standalone question first.
- Ollama may keep models in memory after a response. Local ASR shares that memory; unload
  unused models with `ollama stop` before ASR if necessary. EwP does not terminate your server.
- If no models appear, finish `ollama pull`, check `ollama list` and reload the list in EwP.
- If connection succeeds but generation fails, check model support, available memory and the
  diagnostic code. An incomplete/invalid response is not accepted as a finished candidate.
- EwP refuses silent prompt truncation and does not request tools or web search. Very large
  inputs can therefore produce an error rather than a response based on omitted source text.
- Update Ollama independently and recheck compatibility. Its own updater, model downloads,
  logs and other clients remain under your control.

## Ubuntu and WSL

Install and run Ollama using the official [Linux instructions](https://docs.ollama.com/linux).
Use the same `ollama pull`, `list`, `run`, `ps` and `stop` commands. Set `OLLAMA_NO_CLOUD=1`
in the environment of the server service, not just the EwP client terminal, and restart it.
The [FAQ](https://docs.ollama.com/faq) describes service environment overrides.

For the simplest WSL setup, run EwP and Ollama inside the same WSL environment. Windows/WSL
localhost forwarding depends on networking configuration; do not expose Ollama publicly to
work around an unreachable address. A non-loopback server requires deliberate opt-in and
trusted transport; a server without authentication should not be exposed to a LAN or internet.

## Privacy boundary

A loopback API is a separate process, not in-process offline execution. Ollama can otherwise
route requests from a local server to cloud models. This adapter checks advertised model
metadata before each text request and rejects known remote models; the local-only setting
provides a separate server-side control. Neither is a guarantee about unknown third-party
code, dishonest metadata, server logs, updates or all network traffic. Do not share server
logs without reviewing them for private text. See [Ollama local-only configuration](https://docs.ollama.com/faq)
and the [native API reference](https://docs.ollama.com/api/chat).

## A correction with no changes

The default prompt allows only minimal, high-confidence recognition or spelling repairs. It preserves the speaker’s grammar and style, and asks the model to keep uncertain text unchanged. A candidate may therefore contain zero edits and warnings. This does not certify the text as correct; manual review is still required.
