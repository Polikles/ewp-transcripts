# Installation and updates

Since0.25.0 managed Windows installations open a dedicated window without PowerShell or a separate
browser. The shortcut brings the same window forward. Closing saves work; active tasks can finish
or be stopped. See [Launch and shutdown](windows-native.md). Microsoft WebView2 Evergreen Runtime
is required; a missing-runtime message links to Microsoft. The .NET runtime is bundled.

The wizard includes owner-reviewed EN/PL copy and the application light pattern behind its body.
Newer-installer prompts link to the [releases folder](https://github.com/Polikles/ewp-transcripts/tree/main/releases).
The first public installer will appear there after the native Windows interface is complete.
The smaller $2 comment below the OpenRouter instruction describes previous tests, not a cost
guarantee. Project notices follow the selected language; original AGPL/vendor licenses and
technical logs/reports retain their original English.

New installation checks for an existing registered/managed installation at step 2 before diagnostics
or downloads, even if a different empty folder was selected. Use Update for an older version,
Repair for the same version, or Restore previous version/a newer installer for a newer version.
The original location and version are shown. Both fresh-install disk descriptions require 25 GB.
The check is repeated before preparation; cached complete models still do not require an HF token.

## Recommended hardware

Fully local transcription is recommended with a compatible **NVIDIA GPU and12 GB VRAM or more**,
**32 GB RAM** and SSD. Reference tested: **RTX 3090/24 GB**.12 GB is approximate guidance; smaller
configurations may work, but have not been tested or guaranteed. **Cloud ASR is recommended below 12 GB.**
The locked CUDA 12.8 Update 1 pipeline needs supported Compute Capability 7.0+ hardware (Volta;
common GeForce Turing/RTX 20xx/GTX 16xx or later), with project driver baseline Windows/WSL 572.61 or
native Linux 570.124.06. Maxwell/Pascal, including GTX 1070, is unsupported. No separate CUDA Toolkit is
required. Host checks explain unsupported architecture/driver or low VRAM; low-memory local use
remains a deliberate unqualified choice. A cloud-only install/app-only update remains available.
Allow 25 GB plus extra models/media/outputs. AMD is experimental with CPU alignment/diarization.
[Full hardware/library policy](https://github.com/Polikles/ewp-transcripts/blob/main/docs/HARDWARE.md).

## Choose installation mode

1. For the Windows graphical installer, run `EwP-Setup-0.26.2.exe` and follow the wizard below.
2. For terminal installation, download the Windows ZIP or Ubuntu tar.gz/ZIP and run the short commands below. No manual repository checkout or preinstalled Python/uv is required.
3. Keep an existing source checkout if that is how you develop/run the app; use the source-update section instead of treating it as a managed installation.

Managed installation was introduced in0.22.0;0.25.0 adds the Windows application window. Current test artifacts are provided with the owner handoff and by the repository's Installer build and Windows startup Actions workflow. Public online bootstrap URLs are activated only when the matching versioned release is published. Do not try a guessed download URL. The GUI EXE is currently unsigned; no code-signing certificate has been supplied.

Current targets are Windows 11 x64 and Ubuntu 24.04/26.04, including WSL2. Existing application workflow tests on Windows/WSL remain accepted. The new managed lifecycle has real Ubuntu VM evidence; native Windows 11 installation/removal acceptance is separate from compiling or launching the wizard on a Windows CI runner. Reference GPU: RTX 3090 24 GB. 12 GB+ is approximate local guidance; smaller compatible cards are untested/unguaranteed and should use cloud ASR.

## AMD on Windows (experimental)

Since0.26.0, AMD-only Windows hosts can use the ROCm/HIP ASR adapter. Word alignment and speaker
diarization run on CPU. Physical AMD inference/performance has not been tested. During Install
or Update, detecting an AMD display adapter opens **AMD GPU support is experimental and has not
been tested.** Choose **I understand, continue** to proceed; closing the dialog leaves Next blocked.
Mixed NVIDIA/AMD hosts also show the warning but retain NVIDIA by default on a new installation.
An AMD processor alone does not trigger it. Install the appropriate GPU driver separately.

The verified AMD dependency overlay adds about1.33GB download /3.71GB extracted, without changing
model snapshots. Automatic doctor checks the HIP device and float16 support; unsupported hardware
or drivers fail diagnostics. Terminal installation acknowledges this with `-AcceptExperimentalAmd`.
See [implementation and limits](https://github.com/Polikles/ewp-transcripts/blob/main/docs/AMD_EXPERIMENTAL.md)
and [Windows setup/repair](windows-native.md). This adapter does not enable AMD on Ubuntu/WSL.

## Windows wizard

Run `EwP-Setup-0.26.2.exe` from a normal user account. It embeds the application bundle,
its own graphical runtime and the centered framed EwP icon, not multi-GB model data.

1. **Action and language.** Select English/Polski and one radio action: Install, Update, Repair,
   Add local models, Restore previous version or Uninstall. The next screen follows that choice.
2. **Location and checks.** For Install, choose **Program installation folder**, separate from
   recordings and the old Git checkout. Free space on that volume is checked automatically;
   Next is blocked below **25 GB** (20 GB installation plus5 GB free margin). Required computer
   checks start automatically on entering this page with a valid folder, for Install and Update
   as well as Repair and Add local models. Changing the folder rechecks disk space while retaining
   CPU, OS, GPU and runtime results. **Check this computer** can repeat the full diagnostic. Results use
   OK and change language immediately with the language selector. Windows uses its release name
   (for example26H2); older/unknown releases show a compatibility warning. The Visual C++ link opens
   Microsoft's instructions only after a missing or inconclusive runtime result; it does not trigger a direct executable download. Install a missing
   NVIDIA or AMD driver, as applicable, separately. Host tests prepare a small private Python runtime if needed.
3. **Local models and HF token.** Select **Use local models on my GPU…** to show the fixed checked
   baseline model list and required space (about8.4 GB before cache reuse, plus sentence data).
   Optional unchecked Whisper Large v3 (about3.1 GB) and Large v3 Turbo (about1.6 GB) can be added. Existing
   exact files are reused; the model-cache volume is checked separately. Use **Enter Hugging Face
   token** to open a masked dialog. Pasting checks automatically; **Check token** repeats it and
   **OK** accepts a valid result. The main page then shows Token valid and enables the separate
   pyannote terms acknowledgment. The information icon opens account/access/read-token steps and a link
   to [full HF instructions](https://github.com/Polikles/ewp-transcripts/blob/main/Instructions/HUGGINGFACE_ACCESS.md). The token is transient.
   If a required acknowledgment is missing, attempting Next highlights it.
4. **OpenRouter key (optional).** Create an account, add credits, choose the Default workspace,
   then create an API key with a low credit limit. The linked steps open the relevant pages.
   Use Enter OpenRouter key for the masked validation dialog, or continue without a key.
   You can add one later in the program. The confirmed key is saved in the OS store only during
   installation; no audio-upload consent is granted. Treat tokens like passwords.
5. **Installation and result.** Next starts the selected operation. The custom gear and stage
   feedback show activity. Back/Next/Cancel form the navigation; cancellation during preparation
   stops child work safely and preserves the prior active program and downloaded cache.
   The short final activation/removal steps must finish before closing. After success, launch
   from the wizard or desktop shortcut. Licenses/artwork stays bottom-left on every screen;
   Save report is a link directly below Technical details/log, with Close bottom-right.

Only first installation has five steps; maintenance operations use fewer. The overall stage
bar and download counter cover the operation; the second bar shows the current file. Metrics
keep their positions as values change. Technical details remain open after you expand them.

Maintenance automatically detects a registered managed installation and displays its location.
Only if none is found does it ask for a folder; Choose another installation allows an explicit
alternative. A source checkout is not adopted as a managed install. Changing the action resets
later screens, paths, results and credentials to the defaults for the new action.
Update uses the embedded target version;
Repair and Add local models require a matching installed version so they do not silently upgrade
an older installation. Add local models uses the same pinned model/access checks. Rollback omits
model/key forms. Uninstall shows a removal preview and default-preserve model/key choices before
its explicit confirmation. Windows Add/Remove Programs opens this matching wizard.

Update preserves unchanged model versions without token/key prompts. Repair defaults to program
files and starts computer diagnostics automatically. Use Check models for offline location,
revision and SHA verification, then Download models again to choose exact models for recovery.
Public models need no HF token; the HF control appears only for a selected missing/gated model.
Add local models also starts diagnostics automatically and never asks for an OpenRouter key.
Disk results distinguish the full 20 GB program/basic-model budget from additional free space.

The larger left-aligned gear, current stage, activity and elapsed time remain visible during
installation. Model-file and FFmpeg downloads show measured bytes, rate and approximate remaining
time when available; dependency stages without a measurable total use an activity bar. Saved
reports contain timestamps and propose a unique dated filename.

The desktop and installed-program entries use the EwP icon; the program list reports measured
program/cache/model size. Add/Remove Programs offers Repair, Restore previous version and Uninstall.
`uninstall.exe` in the program folder offers Repair and Uninstall. `Remove-EwP.ps1` can also be
opened directly, without supplying an internal Plan. Removal completes before success; only the running maintenance EXE deletes after closing
the wizard, retries read-only dependencies and preserves user work, including `work-state`.
The program-list entry remains until removal succeeds. On failure, the external removal worker
keeps a dated diagnostic under the report directory shown in the setup log.

A dedicated empty folder such as `D:\Transcripts-test-01` is valid. A dedicated child of Program
Files is also supported. Selecting a drive root or the Program Files container in the picker
adds an `EwPTranscripts` subfolder; the container itself is not used as the app directory.
Host checks run without elevation. Windows may request administrator permission when an actual
installation/update/removal needs it. Approve using the same Windows account; a different account
would change model and credential ownership. Normal app startup keeps its activity lock in the
user profile and does not require administrator permission just because the app is in Program Files.
When elevated, missing models are downloaded only to a directory without links inside that user's
profile. Prepare a custom cache outside it as a normal user first; complete existing models can
still be reused.

Without local models, use OpenRouter ASR or review/export existing results; the program's normal
recording default remains local GPU. OR is optional and never required for local work. No token
or key is written to a profile, report or plaintext fallback. See [Settings](settings.md).

## Terminal installation from the downloaded package

Windows PowerShell, from the directory containing the downloaded ZIP:

```powershell
Expand-Archive .\EwP-0.26.2-windows-x64.zip -DestinationPath .\EwPSetup
powershell -ExecutionPolicy Bypass -File .\EwPSetup\control\Install-EwP.ps1 -Bundle .\EwP-0.26.2-windows-x64.zip
```

Add `-Local -AcceptModelTerms` after accepting the upstream gated-model terms to prepare local models. The token prompt is hidden; blank can reuse complete models. Add `-SaveOpenRouterKey` only if you want a separate hidden prompt and explicit OS-store save. `-Root 'D:\Apps\EwP'` chooses a custom empty location. The execution-policy override applies to this invocation only. Keep filenames/paths quoted when they contain spaces.

Ubuntu 24.04/26.04, from the downloaded tar.gz directory:

```bash
mkdir -p EwPSetup
tar -xzf EwP-0.26.2-ubuntu-x64.tar.gz -C EwPSetup
bash EwPSetup/control/Install-EwP.sh install --bundle "$PWD/EwPSetup/bundle.zip"
```

Add `--local --accept-model-terms` for local models, `--save-openrouter-key` for an optional hidden OR prompt, or `--root "$HOME/Apps/EwP"` for a custom directory. Missing Ubuntu prerequisites can be installed with an explicit sudo prompt. Do not install a Linux display driver inside WSL; the Windows NVIDIA driver provides WSL CUDA. A bare-metal Ubuntu compatibility claim requires actual execution evidence, not inference from WSL alone.

Use the accompanying SHA256SUMS file to check downloaded artifacts. Online entry scripts `Install-EwP-0.26.2.ps1` and `.sh` are generated with exact payload hashes for the corresponding release; they cannot download an unpublished release. These scripts and the GUI share the same lifecycle manager, dependency lock and model rules.

## Managed update and rollback

Save work/backups and finish or safely cancel jobs. Native Windows update/removal requests the
owned window to flush and close; a save refusal blocks replacement/removal. In explicit browser
mode, closing the tab does not stop the server: stop it with Ctrl+C after saving. OS-lifetime locks
and verified process identity prevent unrelated/live owners from being removed; abandoned metadata
is recovered after a dead owner.

Download and run the new version's installer at the existing managed root, or use its terminal bundle. The graphical wizard uses its own embedded version, without a bundle picker. Terminal examples for the default location:

```powershell
powershell -ExecutionPolicy Bypass -File "$env:LOCALAPPDATA\EwPTranscripts\Install-EwP.ps1" -Action update -Bundle 'C:\Downloads\NEW_WINDOWS_BUNDLE.zip'
powershell -ExecutionPolicy Bypass -File "$env:LOCALAPPDATA\EwPTranscripts\Install-EwP.ps1" -Action rollback
```

```bash
bash "$HOME/.local/share/ewp-transcripts/installation/Install-EwP.sh" update --bundle '/path/NEW_UBUNTU_BUNDLE.zip'
bash "$HOME/.local/share/ewp-transcripts/installation/Install-EwP.sh" rollback
```

Replace the uppercase bundle placeholder with the actual downloaded file. CLI update/repair retains the existing local-model choice unless `--cloud-only`/`-CloudOnly` or an explicit local choice is supplied. Unchanged complete models do not need downloading again. New/missing gated models still need terms/token confirmation. Private FFmpeg and locked dependencies are verified, then the installed version is checked before atomically switching the active pointer.

A failed preparation keeps the previous active version. Rollback selects the retained verified previous app; it does not rewrite user data. This release does not migrate workspaces/profiles. Do not assume an arbitrary future schema downgrade is safe. Only the active and immediate previous runtime need to be kept; older app-owned files are pruned after successful activation, preserving added project files. Ordinary outputs/model caches/profiles/dictionaries/keys are not reset by update.

## Managed uninstall

Use Add/Remove Programs/the wizard, or preview in a terminal:

```powershell
powershell -ExecutionPolicy Bypass -File "$env:LOCALAPPDATA\EwPTranscripts\Install-EwP.ps1" -Action uninstall
```

```bash
bash "$HOME/.local/share/ewp-transcripts/installation/Install-EwP.sh" uninstall
```

Read the plan. Re-run with `-Yes`/`--yes` to confirm. Optional `-RemoveModels`/`--remove-models` removes the exact recorded snapshots, and `-RemoveKey`/`--remove-key` removes the common saved OR entry. Those choices are independent; default removal preserves them. Custom/unverifiable model locations remain protected. Shared HF blobs still referenced by other snapshots are retained; the whole HF cache is never removed. Models can also be used by other apps, so review that choice carefully.

Original recordings, publications and user state remain outside managed runtime removal. Added unknown files inside an app release are preserved too; the directory can remain nonempty for that reason. Windows removes program files before showing success; only the running maintenance EXE deletes after its window closes. Desktop/registry entries belonging to another install are not removed. Temporary bootstrap runtimes are cleaned when their wrapper closes. Installed Ubuntu launch/rollback/uninstall reuses the existing private Python offline; no new bootstrap download is needed.

A legacy Git checkout is not a managed install and is never removed by guessing its paths. Back it up before any manual cleanup. The new manager can coexist with it and reuse exact model snapshots; transfer profile/workspaces deliberately and check original media paths.

## Source-checkout installation and update

Use a separate checkout/environment on native Windows and WSL. For a new Windows source install, install Git, uv, NVIDIA driver for local ASR and Microsoft Visual C++ x64, then:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/setup-windows.ps1 -Install
uv run --locked --no-sync python scripts/setup-models.py
uv run --locked transcriber doctor --test-speech-runtime
uv run --locked transcriber gui
```

For a fresh Ubuntu source checkout:

```bash
./scripts/install-fresh-ubuntu.sh --install
./scripts/setup-models.sh
uv run --locked transcriber doctor --test-speech-runtime
uv run --locked transcriber gui
```

Model preparation remains explicit. `--public-only` omits the gated diarizer and does not prepare the complete local mixed-speaker workflow. A missing HF_TOKEN is harmless with complete offline models. Normal transcription does not silently download a missing model. Cloud APIs still require network and their own consent.

For an ordinary checkout update, stop/save/back up first, then:

```text
git pull --ff-only
uv sync --locked
uv run --locked transcriber gui
```

Do not reinstall everything or redownload models on every update. Use [Windows repair](windows-native.md) or [Ubuntu upgrade recovery](ubuntu-upgrade.md) after relevant diagnostics. Launch prints the local URL, normally `http://127.0.0.1:8765/`; `gui --no-open-browser` and `gui --port 8766` are available. Closing the browser does not stop processing. See [Saved work](saved-work.md), [Files/exports](outputs.md) and [Troubleshooting](troubleshooting.md) before moving or deleting project files.

Internal0.26.4 maintenance retains the active runtime and one genuine previous version for rollback.
Same-version repair keeps that older version. Older owned application environments/wizards are
removed after successful activation; user-added files and models stay. The Windows size estimate
counts hardlinked files once, excludes outputs/work-state and is refreshed after cleanup; it
includes retained rollback/cache/models and is not a physical-allocation measurement.
