# Files and exports

## Raw ASR files

1. `episode_results.json` is the canonical, versioned source of truth: source hashes, models, timed words, speakers and provenance. Keep it unchanged.
2. `episode_segments.json` is a derived machine-readable segmentation export, enabled by default.
3. `episode_transcript.txt` is a readable raw transcript, enabled by default. Neither this nor segments means human approval.

By default, EwP saves these three files in `asr/` under the project results folder when transcription finishes. If you only need the raw text, open `asr/episode_transcript.txt`. It is ready without an extra export.

### Why do I have two TXT files?

**Export ASR results** in the queue writes your chosen formats to a separate folder, `exports/asr/`. EwP uses the saved JSON result without running speech recognition again. **TXT** and **SRT** are both selected by default, so you may find a second, identical TXT file in `exports/asr/`. If you only need subtitles, clear **TXT** and choose a subtitle format. The file in `asr/` stays unchanged.

Optional configuration can disable automatic derived outputs or add raw SRT/VTT. EwP skips matching completed source signatures unless you explicitly request a new version. Forcing a new version preserves earlier final files and all source safety checks.

A `*_results.partial.json`, `*_results.running.json` or `*_results.failed.json` describes run state/failure, not a completed canonical transcript. USER_CANCELLED is a cancellation diagnostic. Keep failure details for diagnosis; deleting them does not fix a provider or runtime problem. Interrupted processing restarts from the beginning on explicit retry.

## Review and publication directories

Select completed recordings in the **Status** column. The selection follows you between stages.
Use **Select all** or **Deselect all** in **Optional correction** and **Source review and export**.

- **Export ASR results** in steps 1 and 2 asks you to confirm skipping correction and choose formats. Files go to `exports/asr`.
- **Export LLM-corrected results** in step 2 becomes available when a selected recording has a saved LLM correction. Draft exports go to `exports/unverified`.
- **Export without manual review** in step 3 uses the latest LLM correction for each recording that has one and the ASR result for the others. The report identifies the source for each recording.
- **Batch export after review** uses the latest verified revision of each selected recording. Confirm manual verification and choose **Save and prepare for export** to create a revision. A draft or a preview alone will leave the button disabled if no revision exists. Files go to `exports`.

If only some selected recordings have the required correction, the dialog shows how many are ready
before you export. The others stay selected. Check the report for files written, skipped or failed.

The GUI stores reviews, revisions, candidates and audits in `intermediate/` in the application state directory, even with a custom results folder. Verified source and translation exports share `exports/` in the results folder. Advanced paths and existing queues can still use their earlier locations.

An editable draft is a checkpoint. Apply in the GUI saves and validates it. Save and prepare for export creates an immutable revision/translation after manual verification. These are separate from the final Export/Save and export action. Existing publication files remain unchanged; subsequent versions get distinct identities/filenames.

## Formats

Transcript TXT starts a new paragraph after a pause of at least 2.5 seconds, five sentences
or 120 words. It preserves the word order and labels speaker changes. EwP shortens long
output names and adds a short identifier. If the folder itself is too deep, choose a shorter
output path before starting the queue.

### Closing caption credit

ASR can invent the Polish credit “Napisy stworzone przez społeczność Amara.org”. Raw exports
omit it only when it is the entire final segment, without speakers or overlap and separated
from all earlier text by at least five seconds. The queue reports the time. The original
`*_results.json` and manual review keep the text. Listen before removing the line in review.
Exporting a verified revision respects your decision.

### Choosing a format

TXT is readable text. SRT and VTT are timed subtitles; choose those needed by the publishing platform. YTT is YouTube srv3 with speaker colors from the selected palette. HTML provides the available synchronized transcript export; platform rendering and optional media integration are separate from recognition. Select formats offered for the current source/revision/translation; the same options are not necessarily meaningful in every command.

Editing section/block splits serve human correction. Subtitle generation uses timed words and subtitle layout rules, not one cue per editor block. Export cannot invent timing for an untimed cloud response. Check the publishing platform's actual rendering, especially color profiles, before publication.

## Download, refresh and backup

Existing export downloads retrieves the exact saved file, with identity/hash validation. Exports also remain in the selected destination folder. Refresh checks whether that folder already contains exports; it neither regenerates them nor calls ASR/LLM. Translation files are in `exports`. Exporting a changed palette creates a new YTT without changing a downloaded older YTT.

Keep raw canonical results, verified revisions/translations, audits, dictionaries and exports together in backups, including hidden durable source directories and a separately stored workspace manifest. A profile or workspace alone is not a full project backup.
