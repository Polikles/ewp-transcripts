# Ollama: install, run and use local text models

Ollama is a separate application for running language models. EwP 0.29 and later can use it
for optional transcript correction and translation. Speech recognition still uses the ASR
engine selected in EwP. You can also use Ollama independently as a chat application or from
a terminal. Installing EwP does not install Ollama or download its language models.

## First installation on Windows

Run these commands in **PowerShell on the Windows computer where Ollama will run**.
The [official download page](https://ollama.com/download/windows) provides terminal installation:

```powershell
irm https://ollama.com/install.ps1 | iex
```

A [manual Windows installer](https://ollama.com/download/windows) is also available.
Use the stable version; the integration was developed against the native API of 0.40.21.
A local model needs no Ollama account or OpenRouter key.

### Disable cloud features before supplying text

Choose either method:

- **Ollama settings:** right-click its Windows tray icon, open **Settings → Cloud** and turn
  off cloud features.
- **PowerShell:** set the user variable and the current terminal variable:

```powershell
[Environment]::SetEnvironmentVariable("OLLAMA_NO_CLOUD", "1", "User")
$env:OLLAMA_NO_CLOUD = "1"
```

You can set these variables before running the terminal installer. If Ollama is already
running, quit it from its tray icon and start it again from Start after changing the setting.
The vendor also documents `disable_ollama_cloud: true` in its server configuration.
See [local-only configuration](https://docs.ollama.com/faq#how-do-i-disable-ollamas-cloud-features).
This setting disables supported cloud features, not every update/download or unknown network path.

Open a new PowerShell window and check the installation:

```powershell
ollama --version
Invoke-RestMethod -Uri http://127.0.0.1:11434/api/version
```

If the API is unavailable, start Ollama. With the standalone CLI, `ollama serve` runs the
server in the current terminal. An address-in-use error normally means another instance is
already running. See the [Windows instructions](https://docs.ollama.com/windows).

On Windows, **Start Ollama** starts the installed command-line server in the background
at the default local address and refreshes the model list when ready. It checks the standard
per-user or Program Files installation folder; for a custom installation, start Ollama manually.
This explicit action needs no administrator rights, sets cloud features off for the new process
and binds it to loopback. It does not install Ollama, download/load a model, or alter a running
server. In the native Windows window, a server started by EwP closes with EwP. A server that was
already running independently remains running. The CLI server has no tray icon; tray controls
belong to Ollama's desktop application. In browser mode, closing the browser tab does not stop
the server. If needed, stop a background CLI server through its `ollama.exe` process in Task Manager.
Starting the server only reads model metadata; the text model is requested when you generate text.
A rise in RAM or VRAM alone does not establish that the model has been loaded.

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
   For a server on this computer, opening **Provider settings** after restarting EwP also
   refreshes the list, preserving a valid saved model.
4. Choose the source recording, read and tick the API disclosure, then generate the candidate.
   EwP sends transcript text and selected dictionary/context data, never source audio in this stage.
5. Review the result in [source review](source-review.md) or
   [translation review](translation-review.md). A successful response is not manual verification.

The model must support text generation. JSON schema is the default output mode. A model that
cannot follow the requested format may fail validation; there is no automatic cloud fallback.
Long correction requests are divided into smaller parts, with speaker-labelled read-only
context. If the server rejects an oversized request or cuts off a response, EwP tries smaller
parts within bounded time/request limits. Source text is never silently discarded. A failed
attempt does not produce a successful empty correction. Shorter requests can increase the
number of local model calls; context/VRAM settings are not automatically increased.
Saved work keeps the provider, endpoint and model, while transfer confirmations are reset.
Model changes during an operation stop it. A changed advertised model digest also changes
the operation's resume identity; do not mix old resumable state with updated weights.

Numbers written as digits must retain their exact notation, including decimal separators.
This safeguard applies to Ollama, LM Studio and cloud correction. A model that changes a number
has its response rejected. Ollama can retry a smaller span within the existing time/call limit;
if it still changes the number, use another model or correct that text manually. EwP does not
silently replace the model's answer with an unchanged source or accept a changed value.
Failed numeric replies are not saved as reusable Ollama correction responses.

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

## Saved correction replies and a fresh attempt

EwP can resume a correction from validated saved replies without calling the model again. The result shows the number of new validated API responses and identifies saved-only results. To ask Ollama again, tick **Start a new correction attempt without saved model responses** before generating. This keeps previous results and selects a separate attempt; retrying after interruption resumes that attempt unless you request another fresh one. The option resets after use and is not saved with your profile. More API responses do not guarantee more edits or better quality.

GPU memory shown for the whole adapter can include other applications or a still-resident Ollama model. Before comparing ASR-only memory usage, inspect `ollama ps` and stop an unused model with `ollama stop <model>`; stopping a model does not uninstall it.
