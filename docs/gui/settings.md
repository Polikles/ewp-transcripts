# Settings & About

See [Back up and move your work](backups.md) for a complete backup and transfer procedure.


The locally saved profile is `profiles/<profile name>.json` beside the installation's `outputs` folder. Dictionaries have their separate `dictionaries` folder; saved work normally uses the output folder or its selected catalog, with initial recovery in `work-state`. These files survive result cleanup and normal application maintenance. Protected installations use per-user data folders. Export profile still downloads a portable copy to the location selected in your window/browser; it does not move your recordings or results.


## Interface scale

The bottom-right controls show the current interface scale. Click the percentage to reset to 100%;
use −/+ or Ctrl+−/Ctrl++ to adjust it, and Ctrl+0 to reset. The Windows window reports actual
WebView2 zoom, including Ctrl+mouse-wheel changes. In browser mode these controls scale the EwP
page; zoom selected in the browser's own menu is independent.

The zoom controls keep the same visible size while the rest of the interface is scaled.
When space is limited, stage buttons and review actions wrap onto additional rows.

At 175% or higher, recording panels and workflow steps scroll away with the page. Below 175%,
they follow the existing window layout. The zoom control remains fixed.

Use the numbered steps below with the matching GUI stage.

1. Preferences and profile: Keep ETA off or enable it after calibration. Save, load or transfer one user-profile JSON with preferences, workspaces and dictionaries.
2. Test local dependencies: Run the optional environment test to enable Doctor and repair controls.
3. Read doctor report: Run doctor and inspect failed checks and technical details. Missing HF_TOKEN is harmless with complete offline models.
4. Repair only when needed: Reinstall dependencies opens terminal steps. Save work and stop the GUI before changing its environment.
5. Check application information: Check version, local processing, optional providers, licenses and notices.

## 1. Preferences and profile

Open **Personalization** below **User profile** to choose the interface theme (system/light/dark),
language, default speaker-color palette, playback speed, source/translation review layouts and ETA.
Changes are saved immediately on this device; saving/exporting a user profile also captures them.
The header theme/language shortcuts stay synchronized. The default palette applies to recordings
without saved speaker colors; recording colors already applied remain unchanged.
The Windows application additionally offers a title bar following the system theme, application
theme or a custom color. Browser mode uses the browser's own title bar.

Choose theme and interface language independently of recording/translation language. On first launch the interface follows the Windows user interface language (Polish or English; browser preference elsewhere). An explicitly saved interface language takes precedence. Percent and elapsed time are ordinary queue feedback. ETA is off by default and becomes available after three successful comparable local transcriptions on this computer: matching language, models, stream/speaker arrangement and phases. It estimates processing, not human review, and need not be accurate. Timing calibration is not transferred in a profile.

Save profile stores a local snapshot; Load saved profile restores it. Export profile downloads one JSON using the chosen profile name (for example `Profil_DS.json`); Import profile accepts that single JSON. It contains preferences, custom palettes, named locations/recent project references, workspace catalog records and, by default, available dictionary editions. Clear Include dictionaries in profile for a smaller reference-only export; transfer exact dictionaries separately in that case.

A profile does not contain media, transcripts, active jobs, API keys, confirmations or timing cache. It does not replace saving drafts/workspaces or backing up their files. Import merges catalogs without deleting existing workspaces/dictionaries or running the queue. Embedded dictionaries retain exact content/hash in private content-addressed storage. Foreign/missing paths remain visibly unavailable. The profile size limit is 16 MiB.

Import preserves saved-work identity. Reimporting the same profile does not create another
entry or replace a locally edited record with an older copy. A message confirms that existing
work was preserved. Independent records with the same name receive a distinguishing suffix.
Import does not load a workspace automatically; select it and click Load to open it.
A profile backup merges data rather than reverting the entire device to the export's state.

## Shared OpenRouter key

Manage OpenRouter key opens one dialog for cloud ASR, correction and translation. A typed key can be set with Set session only. Save key deliberately stores it in the OS credential store; Use saved key immediately activates the stored entry for the current server. Set session only is disabled when input is empty; it is unnecessary after Use saved key. Check API key verifies typed input without activating it, or checks the active key if input is empty. If neither session nor environment supplies a key, this explicit check loads the saved OS key and activates it only after a successful connection check. Its result is shown beside the button. It sends no audio/transcript.

