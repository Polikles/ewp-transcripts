# Warning and error code catalogue

Every expected user-visible diagnostic has a stable uppercase code. Human CLI output uses
`WARNING [CODE]: message` or `Error [CODE]: message`; Typer argument errors use
`CODE: message` inside its standard usage panel. Batch records use the same code without
brackets. The prose may improve between versions, but a code's meaning must not be silently
reassigned.

Warnings do not by themselves make an artifact final or invalid. Errors stop the affected
operation; directory batches may continue with other jobs. Unexpected programming defects
may still produce a traceback and are not assigned a misleading expected-error code.

## Input, audio, and transcript warnings

| Code | Meaning and likely cause | Safety implication | Operator action |
|---|---|---|---|
| `INPUT_FILENAME_WHITESPACE` | An input filename contains whitespace. | Processing is unchanged, but shell quoting is easier to get wrong. | Quote paths and consider simpler names for automation. |
| `INPUT_DURATION_MISMATCH` | Grouped sources differ in duration beyond the warning threshold. | Alignment or speaker merging may be incomplete. | Verify that the files belong to one episode. |
| `CHANNEL_CLASSIFICATION_AMBIGUOUS` | Channel evidence cannot distinguish a safe topology. | Automatic channel selection may omit or duplicate speech. | Inspect the media and select `--channel-mode` explicitly. |
| `STEREO_SPEAKERS_AUTO` | Local ASR found distinct or ambiguous stereo channels with one speaker selected. | Both channels are used. Automatic speaker handling applies to this recording only. | Check the speaker labels after processing. Confirmed dual mono still uses one channel. |
| `CHANNEL_MODE_OVERRIDE_IMPLAUSIBLE` | The requested channel mode conflicts with measured audio. | The explicit override is honored but may produce poor output. | Recheck the channel topology before publication. |
| `AUDIO_CLIPPING` | Samples repeatedly reach the digital ceiling. | Speech recognition may lose clipped phonemes. | Prefer an unclipped source when available. |
| `AUDIO_LOW_LEVEL` | The analyzed signal is unusually quiet. | ASR and diarization quality may fall. | Verify the source or normalize it outside the immutable workflow. |
| `AUDIO_CHANNEL_IMBALANCE` | Stereo channel levels differ substantially. | One speaker or channel may be underrepresented. | Inspect channels and choose the correct topology. |
| `AUDIO_HIGH_SILENCE_RATIO` | Much of the analyzed material is inactive. | Processing is valid but runtime and segmentation may be inefficient. | Confirm that the selected stream is the intended recording. |
| `EXISTING_RESULT_SKIPPED` | An exact episode signature already has a result. | No output was overwritten. | Reuse it or pass `--force` for a new immutable version. |
| `SOURCE_NAME_COLLISION` | The job name exists for different source content. | A new version is allocated; similarly named files may be confused. | Verify the selected input and resulting version. |
| `WORD_ALIGNMENT_MISSING` | Alignment produced no usable word timestamp for part of the text. | Timing-dependent exports are less precise. | Review the affected text against audio. |
| `WORD_TIMESTAMP_INTERPOLATED` | A missing word timestamp was reconstructed from neighbors. | Text remains available, but the inferred timing is approximate. | Check subtitle timing around the warning. |
| `SPEAKER_ASSIGNMENT_MISSING` | No diarization turn owned a word. | Speaker attribution is incomplete. | Review and correct speaker assignment manually. |
| `SPEAKER_ASSIGNMENT_AMBIGUOUS` | More than one speaker assignment was similarly plausible. | The selected speaker may be wrong. | Compare the affected interval with audio. |

## Review, correction, and translation warnings

| Code | Meaning and likely cause | Safety implication | Operator action |
|---|---|---|---|
| `REVISION_ALIGNMENT_AMBIGUOUS` | A revision anchor has multiple equally good alignments. | The candidate text is non-final and may attach to the wrong occurrence. | Review the named anchor against source and audio. |
| `REVISION_INSERT_ACROSS_LONG_GAP` | Inserted text spans an unusually long timing gap. | Subtitle timing may not represent the spoken location. | Review timing and split or relocate the edit manually. |
| `PROVIDER_SOURCE_ENVELOPE_DISCARDED` | LM Studio repeated source-envelope fields around a usable target. | Compatibility parsing succeeded, but provider adherence was imperfect. | Manually review the unit. |
| `PROVIDER_TRANSLATOR_NOTES_DISCARDED` | A known translator-notes field accompanied a usable target. | Notes were not accepted into the artifact. | Manually review the named unit. |
| `AUTOMATED_CORRECTION_NON_FINAL` | Automated correction is producing a review candidate. | It is not verified publication text. | Complete manual review and apply an accepted child revision. |
| `AUTOMATED_TRANSLATION_NON_FINAL` | Automated translation is producing a review candidate. | Meaning, names, or conventions may be wrong. | Perform comprehensive manual semantic review. |
| `TRANSLATION_SOURCE_UNREVIEWED` | Translation uses an automated Polish candidate rather than a verified revision. | Source errors can propagate into the translation. | Verify both source and target before acceptance. |
| `EXTERNAL_API_DATA_DISCLOSURE` | Transcript text will be sent to a separate API process or cloud provider. | That process may log, retain, or forward text. | Confirm provider policy and grant consent only for the exact scope. |
| `REMOTE_API_TRANSPORT_UNVERIFIED` | A non-loopback local API endpoint is used. | The application cannot guarantee transport confidentiality. | Use a trusted encrypted network or a loopback endpoint. |

