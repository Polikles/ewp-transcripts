# Saved work & cleanup

See [Back up and move your work](backups.md) for a complete backup and transfer procedure.


Use the numbered steps below with the matching GUI stage.

1. Choose output root and catalog: Leave the catalog blank to use the managed workstate folder, or choose a separate catalog for saves and backups.
2. Save current work state: Save current work state before stopping. A task name with a date and time is suggested; a custom name is optional. Dirty review drafts are checkpointed first.
3. Load saved work: The last work state loads automatically. Choose another project above the queue or load a save from the list. OpenRouter can use the saved system key. Confirm cloud uploads separately.
4. Inspect cleanup before deleting: Refresh the managed-source inventory and read retention reasons before any explicit cleanup.

## 1. Choose output root and catalog

Click **Project** above the recording queue to open a saved project. Choose **New project**,
enter a name and select its results folder. Use a separate folder for each project
to keep outputs apart. New projects created here store their save files in the managed
`workstate/` catalog under the application state directory. Include this catalog,
the original media and the results folder in your backups. Existing saves stay in
their original catalogs.

EwP saves the current selection and open drafts before switching. If saving fails,
resolve the error before switching. Opening another project replaces the inactive
queue without starting jobs. Finish or pause running work before switching. Switching
keeps your application preferences and leaves saved files in place.

Choose the output root before working. By default new saves go in `workstate/` in the application state directory. You can choose a separate catalog. Updating a selected older save keeps its actual owning catalog. Read Saved work file to see the manifest's real path. The server remembers accessible recent output/catalog locations locally; the list refreshes when this section opens. This recall does not start work or supply consent.

Managed installations prefill the output folder with `outputs` beside the program. Protected installations use a writable per-user folder. You can keep the default or select another folder; an existing custom choice takes precedence. File additions trigger a save immediately after selection; other edits save after a short pause. A fallback check runs every15 seconds.

## 2. Save current work state

If planning rejects a recording ID, you can still save, close and reopen the selection.
The unfinished ID remains editable in workspace format 6. Give each recording a unique
ID without reserved characters, or remove that recording from the list. Plan again
before adding the recordings to the queue. If writing the save fails, the window stays open.

Selecting a list entry chooses the target for explicit Save or Load; it does not change the active
workspace. Autosave and save-on-close keep using the active workspace's name and catalog until
you explicitly save or load another one. This also applies when Save as a new workspace is selected.
A changed proposed name takes effect when you click Save current work state.

Leave the suggested `task + date/time` name or enter your own unique name, then Save current work state. Dirty source/translation drafts are checkpointed first. New filenames begin with the name and end with `--<UUID>.workspace.json`. Windows-forbidden filename characters are replaced; Polish letters can remain. Do not identify a workspace only by its UUID.

A custom loaded name is filled automatically and locked against accidental renaming. The suggested default appears in gray and can be replaced. Updating it saves the same workspace. Save as a new workspace requires another name and keeps the original. A duplicate name in known catalogs is rejected; case, surrounding whitespace and equivalent Unicode spellings do not create distinct names. An empty field uses the suggested name; a duplicate custom name highlights the field.

Auto-save starts enabled and saves tracked changes and dirty review drafts within a few seconds.
You can keep typing while the draft saves. Your cursor and selection stay in the same field.
Edits made during a save are included in the next auto-save.
The last active work state loads automatically after startup, including in a fresh browser.
Before an output folder is selected, managed installations save under `work-state` beside the
program; protected installations such as Program Files use a private per-user location instead.
Selecting the output folder associates the initial recovery state with that folder. The Saved
work file line shows its actual path. Named saves remain available for deliberate checkpoints.
Wait until saving finishes before stopping the server. Missing paths do not cause the last
recovery file to be overwritten by an empty state.

Pre-queue plans for selected recordings are saved separately for each episode. Adding an
independent episode keeps earlier plans. Changing its tracks, language, speaker count, model,
stream or output directory requires a new plan for the affected episode. Startup restores the
preview without running planning or starting the queue. Plan confirmation and cloud consent
remain unchecked. Explicitly adding restored work to the queue checks its plan locally against
current sources and output decisions; a changed plan requires fresh planning and review.
All episodes being added must have current plans; newly selected recordings are not planned automatically.

Pending plans require at least format 4 and a paused queue requires at least format 5.
Selected track groups or unfinished recording IDs use format 6. EwP can read older saves.
Keep separate backups before returning to an older version that cannot read the new format.

