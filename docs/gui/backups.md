# Back up and move your work

A profile, a dictionary and a saved workspace contain different things. Exporting a profile is useful for moving preferences; it does not back up recordings or transcription results.

## Profiles

The local profile is in `profiles/<profile name>.json` beside the installation's `outputs` folder. For example, the name `Profil_DS` produces `profiles/Profil_DS.json`. The default name uses `user-profile.json`. Saving another name keeps a separate snapshot; saving the same name updates that snapshot, so it is not a history of backups. Windows-forbidden characters are replaced and, when needed, a short suffix prevents name collisions. The name inside the document remains unchanged.

A profile contains preferences, custom palettes, named locations, saved-work catalog records and workflow settings. With **Include dictionaries in profile** selected, it also embeds the available/referenced dictionary editions. It excludes recordings, transcript/result files, API keys, processing consent and running processes. Catalog records still refer to files that must be copied separately.

If several catalogs contain the same workspace, the profile includes its latest saved snapshot.
Different snapshots with identical save times are kept as separate, consistently named records.
Importing an older profile reconciles repeated snapshots the same way; local catalog files are
not deleted, and an existing local workspace is preserved rather than overwritten.

To transfer a profile:

1. Save your work. In Settings & About, enter the profile name, choose whether to include dictionaries, then **Export profile**. Keep the downloaded named JSON in a dated backup folder.
2. On the other computer, install EwP and use **Import profile** to select that JSON. This also selects it as the locally saved profile. You can import another named JSON when switching snapshots; **Load saved profile** restores the last selected snapshot.
3. Check preferences and dictionary availability. Supply credentials separately for the destination Windows account and confirm any processing consent again. Copy recordings and results before loading the associated saved work.

You can also copy the entire `profiles` folder while EwP is closed. Import the desired JSON afterward; a folder copy alone does not choose which named profile to load. An older `user-profile.json` can remain after migration so existing backups are not removed.

## Dictionaries

The default library is `dictionaries` beside `outputs`. Example layout: `dictionaries/ethics-in-the-loop/correction-pl/ethics-in-the-loop-pl-v2.json`. Translation editions use a directory such as `translation-pl-en`. Filenames keep the edition ID. A short suffix distinguishes conflicting preserved editions; complete hashes remain in metadata.

Dictionary JSON contains project/language scope, approved terms and, where supported, rejected decisions or manual conventions. It does not contain recordings or API credentials. Keep exact bytes and IDs when transferring an existing edition; use a new ID when editing it.

For one edition, choose it in Dictionaries, use **Export dictionary**, then **Add dictionary file** on the other computer. Alternatively, with EwP closed, copy the whole library, including `.edits` and any legacy subdirectories, into the destination library. Restart EwP or refresh the list. Preserve a separately configured library too. Identical editions appear once; older hash directories can remain because saved work still references their paths. Do not remove them while relying on those references. Select a dictionary explicitly in correction or translation; importing it does not enable it globally.

## Saved work, recordings and results

A saved-work file has a name such as `task--<UUID>.workspace.json`. **Saved work file** in Saved work & cleanup shows its actual location. Copy `workstate/` and `intermediate/` from the application state directory, plus any custom save catalogs. Initial recovery state and local catalogs can also be under `work-state/gui-workspaces`.

For projects created with **New project**, include the `workstate/` catalog inside the application state folder (normally `work-state/workstate/` on managed Windows). Also copy the results folder and the original recordings. Desktop selection stores references to the original files.

The workspace records inputs, grouping/options, pre-queue plans, queued/completed-job references and review checkpoints. It is not a self-contained recording/result archive. To resume on another computer, copy:

- The workspace JSON or its entire selected save catalog.
- The complete associated output folders, including hidden `.ewp-gui-sources`, review/checkpoint directories, correction/translation candidates and resumable provider state.
- Original recordings and any external canonical results/revisions still referenced from outside those folders.
- Any separately selected review, export or dictionary directories.

Keep the original absolute paths, including the drive letter, where possible. After installing EwP, restore those files, import your profile if needed, select the copied save catalog and explicitly load the workspace. Check the recording list, source/revision, output folders and dictionaries before starting anything. Missing/changed paths are reported rather than silently replaced. If paths must change, restore the expected locations or select the files again in the GUI; a profile import does not automatically relocate every recording/result reference. You can import an existing canonical result to continue review without rerunning ASR.

## A complete backup

Keep a separate pre-update copy for rollback. Older versions without workspace format 6 support cannot open saves with selected track groups or unfinished recording IDs saved in that format.

1. Finish or stop the queue, save current work and review edits, then close EwP normally and wait for it to exit.
2. Copy `profiles`, `dictionaries`, `work-state` and the complete `outputs` into a dated backup folder. Include hidden files. Also copy all selected external save/data/library folders and externally referenced recordings/results.
3. Keep the copies together. To restore on the same machine/path, close EwP first and copy the data folders back. On another machine, install EwP separately, preserve paths and follow the import/load steps above.
4. Open representative saved work and verify the associated audio, source/revisions and dictionaries before deleting the original copy. A successful profile import alone does not verify a complete backup.

`work-state` includes local recovery/catalog information and the last-profile selection. It is useful for a complete same-path restore; importing a named profile does not require copying that selector. Provider keys are not in these portable files: set them up separately. Models, Python environments and program-version folders can be installed again and are not required in a work-data backup. Ollama and its models are a separate installation. Profiles/work data are ordinary unencrypted files and can reveal project terms and local paths; store their backups accordingly.

For protected installations, the data folders are under the established per-user installation location, normally `%LOCALAPPDATA%/ewp-transcripts/installations/<installation-hash>/`. Unmanaged browser use keeps profiles/dictionaries in the EwP per-user state directory. Use the GUI's displayed library/workspace paths and inspect the profile export location rather than assuming every installation uses the example drive.