## Expected application errors

| Code | Meaning and likely cause | Safety implication | Operator action |
|---|---|---|---|
| `APPLICATION_ERROR` | A controlled application failure used no narrower subtype. | The operation stopped before successful publication. | Read the message and preserve diagnostics for a bug report. |
| `MISSING_CAPABILITY` | A required executable, model, GPU feature, or runtime capability is absent. | The requested stage cannot run safely. | Run `doctor` and follow its setup guidance. |
| `INVALID_CONFIGURATION` | TOML or merged configuration is unreadable or invalid. | Defaults are not silently substituted. | Correct the reported setting or use a known-good config. |
| `INPUT_NOT_FOUND` | The selected path does not exist. | No processing occurred. | Re-export shell variables and verify the exact path. |
| `UNSUPPORTED_INPUT` | The direct input is not a supported regular file or directory. | No unsupported content is guessed. | Select a supported media file or directory. |
| `SYMLINK_INPUT` | A direct symlink was supplied where the safety policy forbids it. | The application avoids resolving an unexpected target. | Select the real intended path explicitly. |
| `MEDIA_PROBE_FAILED` | ffprobe could not read valid media metadata. | Stream selection cannot be trusted. | Verify the file and ffprobe installation. |
| `NO_AUDIO_STREAM` | The selected media contains no supported audio stream. | Transcription cannot proceed. | Choose media with audio or the correct stream. |
| `AUDIO_PREPARATION_FAILED` | FFmpeg could not create the controlled working audio. | ASR did not receive a trusted input. | Check FFmpeg output, permissions, space, and media integrity. |
| `CHANNEL_ANALYSIS_FAILED` | Channel samples could not be analyzed. | Automatic topology selection is unavailable. | Inspect the source and FFmpeg readiness. |
| `AMBIGUOUS_GROUP` | Filename grouping produced more than one plausible episode. | Files are not combined by guesswork. | Use an explicit `--group` and `--group-id`. |
| `AMBIGUOUS_JOB_ID` | Separate episodes discovered in one batch share the same derived job ID, often because formats or directories reuse a stem. | Neither source is silently preferred and version numbers are not misused as source disambiguators. | Select one source directly, or rename/relocate inputs until explicit per-input aliases are available. |
| `MULTIPLE_AUDIO_STREAMS` | Media has multiple audio streams without an explicit choice. | The application refuses to pick possibly wrong audio. | Inspect streams and select the intended one. |
| `SAMPLE_RATE_MISMATCH` | Explicitly grouped sources have incompatible sample rates. | Their timelines cannot be merged safely. | Supply matching sources or preprocess copies separately. |
| `DURATION_MISMATCH` | Grouped duration drift exceeds the hard limit. | Merging could misattribute or omit speech. | Verify the group; override only after manual inspection. |
| `TRANSCRIPT_NORMALIZATION_FAILED` | Engine output cannot form a valid ordered canonical timeline. | No malformed result is published. | Preserve work files and inspect backend output. |
| `UNSUPPORTED_PIPELINE_SCOPE` | The requested media topology or operation is outside the implemented contract. | The application does not apply an unsafe fallback. | Use a supported workflow or follow the cited roadmap limitation. |
| `SPEECH_ENGINE_ERROR` | ASR, alignment, or diarization failed or returned invalid data. | No successful canonical result is published. | Check models, GPU/runtime readiness, and retained work logs. |
| `UNSAFE_OUTPUT_NAME` | An identifier is unsafe or the output folder leaves too little room for filenames. | Unsafe paths and overlong derived names are rejected. | Choose a shorter destination or supply a safe group or recording identifier. |
| `INVALID_EXISTING_RESULT` | Existing output metadata is unreadable or inconsistent. | It is not overwritten or treated as valid. | Move the suspect artifact aside and audit it. |
| `INVALID_CANONICAL_RESULT` | Canonical JSON is malformed, incompatible, or the selected path is not a file. | Review/export does not operate on an untrusted source. | Select the exact results JSON; never hand-edit it. |
| `INVALID_REVISION` | A revision is malformed or incompatible with its base/parent. | Wrong-lineage text is not applied or exported. | Supply the exact base and compatible revision. |
| `REVISION_REVIEW_INVALID` | Review structure or protected metadata is invalid. | Machine-owned lineage cannot be trusted. | Recreate the review and edit only permitted text. |
| `REVISION_ANCHOR_INVALID` | An anchor was removed, reordered, duplicated, or malformed. | Text cannot be mapped safely to canonical words. | Restore it or prepare a fresh review. |
| `REVISION_SPEAKER_INVALID` | A speaker directive is malformed or unsupported. | Speaker reassignment is not guessed. | Use a valid stable speaker ID/label. |
| `REVISION_EDITOR_FAILED` | The configured editor failed, was missing, or returned early without a usable edit. | The review remains non-final and is not applied. | Fix `VISUAL`/`EDITOR` or edit the prepared file manually. |
| `INVALID_CORRECTION_RESPONSE` | Provider correction violated the protected chunk contract. | Untrusted model output is rejected. | Retry or use another model; inspect only sanitized diagnostics. |
| `CORRECTION_PROVIDER_ERROR` | A correction provider failed without a narrower classification. | No candidate is published from an untrusted response. | Verify provider configuration and retry deliberately. |
| `CORRECTION_PROVIDER_RETRYABLE` | A transient correction request still failed after bounded retries. | The partial operation remains resumable. | Check connectivity/rate limits, then reuse the resume directory. |
| `CORRECTION_PROVIDER_PERMANENT` | The correction provider rejected a non-retryable request. | Repeating unchanged input is avoided. | Fix endpoint, model, key, or request settings first. |
| `CORRECTION_CONSENT_REQUIRED` | The exact external API scope lacks authorization. | Transcript text was not sent. | Pass `--consent once`/`persist` after reviewing the warning. |
| `INVALID_TRANSLATION` | A translation/review is malformed or incompatible with its source. | Wrong-lineage target text is not published. | Use the exact canonical result, revision, and parent translation. |
| `INVALID_TRANSLATION_RESPONSE` | Automated target output violated the per-unit contract. | Malformed or cross-unit content is rejected. | Retry/resume or choose a more compatible model/output mode. |
| `TRANSLATION_PROVIDER_ERROR` | A translation provider failed without a narrower classification. | No candidate is published from untrusted output. | Verify provider settings and retry deliberately. |
| `TRANSLATION_PROVIDER_UNAVAILABLE` | LM Studio or the selected endpoint is unreachable. | The command fails at preflight instead of waiting through unit retries. | Start the server and verify `/v1/models`. |
| `TRANSLATION_MODEL_UNAVAILABLE` | The requested model is not advertised by the endpoint. | Requests are not sent to an unintended model. | Load it or copy the exact advertised model ID. |
| `TRANSLATION_PROVIDER_RETRYABLE` | A transient translation request exhausted bounded retries. | Valid completed units remain resumable. | Restore service and reuse the same resume directory. |
| `TRANSLATION_PROVIDER_PERMANENT` | A translation request failed permanently. | Futile retries are avoided. | Correct provider/model/output-mode settings. |
| `TRANSLATION_PROVIDER_HTTP_REJECTED` | The provider returned a permanent HTTP status. | Response content stays sanitized. | Use the reported status to check endpoint/auth/model settings. |
| `OUTPUT_LOCK_UNAVAILABLE` | Another process holds the output-directory lock. | Concurrent publication is prevented. | Wait or select another output directory. |
| `OUTPUT_RESERVATION_FAILED` | A planned immutable output/state name could not be reserved. | Existing files are not overwritten. | Inspect collisions and retry with correct directories. |
| `INVALID_JOB_STATE` | A persisted running/terminal state cannot be trusted or transitioned. | Resume/publication stops safely. | Preserve state for audit and start a fresh work root if needed. |
| `UNSAFE_WORK_DIRECTORY` | Work-directory ownership/marker/path checks failed. | Cleanup does not remove uncertain data. | Inspect the path and remove it manually only when ownership is known. |
| `TRANSCRIPTION_FAILED` | A batch job raised an unexpected non-application processing error. | That job failed; other jobs may continue. | Preserve logs/work files and report the defect. |
| `USER_CANCELLED` | The operator interrupted the active job. | Partial final publication is prevented. | Resume or rerun when ready. |

