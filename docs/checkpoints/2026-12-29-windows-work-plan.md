# Native Windows trial and work plan — 2026-12-29

The maintainer used the native window with real recordings and reported no GPU processing
problem. The [0.30.0 verification](2026-12-27-release-0300-ready.md) covers the original
build from `1fd6995`. The workstation checkout started at `3a01ede`, which adds verification
records only. The maintainer has since designated 0.30.0 internal only. Preserve that build
and its evidence. [Public 0.29.13](2026-12-17-release-02913-published.md) remains the baseline.

This checkpoint records planning and source inspection. All [trial tasks](../../TODO.md#windows-trial-follow-up)
remain open. The numbering tracks the reports across the [roadmap](../99-roadmap-v2.md) and
future tests. The two reports of a blurry file chooser describe the same symptom, WIN-10.

## Evidence to guide reproduction

| Tasks | Observation in the checked-in source | First check |
| --- | --- | --- |
| WIN-01 | `guiAudioEpisodes()` in `web_assets/app.js` groups different stems by the prefix before the final hyphen. `workflow_batch.js` sends that prefix as `group_id`. `web_workflows.py` validates it through `input_options.recording_identity()`, which rejects a trailing space and IDs over 100 characters. | Two names of the form `Lecture - Module A.mp4` and `Lecture - Module B.mp4` yield the same prefix ending in a space. Test separate jobs as well as a genuine pair of synchronized podcast tracks. Quoting a path cannot change the generated ID. |
| WIN-02 | The observed plan failure and close failure occurred in the same session. `web_server.py` preserves pending media, and `web_workspaces.py` validates selection, saved plans and staged jobs separately. | Check save before planning, after rejection, after removing one item and on close. Capture the precise failing operation without recording private paths. Do not assume the two errors share a cause. |
| WIN-03, WIN-14 | Workspace save invokes both draft savers. `translation_review_editor.js` replaces the editor after a successful save. Source review may also rebuild the editor. `review_editor_recovery.js` and `workbench.js` both rebuild after splitting. | Track focus, selection, visible block and unsaved characters before and after each operation. Repeat deep in a long transcript in both layouts, with a delayed response and undo/redo. |
| WIN-04–09 | `project_controls.js` remembers locations and results. `storage.preserve_gui_selected_source()` can persist full media under `.ewp-gui-sources`. This also happens outside the picker. | Trace selection through save, queue, pause, reopen, playback and export. Measure extra bytes on disk during each step. Include project switching and older saved work. |
| WIN-10–13 | The desktop manifest declares PerMonitorV2. The media picker runs in a separate PowerShell/WinForms process in `native_picker.py`. File selection and probing run in multiple calls. | Inspect the actual picker at the affected scale. Compare picker and Explorer drop with long names, partial failure and cancellation. Verify continuous progress until the controls are usable. |
| WIN-15 | The editor disables merging at the start of every section. `web_reviews.py` checks anchor count and word IDs and requires at least one non-empty block in each anchor. | Exercise a sentence across adjacent anchors, including one block on each side. Check saved text, speakers, audio position, timing and exported subtitles. Enabling the button alone cannot handle this case. |
| WIN-16–18 | The translation editor currently renders a plain **Source** label. Both editors create text fields dynamically. | Inspect focus outlines, displayed speakers and spellchecking on initial open, after saving and after reopening. |
| WIN-19–21 | `/api/v1/speech/check` has a saved-key fallback. Translation uses `/api/v1/translations/check`. The connection light is placed alongside the action buttons. | Start with an empty session and a mock saved credential. Check translation first, then correction and ASR. Compare button and light centers across states and include all stages in the layout review. |

## Workstation checks for the implementation phase

- Start with WIN-01–03 after review of the proposed order. Record the reproduction, expected
  result, tested revision, mode and outcome per task. Keep native Windows, shared renderer,
  isolated backend and manual observations separate. A test of 0.30.0 establishes the baseline.
  Repeat the affected path on the changed code before closing a task.
- Build only inside WSL on this workstation. Keep toolchains, caches and build outputs there.
  Use the installed Windows application for native comparison. Work in isolated project and
  output directories. Use local provider doubles without real keys, paid requests or uploads.
- Use synthetic cases or working copies of selected published podcast recordings and matching
  transcripts. Leave the source dataset unchanged. Model the 77-item, roughly 120 GB workload
  with safe fixtures.
- REF-PRIVATE-01 is a future option. Exclude the restricted collection from shared test
  artifacts, screenshots, Git, CI and provider requests. No private benchmark is part of this phase.
- For R11-MUSIC-01, first compare music alone, speech alone and speech over music with known
  speech intervals. Count invented speech and missed words separately. Check boundary timing
  before deciding on any ASR change.
- For visible changes, update Unreleased, EN/PL instructions and packaged help with the change.
  Capture DOC-SCREEN-01 after layout acceptance. Keep the work local in focused conventional
  commits. No push, publication, version change, website edit or release workflow is planned.

## Confirmed design decisions

1. **WIN-01** Each file is a separate recording by default. Ask whether common-prefix
   files are one episode before grouping. Test both outcomes with `s0e01-Szymon.wav` and
   `s0e01-Damian.wav`. Declining produces two jobs. Confirming produces one synchronized
   episode. Dismissing the prompt must never join tracks. For three or more matches, offer
   one checkbox per file. Confirming all four speaker tracks creates one four-track episode.
   Selecting three creates one three-track episode and one independent job. Also test two
   selected out of four, leaving two independent jobs. Check both file intake methods,
   plan confirmation and restore. Every file must occur exactly once in the chosen grouping.
   The current group validators in `web_workflows.py` and `web_workspaces.py` accept two
   to six tracks. Apply this limit to the checked subset, regardless of the number of matches.
2. **WIN-06** The chosen results root contains `asr/`, `exports/` and `audio/` side by side.
   Check actual locations of canonical JSON, automatic segments and TXT, explicit source and
   translation exports, and extracted audio with both default and custom roots.
3. **WIN-09** Keep audio extracted from video by default for block-level review. Test
   playback near the beginning, middle and end after restarting, including a split block.
   Check the project opt-out and direct use of original audio inputs.
4. **WIN-22** Deleting a saved state must warn about loss of its exclusive intermediate
   files and extracted audio and remind the user to back up exported transcripts and
   translations first. Retain every shared file and report it by filename with the names
   of the remaining saves that reference it. For one remaining save, the Polish message reads

   > Plik abc.json nie został usunięty, bo jest z nim powiązany zapis nazwa_projektu2.

For WIN-22, test only with disposable data. Verify that cancelling changes nothing and
confirming removes the selected save and its exclusive intermediates and extracted audio.
Share JSON and audio with one or more other saves. Verify the EN/PL report names each
retained file and all remaining references, excluding the deleted save. Check playback in
the other saves, project switching and preservation of original media, ASR results, exports
and unrelated files. These are planned safeguards and checks.
