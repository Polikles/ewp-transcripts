# Transcribe

Use the numbered steps below with the matching GUI stage.

1. Choose output and recordings: Choose the shared output directory first, then audio/video or saved canonical result JSON files. Select matching speaker tracks for one episode together.
2. Plan and add to queue: Choose language and speaker count per recording. Dry-run checks and plans all unqueued files. Review the full plan, confirm it and Add to queue once for the batch.
3. Start queue: Start queue runs staged episodes in order. After completion, continue to optional correction or source review.

## 1. Choose output and recordings

**Keep extracted video audio for review in the project audio folder** is on by default.
Turn it off before planning if you want to rely on the original video. A staged recording
keeps its planned setting. Changing the setting affects new plans and leaves existing files
alone. A successful video transcription normally retains a mono WAV file in `audio/`
beside `asr/` in the chosen results folder. Allow about 115 MB per hour per 16 kHz track.
Keep the original if the queue reports an audio retention problem.

Click **Add files** in the left column or drop one or more files on that button. Both
methods use the same checks and ask how to group matching tracks before planning.

The gear shows the current file and total for each processing step. Long names are
shortened in the middle for display. Hover over a name to see the full filename.

The Windows app reads selected recordings at their original paths. Keep them in place
and back them up separately. Checking large files can take time. Browser uploads still
create a local copy.

During processing Windows allows other readers and blocks changes to all active tracks.
If a file is missing, restore the original to the same location. Close any application
writing to it. If you intended to use a changed recording, select it and plan it again.

Choose one durable shared output folder before adding files. The main file picker and Add files in the left rail both accept supported audio/video and canonical `*_results.json`. Add all synchronized speaker tracks of one episode together. Video audio is extracted for processing; the original video is not changed. A canonical JSON result is imported for review, without ASR. Failure/partial JSON and arbitrary JSON are not completed results.

Supported defaults: WAV, MP3, FLAC, M4A, OGG, OPUS; MP4, MKV, MOV, WEBM, AVI, M4V. Actual decoding depends on FFmpeg and the source codec. A server-side path is an alternative to the picker; it must be accessible to the server. User-space Windows/WSL paths are accepted; system directories, symlinks and junction targets are blocked.

Each file starts as a separate recording. If names share a prefix, such as `s0e01-Szymon.wav` and
`s0e01-Damian.wav`, EwP asks whether they are tracks of one episode. Choose **Keep separate**
for different recordings. For more than two matches, check the 2–6 tracks that belong together
and choose **Combine into one episode**. Each unchecked file stays separate. Check the grouping
again in the plan before adding jobs. Saving a pending group uses workspace format 6. Keep a
backup before returning to an earlier version.

Combine only synchronized tracks with the same starting point and sample rate. EwP plays them
on a shared timeline without correcting drift. Duration differences above 100 ms give a warning.
Above 500 ms, processing requires an explicit supported override. For multiple audio streams
in a file, choose the intended stream before planning.

Language and speaker count belong to each recording, not to the whole queue. Select PL, EN or automatic language, and automatic or a known speaker count. Selected fallback values have `*`/`**` explanations when metadata does not provide them; these are choices, not detected facts. EN selected for Polish speech has occasionally produced plausible English text, but correctness is not guaranteed; use the explicit translation workflow for reviewed translations.

## 2. Plan and add to queue

Dry-run performs inspection and planning for all selected recordings that are not already queued. There is no separate GUI Inspect action. Read source grouping, language, speaker count, processing/skip decisions and warnings for every row. Resolve errors, confirm the exact plan and Add to queue once for the batch. A changed source, output or option requires a new plan and confirmation. Planning does not start ASR. Remove from list removes only an input selection.

The local GPU provider is the default. Cloud ASR is optional; expand the engine controls and choose OpenRouter plus a model. A queue can contain local and cloud jobs. Every active staged/running job must share the output folder. To use another output folder, finish or remove active rows first; terminal history alone does not lock the old output.

## Cloud model and cost choices

Available presets are `openai/whisper-large-v3`, `openai/whisper-large-v3-turbo`, `elevenlabs/scribe-v2` and `microsoft/mai-transcribe-2`. Availability and prices can change. Refresh and estimate cost checks current provider information and selected media duration. Checking a key or refreshing prices does not upload audio or create a transcription charge. The final bill can differ from the estimate; the internal guard is not a provider billing limit.

Whisper requires one speaker per track; mixed multiple-speaker audio is better handled by Scribe/MAI. The endpoint must return word timestamps, not just text. Long audio is automatically divided into requests below the 24 MB complete-request limit, including encoding overhead; overlapping context is merged on the original timeline. Uncertain speaker continuity needs manual review. The app does not invent word timestamps or silently make another paid attempt after a failed response.

Use [the shared OpenRouter key controls](settings.md). Cloud upload consent is specific to the currently staged jobs and is not saved. Restoring work, retrying or changing those jobs requires fresh consent. The application checks consent and the active key before starting any worker in a mixed queue. Loading saved work never authorizes an upload.

## 3. Start queue and continue

**Pause after this recording** stops new queue starts. EwP finishes and validates the recording
already in progress, saves the pending queue and tells you when it is safe to close. This may take
as long as the remaining work on a long recording. Finishing the whole recording gives ASR, word
alignment and speaker attribution one complete processing run. When you reopen EwP or restart the
computer, open the saved work and click **Resume queue**. For cloud jobs, confirm the pending
audio transfer again. After an unexpected interruption, check the interrupted recording before
retrying it.

Above the queue, **Select completed recordings** selects the recordings ready now. You can also
select individual entries while the remaining recordings run. Choose **Send to LLM correction**
to open the correction settings, or **Export ASR results** to confirm skipping correction for
this export and then choose formats. [Files and exports](outputs.md).

Start queue processes staged jobs sequentially, skipping completed ASR. Percentage and phases are approximate activity indicators; elapsed time is shown without needing ETA. The spinning gear means work is in progress. A completed ASR row continues to correction/source review; it does not mark the entire workflow finished.

Cancel task immediately cancels waiting work; running work waits for a safe boundary. Wait for a terminal status. Retry replaces the failed/cancelled row with a fresh staged attempt and starts processing from the beginning only after Start queue; it does not rerun completed jobs. Remove completed tasks from queue keeps unfinished/failed ones. Removing a queue row does not delete published files.

By default successful ASR writes `*_results.json`, `*_segments.json` and `*_transcript.txt`. These are raw results, not manually approved subtitles. See [Files and exports](outputs.md). Continue with [Optional correction](optional-correction.md) or directly [Source review & export](source-review.md). Save a checkpoint before stopping; [Saved work](saved-work.md) explains restart behavior.

## Optional local ASR models

The local model selector offers the configured model (large-v2 by default), Whisper Large v3 and
Whisper Large v3 Turbo. Install the latter two with the matching installer using Add local models;
they are optional and unchecked by default. Select a model before planning each recording. The
queue names the model for each job and saved work preserves that choice. A local choice never
falls back to a cloud API or downloads weights during transcription. Missing weights must be
installed explicitly. Both optional models use the existing GPU/alignment/diarization pipeline.
Scribe v2 and MAI remain cloud-only in this application: no public downloadable desktop weights
were established for these exact models. Local Whisper choices cover their corresponding cloud
presets, not the full set of proprietary providers.

Planning checks whether the selected local ASR snapshot is installed. If it is missing or
incomplete, install that model with the matching installer, restart the program and plan again.
Staging and queue start check again; unavailable models leave jobs waiting. No automatic model
download or cloud fallback occurs. The queue displays the model on a separate line from the
recording name/settings.
