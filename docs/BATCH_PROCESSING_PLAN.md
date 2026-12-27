# Batch processing, queue pause and external corrections for 0.30.0

The 0.30.0 scope includes pausing after the active recording, batch export before and after
LLM correction, and importing text corrected externally. The release baseline is public
0.29.13, source `9595b41a7adc6060477e168f07b309b2d6e02667`. The planning scenario has 77 training
recordings totalling about 120 hours. For that collection, the operator will export raw ASR so
an external agent can edit it using the training materials and subject context.
[Implementation and local verification](checkpoints/2026-12-27-batch-workflow.md).

## Available in 0.29.13

| Operation | Current behaviour |
| --- | --- |
| ASR | Plan and queue multiple recordings. A single worker handles the jobs in order. Completed results remain available for the next workflow step. |
| GUI correction | Optional correction has per-item checkboxes and **Select all actionable items**. Generate correction submits the selected eligible results one by one using the chosen settings. It produces candidates and reports errors by recording. Selection and orchestration live in the current page. Per-recording correction can reuse compatible saved responses. |
| GUI export | The source review screen opens and exports one verified revision at a time. Successful ASR writes raw TXT by default. Local configuration can enable raw SRT as an ASR output. |
| CLI export | `transcriber export` accepts a folder of canonical results. It can write raw TXT and SRT, recurse into subfolders and skip identical outputs on rerun. The operation reads existing results without rerunning ASR or contacting a text provider. |
| Stop and recovery | Cancellation requests a safe point for active work. Retry starts the interrupted recording from the beginning. Saved work can restore pending plans and completed results. The ASR queue has no durable pause or restart at internal stage boundaries. |

The current CLI command can export the existing results while the GUI is closed. Use a folder
scoped to the training collection. Remove `--recursive` when all results are directly under it.
Replace the example paths with the actual installation and data paths.

```powershell
& 'C:\EwP Transcripts\transcriber.cmd' export 'D:\Szkolenia\wyniki' --recursive --revision none --format txt --format srt --output-dir 'D:\Szkolenia\eksport-ASR'
```

Local verification on 2026-12-27 used two synthetic canonical results in separate folders.
The first run produced two TXT and two SRT files. The second run skipped all four identical
outputs. This measured CLI behaviour with a synthetic fixture.

## Batch actions on completed recordings

- Put **Select completed**, **Send to LLM correction** and **Export ASR results** above the
  completed queue table in stage 1, **Transcription**. Show **Export ASR results** above the queue
  in stages 2 and 3, **Optional correction** and **Source review and export**. Make individual
  selection and the selected and eligible counts available at the same locations. Users can run
  an action on completed recordings while the rest of the ASR queue is still running. Freeze the
  confirmed list so later completions require a new selection.
- **Send to LLM correction** reuses the existing processing and checks. It runs one recording
  at a time and persists the batch order, progress and errors so the remaining files can be
  resumed. Keep the chosen model, provider or local endpoint, and dictionary edition with the
  batch. Cloud resumption requires fresh consent and available credentials. Compatible results
  and confirmed responses already stored locally can be reused.
- **Export ASR results** first asks the user to confirm skipping correction for this export.
  Confirmation opens the format picker. Include TXT, SRT and the other formats supported for
  the selected source, such as VTT, YTT, HTML and segments JSON where available. Cancelling either
  dialog leaves the selection available and keeps the recording eligible for later correction.
  The export uses the selected canonical results and identifies its files as raw ASR.
- **Export LLM-corrected results** uses the exact available correction for each selected recording.
  Show eligibility and offer the formats that the corrected source can produce. Use the existing
  format and validation rules. Identify drafts without human review and distinguish them from raw
  ASR exports and verified revisions. Missing or invalid candidates appear in the report. Raw ASR
  export is a separate choice.
- Both export actions protect previously written files and report outputs written, skipped or
  failed per recording. A format failure identifies the recording and format. The existing
  manual verification flow remains the way to mark a revision as human-verified.

## Pause after the active recording

The maintainer chose the recording boundary to prioritise processing quality and consistency.
A pause may take as long as the remaining processing for a long recording. In return, the job
completes its normal ASR, alignment, diarization and output validation in one run. Resuming within
a recording would require robust saved intermediate results, tied to the exact source and processing
settings, with additional tests for timing and speaker continuity. Stage and chunk checkpoints are
outside the selected 0.30.0 scope.

Apply the recording boundary to ASR and durable LLM correction batches. Pause blocks the next
dispatch even when the current job finishes during the request. Show **Pausing after the current
recording**, then **Paused** once the terminal result and pending order are durably saved. After a
clean application or workstation restart, **Resume** explicitly starts the next pending item.
After an unexpected interruption, reuse already committed results and identify any item that needs
explicit recovery or retry. Cloud resume requires current consent and credentials. Requests with
unknown chargeable outcomes need an explicit recovery choice.

## Import text corrected outside EwP

Offer **Import text correction** in **Source review and export** for the selected recording.
Identify its exact ASR result or the revision used as the editing base before comparing texts.
The first input format is one UTF-8 TXT per recording. Reusing the existing
anchored review format is an option for an agent that can preserve stable word anchors. Plain text
uses the original wording and its surrounding context to locate edits. Repeated phrases, moved
passages and changes spanning multiple speaker blocks may have several plausible locations.

External edits can change the wording within existing blocks. EwP owns the speaker assignments,
block boundaries and source time anchors. This keeps the original timing and attribution, while
external changes to speaker labels, block arrangement or subtitle timestamps fall outside the
import contract. A clear one-word replacement inherits that word's anchor. A longer edit is
eligible only when it maps unambiguously to an existing block and time span. New words have no
independently measured timing. Carry forward only timing supported by the existing anchors and
warn when the edit cannot be placed reliably.

Preview straightforward changes and flag unresolved ones for review. In the comparison view,
the left side contains the editable EwP text in the existing speaker blocks. The right side shows
the externally corrected text for reference. Highlight the differences and where a change could
not be placed unambiguously. The operator can edit the left side to resolve the differences, then
save it as the new working revision through the existing review and revision flow. The ASR JSON
is retained as the immutable base against which the new revision is validated. The working
revision becomes the selected source for later export. Recheck the base and warn if the imported
text refers to a different result or the working revision changed during review.

## Acceptance and documentation

- Exercise a model-free batch of 77 queue entries. Check the three queue views, controls above
  long lists, selection of completed items while ASR runs, correction-skipping confirmation before
  format selection, exact raw and corrected sources, and per-recording export outcomes.
- Check pause while a recording runs and when a job finishes as the pause is requested. Reopen on
  the same workstation and after a reboot. Explicit resume should respect pending order and reuse
  completed results. Exercise restart and error handling for a controlled correction batch.
- Check external one-word replacement, punctuation and longer edits against repeated wording,
  crossed speaker boundaries, stale sources and pre-existing drafts. Verify conflict rendering and
  manual resolution, preserved speaker blocks and source time anchors, and export of the selected
  working revision through the existing formatters.
- Update the English and Polish guides and offline mirrors for 0.30.0. Explain why pausing waits
  for the active recording, and why external correction imports text within existing speaker and
  timing boundaries. Explain the distinction between raw, LLM-corrected and human-verified exports.