## Command and reporting errors

| Code | Meaning and likely cause | Safety implication | Operator action |
|---|---|---|---|
| `GUI_START_FAILED` | The loopback listener could not be initialized. | The browser service did not start. | Check the port and permissions, then retry. |
| `GUI_HOST_REJECTED` | A browser request used a Host value other than the active loopback endpoint. | DNS-rebinding and unintended virtual-host access are rejected. | Open the exact URL printed by `transcriber gui`. |
| `GUI_ROUTE_NOT_FOUND` | The browser requested an unknown API or asset route. | No filesystem fallback is attempted. | Refresh the bundled frontend; report persistent frontend/backend mismatch. |
| `GUI_ORIGIN_REJECTED` | A POST request did not originate from the active loopback GUI. | Cross-site browser requests cannot invoke application workflows. | Use the exact printed GUI URL rather than another page or proxy. |
| `GUI_REQUEST_INVALID` | A GUI API body is missing, malformed, oversized, or lacks required fields. | The application service is not called with ambiguous input. | Correct the form/request and retry. |
| `GUI_RESPONSE_INVALID` | The frontend received neither a completed result nor a structured error. | The interface does not imply that the operation succeeded. | Preserve the browser console/server state and report the defect. |
| `GUI_PATH_REJECTED` | An input/output path is missing, a symlink, the wrong type, or in a prohibited operating-system directory. | The GUI prevents accidental operation on system trees while accepting ordinary user-space paths. | Select a real non-symlink path outside system directories. |
| `GUI_FILESYSTEM_REQUEST_INVALID` | The legacy local path browser received a missing, unreadable, symlinked, unsupported-filter, or out-of-root path. | That constrained browser cannot enumerate outside its supplied search locations or follow symlinks. | Use a direct user-space path or a browser-native result picker; report a needed picker workflow. |
| `GUI_WORKSPACE_REQUEST_INVALID` | Saving/loading a workspace used an invalid name, identifier, field, saved document, or unavailable/out-of-root path. | Secrets and unsupported browser state are not persisted, and stale paths are not restored as trusted inputs. | Correct the named workspace or path; unavailable saved work remains listed but disabled. |
| `GUI_MANAGED_SOURCE_REQUEST_INVALID` | Managed-source inventory or cleanup omitted a valid shared output directory, workspace catalog, selection, or confirmation. | No durable source copy is removed. | Select the exact shared output directory, refresh the inventory, select eligible copies, and confirm cleanup. |
| `GUI_MANAGED_SOURCE_CLEANUP_REFUSED` | A selected managed copy is referenced, changed, unsafe, or no longer matches the freshly audited inventory. | Cleanup fails closed before deleting the selected set. | Refresh the inventory and retain referenced copies; remove queue/workspace references only when that work is intentionally retired. |
| `GUI_SOURCE_FINGERPRINT_MISMATCH` | A queued source no longer has the exact SHA-256 fingerprint inspected during dry-run. | The queue fails before opening the changed media for transcription. | Inspect the current file again, review the new dry-run, and stage it as a new job. |
| `GUI_WORKSPACE_SELECTION_REQUIRED` | Load was selected without choosing a saved workspace. | Existing form state is left unchanged. | Select one available saved workspace, then load it. |
| `GUI_OUTPUT_REQUIRED` | Dry-run or queue staging was requested without a shared output directory. | Planning and execution cannot silently disagree about a default destination. | Enter the highlighted output directory, then rerun dry-run. |
| `GUI_CSRF_REJECTED` | A state-changing request lacks the unguessable token for the active local GUI process. | Cross-site requests cannot enqueue transcription. | Refresh the exact GUI URL and retry from that page. |
| `GUI_CONFIRMATION_REQUIRED` | A matching dry-run exists, but transcription was requested without checking its explicit confirmation. | Expensive GPU work and output publication do not begin accidentally. | Check the highlighted “I reviewed this exact dry-run” control, then queue deliberately. |
| `GUI_DRY_RUN_REQUIRED` | No completed dry-run in this server session matches the exact input and output paths. | Stale or unreviewed plans cannot start expensive publication work. | Run dry-run for those exact paths, review it, then confirm transcription. |
| `GUI_QUEUE_OUTPUT_MISMATCH` | A new item uses a different output directory from an existing staged, queued, or running item. | One active queue cannot scatter outputs across unintended locations. | Use the active queue's shared output directory or wait until it finishes. |
| `GUI_QUEUE_DUPLICATE` | The same input is already staged, queued, or running. | Duplicate GPU work and output races are prevented. | Keep the existing item or wait for it to finish. |
| `GUI_QUEUE_JOB_ID_COLLISION` | Another active queue item resolves to the same logical job ID. | Separately added sources cannot silently target the same canonical result name. | Rename one source so each intended episode has a unique stem, then inspect and stage it again. |
| `GUI_QUEUE_ITEM_IMMUTABLE` | The single-row staging control targeted a missing item or one that has already started. | Running work cannot be deleted through the staging control. | Remove a staged row, or use the confirmed selected-item control for inactive history. |
| `GUI_QUEUE_REMOVE_INVALID` | Selected-item removal lacked confirmation or a valid unique list of queue IDs. | No queue state or files are changed. | Select at least one inactive row, confirm the warning, and retry. |
| `GUI_QUEUE_ACTIVE` | A clear/remove request included queued or running transcription. | Active GPU work is not interrupted or forgotten. | Let active transcription finish before clearing/removing it. |
| `GUI_WORKFLOW_ERROR_INVALID` | The browser attempted to record an unsupported workflow stage or malformed error code. | Queue state cannot be poisoned by arbitrary browser content. | Retry the supported operation from the current GUI page. |
| `GUI_WORKFLOW_SKIP_INVALID` | The browser attempted to skip a required stage or an unknown workflow stage. | Only optional LLM correction and translation may be explicitly skipped. | Use the offered skip control for correction or translation only. |
| `GUI_WORKFLOW_OPERATION_FAILED` | The frontend could not identify a narrower code for a later workflow operation. | The affected queue stage is marked failed rather than implied complete. | Inspect the displayed operation error and retry deliberately. |
| `GUI_REVIEW_RESULT_INVALID` | Review preparation did not receive one canonical result file. | No editable review is published from an ambiguous source. | Select one completed `*_results.json` file. |
| `GUI_REVIEW_CONFLICT` | The mutable review changed after the browser loaded it. | A stale browser tab cannot overwrite newer edits. | Reload or prepare the current review, then repeat the edit. |
| `GUI_REVIEW_STRUCTURE_INVALID` | Submitted GUI edits changed protected anchors, used malformed blocks, referenced an unknown speaker, or left a split block empty. | Machine-owned alignment structure remains immutable. | Edit only visible text and offered speaker choices; each visible block must contain text. Reload if the page is stale. |
| `GUI_REVIEW_SELECTION_REQUIRED` | Separating text was requested without a nonempty selection of complete words or a sentence. | The current block remains unchanged. | Select the intended words or sentence, including any desired punctuation, then select **Separate selected text**. A leading `.`, `!`, or `?` immediately before a selected new sentence is accepted and remains with the preceding sentence. |
| `GUI_REVIEW_PREVIEW_REQUIRED` | Apply was requested without a successful preview of the current saved review hash. | An unvalidated or subsequently edited draft cannot be marked verified. | Save the draft, run Preview, inspect warnings, then apply. |
| `GUI_REVIEW_SAVE_REQUIRED` | Preview was selected while visible editor changes were still unsaved. | Preview evidence always describes the exact review file that may later be applied. | Save the draft, then preview it. |
| `GUI_REVIEW_ACTIVE` | Prepare was selected while a review was already open in the browser. | A new prepared file cannot replace visible edits or create accidental review versions. | Save any wanted edits, then use Clear current review before preparing another review. Clearing the browser does not delete saved files. |
| `GUI_REVIEW_RESTORE_FAILED` | The browser remembered a review whose result or review file is no longer readable or is prohibited. | The stale pointer is discarded; no artifact is changed. | Restore access to the user-space path, or prepare the existing saved review again. |
| `GUI_REVIEW_RESULT_MISMATCH` | A saved review was paired with a different canonical result. | Cross-episode review content cannot be loaded or applied. | Select the exact canonical result from which the review was prepared. |
| `GUI_REVIEW_SESSION_NOT_FOUND` | Restore was requested under an output root without a saved GUI review session. | The GUI does not guess among unrelated review files. | Select the persistent output root previously used by the GUI, or prepare a new review there. |
| `GUI_REVIEW_SESSION_INPUT_REQUIRED` | Restore was requested without both a canonical result and review output root. | The GUI cannot select a saved draft ambiguously. | Choose the canonical result and its persistent review root, then restore. |
| `GUI_REVIEW_SESSION_INVALID` | The disk-backed GUI review pointer is malformed, incomplete, or references disallowed files. | No untrusted or ambiguous session state is restored. | Preserve the file for diagnosis, then prepare a new review session under an allowed persistent root. |
| `GUI_REVIEW_REQUEST_INVALID` | A review request omitted a required path, confirmation, array, or valid editable value. | No ambiguous review mutation is performed. | Correct the displayed fields and repeat the action. |
| `GUI_REVIEW_FILE_MISSING` | A canonical result, review, revision, or other file required by transcript review was removed or moved. | Review stops before publishing from incomplete lineage. | If the managed canonical copy was removed, add the original `*_results.json` to a workflow queue again; otherwise restore the named file from backup. |
| `GUI_EXPORT_FORMAT_INVALID` | Verified export requested an unknown format name. | No partially interpreted export set is published. | Select only the offered GUI formats. |
| `GUI_TRANSCRIPTION_FAILED` | A queued transcription raised an unexpected failure whose details are retained outside the browser response. | The job is marked failed without exposing backend or secret details. | Inspect retained application job state/logs and report the failure code. |
| `GUI_CORRECTION_CONFIRMATION_REQUIRED` | Correction was requested without accepting provider disclosure and non-final review requirements. | Transcript text is not transferred accidentally. | Read and accept the exact confirmation before generation. |
| `GUI_CORRECTION_PROVIDER_INVALID` | The GUI submitted an unsupported correction provider. | No ambiguous endpoint is contacted. | Select LM Studio or OpenRouter. |
| `GUI_CORRECTION_MODEL_REQUIRED` | No exact correction model ID was supplied. | The application never lets a backend choose a model implicitly. | Enter the exact loaded/provider model ID. |
| `GUI_CORRECTION_CLOUD_OPT_IN_REQUIRED` | OpenRouter was selected without explicit cloud mode. | Strict offline policy cannot be bypassed implicitly. | Select cloud operation knowingly and confirm disclosure. |
| `GUI_CORRECTION_DICTIONARY_INVALID` | A dictionary is invalid, or an explicitly supplied project ID does not match it. | A dictionary cannot lose project scope or provenance. | Select a valid project dictionary; the GUI reads its embedded project ID automatically. |
| `GUI_CORRECTION_CREDENTIAL_MISSING` | Neither the configured OpenRouter environment variable nor a GUI session key is available. | Credentials are never persisted in browser storage, project files, artifacts, or logs. | Set the key in the server environment or use the loopback GUI’s session-only key dialog. |
| `GUI_CREDENTIAL_INVALID` | The GUI session-key dialog received an empty, oversized, or whitespace-containing value. | Malformed or accidentally pasted multi-line secrets never enter provider state. | Paste one API key only and retry. |
| `GUI_CORRECTION_CREDENTIAL_REJECTED` | OpenRouter’s current-key endpoint rejected the supplied key with HTTP 401/403 or returned invalid key metadata. | Authentication failure is verified independently and distinguished from public model discovery. | Check that the key is current, correctly pasted, and authorized for the provider. |
| `GUI_CORRECTION_BACKEND_REJECTED` | The provider endpoint answered with another HTTP error. | A reachable but rejecting API is not mislabeled as offline. | Read the reported HTTP status and check provider availability/account state. |
| `GUI_CORRECTION_BACKEND_UNAVAILABLE` | The provider did not answer the bounded readiness request. | Per-chunk retries do not hide a wholly unavailable backend. | Start/check the provider and endpoint, then retry. |
| `GUI_CORRECTION_MODEL_UNAVAILABLE` | The provider model list does not contain the exact requested model. | Work cannot silently run on another model. | Load/select the exact model ID returned by the provider. |
| `GUI_CORRECTION_BUSY` | Another browser correction is already running. | Duplicate candidate publication and provider calls are prevented. | Wait for the active operation to finish. |
| `GUI_GPU_BUSY` | Local correction was requested while transcription GPU work was queued or running. | Competing GUI GPU workflows do not run concurrently. | Wait for transcription to finish or use an explicitly consented cloud provider. |
| `GUI_CORRECTION_REQUEST_INVALID` | Correction paths or numeric/request fields are malformed or prohibited. | No provider request is made from ambiguous input. | Correct the displayed fields and select ordinary user-space locations. |
| `GUI_TRANSLATION_CONFIRMATION_REQUIRED` | Translation was requested without accepting endpoint disclosure and non-final semantic-review requirements. | Transcript text is not transferred accidentally. | Read and accept the exact confirmation before generation. |
| `GUI_TRANSLATION_CLOUD_OPT_IN_REQUIRED` | OpenRouter translation was selected without explicit cloud opt-in. | The local-first policy cannot be bypassed implicitly. | Select cloud operation knowingly and confirm disclosure. |
| `GUI_TRANSLATION_LANGUAGE_INVALID` | The requested target language is unsupported. | No ambiguous translation direction is inferred. | Select Polish or English. |
| `GUI_TRANSLATION_PROVIDER_INVALID` | The GUI submitted an unsupported translation provider. | No ambiguous endpoint is contacted. | Select LM Studio or OpenRouter. |
| `GUI_TRANSLATION_MODEL_REQUIRED` | No exact translation model ID was supplied. | The backend cannot choose a model implicitly. | Enter the exact ID advertised by the selected provider. |
| `GUI_TRANSLATION_MODEL_UNAVAILABLE` | The selected backend does not advertise the exact translation model. | Work cannot silently run on another model. | Load/select the exact advertised model ID. |
| `GUI_TRANSLATION_REASONING_INVALID` | The OpenRouter reasoning-token budget is malformed or negative. | The provider request cannot change reasoning behavior implicitly. | Enter a non-negative whole number. |
| `GUI_TRANSLATION_OUTPUT_MODE_INVALID` | The selected response compatibility mode is unsupported. | Provider output is not parsed under an unknown contract. | Select one offered mode; Bielik pilots use plain text. |
| `GUI_TRANSLATION_CREDENTIAL_MISSING` | No OpenRouter key is available to the active GUI server process. | Browser or project storage is not searched for credentials. | Set a session-only key or the configured server environment variable. |
| `GUI_TRANSLATION_CREDENTIAL_REJECTED` | OpenRouter rejected the active key or returned invalid key metadata. | Authentication failure is distinct from model availability. | Check the key, provider account, and permissions. |
| `GUI_TRANSLATION_BACKEND_REJECTED` | The translation endpoint returned a non-authentication HTTP error during readiness. | A reachable but rejecting service is not labeled offline. | Read the status and check the provider or endpoint. |
| `GUI_TRANSLATION_BACKEND_UNAVAILABLE` | The translation backend did not pass the bounded readiness check. | Source text is not sent while the backend is unavailable. | Start/check the backend and endpoint, then retry. |
| `GUI_TRANSLATION_BUSY` | Another local provider operation is already running. | Local correction and translation do not compete for the same model service. | Wait for the active operation to finish. |
| `GUI_TRANSLATION_REQUEST_INVALID` | Translation paths, dictionary, endpoint, or request fields are invalid. | No candidate is published from ambiguous input. | Correct the displayed fields and select ordinary user-space locations. |
| `GUI_TRANSLATION_RESULT_REQUIRED` | Translation skip was requested without a canonical result. | The queue cannot record a skip against an unknown item. | Choose a completed canonical result first. |
| `GUI_TRANSLATION_CANDIDATE_NOT_FOUND` | The queue has no non-final translation candidate to reopen for semantic review. | The GUI does not guess a candidate or create a final translation. | Generate or select the intended candidate, then open semantic review. |
| `GUI_TRANSLATION_REVIEW_CONFLICT` | A translation review changed after the browser loaded it. | A stale tab cannot overwrite newer target text. | Reload the current review before editing. |
| `GUI_TRANSLATION_REVIEW_SAVE_REQUIRED` | Preview was selected while editable target changes were still unsaved. | Preview evidence always describes the exact review file that may later be applied. | Save the translation draft, then preview it. |
| `GUI_TRANSLATION_REVIEW_RESTORE_FAILED` | A browser-saved translation-review pointer cannot be read or validated. | The stale pointer is discarded; no translation artifact changes. | Reopen the intended candidate or prepare its semantic review again. |
| `GUI_TRANSLATION_REVIEW_STRUCTURE_INVALID` | Submitted target units are missing, duplicated, or changed identity. | Source ownership and unit lineage remain immutable. | Reload and edit only offered target text. |
| `GUI_TRANSLATION_REVIEW_PREVIEW_REQUIRED` | Apply was requested without previewing the exact saved translation review with the current empty-unit setting. | Unvalidated target text or a changed omission policy cannot become final. | Save, choose whether intentional empty units are allowed, preview, inspect, confirm, then apply without changing that setting. |
| `GUI_TRANSLATION_EXPORT_FORMAT_INVALID` | An unsupported translated export format was requested. | No partial format interpretation occurs. | Select TXT, SRT, VTT, or HTML. |
| `GUI_TRANSLATION_REVIEW_REQUEST_INVALID` | Translation-review paths, confirmation, or editable targets are malformed. | No ambiguous review mutation is performed. | Correct the displayed inputs and retry. |
| `GUI_DICTIONARY_PROJECT_REQUIRED` | Proposal generation lacks a project ID. | Cross-project dictionary scope is never inferred. | Enter the stable project ID. |
| `GUI_DICTIONARY_CONFLICT` | The editable proposal changed after the browser loaded it. | A stale tab cannot overwrite newer decisions. | Reload the current proposal. |
| `GUI_DICTIONARY_DECISIONS_INVALID` | Candidate identities changed or a decision is missing/unknown. | Proposal mappings remain machine-owned and every decision explicit. | Decide only through the offered pending/approved/rejected controls. |
| `GUI_DICTIONARY_ID_REQUIRED` | Publication lacks a versioned dictionary ID. | An anonymous dictionary is not published. | Enter the project dictionary ID/version. |
| `GUI_DICTIONARY_REQUEST_INVALID` | Corpus paths, minimum count, proposal, confirmation, or output is invalid. | No ambiguous proposal/dictionary is written. | Correct the displayed inputs and retry. |
| `GUI_DICTIONARY_CATALOG_TOO_LARGE` | A selected catalog contains more than 1,000 JSON files. | Unbounded filesystem scanning is prevented. | Select the project dictionary directory rather than a broad data root. |
| `GUI_CORRECTION_RESULT_REQUIRED` | Correction skip was requested without a canonical result. | The queue cannot record a skip against an unknown item. | Choose a completed canonical result first. |
| `GUI_REVIEW_SPEAKER_IN_USE` | A revision-only speaker was removed while still assigned to visible review text. | Existing text is not silently reassigned. | Reassign or merge the speaker's blocks, then remove the unused speaker. |
| `GUI_TRANSCRIPTION_OPTIONS_INVALID` | The GUI received an unsupported language or speaker-count setting. | Dry-run and transcription cannot disagree about their settings. | Select an offered language and automatic or 1–6 speakers. |
| `GUI_API_UNAVAILABLE` | The browser cannot reach or negotiate with the local GUI API. | No operation result is assumed. | Verify that `transcriber gui` is still running and reload the printed loopback URL. |
| `GUI_API_VERSION_MISMATCH` | Browser assets and the local GUI API advertise incompatible versions. | The frontend stops rather than sending mismatched requests. | Refresh after updating the repository; restart the GUI if needed. |
| `CLI_USAGE_ERROR` | Typer rejected a missing argument/option, unknown command/option, or invalid declared value. | The command body did not run. | Read the usage panel and command-specific `--help`, then correct the invocation. |
| `CLI_CONSENT_INVALID` | Interactive consent was not `reject`, `once`, or `persist`. | No new consent is granted. | Enter one documented value. |
| `CLI_SPEAKER_COUNT_INVALID` | Speaker count is neither `auto` nor a positive integer. | Invalid diarization settings are rejected. | Correct the option value. |
| `CLI_SPEAKER_MAP_INVALID` | A mapping does not use `SOURCE=NAME`. | Ambiguous labels are not applied. | Correct the mapping syntax. |
| `CLI_SPEAKER_MAP_DUPLICATE` | One source speaker was mapped more than once. | Conflicting labels are rejected. | Keep one mapping per source. |
| `CLI_INPUT_SELECTION_INVALID` | Positional input and explicit grouping were combined. | Selection precedence is not guessed. | Choose one input mode. |
| `CLI_GROUP_TOO_SMALL` | Explicit grouping contains fewer than two files. | A meaningless group is rejected. | Use direct input or provide at least two files. |
| `CLI_GROUP_ID_REQUIRED` | An explicit group has no stable ID. | Unsafe/ambiguous output naming is prevented. | Add `--group-id`. |
| `CLI_GROUP_REQUIRED` | `--group-id` was provided without grouped files. | The unused ID is rejected. | Add repeated `--group` options or remove the ID. |
| `CLI_INPUT_REQUIRED` | Neither direct input nor an explicit group was supplied. | No implicit path is selected. | Provide one input mode. |
| `CLI_CLEAN_MODE_INVALID` | Cleanup received both or neither of `--dry-run` and `--yes`. | Deletion never occurs without one explicit mode. | Preview first, then rerun with `--yes`. |
| `CLI_SPEAKER_LABEL_EMPTY` | The one-speaker label is blank. | Empty visible identity is rejected. | Supply a non-empty label. |
| `CLI_SPEAKER_INPUT_INVALID` | A one-speaker label was requested for a directory/group. | One label is not silently applied to multiple sources. | Use a single file or speaker mappings. |
| `CLI_SPEAKER_COUNT_CONFLICT` | `--speaker` conflicts with a count other than one. | Contradictory attribution is rejected. | Use `--speaker-count 1` or remove `--speaker`. |
| `CORRECTION_DICTIONARY_PROPOSAL_FAILED` | Proposal inputs, prior decisions, or output path are invalid. | No partial proposal is published. | Correct the reported corpus/path problem. |
| `CORRECTION_DICTIONARY_APPROVAL_FAILED` | Proposal review is incomplete/invalid or output exists. | Pending mappings are never activated. | Resolve every decision and choose a new immutable output. |
| `TRANSLATION_BENCHMARK_PREPARE_FAILED` | Candidate/gold lineage cannot form assessments. | Incompatible artifacts are not compared. | Correct directories and exact lineage. |
| `TRANSLATION_BENCHMARK_REPORT_FAILED` | Assessments are pending, inconsistent, or unreadable. | No misleading aggregate is emitted. | Complete and validate every assessment. |
| `TRANSLATION_OPERATIONS_REPORT_FAILED` | Translation resume evidence is missing or invalid. | Operational metrics are not guessed. | Select the exact resume directory. |
| `CORRECTION_BENCHMARK_BUILD_FAILED` | Canonical/candidate/gold inputs cannot form a manifest. | Incompatible cases are excluded by failure. | Correct the exact-hash directories. |
| `CORRECTION_BENCHMARK_REPORT_FAILED` | The correction manifest or referenced artifacts are invalid. | No misleading quality score is emitted. | Rebuild or repair the private bundle. |
| `CORRECTION_BENCHMARK_REVIEW_FAILED` | Unsupported-edit review cannot be created safely. | Existing private review files are not overwritten. | Select a valid manifest and fresh `/tmp` output. |
| `CORRECTION_OPERATIONS_REPORT_FAILED` | Correction resume evidence is missing or invalid. | Token/cost/latency values are not guessed. | Select the exact resume directory. |
| `AUTOMATED_TRANSLATION_REQUEST_INVALID` | CLI options cannot form one automated translation request. | No ambiguous provider request is sent. | Correct the reported model/path/mode combination. |
| `TRANSLATION_PREPARE_FAILED` | Translation-review preparation options or source selection conflict. | No misleading review lineage is written. | Correct the source/parent selection. |