Queue outcomes continue to be checkpointed while the browser is closed. Unfinished work restores
as staged jobs and requires a new explicit start. Closing a browser tab still leaves the local
server running; stop it with Ctrl+C after work finishes. Managed Windows uses the delivered native window: closing flushes saved work/review drafts and
stops its owned backend; active work offers wait/stop. A save failure keeps the window open.


When the selected folder no longer contains its saved-work file, automatic recovery creates a
checkpoint of current work, including during native close; manual Save is not required first.
An existing damaged/unavailable checkpoint is preserved and current work gets a separate identity.
Deleted recordings/results cannot be reconstructed by this step. Automatic saving drops stale file
references the backend could not retain, without clearing a value edited during that save request.
Actual permission/unsafe-path/save errors still keep the native window open. Default task datecodes
include milliseconds to distinguish rapid restarts.

## 3. Load saved work

After **Pause after this recording**, wait for the queue to report that it is saved. The reopened
transcription queue can continue with **Resume queue**. Pending LLM corrections use the correction
batch saved on this computer and resume explicitly from **Optional correction**. Check any item
shown as interrupted before retrying it. Queue recovery records contain paths, settings and status.
Provider secrets and permission to send new requests are supplied for the active session.

Select a listed workspace and Load selected work state, or open its manifest file. The progress overlay reports loaded/total jobs while checking paths, sources and editors. Wait for completion. Completed, failed and cancelled jobs are restored, along with staged jobs and their per-file options. Interrupted work is never silently resumed. Retry is explicit and starts from the beginning.

Selected files are retained even before planning, including multiple speaker tracks for one episode. Loading restores files and settings without planning. Click Plan processing explicitly, then review and confirm the plan before Add to queue. Selecting the same named file with the same content again does not duplicate it. Distinct content may need a distinct recording ID. Older saves without durable pending-selection metadata may require selecting the original files again.

Credentials and upload/manual-verification checkboxes are excluded. OpenRouter can use a key saved in the OS store. Give fresh cloud consent. A key still present in the same server process is independent of loading work. Missing paths remain a recovery issue; a saved manifest is not an embedded copy of every file.

## Back up or move a project

Back up the entire output folder INCLUDING hidden directories such as `.ewp-gui-sources`, and all separately configured review, revision, translation, dictionary and workspace catalogs. Back up the original recordings separately. The Windows file picker saves references to their original locations. Browser uploads and older saves can still depend on managed copies in the output folder.

The workspace JSON contains references, hashes, options and workflow identity, not media bytes, secrets or consent. Reopening a completed result can permit editing/export without audio; playback needs unchanged media. Moving to another computer requires transferring these files and checking paths. A [user profile](settings.md) transfers preferences/catalog records and optional dictionaries, not recordings or transcripts. Do not edit hashes to bypass a changed source.

## 4. Inspect cleanup before deleting

Click the project name above the queue and choose **Remove project** next to the correct entry.
This also works for unavailable projects with missing recordings. **Remove project and its files**
includes unshared copies under `.ewp-gui-sources/media` when EwP can verify their location and
content. Files selected directly in Explorer stay on disk.

Back up exported transcripts and translations before removing a save. Check the project name in the confirmation dialog. Removal deletes the save, associated intermediate files (including drafts and revisions) and extracted video audio. Original media, ASR results and exports stay on disk. The confirmation identifies the open project. Removing it closes its queue. Choose **Open empty project** to continue with a new one.

The report confirms whether the save file was deleted from disk. If saved project folders are unavailable, EwP shows their count when known and retains the working files and recording copies to protect other projects.

EwP checks known save catalogs and lists each shared file with the names of the other saves using it. If the check is incomplete, all working files stay on disk. Cleanup covers only recognized, unchanged files created by EwP. Legacy and custom files stay in place. Check copies of saves outside known catalogs separately.

**Clear current work state** clears the current queue and forms after confirmation. It leaves saved projects and their files intact. Finish active processing first.

Managed source copies inventory lists app-owned durable copies and why each is retained. Preview deletion only for unreferenced copies, inspect the plan, then confirm explicitly. Current work, known saved catalogs and lineage references protect files. Other catalogs outside those known to this operation must be audited separately. This is separate from temporary-workdir cleanup in Settings; it does not delete original external recordings or model caches.

## Projects and locations

Recent projects reopen result/output references. Named locations fill input/output fields without starting ASR; changing the input location replaces the pending selection, not staged jobs. Find saved results scans the selected directory, validates canonical JSON and allows adding selected results without ASR. It scans up to 500 entries and imports at most 50 selected results in one action. Unavailable paths are references needing restoration, not permission to regenerate data.