OpenRouter checks and authorized jobs use the session key first, then the server environment key, then the saved OS key. This applies to ASR, correction and translation. Automatic lookup for text requests is limited to the built-in OpenRouter addresses. Cloud uploads still require separate consent.

**Clear session key** also stops automatic use of the saved key until you activate a key or restart. **Remove saved key** deletes the OS entry and clears the session. A key supplied through `OPENROUTER_API_KEY` remains available until removed from the launching environment. Closing the dialog clears unsubmitted input. Clearing work leaves an active key in memory. Restarting clears memory-only keys.

Windows uses Credential Manager. Linux/WSL requires an available Secret Service; there is no plaintext fallback. Store access can prompt to unlock it. Browsers connected to one local server share its active key; this is a single-user deployment. Keys never enter portable profiles, workspace JSON, transcript files or browser storage. Provider consent is always separate from key availability.

## 2. Test local dependencies

Use this when installing or diagnosing a local runtime problem, not as a mandatory workflow step. It checks Python/platform, FFmpeg/ffprobe, GPU/CUDA, speech-library loading and pinned snapshots in bounded processes without downloading models or transcribing. Completed testing enables Doctor and repair controls. A working FFmpeg executable alone does not prove TorchCodec's shared libraries load.

## 3. Read doctor report

Read failed checks and expand technical details when needed. Native Windows 11 and WSL Ubuntu 24.04/26.04 are accepted baselines. A missing HF_TOKEN is harmless with complete offline snapshots. For a terminal report use `uv run --locked transcriber doctor --test-speech-runtime`; ordinary doctor stays model-lazy. Passing diagnostics establishes readiness checks, not complete recognition quality or all possible model/GPU execution paths.

## 4. Repair only when needed

Save work, stop the GUI and follow the platform-specific terminal repair instructions. [Windows](windows-native.md) uses `scripts/setup-windows.ps1 -Repair`. [Ubuntu upgrade recovery](ubuntu-upgrade.md) uses `bash scripts/repair-dependencies.sh`. Repair restores locked Python/native audio dependencies; it is not a new model download or deletion of previous results. Do not run installers merely to test an ordinary update that is already working.

## Temporary work directories

Refresh the inventory, filter retention reason/minimum age, select unprotected rows and Preview cleanup. Read count and size, then Confirm deletion within five minutes. A changed selection/reference requires another preview. Active tasks, known queue/workspace references, unknown files and legacy directories without known ownership are protected. Only the configured temporary root is inspected. Inspect other workspace catalogs separately. This operation is distinct from managed-source cleanup, and never targets published results or models.

## 5. Check application information

About shows application/API version, processing scope, licenses and artwork notices. Local GPU work stays local after setup; optional providers have their own policies and fees. Error codes and technical JSON are diagnostic references, not normal workflow steps. Read [Troubleshooting](troubleshooting.md) before sending a report; omit secrets and private transcript/audio content.

## Privacy and telemetry

Known dependency telemetry (pyannote, Hugging Face/Transformers, hf_xet and OpenTelemetry) is disabled by default for EwP processes and their children using supported opt-outs. **Check telemetry settings** in Settings & About verifies/restores those controls without loading models or contacting a service. Controls are checked at queue start and again before each processing job. Unexpected changes produce `TELEMETRY_REACTIVATED_DISABLED` in the processing report and a content-free warning. This cannot establish that no earlier traffic occurred or audit unknown third-party code. The app does not change other programs' global preferences.

OpenRouter calls require `data_collection=deny`. The cloud ASR endpoint does not support a fixed downstream provider; the provider handling a request may change. No ZDR or independently verified retention guarantee is implied. Missing local sentence-tokenizer data fails with an explicit repair message; it is not silently downloaded during processing.

Text correction/translation requires **Load providers for this model**, then an explicit downstream-provider choice and fresh disclosure confirmation. No provider is automatically chosen. Changing model invalidates the selection. The chosen model/route is saved with workspace/profile settings and recorded in provenance; API keys/consent are still excluded. Provider catalog refresh sends only the model ID, without a key or transcript. If deny or the selected route cannot be satisfied, the request fails instead of silently relaxing the policy.
