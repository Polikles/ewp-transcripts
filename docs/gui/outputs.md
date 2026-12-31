# Files and exports

## Raw ASR files

1. `episode_results.json` is the canonical, versioned source of truth: source hashes, models, timed words, speakers and provenance. Keep it unchanged.
2. `episode_segments.json` is a derived machine-readable segmentation export, enabled by default.
3. `episode_transcript.txt` is a readable raw transcript, enabled by default. Neither this nor segments means human approval.

New GUI plans write these files to `asr/` in the chosen results folder. Optional configuration can disable derived outputs or add raw SRT/VTT. Re-exporting canonical JSON does not run ASR and does not create a manually verified revision. Matching completed source signatures are skipped unless an explicit force/new-version operation is used; force does not overwrite previous final files or bypass source safety checks.

A `*_results.partial.json`, `*_results.running.json` or `*_results.failed.json` describes run state/failure, not a completed canonical transcript. USER_CANCELLED is a cancellation diagnostic. Keep failure details for diagnosis; deleting them does not fix a provider or runtime problem. Interrupted processing restarts from the beginning on explicit retry.

## Review and publication directories

In **Transcribe**, **Optional correction** or **Source review and export**, use the controls above
the queue to select completed recordings. **Export ASR results** opens a confirmation, then the
format picker. **Export LLM-corrected results** uses the saved correction draft for each selected
recording. Each output goes into `exports/asr` or `exports/unverified` under its
project output directory. The report lists each recording and the files written, skipped or failed.
Check the source explicitly when both exports exist. To record human verification, apply a verified
revision in **Source review and export** and export that revision.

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