## Maintenance rule

New user-visible warnings and expected errors must add a code here in the same change as the
implementation and tests. Tests verify that expected exception classes have valid stable codes
and that codes emitted directly by the CLI are present in this catalogue. Removing or renaming
a code is a compatibility change and requires an explicit migration note.

### GUI local dependency test

**Test local dependencies** calls the application doctor service with an explicit native-library
probe. It runs speech imports in a bounded child process, with Hugging Face offline, and reports
`speech_runtime` as pass/fail alongside the existing tool, model-path and GPU/CUDA checks. A failed
native import retains bounded diagnostic detail with environment credentials redacted. This check
can detect missing TorchCodec-compatible FFmpeg shared libraries even when `ffmpeg -version` works.
It downloads no models and does not prove full GPU inference or model checkpoint loading.

A failed GUI queue item exposes its stable code, message and separate failure technical details.
For `SPEECH_ENGINE_ERROR`, those details include the underlying backend exception type and a bounded,
credential-redacted cause message. Unknown unexpected exceptions keep the sanitized
`GUI_TRANSCRIPTION_FAILED` message. Run the dependency test, fix failed checks, and use the retained
error details/state when a failure persists despite readiness checks.

## Selected local ASR availability

`GUI_LOCAL_ASR_MODEL_REQUIRED`: the selected pinned local ASR snapshot is absent or incomplete.
Install the selected model with the matching installer, restart the program and try again.
Planning/staging/start stop before media preparation or model loading. No automatic download or
cloud fallback occurs. This check reads file presence/sizes; use Repair → Check models for hashes.

## Dependency privacy preflight

| Code | Meaning | Consequence | Action |
| --- | --- | --- | --- |
| `TELEMETRY_REACTIVATED_DISABLED` | Known dependency telemetry controls changed despite EwP's disabled policy. | Controls were restored before processing; the canonical processing report records a warning. Earlier activity cannot be ruled out. | Review inherited startup settings; use Settings & About → Check telemetry settings. This is a configuration check, not packet capture. |
