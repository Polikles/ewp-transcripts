"use strict";
const expectedApi = "1.0";
const guiQueuedInputPaths = new Set();
let csrfToken = "";
let jobsSignature = "";
let guiQueueStarting = false;
let guiQueueJobs = [];
let guiBatchBusy = false;
let guiBatchPlan = null;
let guiSavedPlans = [];
let guiPlanPreviewVisible = false;
let openRouterKeyConfigured = false;
let guiPendingRequests = 0;
const inlineWorkingIndicators = new Map();
let lastClickedButton = null;
document.addEventListener("click", event => { if (event.target instanceof Element) lastClickedButton = event.target.closest("button"); }, true);
const guiWorking = document.createElement("p");
guiWorking.id = "gui-working";
guiWorking.hidden = false;
guiWorking.className = "gui-working-idle";
guiWorking.setAttribute("role", "status");
guiWorking.textContent = "Working…";
document.querySelector("header").append(guiWorking);
function setGuiWorking(active, trigger = null, succeeded = true) { guiPendingRequests += active ? 1 : -1; guiPendingRequests = Math.max(0, guiPendingRequests); guiWorking.classList.toggle("gui-working-idle", guiPendingRequests === 0); if (typeof syncGuiStatusMotion === "function") syncGuiStatusMotion(); if (!(trigger instanceof HTMLButtonElement) || !trigger.parentElement?.classList.contains("feedback-anchor")) return; let entry = inlineWorkingIndicators.get(trigger); if (active) { if (!entry) { const indicator = document.createElement("span"); indicator.className = "inline-working"; indicator.setAttribute("role", "status"); const parent = trigger.parentElement; parent.append(indicator); entry = {indicator, count: 0, timeout: null}; inlineWorkingIndicators.set(trigger, entry); } if (entry.timeout) { window.clearTimeout(entry.timeout); entry.timeout = null; } entry.count += 1; entry.indicator.className = "inline-working"; entry.indicator.textContent = "Working…"; trigger.setAttribute("aria-busy", "true"); } else if (entry) { entry.count = Math.max(0, entry.count - 1); if (entry.count === 0) { entry.indicator.className = succeeded ? "inline-working inline-done" : "inline-working inline-error"; entry.indicator.textContent = succeeded ? "Done!" : "Error"; entry.timeout = window.setTimeout(() => { entry.indicator.remove(); inlineWorkingIndicators.delete(trigger); }, 1800); trigger.removeAttribute("aria-busy"); } } }
async function loadJson(path) { const response = await fetch(path, {headers: {"Accept": "application/json"}}); if (!response.ok) throw new Error(`HTTP ${response.status}`); return response.json(); }
let guiQueuePollingTimer = null;
function startGuiQueuePolling() {
  if (guiQueuePollingTimer !== null) return;
  guiQueuePollingTimer = setInterval(() => {
    void refreshJobs().catch(error => {
      document.querySelector("#operation-status").textContent = `GUI_API_UNAVAILABLE: ${error.message}`;
    });
  }, 2000);
}
async function start() {
  const status = document.querySelector("#compatibility");
  const roots = document.querySelector("#roots");
  const rootsHint = roots?.previousElementSibling, rootsHeading = rootsHint?.previousElementSibling;
  roots?.remove(); rootsHint?.remove(); rootsHeading?.remove();
  let connected = false;
  try {
    const [health, about, session] = await Promise.all([
      loadJson("/api/v1/health"), loadJson("/api/v1/about"), loadJson("/api/v1/session"),
    ]);
    if (health.api_version !== expectedApi) throw new Error("GUI_API_VERSION_MISMATCH");
    connected = true;
    csrfToken = session.csrf_token;
    startGuiQueuePolling();
    openRouterKeyConfigured = session.openrouter_key_configured === true;
    updateOpenRouterKeyStatus();
    status.textContent = "Status: local service ready";
    document.querySelector("#application-version").textContent = `${about.application} v${about.application_version}`;
    document.querySelector("#api-version").textContent = `v${about.api_version}`;
    for (const [id, key] of [["license", "license_url"], ["source", "repository_url"], ["issues", "issues_url"]]) {
      document.querySelector(`#${id}`).href = about[key];
    }
    if (session.platform === "win32") {
      document.querySelector("#dependency-repair pre").textContent = "powershell -ExecutionPolicy Bypass -File scripts/setup-windows.ps1 -Repair";
      const link = document.querySelector("#dependency-upgrade-help");
      link.href = "/help/windows-native";
      link.textContent = "Native Windows setup and repair instructions";
      document.querySelector("#dependency-repair pre").nextElementSibling.textContent = "This restores locked Python dependencies and the pinned private FFmpeg 7 shared runtime. Internet access is required. Save work and stop the GUI first.";
    }
    document.dispatchEvent(new Event("ewp-session-ready"));
    await refreshJobs();
    await restoreReview();
  } catch (error) {
    const code = connected ? "GUI_INITIALIZATION_FAILED" : "GUI_API_UNAVAILABLE";
    status.textContent = `Status: ${code}: ${error.message}`;
  }
}
function clearEwpBrowserState() { if (!window.confirm("Clear EWP browser state and reload? This removes browser-stored paths, active review pointers, and display choices. It does not delete saved reviews, revisions, exports, dictionaries, queued server jobs, or any other files on disk. Unsaved changes will be lost.")) return; for (const storage of [window.localStorage, window.sessionStorage]) { for (let index = storage.length - 1; index >= 0; index -= 1) { const key = storage.key(index); if (key?.startsWith("ewp-")) storage.removeItem(key); } } window.location.reload(); }
document.querySelector("#clear-browser-state").addEventListener("click", clearEwpBrowserState);
function shortName(path) { return path ? path.split(/[\\/]/).pop() : "—"; }
function appendSelectionFootnotes(summary) {
  const notes = document.createElement("div"); notes.className = "summary-selection-notes";
  for (const message of [
    "* Recording language: selected processing value; media metadata does not provide it. Auto-detect requests detection during processing.",
    "** Number of speakers: selected processing value because media metadata does not provide it. Auto-detect requests detection during processing.",
  ]) {
    const note = document.createElement("p"); note.className = "field-hint"; note.textContent = message; notes.append(note);
  }
  summary.append(notes);
}
function showSummary(kind, result, operation = {}) {
  const summary = document.querySelector("#operation-summary"); summary.replaceChildren();
  const selected = operation.language ?? document.querySelector("#workflow-language").value;
  const count = operation.speaker_count ?? (document.querySelector("#workflow-speaker-auto").checked ? "auto" : document.querySelector("#workflow-speaker-count").value);
  const speakers = count === "auto" ? "Automatically" : count;
  const language = selected === "auto" ? "Auto-detect" : selected;
  if (kind === "inspect") {
    const entries = [
      ["Episodes", result.episodes?.length ?? 0], ["Files", result.discovery?.files?.length ?? 0],
      ["Skipped", result.discovery?.skipped?.length ?? 0],
      ["Recording language", `${language} *`], ["Speakers", `${speakers} **`]
    ];
    for (const [label, value] of entries) {
      const card = document.createElement("div"); card.className = "result-card";
      const heading = document.createElement("strong"); heading.textContent = label;
      card.append(heading, String(value)); summary.append(card);
    }
  } else {
    const total = document.createElement("div"), heading = document.createElement("strong");
    total.className = "plan-total";
    heading.textContent = "Jobs";
    total.append(heading, ` · ${result.jobs?.length || 0}`);
    summary.append(total);
  }
  if (kind === "dry-run" && result.jobs?.length) {
    const table = document.createElement("table"); table.className = "queue-table plan-table";
    table.innerHTML = "<thead><tr><th>Jobs</th><th>Decision</th><th>Warnings</th><th>Recording language</th><th>Speakers</th></tr></thead>";
    const body = document.createElement("tbody");
    const episodes = new Map((result.inspection?.episodes || []).map(item => [item.job_id, item]));
    for (const [index, job] of result.jobs.entries()) {
      const episode = episodes.get(job.job_id);
      const files = episode?.sources?.map(source => source.fingerprint?.filename).filter(Boolean) || [];
      const row = document.createElement("tr");
      const rowLanguage=job.gui_language ?? selected,rowSpeakers=job.gui_speaker_count ?? count;
      const task = document.createElement("td");
      const name = document.createElement("strong");
      name.className = "plan-job-name";
      name.dataset.guiContent = "true";
      name.title = job.job_id;
      name.textContent = `${index+1}. ${shortRecordingName(job.job_id,48)}`;
      task.append(name);
      const sources = document.createElement("small");
      sources.textContent = "Source files";
      task.append(sources);
      appendRecordingNames(task, files.length ? files : ["—"]);
      const output = document.createElement("small"), filename = document.createElement("span");
      output.textContent = "Output";
      filename.className = "plan-output";
      filename.dataset.guiContent = "true";
      filename.title = shortName(job.outputs?.results || job.existing_result?.path);
      filename.textContent = shortRecordingName(filename.title,54);
      task.append(output, filename);
      row.append(task);
      for (const value of [job.decision, job.warnings?.map(warning => warning.code).join(", ") || "None", `${rowLanguage==="auto" ? "Auto-detect" : rowLanguage} *`, `${rowSpeakers==="auto" ? "Automatically" : rowSpeakers} **`]) {
        const cell = document.createElement("td");
        cell.textContent = value;
        row.append(cell);
      }
      body.append(row);
    }
    table.append(body); const scroll=document.createElement("div");scroll.className="plan-table-scroll";scroll.append(table);summary.append(scroll);
  }
  appendSelectionFootnotes(summary);
}

async function queuePost(path, body, options = {}) {
  if (/^\/api\/v1\/(?:reviews|translation-reviews|corrections|translations)\//.test(path) && body?.result_path) {
    const custom = path.startsWith("/api/v1/reviews/") && document.querySelector("#custom-review-paths")?.checked;
    body = {...body, project_folders: !custom || path.includes("/session/"), custom_review_paths: Boolean(custom)};
  }
  if (/^\/api\/v1\/(corrections|translations)\/(check|generate)$/.test(path) && body?.provider === "openrouter") { const prefix=path.includes("/corrections/") ? "correction" : "translation"; body={...body,provider_route:document.getElementById(`${prefix}-provider-route`)?.value || ""}; } const feedback = options.feedback !== false; const trigger = options.trigger ?? lastClickedButton; let succeeded = false; if (feedback) setGuiWorking(true, trigger); try { const response = await fetch(path, {method: "POST", headers: {"Content-Type": "application/json", "Accept": "application/json", "X-EWP-CSRF": csrfToken}, body: JSON.stringify(body)}); const payload = await response.json(); if (!response.ok) throw new Error(`${payload.error.code}: ${payload.error.message}`); succeeded = true; return payload; } finally { if (feedback) setGuiWorking(false, trigger, succeeded); } }
async function postSelectedFile(path, file, trigger, extraHeaders = {}) { let succeeded = false; setGuiWorking(true, trigger); try { const response = await fetch(path, {method: "POST", headers: {"Content-Type": "application/octet-stream", "Accept": "application/json", "X-EWP-CSRF": csrfToken, "X-EWP-Filename": encodeURIComponent(file.name), ...extraHeaders}, body: file}); const payload = await response.json(); if (!response.ok) throw new Error(`${payload.error.code}: ${payload.error.message}`); succeeded = true; return payload; } finally { setGuiWorking(false, trigger, succeeded); } }
function diagnosticCode(error) { const message = String(error?.message || "GUI_WORKFLOW_OPERATION_FAILED"); return message.split(":", 1)[0] || "GUI_WORKFLOW_OPERATION_FAILED"; }
async function reportWorkflowError(resultPath, stage, error) { if (!resultPath) return; try { await queuePost("/api/v1/transcriptions/workflow-error", {result_path: resultPath, stage, code: diagnosticCode(error)}, {feedback: false}); jobsSignature = ""; await refreshJobs(); } catch (_) { /* the operation's original error remains the primary status */ } }
async function reportWorkflowSuccess(resultPath, stage) { if (!resultPath) return; try { await queuePost("/api/v1/transcriptions/workflow-success", {result_path: resultPath, stage}, {feedback: false}); jobsSignature = ""; await refreshJobs(); } catch (_) { /* completed output remains authoritative even if annotation cleanup fails */ } }
async function reportWorkflowSkip(resultPath, stage) { await queuePost("/api/v1/transcriptions/workflow-skip", {result_path: resultPath, stage}); jobsSignature = ""; await refreshJobs(); }
function workflowIndicator(label, stage) { const item = document.createElement("span"); const state = stage?.state || "pending"; item.className = `workflow-indicator workflow-${state}`; item.title = stage?.path ? `${label}: ${shortName(stage.path)}` : `${label}: ${state}`; const circle = document.createElement("span"); circle.className = "workflow-circle"; circle.textContent = state === "complete" ? "✓" : state === "failed" ? "×" : ""; circle.setAttribute("aria-hidden", "true"); item.append(circle, ` ${label}`); return item; }
function renderWorkflowProgress(job) {
  const workflow = job.workflow || {};
  const container = document.createElement("div");
  container.className = "workflow-progress queue-workflow-progress";
  const heading = document.createElement("span");
  heading.className = "workflow-progress-label";
  heading.textContent = "Completion:";
  container.append(heading);
  for (const group of [
    [["ASR", workflow.transcription], ["Correction", workflow.correction]],
    [["Review", workflow.review], ["Original export", workflow.original_export], ["LLM translation", workflow.assisted_translation]],
    [["Translation", workflow.translation], ["Translated export", workflow.translated_export]],
  ]) {
    const row = document.createElement("div");
    row.className = "queue-workflow-row";
    row.append(...group.map(([label, stage]) => workflowIndicator(label, stage)));
    container.append(row);
  }
  return container;
}
const workflowLegend = document.createElement("p");
workflowLegend.id = "workflow-legend";
workflowLegend.className = "workflow-progress";
workflowLegend.append("Legend:", workflowIndicator("not started", {state: "pending"}), workflowIndicator("completed", {state: "complete"}), workflowIndicator("error", {state: "failed"}), workflowIndicator("skipped", {state: "skipped"}));
document.querySelector("#transcription-jobs").after(workflowLegend);
const removeCompletedQueueItems = document.createElement("button");
removeCompletedQueueItems.type = "button";
removeCompletedQueueItems.id = "remove-completed-queue-items";
removeCompletedQueueItems.textContent = "Remove completed tasks from the queue";
removeCompletedQueueItems.hidden = true;
workflowLegend.after(removeCompletedQueueItems);
function queueJobFinished(job) {
  return job.status === "completed" && ["transcription", "correction", "review", "original_export", "assisted_translation", "translation", "translated_export"].every(stage => ["complete", "skipped"].includes(job.workflow?.[stage]?.state));
}
removeCompletedQueueItems.addEventListener("click", async () => {
  try {
    await queuePost("/api/v1/transcriptions/remove-completed", {confirmed:true});
    jobsSignature = ""; await refreshJobs();
  } catch (error) { document.querySelector("#operation-status").textContent = error.message; }
});
function clearCorrectionForResult(resultPath, outputRoot, workflow = {}) { correctionCandidate = null; document.querySelector("#review-correction").disabled = true; document.querySelector("#correction-result").textContent = ""; document.querySelector("#correction-summary").replaceChildren(); correctionForm.elements.namedItem("result_path").value = resultPath; correctionForm.elements.namedItem("output_root").value = outputRoot; correctionForm.elements.namedItem("confirmed").checked = false; correctionForm.elements.namedItem("allow_remote_endpoint").checked = false; const candidatePath = workflow.correction?.path || ""; if (candidatePath) { correctionCandidate = {candidate_path: candidatePath, result_path: resultPath, output_root: outputRoot}; document.querySelector("#correction-status").textContent = "Existing non-final correction candidate found for this canonical result; manual review is still required."; const table = document.createElement("table"); table.className = "review-summary-table"; table.innerHTML = `<tbody><tr><th scope="row">Candidate</th><td></td></tr><tr><th scope="row">Final</th><td>No — manual review required</td></tr></tbody>`; table.querySelector("td").textContent = shortName(candidatePath); document.querySelector("#correction-summary").append(table); document.querySelector("#review-correction").disabled = false; return; } document.querySelector("#correction-status").textContent = "Completed canonical transcription loaded; configure optional correction before generating a candidate."; }
function nextWorkflowStage(job) { if (job.status !== "completed" || !job.result_path) return "transcription"; const workflow = job.workflow || {}; if (["pending", "failed"].includes(workflow.correction?.state)) return "correction"; if (["pending", "failed"].includes(workflow.review?.state)) return "review"; if (["pending", "failed"].includes(workflow.original_export?.state)) return "original-export"; if (["pending", "failed"].includes(workflow.assisted_translation?.state)) return "translation"; if (["pending", "failed"].includes(workflow.translation?.state)) return workflow.assisted_translation?.candidate_path || workflow.assisted_translation?.state==="skipped" ? "semantic-review" : "translation"; if (["pending", "failed"].includes(workflow.translated_export?.state)) return "translated-export"; return "finished"; }
function nextWorkflowLabel(stage) { return ({transcription: "Next step: transcription", correction: "Next step: correction", review: "Next step: manual review", "original-export": "Next step: export verified transcript", translation: "Next step: translation", "semantic-review": "Next step: translation review", "translated-export": "Next step: export verified translation", finished: "Completed"})[stage]; }
function advanceQueueJob(job) {
  guiActiveResult = job.result_path || "";
  const resultPath = job.result_path;
  const outputRoot = job.output_directory;
  const stage = nextWorkflowStage(job);
  if (stage === "correction") {
    clearCorrectionForResult(resultPath, outputRoot, job.workflow);
    guiScrollTo(document.querySelector("#correction-heading"), {behavior: "smooth", block: "start"});
    return;
  }
  if (stage === "review" || stage === "original-export") {
    void openManualReviewForResult(resultPath, outputRoot, job.workflow?.correction?.path || "");
    return;
  }
  if (stage === "translation") {
    translationForm.elements.namedItem("result_path").value = resultPath;
    translationForm.elements.namedItem("source_revision_path").value = job.workflow?.review?.path || "";
    translationForm.elements.namedItem("output_root").value = outputRoot;
    document.querySelector("#translation-status").textContent = "Verified transcript source loaded from this queue output.";
    refreshGuiTranslationDirection();
    guiScrollTo(document.querySelector("#translation-heading"), {behavior: "smooth", block: "start"});
    return;
  }
  void openStageQueueItem(job,"semantic-review");
}
function queueJobStatusLabel(job) {
  if (job.status === "cancelled" && job.on_hold) return "ON HOLD";
  if (job.status === "completed") return queueJobFinished(job) ? "Workflow completed" : "ASR completed";
  return job.status === "cancel_requested" ? "CANCELLATION REQUESTED" : job.status.toUpperCase();
}
function editQueueOptions(job) {
  const panel = document.createElement("dialog");
  panel.id = "queue-job-options";
  panel.className = "source-batch-dialog";
  panel.setAttribute("aria-labelledby","queue-options-heading");
  panel.innerHTML = `<form>
    <h2 id="queue-options-heading">Job settings</h2>
    <p data-gui-content></p>
    <label>Recording language<select name="language">
      <option value="pl">Polish</option><option value="en">English</option>
      <option value="auto">Auto-detect</option>
    </select></label>
    <label>Speakers<select name="speaker_count"><option value="auto">Auto-detect</option></select></label>
    <p class="field-hint" hidden>Grouped tracks use one speaker per file.</p>
    <p class="field-hint"></p><p role="status"></p>
    <div class="actions"><button type="button">Cancel</button>
    <button class="primary" type="submit">Save settings</button></div>
  </form>`;
  const form = panel.querySelector("form"), state = panel.querySelector("[role=status]");
  const language = form.elements.namedItem("language"), speakers = form.elements.namedItem("speaker_count");
  for (let count=1; count<=6; count++) speakers.add(new Option(String(count),String(count)));
  language.value = job.language;
  speakers.value = String(job.speaker_count);
  const grouped = Object.keys(job.group_sources || {}).length > 1;
  speakers.closest("label").hidden = grouped;
  panel.querySelector(".field-hint").hidden = !grouped;
  panel.querySelector("[data-gui-content]").textContent = job.planned_job_id;
  panel.querySelectorAll(".field-hint")[1].textContent =
    ["cancelled","failed"].includes(job.status) ? "Save the settings, then choose Retry for this job." :
    job.status === "queued" ? "The queue is running. Changes apply only if this job is still waiting." :
    "Saving these settings does not start the queue.";
  const cancel = form.querySelector("button[type=button]"), submit = form.querySelector("button[type=submit]");
  cancel.onclick = () => panel.close();
  panel.oncancel = event => { if (submit.disabled) event.preventDefault(); };
  panel.onclose = () => panel.remove();
  form.onsubmit = async event => {
    event.preventDefault();
    if (submit.disabled) return;
    cancel.disabled = submit.disabled = true;
    state.textContent = "Checking the sources and output…";
    state.classList.add("gui-status-working");
    try {
      const result = await queuePost("/api/v1/transcriptions/options", {
        job_id:job.job_id, updated_at:job.updated_at, confirmed:true, language:language.value,
        speaker_count:grouped ? job.speaker_count : speakers.value === "auto" ? "auto" : Number(speakers.value),
      }, {feedback:false});
      if (typeof resetGuiCloudConsent === "function") resetGuiCloudConsent();
      const paths = Object.keys(job.group_sources || {});
      for (const file of selectedGuiAudio) {
        if (file.staged && (file.path === job.input_path || paths.includes(file.path))) {
          file.language = result.job.language;
          file.speaker_count = result.job.speaker_count;
        }
      }
      jobsSignature = "";
      await refreshJobs();
      renderGuiAudioChoices();
      scheduleAutomaticWorkspaceSave();
      panel.close();
      const row = [...document.querySelectorAll("[data-queue-job-id]")].find(el=>el.dataset.queueJobId===job.job_id);
      row?.querySelector(".edit-queue-options")?.focus({preventScroll:true});
    } catch (error) {
      state.textContent = error.message;
    } finally {
      state.classList.remove("gui-status-working");
      cancel.disabled = submit.disabled = false;
    }
  };
  document.body.append(panel);
  panel.showModal();
}
function addJobActions(job, action) {
  if (["staged","cancelled","failed"].includes(job.status) || (job.status === "queued" && job.speech?.provider !== "openrouter")) {
    const edit = document.createElement("button");
    edit.type = "button";
    edit.className = "edit-queue-options";
    edit.textContent = "Job settings";
    edit.onclick = () => editQueueOptions(job);
    action.append(edit);
  }
  if (["staged", "queued", "running", "cancel_requested", "failed", "cancelled"].includes(job.status)) {
    const retry = ["failed", "cancelled"].includes(job.status);
    const button = document.createElement("button"); button.type = "button";
    const hold = ["staged","queued"].includes(job.status);
    button.textContent = retry ? "Retry" : hold ? "Pause task" : job.status === "cancel_requested" ? "Cancellation requested…" : "Cancel task";
    button.title = hold ? "Keep this recording on hold until you choose Retry." : retry ? "Retry with the saved settings. Local jobs rejoin an active queue. Otherwise start or resume the queue." : "Cancellation waits for the current processing stage to return. Final publication cannot be cancelled.";
    button.disabled = job.status === "cancel_requested";
    button.addEventListener("click", async () => { button.disabled = true; try {
      const resume = retry && job.speech?.provider !== "openrouter" && queuePauseState === "ready" &&
        guiQueueJobs.some(other => ["queued","running"].includes(other.status));
      const response = await queuePost(`/api/v1/transcriptions/${retry ? "retry" : "cancel"}`, {job_id:job.job_id, resume_local:resume, hold});
      if (retry && guiActiveJobId === job.job_id) guiActiveJobId = response.job.job_id;
      if (typeof resetGuiCloudConsent === "function") resetGuiCloudConsent();
      jobsSignature = ""; await refreshJobs();
      scheduleAutomaticWorkspaceSave();
    } catch (error) { document.querySelector("#operation-status").textContent = error.message; button.disabled = false; } });
    action.append(button);
  }

  if (job.status === "completed" && job.result_path) {
    const stage = nextWorkflowStage(job), next = document.createElement("button");
    next.type = "button"; next.className = "primary";
    next.textContent = nextWorkflowLabel(stage); next.disabled = stage === "finished";
    next.addEventListener("click", () => advanceQueueJob(job)); action.append(next);
  }
  if (!["queued", "running", "cancel_requested"].includes(job.status)) {
    const remove = document.createElement("button"); remove.type = "button"; remove.textContent = "Remove";
    remove.title = "Remove this queue entry. Saved files remain on disk.";
    remove.addEventListener("click", async () => {
      try {
        await queuePost("/api/v1/transcriptions/remove-batch", {job_ids:[job.job_id], confirmed:true});
        jobsSignature = ""; await refreshJobs();
      } catch (error) { document.querySelector("#operation-status").textContent = error.message; }
    }); action.append(remove);
  }
}
const transcriptionErrors = document.createElement("div");
transcriptionErrors.id = "transcription-errors";
transcriptionErrors.hidden = true;
transcriptionErrors.setAttribute("role", "status");
document.querySelector("#transcription-jobs").before(transcriptionErrors);
const dependencyPanel = document.createElement("div");
const telemetryPanel = document.createElement("div");
telemetryPanel.id = "telemetry-panel";
telemetryPanel.innerHTML = `<h3>Privacy and telemetry</h3><p>Known dependency telemetry is disabled by default for EwP. Settings are checked before processing.</p><button type="button" id="check-telemetry">Check telemetry settings</button><p id="telemetry-status" role="status"></p>`;
document.querySelector("#workflow").after(telemetryPanel);
const cloudPrivacyNotice = document.createElement("p");
cloudPrivacyNotice.textContent = "OpenRouter requests require data_collection=deny. This relies on provider declarations. Cloud ASR routing can change providers; no fixed ASR provider or zero-retention guarantee is promised.";
telemetryPanel.append(cloudPrivacyNotice);
document.querySelector("#check-telemetry").addEventListener("click", async event => {
  const button = event.currentTarget; button.disabled = true;
  const status = document.querySelector("#telemetry-status");
  try {
    const result = await queuePost("/api/v1/privacy/telemetry", {});
    status.textContent = result.warning_pending
      ? "WARNING: changed telemetry settings were disabled. The next processing report will record the warning. Earlier traffic cannot be ruled out."
      : "Known telemetry settings are disabled. This checks configuration, not network traffic or unknown third-party code.";
    if (typeof window.checkNativeRuntimePrivacy === "function") {
      const native = await window.checkNativeRuntimePrivacy();
      const pl = document.documentElement.lang === "pl";
      const nativeText = native.ok
        ? (pl ? "WebView2: automatyczne wysyłanie raportów awarii i zapytania SmartScreen są wyłączone w oknie EwP. Diagnostyka Windows pozostaje pod kontrolą systemu."
              : "WebView2: automatic crash uploads and SmartScreen requests are disabled in the EwP window. Windows controls its diagnostics.")
        : (pl ? "Nie udało się potwierdzić ustawień prywatności WebView2."
              : "WebView2 privacy settings could not be confirmed.");
      status.append(document.createElement("br"), document.createTextNode(nativeText));
      if (native.repaired) status.append(document.createElement("br"), document.createTextNode(pl
        ? "OSTRZEŻENIE: aktywne zapytania reputacyjne WebView2 zostały wyłączone. Nie można wykluczyć wcześniejszego ruchu."
        : "WARNING: active WebView2 reputation requests were disabled. Earlier traffic cannot be ruled out."));
    }
  } catch (error) { status.textContent = error.message; }
  finally { button.disabled = false; }
});
dependencyPanel.id = "dependency-panel";
dependencyPanel.innerHTML = `<h3>Local dependencies</h3>
  <p>Test the environment to enable Doctor and dependency repair. These tools are optional maintenance actions.</p>
  <div class="actions"><button type="button" id="test-dependencies">Test local dependencies</button>
  <button type="button" id="run-doctor" disabled>Run doctor</button>
  <button type="button" id="repair-dependencies" disabled>Reinstall dependencies…</button></div>
  <p><a id="dependency-upgrade-help" href="/help/ubuntu-upgrade" target="_blank" rel="noopener noreferrer">Ubuntu upgrade and dependency repair instructions</a></p>
  <p id="dependency-status" role="status"></p><div id="dependency-checks"></div>
  <details><summary>Dependency technical details (JSON)</summary><pre id="dependency-result" tabindex="0"></pre></details>
  <div id="dependency-repair" hidden><h4>Repair dependencies in the terminal</h4>
  <p>Save your work and stop the GUI with Ctrl+C. In the transcription checkout, run:</p>
  <pre tabindex="0">bash scripts/repair-dependencies.sh</pre>
  <p>This restores locked TorchCodec and pyannote packages. If compatible FFmpeg libraries are missing, it downloads and builds private FFmpeg 7 audio libraries. Internet access and build tools are needed; missing tools are listed with their install command. System FFmpeg and model caches are preserved.</p>
  <p>Restart the GUI and rerun Test local dependencies before retrying the queue.</p></div>
  <p id="doctor-status" role="status"></p>
  <details id="doctor-details" hidden><summary>Doctor report (JSON)</summary><pre id="doctor-result" tabindex="0"></pre></details>`;
document.querySelector("#workflow").after(dependencyPanel);
document.querySelector("#test-dependencies").addEventListener("click", async event => {
  const button = event.currentTarget;
  button.disabled = true;
  const status = document.querySelector("#dependency-status");
  status.textContent = "Testing local dependencies… This can take a minute. No models are downloaded.";
  try {
    const result = await queuePost("/api/v1/dependencies/test", {}, {trigger:button});
    document.querySelector("#run-doctor").disabled = false;
    document.querySelector("#repair-dependencies").disabled = false;
    status.textContent = result.ready ? "Local dependency checks passed. This checks library loading, CUDA visibility and local model paths; it does not run transcription." : "Local dependency checks found a problem. Fix failed checks before retrying transcription.";
    document.querySelector("#dependency-result").textContent = JSON.stringify(result, null, 2);
    const checks = document.querySelector("#dependency-checks"); checks.replaceChildren();
    for (const check of result.checks) {
      const row = document.createElement("p");
      row.textContent = `${check.status.toUpperCase()} · ${check.code}: ${check.message}`;
      checks.append(row);
    }
  } catch (error) { status.textContent = error.message; }
  finally { button.disabled = false; }
});
document.querySelector("#run-doctor").addEventListener("click", async event => {
  const button = event.currentTarget; button.disabled = true;
  const status = document.querySelector("#doctor-status"); status.textContent = "Running doctor…";
  try {
    const result = await queuePost("/api/v1/dependencies/doctor", {}, {trigger:button});
    document.querySelector("#doctor-result").textContent = JSON.stringify(result, null, 2);
    document.querySelector("#doctor-details").hidden = false;
    document.querySelector("#doctor-details").open = true;
    status.textContent = "Doctor finished. Native speech loading is reported separately by Test local dependencies.";
  } catch (error) { status.textContent = error.message; }
  finally { button.disabled = false; }
});
document.querySelector("#repair-dependencies").addEventListener("click", () => {
  const steps = document.querySelector("#dependency-repair"); steps.hidden = false;
  steps.scrollIntoView({behavior:"smooth", block:"nearest"});
});
function renderTranscriptionErrors(jobs) {
  transcriptionErrors.replaceChildren();
  const failures = jobs.filter(job => job.status === "failed");
  transcriptionErrors.hidden = failures.length === 0;
  for (const job of failures) {
    const entry=document.createElement("details"); entry.className="transcription-failure";
    const title=document.createElement("summary");
    const name=document.createElement("span"); name.dataset.guiContent="true"; name.textContent=job.planned_job_id;
    const code=document.createElement("code"); code.textContent=job.error?.code || "GUI_TRANSCRIPTION_FAILED";
    title.append(name," · ",code); entry.append(title);
    const message=document.createElement("p"); message.textContent=job.error?.message || "Transcription failed.";
    entry.append(message);
    if(job.error?.action && job.error.code!=="GUI_TRANSCRIPTION_FAILED") {const action=document.createElement("p");action.textContent=job.error.action;entry.append(action);}
    const details=document.createElement("details"); details.className="technical-details";
    const summary=document.createElement("summary"); summary.textContent="Failure technical details (JSON)";
    const json=document.createElement("pre"); json.textContent=JSON.stringify(job.error || {},null,2);
    details.append(summary,json);entry.append(details);transcriptionErrors.append(entry);
    if(job.error?.help_url==="/help/ubuntu-upgrade") {
      const guidance=document.createElement("p");guidance.textContent=job.error.upgrade_guidance || "Ubuntu upgrade and dependency repair instructions";
      const link=document.createElement("a");link.href="/help/ubuntu-upgrade";link.textContent="Open Ubuntu upgrade instructions";link.target="_blank";link.rel="noopener noreferrer";
      guidance.append(" ",link);entry.append(guidance);
    }
  }
}
async function refreshJobs() {
  const payload = await loadJson("/api/v1/transcriptions");
  guiQueueJobs = payload.jobs;
  updateQueuePause(payload.pause_state || "ready");
  updateGuiQueueStart();
  const signature = JSON.stringify(payload.jobs);
  if (signature === jobsSignature) return payload;
  jobsSignature = signature;
  renderTranscriptionErrors(payload.jobs);
  guiQueuedInputPaths.clear();
  for (const job of payload.jobs) { guiQueuedInputPaths.add(job.input_path); Object.keys(job.group_sources || {}).forEach(path=>guiQueuedInputPaths.add(path)); }
  for (const file of selectedGuiAudio) if (file.staged && !guiQueuedInputPaths.has(file.path)) file.staged = false;
  renderGuiAudioChoices();
  const container = document.querySelector("#transcription-jobs");
  removeCompletedQueueItems.hidden = !payload.jobs.some(queueJobFinished);
  if (!payload.jobs.length) { container.innerHTML = "<p>No jobs in this server session.</p>"; updateBatchQueueControls(); return payload; }
  const table = document.createElement("table");
  table.className = "queue-table";
  const head = document.createElement("thead");
  head.innerHTML = "<tr><th>Status</th><th>Job and settings</th><th>Input</th><th>Planned/actual result</th><th>Action</th></tr>";
  const body = document.createElement("tbody");
  for (const job of payload.jobs) {
    const row = document.createElement("tr");
    row.dataset.queueJobId = job.job_id;
    const status = document.createElement("td");
    status.className = `status-${job.status}`;
    const statusText = document.createElement("span"); statusText.className = "gui-job-status";
    statusText.textContent = queueJobStatusLabel(job);
    const progress = renderRuntimeProgress(job);
    if (job.status === "completed" && job.result_path) {
      const label = document.createElement("label"), details = document.createElement("span");
      label.className = "completed-recording-selection";
      label.title = guiUiText("Select completed recording");
      details.append(statusText, progress);
      label.append(sourceSelectionCheckbox(job), details);
      status.append(label);
    } else status.append(statusText, progress);
    const identity = document.createElement("td");
    {const hint=document.createElement("small"); hint.className="queue-asr-model"; hint.dataset.guiContent="true";
      hint.textContent=job.speech?.provider === "openrouter" ? `OpenRouter · ${job.speech.model}`
        : `ASR · ${job.asr_model_name || (job.speech?.local_model !== "configured" && job.speech?.local_model) || guiUiText("Configured local model (default)")}`;
      identity.append(hint);}
    identity.append(`${job.planned_job_id} · ${job.language} · speakers: ${job.speaker_count}`, renderWorkflowProgress(job));
    const input = document.createElement("td");
    const sources = Object.keys(job.group_sources || {});
    appendRecordingNames(input, (sources.length ? sources : [job.input_path]).map(shortName));
    const output = document.createElement("td");
    output.textContent = (job.error ? job.error.code : shortName(job.result_path || job.planned_result_path));
    output.title = job.result_path || job.planned_result_path;
    if (job.stereo_auto) {
      const note = document.createElement("p");
      note.className = "field-hint";
      note.textContent = "Stereo channels differ. Automatic speaker detection was used for this recording.";
      identity.append(note);
    }
    if (Number.isInteger(job.omitted_caption_ms)) {
      const note = document.createElement("p");
      note.className = "notice";
      const seconds = Math.floor(job.omitted_caption_ms / 1000);
      const time = [Math.floor(seconds / 3600), Math.floor(seconds / 60) % 60, seconds % 60]
        .map(n => String(n).padStart(2, "0")).join(":");
      note.textContent = `Possible ASR hallucination at ${time}. Amara.org credit omitted from raw exports. Check the original in manual review.`;
      output.append(note);
    }
    if (job.unassigned_words) {
      const warning = document.createElement("p");
      warning.className = "notice";
      warning.textContent = `Words without an identified speaker: ${job.unassigned_words}. The text was kept. Check the speaker in manual review.`;
      output.append(warning);
    }
    if (job.audio_retention_failed) {
      const warning = document.createElement("p");
      warning.className = "notice";
      warning.textContent = "The transcript was saved. Video audio could not be retained. Keep the original for playback.";
      output.append(warning);
    }
    const action = document.createElement("td");
    const buttons = document.createElement("div");
    buttons.className = "queue-job-actions";
    addJobActions(job, buttons);
    action.append(buttons);
    row.append(status, identity, input, output, action);
    body.append(row);
  }
  table.append(head, body);
  container.replaceChildren(table);
  updateBatchQueueControls();
  return payload;
}
async function enableProceedNextOutput() { const button = document.querySelector("#proceed-next-output"); const payload = await refreshJobs(); const completeJobs = payload?.jobs?.filter(job => job.status === "completed") || []; const allTranslated = completeJobs.length > 0 && completeJobs.every(job => ["complete", "skipped"].includes(job.workflow?.translated_export?.state)); button.textContent = allTranslated ? "Queue finished" : "Proceed with next output"; button.title = allTranslated ? "All completed queue outputs have verified translated exports or an explicitly skipped translation. Return to the transcription queue." : "Return to the transcription queue to continue the next output."; button.disabled = false; }
document.querySelector("#proceed-next-output").addEventListener("click", () => guiScrollTo(document.querySelector("#workspace-heading"), {behavior: "smooth", block: "start"}));
document.querySelector("#workflow").addEventListener("submit", async event => { event.preventDefault(); const formElement = event.currentTarget; const submitter = event.submitter; const kind = submitter.value; if (!selectedGuiAudio.length && typeof prepareDirectGuiMedia === "function" && !(await prepareDirectGuiMedia())) return; if (selectedGuiAudio.length && ["inspect", "dry-run", "transcriptions"].includes(kind)) { await runGuiBatch(kind, submitter); return; } if (guiInputAlreadyStaged()) return; const form = new FormData(formElement); const autoSpeakers = form.get("speaker_count_auto") === "on"; const request = {path: form.get("path"), language: form.get("language"), speaker_count: autoSpeakers ? "auto" : Number(form.get("speaker_count"))}; if (activeGuiAudio && request.path === activeGuiAudio.paths[0] && activeGuiAudio.paths.length > 1) { request.group_paths = activeGuiAudio.paths; request.group_id = activeGuiAudio.name; } if (typeof decorateGuiMediaRequest === "function") decorateGuiMediaRequest(request); if (form.get("output_directory")) { request.output_directory = form.get("output_directory"); request.project_audio = retainVideoAudio.checked; } const status = document.querySelector("#operation-status"); const result = document.querySelector("#operation-result"); const summary = document.querySelector("#operation-summary"); submitter.disabled = true; status.textContent = kind === "inspect" ? "Inspecting…" : kind === "dry-run" ? "Planning…" : "Adding…"; if (kind !== "transcriptions") { result.textContent = ""; summary.replaceChildren(); } try { const headers = {"Content-Type": "application/json", "Accept": "application/json"}; if (kind === "transcriptions") { request.confirmed = form.get("confirmed") === "on"; headers["X-EWP-CSRF"] = csrfToken; } const response = await fetch(`/api/v1/${kind}`, {method: "POST", headers, body: JSON.stringify(request)}); const payload = await response.json(); if (kind === "transcriptions") { if (response.ok) { status.textContent = "Added to staged queue"; if (activeGuiAudio) activeGuiAudio.files.forEach(file => { file.staged = true; }); formElement.elements.confirmed.checked = false; if (payload.input_path) formElement.elements.path.value = payload.input_path; if (payload.group_sources && activeGuiAudio) { for (const file of activeGuiAudio.files) { const durable = activeGuiAudio.files.length === 1 ? payload.input_path : Object.keys(payload.group_sources).find(path => shortName(path) === file.name); if (durable) file.path = durable; } activeGuiAudio.paths = activeGuiAudio.files.map(file => file.path); renderGuiAudioChoices(); } result.textContent = ""; summary.replaceChildren(); await refreshJobs(); const next = guiAudioEpisodes().find(item => !item.files.some(file => file.staged)); if (next) selectGuiAudio(next); else renderGuiAudioChoices(); } else { status.textContent = `${payload.error.code}: ${payload.error.message}`; result.textContent = JSON.stringify(payload.error, null, 2); if (payload.error.code === "GUI_DRY_RUN_REQUIRED") highlightDryRun(); } } else if (payload.status === "completed" && payload.result) { status.textContent = `${kind === "inspect" ? "Inspection" : "Dry-run"} completed`; showSummary(kind, payload.result, payload); if (kind === "dry-run") document.querySelector('#workflow button[value="dry-run"]').classList.remove("next-required"); result.textContent = JSON.stringify(payload.result, null, 2); } else { const error = payload.error || {code: "GUI_RESPONSE_INVALID", message: "The local service returned no result."}; status.textContent = `${error.code}: ${error.message}`; result.textContent = JSON.stringify(error, null, 2); } } catch (error) { status.textContent = `GUI_API_UNAVAILABLE: ${error.message}`; } finally { submitter.disabled = guiInputAlreadyStaged(); } });
function updateGuiQueueStart() {
  const start = document.querySelector("#start-queue");
  start.disabled = guiQueueStarting || queuePauseState === "pausing" ||
    queuePauseState === "paused" && !queuePauseSaved ||
    !guiQueueJobs.some(job => ["staged", "queued", "running"].includes(job.status));
  const label = queuePauseState === "ready" ? "Start queue" : "Resume queue";
  if (start.dataset.pauseLabel !== label) { start.dataset.pauseLabel = label; start.textContent = label; }
}
document.querySelector("#start-queue").addEventListener("click", async () => {
  if (guiQueueStarting || workspaceRestoreBusy) return;
  guiQueueStarting = true; updateGuiQueueStart();
  try {
    await refreshJobs();
    if(typeof ensureGuiCloudConsent==="function" && !(await ensureGuiCloudConsent()))return;
    const consent=document.querySelector("#cloud-asr-confirmed");
    if(guiQueueJobs.some(job=>job.status==="staged" && job.speech?.provider==="openrouter") && consent && !requireGuiVerification(consent,document.querySelector("#operation-status"),"Confirm audio upload and paid API usage before starting cloud ASR.","GUI_CLOUD_CONSENT_REQUIRED"))return;
    const payload = await queuePost("/api/v1/transcriptions/start", {resume: queuePauseState === "paused", cloud_confirmed:document.querySelector("#cloud-asr-confirmed")?.checked === true,cloud_consent_token:typeof currentGuiCloudConsentToken==="function" ? currentGuiCloudConsentToken() : ""});
    if(document.querySelector("#cloud-asr-confirmed")) document.querySelector("#cloud-asr-confirmed").checked=false;
    document.querySelector("#operation-status").textContent = payload.queued
      ? `Started ${payload.queued} queued job(s)`
      : guiQueueJobs.some(job => ["queued", "running", "cancel_requested"].includes(job.status)) ? "Queue is already running" : "No staged jobs to start";
    await refreshJobs();
  } catch (error) { document.querySelector("#operation-status").textContent = error.message; }
  finally { guiQueueStarting = false; if(typeof resetGuiCloudConsent==="function")resetGuiCloudConsent(); updateGuiQueueStart(); }
});

document.querySelector("#workflow").addEventListener("reset", () => { activeGuiAudio = null; selectedGuiAudio.length = 0; renderGuiAudioChoices(); document.querySelector("#operation-status").textContent = ""; document.querySelector("#operation-summary").replaceChildren(); document.querySelector("#operation-result").textContent = ""; document.querySelector("#raw-result").open = false; });
let correctionCandidate = null;
const correctionForm = document.querySelector("#correction-workflow");
const skipCorrection = document.createElement("button");
skipCorrection.type = "button";
skipCorrection.id = "skip-correction";
skipCorrection.textContent = "Skip LLM-assisted correction";
correctionForm.prepend(skipCorrection);
skipCorrection.addEventListener("click", async () => {
  const selected = stageQueueJobs.filter(job => (
    stageQueueSelections.correction.has(job.job_id)
    && stageQueueItemIsActionable(job, "correction")
  ));
  const status = document.querySelector("#correction-status");
  try {
    if (selected.length) {
      const payload = await queuePost("/api/v1/transcriptions/workflow-skip-batch", {
        stage: "correction", result_paths: selected.map(job => job.result_path),
      });
      for (const job of selected) {
        if (payload.skipped.includes(job.result_path)) stageQueueSelections.correction.delete(job.job_id);
      }
      jobsSignature = "";
      await refreshJobs();
      correctionForm.elements.namedItem("result_path").value = "";
      correctionForm.elements.namedItem("output_root").value = "";
      const names = payload.skipped.map(shortName).join(", ");
      status.textContent = `LLM-assisted correction skipped for ${payload.skipped.length} of ${selected.length} selected outputs: ${names || "none"}. ${payload.not_found.length ? `Not in queue: ${payload.not_found.map(shortName).join(", ")}.` : ""}`;
      return;
    }
    const resultPath = String(correctionForm.elements.namedItem("result_path").value || "").trim();
    const outputRoot = String(correctionForm.elements.namedItem("output_root").value || "").trim();
    if (!resultPath) { status.textContent = "GUI_CORRECTION_RESULT_REQUIRED: Choose a canonical result before skipping correction."; return; }
    if (!outputRoot) { status.textContent = "GUI_CORRECTION_OUTPUT_ROOT_REQUIRED: Choose a correction output root before skipping correction."; return; }
    await reportWorkflowSkip(resultPath, "correction");
    await openManualReviewForResult(resultPath, outputRoot);
    status.textContent = "LLM-assisted correction skipped; this output is now ready for manual review.";
  } catch (error) { status.textContent = error.message; }
});
function updateCorrectionProvider() { const selectedProvider = correctionForm.elements.namedItem("provider").value; const cloud = selectedProvider === "openrouter"; document.querySelector("#openrouter-options").hidden = !cloud; correctionForm.elements.namedItem("allow_remote_endpoint").closest("label").hidden = cloud; correctionForm.elements.namedItem("model").value = cloud ? "google/gemini-2.5-flash" : ""; correctionForm.elements.namedItem("endpoint").value = cloud ? "https://openrouter.ai/api/v1" : selectedProvider === "ollama" ? "http://127.0.0.1:11434" : "http://127.0.0.1:1234/v1"; }
correctionForm.elements.namedItem("provider").addEventListener("change", updateCorrectionProvider);
updateCorrectionProvider();
const correctionProviderSettings = document.createElement("details");
correctionProviderSettings.className = "provider-settings";
const correctionProviderSummary = document.createElement("summary");
correctionProviderSummary.textContent = "Provider settings";
correctionProviderSettings.append(correctionProviderSummary);
const correctionProviderNodes = [correctionForm.querySelector('label[for="correction-provider"]'), correctionForm.elements.namedItem("provider"), correctionForm.querySelector('label[for="correction-model"]'), correctionForm.elements.namedItem("model"), correctionForm.querySelector('label[for="correction-endpoint"]'), correctionForm.elements.namedItem("endpoint"), document.querySelector("#openrouter-options"), correctionForm.elements.namedItem("allow_remote_endpoint").closest("label")];
correctionForm.elements.namedItem("output_root").nextElementSibling.after(correctionProviderSettings);
correctionProviderSettings.append(...correctionProviderNodes);
const correctionModelInput = correctionForm.elements.namedItem("model");
const correctionModelInputLabel = correctionForm.querySelector('label[for="correction-model"]');
correctionModelInputLabel.textContent = "Model ID";
const correctionModelPresetLabel = document.createElement("label");
correctionModelPresetLabel.textContent = "Model";
const correctionModelPreset = document.createElement("select");
correctionModelPreset.innerHTML = '<option value="google/gemini-2.5-flash">Gemini 2.5 Flash (recommended) · input ≈3.33M tok/USD · output ≈400k tok/USD</option><option value="google/gemini-2.5-flash-lite">Gemini 2.5 Flash Lite · input ≈10M tok/USD · output ≈2.5M tok/USD</option><option value="google/gemini-2.5-pro">Gemini 2.5 Pro · input ≈800k tok/USD · output ≈100k tok/USD</option><option value="manual">Enter ID manually</option>';
correctionModelPresetLabel.append(correctionModelPreset);
correctionModelInputLabel.before(correctionModelPresetLabel);
const liveModelDetails = document.createElement("details");
liveModelDetails.className = "live-model-details";
liveModelDetails.innerHTML = '<summary>Check for current models and pricing</summary><p class="field-hint">This makes an external request to the selected provider to read current model availability and listed input/output prices. It does not send transcript text and never runs automatically.</p><button type="button" id="check-model-pricing">Check models and pricing</button><div id="model-pricing-result" role="status"></div>';
correctionModelInput.after(liveModelDetails);
function updateCorrectionModelChoice() { const cloud = correctionForm.elements.namedItem("provider").value === "openrouter"; correctionModelPresetLabel.hidden = !cloud; liveModelDetails.hidden = !cloud; if (!cloud) { correctionModelInputLabel.hidden = false; correctionModelInput.hidden = false; return; } const manual = correctionModelPreset.value === "manual"; correctionModelInputLabel.hidden = !manual; correctionModelInput.hidden = !manual; if (!manual) correctionModelInput.value = correctionModelPreset.value; setProviderCheckState("unknown", "Not checked"); }
correctionModelPreset.addEventListener("change", updateCorrectionModelChoice);
correctionForm.elements.namedItem("provider").addEventListener("change", updateCorrectionModelChoice);
const openRouterKeyButton = document.createElement("button");
openRouterKeyButton.type = "button";
openRouterKeyButton.textContent = "Set an OpenRouter API key";
const providerCheckButton = document.createElement("button");
providerCheckButton.type = "button";
providerCheckButton.textContent = "Check connection";
const providerCheckLight = document.createElement("span");
providerCheckLight.className = "connection-light connection-unknown";
providerCheckLight.setAttribute("aria-hidden", "true");
const providerCheckStatus = document.createElement("span");
providerCheckStatus.setAttribute("role", "status");
providerCheckStatus.textContent = "Not checked";
const providerActions = document.createElement("div");
providerActions.className = "actions";
const providerCheckGroup = document.createElement("span");
providerCheckGroup.className = "provider-connection-check";
providerCheckGroup.append(providerCheckButton, providerCheckLight);
providerActions.append(openRouterKeyButton, providerCheckGroup);
const providerCheckResult = document.createElement("div");
providerCheckResult.className = "connection-status";
const providerCheckLabel = document.createElement("strong");
providerCheckLabel.textContent = "API check";
providerCheckResult.append(providerCheckLabel, providerCheckStatus);
const openRouterKeyStatus = document.createElement("p");
openRouterKeyStatus.className = "field-hint";
openRouterKeyStatus.classList.add("session-secret-status");
openRouterKeyStatus.setAttribute("role", "status");
document.querySelector("#openrouter-options .field-hint").textContent = "Set a key for the active process or save it on local server. The key is shared with browsers connected to that process, but is never written to project files, saved workspaces, or browser storage.";
document.querySelector("#openrouter-options").append(providerActions, providerCheckResult, openRouterKeyStatus);
const openRouterKeyDialog = document.createElement("div");
openRouterKeyDialog.id = "openrouter-key-dialog";
openRouterKeyDialog.className = "credential-dialog";
openRouterKeyDialog.hidden = true;
openRouterKeyDialog.setAttribute("role", "dialog");
openRouterKeyDialog.setAttribute("aria-modal", "true");
openRouterKeyDialog.setAttribute("aria-labelledby", "openrouter-key-dialog-heading");
openRouterKeyDialog.innerHTML = '<div class="credential-dialog-panel"><div class="credential-dialog-heading"><h3 id="openrouter-key-dialog-heading">Set an OpenRouter API key</h3><button type="button" id="close-openrouter-key-icon" aria-label="Close window">×</button></div><p class="notice">Treat API keys as secrets. Use a dedicated key with a low spending limit. Our testing on LLM correction of 20 podcast episodes used substantially less than a $2 limit.</p><p>The key is saved only to this local server. Session-only keys are erased when server stops. You can explicitly save a key in the OS credential store and use it after a restart. ASR, correction and translation share this key; profiles and browser storage never contain it.</p><label for="openrouter-api-key">API key</label><input id="openrouter-api-key" type="password" autocomplete="new-password" spellcheck="false"><div class="actions"><button type="button" class="primary" id="save-openrouter-key">Set session only</button><button type="button" id="check-openrouter-key">Check API key</button><button type="button" id="cancel-openrouter-key">Close window</button></div><p id="openrouter-key-dialog-status" role="status"></p></div>';
document.body.append(openRouterKeyDialog);
let openRouterKeyReturnFocus=null;
let openRouterSessionKeyBusy = false;
function closeOpenRouterKeyDialog() { document.querySelector("#openrouter-api-key").value = ""; openRouterKeyDialog.hidden = true; (openRouterKeyReturnFocus || openRouterKeyButton).focus(); }
function updateOpenRouterKeyStatus() { openRouterKeyStatus.textContent = openRouterKeyConfigured ? "One OpenRouter key is available for ASR, correction and translation on this server. Session memory is cleared on exit; an explicitly saved OS entry remains until removed." : "No API key is configured for this active GUI server process."; }
openRouterKeyButton.addEventListener("click", () => { openRouterKeyReturnFocus=document.activeElement; document.querySelector("#openrouter-api-key").value = ""; document.querySelector("#openrouter-key-dialog-status").textContent = ""; openRouterKeyDialog.hidden = false; document.querySelector("#openrouter-api-key").focus(); });
document.querySelector("#cancel-openrouter-key").addEventListener("click", closeOpenRouterKeyDialog);
document.querySelector("#save-openrouter-key").addEventListener("click", async event => {
  const input = document.querySelector("#openrouter-api-key");
  const status = document.querySelector("#openrouter-key-dialog-status");
  const key = input.value;
  if (openRouterSessionKeyBusy || !key.trim()) return;
  openRouterSessionKeyBusy = true;
  updateSessionKeyButton();
  try {
    await queuePost("/api/v1/credentials/openrouter", {api_key: key}, {trigger: event.currentTarget});
    if (input.value === key) input.value = "";
    openRouterKeyConfigured = true;
    updateOpenRouterKeyStatus();
    status.textContent = "OpenRouter key is active for this session.";
  } catch (error) {
    status.textContent = error.message;
  } finally {
    openRouterSessionKeyBusy = false;
    updateSessionKeyButton();
  }
});
function setProviderCheckState(state, message) { providerCheckLight.className = `connection-light connection-${state}`; providerCheckStatus.textContent = message; }
updateCorrectionModelChoice();
providerCheckButton.addEventListener("click", async () => { const form = new FormData(correctionForm); const reasoning = String(form.get("reasoning_max_tokens") || ""); providerCheckButton.disabled = true; setProviderCheckState("unknown", "Checking…"); try { const payload = await queuePost("/api/v1/corrections/check", {provider: form.get("provider"), model: form.get("model"), endpoint: form.get("endpoint"), allow_remote_endpoint: form.get("allow_remote_endpoint") === "on", reasoning_max_tokens: reasoning === "" ? null : Number(reasoning)}); setProviderCheckState("ok", `API OK · ${payload.model}`); } catch (error) { setProviderCheckState("error", error.message); } finally { providerCheckButton.disabled = false; } });
function compactTokens(value) { if (!value) return "unknown"; if (value >= 1000000) return `${(value / 1000000).toFixed(2).replace(/\.00$/, "")}M`; if (value >= 1000) return `${(value / 1000).toFixed(1).replace(/\.0$/, "")}k`; return String(value); }
document.querySelector("#check-model-pricing").addEventListener("click", async event => { const button = event.currentTarget; const result = document.querySelector("#model-pricing-result"); const modelIds = [...correctionModelPreset.options].map(option => option.value).filter(value => value !== "manual"); button.disabled = true; result.textContent = "Checking current external model data…"; try { const payload = await queuePost("/api/v1/corrections/models", {endpoint: correctionForm.elements.namedItem("endpoint").value, model_ids: modelIds}); const table = document.createElement("table"); table.className = "review-summary-table"; table.innerHTML = "<thead><tr><th>Model</th><th>Availability</th><th>Listed input</th><th>Listed output</th></tr></thead>"; const body = document.createElement("tbody"); for (const item of payload.items) { const row = document.createElement("tr"); const input = item.input ? `$${item.input.usd_per_million}/M · ≈${compactTokens(item.input.tokens_per_usd)} tok/USD` : "Unknown"; const output = item.output ? `$${item.output.usd_per_million}/M · ≈${compactTokens(item.output.tokens_per_usd)} tok/USD` : "Unknown"; for (const value of [item.id, item.available ? "Available" : "Unavailable", input, output]) { const cell = document.createElement("td"); cell.textContent = value; row.append(cell); } body.append(row); } table.append(body); result.replaceChildren(table); } catch (error) { result.textContent = error.message; } finally { button.disabled = false; } });
for (const name of ["provider", "model", "endpoint", "reasoning_max_tokens"]) correctionForm.elements.namedItem(name).addEventListener("change", () => setProviderCheckState("unknown", "Not checked"));
correctionForm.addEventListener("submit", async event => { event.preventDefault(); const submit = document.querySelector("#generate-correction"); const submitLabel = submit.textContent; const form = new FormData(correctionForm); const root = String(form.get("output_root") || "").replace(/[\\/]+$/, ""); const reasoning = String(form.get("reasoning_max_tokens") || ""); const request = {result_path: form.get("result_path"), output_directory: `${root}/correction-candidates`, resume_directory: `${root}/correction-state`, fresh_generation: form.get("fresh_generation") === "on", provider: form.get("provider"), model: form.get("model"), endpoint: form.get("endpoint"), allow_remote_endpoint: form.get("allow_remote_endpoint") === "on", allow_cloud: form.get("provider") === "openrouter", reasoning_max_tokens: reasoning === "" ? null : Number(reasoning), dictionary_path: form.get("dictionary_path"), project_id: form.get("project_id"), confirmed: form.get("confirmed") === "on"}; if (correctionForm.elements.namedItem("fresh_generation")) correctionForm.elements.namedItem("fresh_generation").checked = false; const status = document.querySelector("#correction-status"); const result = document.querySelector("#correction-result"); const summary = document.querySelector("#correction-summary"); correctionCandidate = null; document.querySelector("#review-correction").disabled = true; submit.disabled = true; submit.textContent = "Generating correction…"; status.textContent = "Correction is running; do not close the server."; result.textContent = ""; summary.replaceChildren(); try { const payload = await queuePost("/api/v1/corrections/generate", request); correctionCandidate = {...payload, output_root: root}; status.textContent = payload.execution?.saved_responses_only ? "Saved model responses were reused; no new model response was requested. Select a new correction attempt to call the model again." : Object.entries(payload.statistics || {}).some(([key,value]) => !["source_tokens", "revision_tokens", "unchanged", "alignment_warnings", "speaker_changes"].includes(key) && value > 0) ? "Non-final correction candidate generated; manual review is required." : "The model returned the text unchanged; manual review is still required."; result.textContent = JSON.stringify(payload, null, 2); const table = document.createElement("table"); table.className = "review-summary-table"; const dictionary = payload.dictionary ? `${payload.dictionary.dictionary_id} · ${payload.dictionary.sha256}` : "None"; const rows = [["Final", "No — manual review required"], ["Candidate", shortName(payload.candidate_path)], ["Provider", payload.provider], ["Model", payload.model], ["Dictionary", dictionary], ["Changes", (payload.statistics?.substitutions || 0) + (payload.statistics?.insertions || 0) + (payload.statistics?.deletions || 0)], ["Warnings", payload.warnings?.length || 0]]; const body = document.createElement("tbody"); for (const [label, value] of rows) { const row = document.createElement("tr"); const heading = document.createElement("th"); heading.scope = "row"; heading.textContent = label; const cell = document.createElement("td"); cell.textContent = String(value); row.append(heading, cell); body.append(row); } if (payload.execution) { const row = document.createElement("tr"); const th = document.createElement("th"); th.textContent = "New API responses"; const td = document.createElement("td"); td.textContent = String(payload.execution.new_api_responses); row.append(th,td); body.append(row); } table.append(body); summary.append(table); document.querySelector("#review-correction").disabled = false; } catch (error) { status.textContent = error.message; await reportWorkflowError(String(request.result_path || ""), "correction", error); } finally { submit.disabled = false; submit.textContent = submitLabel; } });
const translationForm = document.querySelector("#translation-workflow");
const skipTranslation = document.createElement("button");
skipTranslation.type = "button";
skipTranslation.id = "skip-translation";
skipTranslation.textContent = "Skip LLM-assisted translation";
translationForm.prepend(skipTranslation);
skipTranslation.addEventListener("click", async () => {
  const status = document.querySelector("#translation-status");
  const selected = stageQueueJobs.filter(job => (
    stageQueueSelections.translation.has(job.job_id)
    && stageQueueItemIsActionable(job, "translation")
  ));
  if (selected.length) {
    const skipped = [];
    const failed = [];
    for (const job of selected) {
      try {
        await reportWorkflowSkip(job.result_path, "assisted_translation");
        skipped.push(job);
      } catch (error) { failed.push(`${shortName(job.result_path)}: ${error.message}`); }
      stageQueueSelections.translation.delete(job.job_id);
    }
    jobsSignature = "";
    await refreshJobs();
    translationForm.elements.namedItem("result_path").value = "";
    translationForm.elements.namedItem("source_revision_path").value = "";
    translationForm.elements.namedItem("output_root").value = "";
    status.textContent = `Skipped LLM-assisted translation for ${skipped.length} selected output${skipped.length === 1 ? "" : "s"}. ${failed.length ? `Errors: ${failed.join("; ")}` : "Use each semantic review queue row for manual translation."}`;
    if (!skipped.length) return;
    const first = skipped[0];
    const requestedCandidate = {
      result_path: first.result_path,
      revision_path: first.workflow?.review?.path || "",
      candidate_path: "",
      output_root: first.output_directory,
      target_language: first.language === "pl" ? "en" : first.language === "en" ? "pl" : String(translationForm.elements.namedItem("target_language").value || ""),
    };
    await openEnhancedTranslationReview(requestedCandidate);
    return;
  }
  const resultPath = String(translationForm.elements.namedItem("result_path").value || "");
  const root = String(translationForm.elements.namedItem("output_root").value || "").replace(/[\\/]+$/, "");
  if (!resultPath) { status.textContent = "GUI_TRANSLATION_RESULT_REQUIRED: Choose a canonical result before starting manual translation."; return; }
  if (!root) { status.textContent = "GUI_TRANSLATION_OUTPUT_REQUIRED: Choose a translation output root before starting manual translation."; return; }
  const requestedCandidate = {result_path: resultPath, revision_path: String(translationForm.elements.namedItem("source_revision_path").value || ""), candidate_path: "", output_root: root, target_language: String(translationForm.elements.namedItem("target_language").value || "")};
  document.querySelector("#translation-result").textContent = "";
  document.querySelector("#translation-summary").replaceChildren();
  document.querySelector("#review-translation").disabled = false;
  try {
    await reportWorkflowSkip(resultPath, "assisted_translation");
    const opened = await openEnhancedTranslationReview(requestedCandidate);
    if (opened) status.textContent = "LLM-assisted translation skipped. An editable manual translation review is open below; save, preview, verify, apply, and optionally export it.";
  } catch (error) { status.textContent = error.message; }
});
let translationCandidate = null;
let translationReview = null;
let appliedTranslation = "";
let reviewDocument = null;
let reviewDirty = false;
let appliedRevisionPath = "";
let reviewSourceRevisionPath = "";
let reviewSectionIndex = 0;
const reviewForm = document.querySelector("#review-workflow");
const reviewStatus = document.querySelector("#review-status");
const reviewResult = document.querySelector("#review-result");
const reviewSummary = document.querySelector("#review-summary");
const reviewStorageKey = "ewp-active-review-v1";
const proceedToTranslation = document.createElement("button");
proceedToTranslation.type = "button";
proceedToTranslation.id = "proceed-to-translation";
proceedToTranslation.className = "primary";
proceedToTranslation.textContent = "Proceed to translation";
proceedToTranslation.disabled = true;
proceedToTranslation.title = "Apply a verified immutable revision before proceeding to translation.";
document.querySelector("#export-review").after(proceedToTranslation);
function joinedPath(root, child) { return `${root.replace(/[\\/]+$/, "")}/${child}`; }
function updateReviewDirectories() { const custom = document.querySelector("#custom-review-paths").checked; document.querySelector("#custom-review-directories").hidden = !custom; if (custom) return; const root = reviewForm.elements.namedItem("project_output_directory").value.trim(); reviewForm.elements.namedItem("review_output_directory").value = root ? joinedPath(root, "reviews") : ""; reviewForm.elements.namedItem("revision_output_directory").value = root ? joinedPath(root, "revisions") : ""; reviewForm.elements.namedItem("export_output_directory").value = root ? joinedPath(root, "exports") : ""; }
function reviewValue(name) { updateReviewDirectories(); return reviewForm.elements.namedItem(name).value; }
function persistReview() { if (!reviewDocument) return; localStorage.setItem(reviewStorageKey, JSON.stringify({result_path: reviewDocument.result_path, review_path: reviewDocument.review_path, project_output_directory: reviewValue("project_output_directory"), review_output_directory: reviewValue("review_output_directory"), revision_output_directory: reviewValue("revision_output_directory"), export_output_directory: reviewValue("export_output_directory"), custom_paths: document.querySelector("#custom-review-paths").checked, applied_revision_path: appliedRevisionPath, source_revision_path: reviewSourceRevisionPath})); }
async function rememberReviewSession() { if (!reviewDocument) return; await postReview("session/save", {project_output_directory: reviewValue("project_output_directory"), result_path: reviewDocument.result_path, review_path: reviewDocument.review_path, review_output_directory: reviewValue("review_output_directory"), revision_output_directory: reviewValue("revision_output_directory"), export_output_directory: reviewValue("export_output_directory"), applied_revision_path: appliedRevisionPath, source_revision_path: reviewSourceRevisionPath}, {feedback: false}); }
async function preserveActiveReviewBeforeSwitch() { if (!reviewDocument) return; if (reviewDirty) await saveReviewDraft(); else { persistReview(); await rememberReviewSession(); } }
function resetActiveReviewState(message = "No review is open.") { reviewDocument = null; reviewDirty = false; appliedRevisionPath = ""; reviewSourceRevisionPath = ""; reviewSectionIndex = 0; reviewForm.elements.namedItem("verified").checked = false; document.querySelector("#review-identity").textContent = ""; document.querySelector("#review-navigation").hidden = true; document.querySelector("#review-editor").replaceChildren(); document.querySelector("#save-review").disabled = true; document.querySelector("#preview-review").disabled = true; lockReviewPublication(); setReviewStatus(message); }
function loadReviewSessionPayload(payload, message) { const session = payload.session; reviewForm.elements.namedItem("result_path").value = session.result_path; const root = reviewForm.elements.namedItem("project_output_directory").value; const standard = ["review_output_directory", "revision_output_directory", "export_output_directory"].every(name => session[name] === joinedPath(root, name.replace("_output_directory", "s"))); document.querySelector("#custom-review-paths").checked = !standard; for (const name of ["review_output_directory", "revision_output_directory", "export_output_directory"]) reviewForm.elements.namedItem(name).value = session[name]; updateReviewDirectories(); reviewSourceRevisionPath = session.source_revision_path || ""; renderReview(payload); appliedRevisionPath = session.applied_revision_path || ""; if (appliedRevisionPath) { const exportButton = document.querySelector("#export-review"); exportButton.disabled = false; exportButton.title = "Export publication files from the applied verified revision."; } persistReview(); setReviewStatus(message, payload); showReviewSummary([["Publication", appliedRevisionPath ? "Immutable revision already written" : "None — restored editable draft"], ["Review file", shortName(payload.review_path)], ["Session file", shortName(payload.session_path)]]); }
async function openManualReviewForResult(resultPath, outputRoot, sourceRevisionPath = "") { try { await preserveActiveReviewBeforeSwitch(); resetActiveReviewState(); reviewForm.elements.namedItem("result_path").value = resultPath; reviewForm.elements.namedItem("project_output_directory").value = outputRoot; document.querySelector("#custom-review-paths").checked = false; updateReviewDirectories(); try { const restored = await postReview("session/restore", {project_output_directory: outputRoot, result_path: resultPath}); loadReviewSessionPayload(restored, "Saved review for this output restored."); } catch (error) { if (!error.message.startsWith("GUI_REVIEW_SESSION_NOT_FOUND")) throw error; reviewSourceRevisionPath = sourceRevisionPath; const payload = await postReview("prepare", {result_path: reviewValue("result_path"), review_output_directory: reviewValue("review_output_directory"), source_revision_path: reviewSourceRevisionPath}); reviewSourceRevisionPath = payload.source_revision_path || ""; renderReview(payload); persistReview(); await rememberReviewSession(); setReviewStatus("Editable review prepared", {review_path: payload.review_path, source: payload.source_verification}); showReviewSummary([["Publication", "None — editable draft only"], ["Review file", shortName(payload.review_path)], ["Source", payload.source_verification]]); } guiScrollTo(document.querySelector("#review-heading"), {behavior: "smooth", block: "start"}); } catch (error) { setReviewStatus(error.message); guiScrollTo(document.querySelector("#review-heading"), {behavior: "smooth", block: "start"}); } }
async function restoreReview() { const raw = localStorage.getItem(reviewStorageKey); if (!raw) return; try { const saved = JSON.parse(raw); reviewForm.elements.namedItem("result_path").value = saved.result_path || ""; reviewForm.elements.namedItem("project_output_directory").value = saved.project_output_directory || ""; document.querySelector("#custom-review-paths").checked = saved.custom_paths === true; for (const name of ["review_output_directory", "revision_output_directory", "export_output_directory"]) reviewForm.elements.namedItem(name).value = saved[name] || ""; updateReviewDirectories(); const payload = await postReview("load", {result_path: saved.result_path, review_path: saved.review_path}); reviewSourceRevisionPath = saved.source_revision_path || ""; renderReview(payload); appliedRevisionPath = saved.applied_revision_path || ""; if (appliedRevisionPath) { const exportButton = document.querySelector("#export-review"); exportButton.disabled = false; exportButton.title = "Export publication files from the applied verified revision."; setReviewStatus("Saved applied review restored", payload); showReviewSummary([["Publication", "Immutable revision already written"], ["Revision file", shortName(appliedRevisionPath)], ["Review file", shortName(payload.review_path)]]); } else { setReviewStatus("Saved review restored; preview is required again", payload); showReviewSummary([["Publication", "None — restored editable draft"], ["Review file", shortName(payload.review_path)], ["Source", payload.source_verification]]); } } catch (error) { localStorage.removeItem(reviewStorageKey); setReviewStatus(`GUI_REVIEW_RESTORE_FAILED: ${error.message}`); } }
async function postReview(action, body, options = {}) { const payload = action === "save" && reviewDocument ? {...body, join_sections:reviewDocument.join_sections === true, speaker_labels: reviewDocument.speaker_labels} : body; return queuePost(`/api/v1/reviews/${action}`, payload, options); }
function setReviewStatus(message, payload = null) { reviewStatus.textContent = message; reviewSummary.replaceChildren(); reviewResult.textContent = payload ? JSON.stringify(payload, null, 2) : ""; document.querySelector("#review-raw").open = false; }
function showReviewSummary(entries) { const table = document.createElement("table"); table.className = "review-summary-table"; table.innerHTML = "<thead><tr><th>Review check</th><th>Result</th></tr></thead>"; const body = document.createElement("tbody"); for (const [label, value] of entries) { const row = document.createElement("tr"); const heading = document.createElement("th"); heading.scope = "row"; heading.textContent = label; const cell = document.createElement("td"); cell.textContent = String(value); row.append(heading, cell); body.append(row); } table.append(body); reviewSummary.replaceChildren(table); }
function markReviewDirty() { reviewDirty = true; appliedRevisionPath = ""; const apply = document.querySelector("#apply-review"); const exportButton = document.querySelector("#export-review"); apply.disabled = true; apply.title = "Preview the current draft before applying."; exportButton.disabled = true; exportButton.title = "Apply a verified immutable revision before exporting."; lockTranslationHandoff(); reviewForm.elements.namedItem("verified").checked = false; }
function lockTranslationHandoff() { proceedToTranslation.disabled = true; proceedToTranslation.title = "Apply a verified immutable revision before proceeding to translation."; }
function unlockTranslationHandoff() { proceedToTranslation.disabled = false; proceedToTranslation.title = "Fill translation source fields from this verified revision."; }
function lockReviewPublication() { const apply = document.querySelector("#apply-review"); const exportButton = document.querySelector("#export-review"); apply.disabled = true; apply.title = "Preview the current draft before applying."; exportButton.disabled = true; exportButton.title = "Apply a verified immutable revision before exporting."; lockTranslationHandoff(); }
new MutationObserver(() => { if (appliedRevisionPath && !document.querySelector("#export-review").disabled) unlockTranslationHandoff(); else lockTranslationHandoff(); }).observe(document.querySelector("#export-review"), {attributes: true, attributeFilter: ["disabled"]});
function updateReviewSections() { const sections = [...document.querySelectorAll(".review-anchor")]; const layout = document.querySelector("#review-layout").value; if (!sections.length) return; reviewSectionIndex = Math.max(0, Math.min(reviewSectionIndex, sections.length - 1)); sections.forEach((section, index) => { section.hidden = layout === "one" && index !== reviewSectionIndex; }); document.querySelector("#review-position").textContent = layout === "one" ? `Section ${reviewSectionIndex + 1} of ${sections.length}` : `${sections.length} sections`; document.querySelector("#previous-review-section").disabled = layout !== "one" || reviewSectionIndex === 0; document.querySelector("#next-review-section").disabled = layout !== "one" || reviewSectionIndex === sections.length - 1; }
function renderReviewSpeakerLabels(document) { const fieldset = window.document.querySelector("#review-speaker-names"); const container = window.document.querySelector("#review-speaker-labels"); container.replaceChildren(); for (const speakerId of document.speakers) { const label = window.document.createElement("label"); label.textContent = `${speakerId} display name`; const input = window.document.createElement("input"); input.type = "text"; input.value = document.speaker_labels?.[speakerId] || speakerId; input.dataset.speakerId = speakerId; input.autocomplete = "off"; label.append(input); container.append(label); } fieldset.hidden = document.speakers.length === 0; }
document.querySelector("#review-speaker-labels").addEventListener("input", event => { const input = event.target; if (!(input instanceof HTMLInputElement) || !reviewDocument) return; const speakerId = input.dataset.speakerId; if (!speakerId) return; reviewDocument.speaker_labels[speakerId] = input.value; for (const option of document.querySelectorAll(`#review-editor select option[value="${speakerId}"]`)) option.textContent = `${input.value || speakerId} (${speakerId})`; markReviewDirty(); });
new MutationObserver(() => { if (reviewDocument) renderReviewSpeakerLabels(reviewDocument); else { document.querySelector("#review-speaker-names").hidden = true; document.querySelector("#review-speaker-labels").replaceChildren(); } }).observe(document.querySelector("#review-editor"), {childList: true});
// A draft save normalizes whitespace. Keep the live editor and its event bindings
// when that is the only difference, including a space just typed before a pause.
function normalizedReviewFields(value) {
  const normalize = text => text.trim().replace(/\s+/gu, " ");
  return JSON.stringify([
    value.anchors.map(anchor => [
      anchor.first_word_id, anchor.last_word_id,
      anchor.blocks.map(block => [block.speaker_id, normalize(block.text)]),
    ]),
    Object.entries(value.speaker_labels || {}).sort().map(([id, name]) => [id, normalize(name)]),
  ]);
}

async function saveReviewDraft() {
  const active = reviewDocument;
  const section = reviewSectionIndex;
  const editableSnapshot = value => JSON.stringify([value.anchors.map(({first_word_id,last_word_id,blocks})=>({first_word_id,last_word_id,blocks})), value.speaker_labels]);
  const snapshot = editableSnapshot(active);
  const payload = await postReview("save", {result_path: active.result_path, review_path: active.review_path, review_sha256: active.review_sha256, anchors: active.anchors}, {feedback: !workspaceAutosaveBusy});
  if (reviewDocument !== active) throw new Error("GUI_REVIEW_ACTIVE_CHANGED: The active review changed while saving. Reopen the requested recording.");
  if (editableSnapshot(active) !== snapshot) {
    active.review_sha256 = payload.review_sha256;
    persistReview();
    scheduleAutomaticWorkspaceSave();
    throw new Error("GUI_REVIEW_CHANGED_DURING_SAVE: The earlier draft was saved. Newer edits remain open; save and preview them again.");
  }
  if (editableSnapshot(payload) === snapshot || normalizedReviewFields(payload) === normalizedReviewFields(active)) {
    const anchors = active.anchors;
    payload.anchors.forEach((anchor,index)=>Object.assign(anchors[index], anchor, {blocks:anchors[index].blocks}));
    Object.assign(active, payload, {anchors, speaker_labels: active.speaker_labels});
    document.dispatchEvent(new Event("ewp-review-metadata"));
    reviewDirty = false;
    appliedRevisionPath = "";
    reviewForm.elements.namedItem("verified").checked = false;
    lockReviewPublication();
  } else {
    renderReview(payload);
    reviewSectionIndex = section;
    updateReviewSections();
  }
  persistReview(); await rememberReviewSession(); return payload;
}
function renderReview(document, dirty = false) { reviewDocument = document; reviewDirty = dirty; appliedRevisionPath = ""; reviewSectionIndex = 0; reviewForm.elements.namedItem("verified").checked = false; const identity = window.document.querySelector("#review-identity"); identity.textContent = `${document.job_id} · ${document.language} · source: ${document.source_verification}`; const editor = window.document.querySelector("#review-editor"); editor.replaceChildren(); document.anchors.forEach((anchor, anchorIndex) => { const group = window.document.createElement("fieldset"); group.className = "review-anchor"; const legend = window.document.createElement("legend"); legend.textContent = `Transcript section ${anchorIndex + 1}`; group.append(legend); anchor.blocks.forEach((block, blockIndex) => { const row = window.document.createElement("div"); row.className = "review-block"; const speakerLabel = window.document.createElement("label"); speakerLabel.textContent = "Speaker"; const speaker = window.document.createElement("select"); for (const speakerId of document.speakers) { const option = window.document.createElement("option"); const label = document.speaker_labels?.[speakerId]; option.value = speakerId; option.textContent = label ? `${label} (${speakerId})` : speakerId; option.selected = speakerId === block.speaker_id; speaker.append(option); } speaker.addEventListener("change", () => { block.speaker_id = speaker.value; markReviewDirty(); }); speakerLabel.append(speaker); const textLabel = window.document.createElement("label"); textLabel.textContent = "Transcript text"; const text = window.document.createElement("textarea"); text.spellcheck = false; text.value = block.text; text.addEventListener("input", () => { block.text = text.value; markReviewDirty(); }); textLabel.append(text); const controls = window.document.createElement("div"); controls.className = "review-block-controls"; const split = window.document.createElement("button"); split.type = "button"; split.className = "review-isolate"; split.textContent = "Separate selected text"; split.title = "Select complete words or a sentence, then isolate that selected text for separate speaker assignment."; const separateSelectedText = () => { let start = text.selectionStart; let end = text.selectionEnd; const value = text.value; while (start < end && /\s/.test(value.charAt(start))) start += 1; while (end > start && /\s/.test(value.charAt(end - 1))) end -= 1; const before = value.slice(0, start).trim(); const selected = value.slice(start, end); const after = value.slice(end).trim(); const startsWithTerminalPunctuation = ".!?".includes(value.charAt(start)) && /\s/.test(value.charAt(start + 1)); const startsAtBoundary = start === 0 || /\s/.test(value.charAt(start - 1)) || startsWithTerminalPunctuation; const endsAtBoundary = end === value.length || /\s/.test(value.charAt(end)); if (!selected || !startsAtBoundary || !endsAtBoundary) { setReviewStatus("GUI_REVIEW_SELECTION_REQUIRED: Select one or more complete words or a sentence before separating it."); text.focus(); return; } const replacement = []; if (before) replacement.push({speaker_id: block.speaker_id, text: before}); replacement.push({speaker_id: block.speaker_id, text: selected}); if (after) replacement.push({speaker_id: block.speaker_id, text: after}); const selectedIndex = blockIndex + (before ? 1 : 0); anchor.blocks.splice(blockIndex, 1, ...replacement); markReviewDirty(); renderReview(document, true); reviewSectionIndex = anchorIndex; updateReviewSections(); [...editor.querySelectorAll(".review-anchor")][anchorIndex]?.querySelectorAll("select")[selectedIndex]?.focus(); setReviewStatus("Selected text isolated. Choose its speaker, then save the draft."); }; let separatedByPointer = false; split.addEventListener("pointerdown", event => { event.preventDefault(); separatedByPointer = true; separateSelectedText(); }); split.addEventListener("click", () => { if (!separatedByPointer) separateSelectedText(); }); const merge = window.document.createElement("button"); merge.type = "button"; merge.className = "review-merge"; merge.dataset.anchorIndex = String(anchorIndex); merge.dataset.blockIndex = String(blockIndex); merge.textContent = "Merge with previous block"; merge.disabled = anchorIndex === 0 && blockIndex === 0; merge.title = merge.disabled ? "There is no earlier block in this recording." : "Append this entire block to the previous block. Set the previous block's speaker first if needed."; controls.append(split, merge); row.append(speakerLabel, textLabel, controls); group.append(row); }); editor.append(group); }); window.document.querySelector("#review-navigation").hidden = false; const layout = window.document.querySelector("#review-layout"); layout.value = localStorage.getItem("ewp-review-layout") || "one"; updateReviewSections(); window.document.querySelector("#save-review").disabled = false; window.document.querySelector("#preview-review").disabled = false; lockReviewPublication(); }
function reviewBlockPosition(button) { const row = button.closest(".review-block"); const anchorElement = row?.closest(".review-anchor"); const anchorIndex = [...document.querySelectorAll(".review-anchor")].indexOf(anchorElement); const blockIndex = anchorElement ? [...anchorElement.querySelectorAll(".review-block")].indexOf(row) : -1; return {row, anchorIndex, blockIndex}; }
function separateSelectedReviewText(button) { const {row, anchorIndex, blockIndex} = reviewBlockPosition(button); const text = row?.querySelector("textarea"); const anchor = reviewDocument?.anchors?.[anchorIndex]; const block = anchor?.blocks?.[blockIndex]; if (!text || !anchor || !block) { setReviewStatus("GUI_REVIEW_STRUCTURE_INVALID: The selected review block is no longer available."); return; } let start = text.selectionStart; let end = text.selectionEnd; const value = text.value; while (start < end && /\s/.test(value.charAt(start))) start += 1; while (end > start && /\s/.test(value.charAt(end - 1))) end -= 1; const startsWithTerminalPunctuation = ".!?".includes(value.charAt(start)) && /\s/.test(value.charAt(start + 1)); const startsAtBoundary = start === 0 || /\s/.test(value.charAt(start - 1)) || startsWithTerminalPunctuation; const endsAtBoundary = end === value.length || /\s/.test(value.charAt(end)); let before = value.slice(0, start).trim(); let selected = value.slice(start, end); const after = value.slice(end).trim(); if (startsWithTerminalPunctuation && before) { before = `${before}${selected.charAt(0)}`; selected = selected.slice(1).trimStart(); } if (!selected || !startsAtBoundary || !endsAtBoundary) { setReviewStatus("GUI_REVIEW_SELECTION_REQUIRED: Select one or more complete words or a sentence before separating it."); text.focus(); return; } const replacement = []; if (before) replacement.push({speaker_id: block.speaker_id, text: before}); replacement.push({speaker_id: block.speaker_id, text: selected}); if (after) replacement.push({speaker_id: block.speaker_id, text: after}); const selectedIndex = blockIndex + (before ? 1 : 0); anchor.blocks.splice(blockIndex, 1, ...replacement); markReviewDirty(); renderReview(reviewDocument, true); reviewSectionIndex = anchorIndex; updateReviewSections(); [...document.querySelectorAll(".review-anchor")][anchorIndex]?.querySelectorAll("select")[selectedIndex]?.focus(); setReviewStatus("Selected text isolated. Choose its speaker, then save the draft."); }
async function mergeReviewBlock(button) {
  const {row, anchorIndex, blockIndex} = reviewBlockPosition(button);
  if (!reviewDocument || !row || (anchorIndex === 0 && blockIndex === 0)) return;
  const previousTop = row.getBoundingClientRect().top;
  const reviewPath = reviewDocument.review_path;
  const crossesSection = blockIndex === 0;
  try {
    if (reviewDirty) await saveReviewDraft();
    if (reviewDocument?.review_path !== reviewPath) return;
    const anchors = reviewDocument.anchors;
    const anchor = anchors[anchorIndex];
    const targetIndex = crossesSection ? anchorIndex - 1 : anchorIndex;
    const target = anchors[targetIndex];
    const previousIndex = crossesSection ? target?.blocks.length - 1 : blockIndex - 1;
    const previous = target?.blocks[previousIndex];
    const current = anchor?.blocks[blockIndex];
    if (!previous || !current) throw new Error("GUI_REVIEW_STRUCTURE_INVALID: The selected review blocks are no longer available.");
    if (previous.speaker_id !== current.speaker_id) {
      const label = id => reviewDocument.speaker_labels?.[id] || id;
      const message = guiUiText("The speakers differ. Assign the joined text to the previous speaker?");
      if (!window.confirm(message + "\n" + label(current.speaker_id) + " → " + label(previous.speaker_id))) return;
    }
    recordReviewHistory();
    previous.text = `${previous.text.trimEnd()} ${current.text.trimStart()}`;
    anchor.blocks.splice(blockIndex, 1);
    if (crossesSection) {
      target.blocks.push(...anchor.blocks);
      target.last_word_id = anchor.last_word_id;
      target.end_ms = anchor.end_ms;
      anchors.splice(anchorIndex, 1);
      reviewDocument.join_sections = true;
    }
    markReviewDirty();
    renderReview(reviewDocument, true);
    reviewSectionIndex = targetIndex;
    updateReviewSections();
    focusReviewBlock(targetIndex, previousIndex, "textarea", previousTop);
    setReviewStatus("Entire block merged with the previous block. Save the draft before previewing.");
  } catch (error) { setReviewStatus(error.message); }
}
document.querySelector("#review-editor").addEventListener("pointerdown", event => { const button = event.target.closest("button"); if (button?.classList.contains("review-isolate")) { event.preventDefault(); event.stopImmediatePropagation(); } }, true);
document.querySelector("#review-editor").addEventListener("click", event => { const button = event.target.closest("button"); if (!button) return; if (button.classList.contains("review-isolate")) { event.preventDefault(); event.stopImmediatePropagation(); separateSelectedReviewText(button); return; } if (button.classList.contains("review-merge")) { event.preventDefault(); event.stopImmediatePropagation(); void mergeReviewBlock(button); } }, true);
document.querySelector("#review-project-path").addEventListener("input", updateReviewDirectories);
document.querySelector("#custom-review-paths").addEventListener("change", updateReviewDirectories);
async function prepareCurrentReview() { if (reviewDocument) { setReviewStatus("GUI_REVIEW_ACTIVE: Clear the current review before preparing another one."); return; } try { const payload = await postReview("prepare", {result_path: reviewValue("result_path"), review_output_directory: reviewValue("review_output_directory"), source_revision_path: reviewSourceRevisionPath}); reviewSourceRevisionPath = payload.source_revision_path || ""; renderReview(payload); persistReview(); await rememberReviewSession(); setReviewStatus("Editable review prepared", {review_path: payload.review_path, source: payload.source_verification}); showReviewSummary([["Publication", "None — editable draft only"], ["Review file", shortName(payload.review_path)], ["Source", payload.source_verification]]); } catch (error) { setReviewStatus(error.message); } }
document.querySelector("#review-correction").addEventListener("click", () => { if (!correctionCandidate) return; if (reviewDocument) { setReviewStatus("GUI_REVIEW_ACTIVE: Clear the current review before opening the correction candidate."); guiScrollTo(document.querySelector("#review-heading"), {behavior: "smooth", block: "start"}); return; } reviewForm.elements.namedItem("result_path").value = correctionCandidate.result_path; reviewForm.elements.namedItem("project_output_directory").value = correctionCandidate.output_root; document.querySelector("#custom-review-paths").checked = false; updateReviewDirectories(); reviewSourceRevisionPath = correctionCandidate.candidate_path; void prepareCurrentReview(); guiScrollTo(document.querySelector("#review-heading"), {behavior: "smooth", block: "start"}); });
document.querySelector("#restore-review").addEventListener("click", async () => { if (reviewDocument) { setReviewStatus("GUI_REVIEW_ACTIVE: Clear the current review before restoring another one."); return; } try { const root = reviewValue("project_output_directory"); const payload = await postReview("session/restore", {project_output_directory: root, result_path: reviewValue("result_path")}); const session = payload.session; reviewForm.elements.namedItem("result_path").value = session.result_path; const standard = ["review_output_directory", "revision_output_directory", "export_output_directory"].every(name => session[name] === joinedPath(root, name.replace("_output_directory", "s"))); document.querySelector("#custom-review-paths").checked = !standard; for (const name of ["review_output_directory", "revision_output_directory", "export_output_directory"]) reviewForm.elements.namedItem(name).value = session[name]; updateReviewDirectories(); reviewSourceRevisionPath = session.source_revision_path || ""; renderReview(payload); appliedRevisionPath = session.applied_revision_path || ""; if (appliedRevisionPath) { const exportButton = document.querySelector("#export-review"); exportButton.disabled = false; exportButton.title = "Export publication files from the applied verified revision."; } persistReview(); setReviewStatus(appliedRevisionPath ? "Saved applied review restored from disk" : "Saved review restored from disk; preview is required again", payload); showReviewSummary([["Publication", appliedRevisionPath ? "Immutable revision already written" : "None — restored editable draft"], ["Review file", shortName(payload.review_path)], ["Session file", shortName(payload.session_path)]]); } catch (error) { setReviewStatus(error.message); } });
document.querySelector("#clear-review").addEventListener("click", () => { if (reviewDocument && !window.confirm("Clear the current review from this browser? Saved review files will remain on disk.")) return; reviewDocument = null; reviewDirty = false; appliedRevisionPath = ""; reviewSourceRevisionPath = ""; reviewSectionIndex = 0; localStorage.removeItem(reviewStorageKey); reviewForm.elements.namedItem("verified").checked = false; document.querySelector("#review-identity").textContent = ""; document.querySelector("#review-navigation").hidden = true; document.querySelector("#review-editor").replaceChildren(); document.querySelector("#save-review").disabled = true; document.querySelector("#preview-review").disabled = true; lockReviewPublication(); setReviewStatus("Current review cleared from the browser. Saved files were not deleted."); });
document.querySelector("#review-layout").addEventListener("change", event => { localStorage.setItem("ewp-review-layout", event.currentTarget.value); updateReviewSections(); });
document.querySelector("#previous-review-section").addEventListener("click", () => { reviewSectionIndex -= 1; updateReviewSections(); });
document.querySelector("#next-review-section").addEventListener("click", () => { reviewSectionIndex += 1; updateReviewSections(); });
document.querySelector("#save-review").addEventListener("click", async () => { if (!reviewDocument) return; try { const payload = await saveReviewDraft(); setReviewStatus("Draft saved; preview is required again", {review_path: payload.review_path, review_sha256: payload.review_sha256}); } catch (error) { setReviewStatus(error.message); } });
new MutationObserver(() => { if (activeWorkspaceId && reviewStatus.textContent.startsWith("Draft saved;")) document.querySelector("#save-workspace").click(); }).observe(reviewStatus, {childList: true, characterData: true, subtree: true});
document.querySelector("#preview-review").addEventListener("click", async () => {
  if (!reviewDocument) return;
  try {
    if (reviewDirty) await saveReviewDraft();
    const payload = await postReview("preview", {result_path: reviewDocument.result_path, review_path: reviewDocument.review_path, source_revision_path: reviewSourceRevisionPath});
    const statistics = payload.statistics || {};
    const changes = ["substitutions", "merges", "splits", "insertions", "deletions", "punctuation_only_changes", "speaker_changes"].reduce((total, key) => total + (statistics[key] || 0), 0);
    const apply = document.querySelector("#apply-review");
    apply.disabled = Boolean(appliedRevisionPath);
    apply.title = appliedRevisionPath ? "This saved review has already been applied." : "Publish this exact previewed draft as an immutable verified revision.";
    setReviewStatus(appliedRevisionPath ? "Preview passed; this review is already published" : "Preview passed; review remains unpublished", payload);
    showReviewSummary([["Publication", appliedRevisionPath ? "Immutable revision already written" : "None — validation only"], ["Planned revision", payload.revision_number], ["Source tokens", statistics.source_tokens], ["Revision tokens", statistics.revision_tokens], ["Changes", changes], ["Speaker changes", statistics.speaker_changes || 0], ["Alignment warnings", statistics.alignment_warnings || 0], ["Warnings", payload.warnings?.length || 0]]);
  } catch (error) { setReviewStatus(error.message); }
});
document.querySelector("#apply-review").addEventListener("click", async () => { if (!reviewDocument) return; if (!requireGuiVerification(reviewForm.elements.namedItem("verified"), document.querySelector("#review-status"), "Confirm that you manually verified the text before saving and preparing for export.", "GUI_REVIEW_REQUEST_INVALID")) return; try { const payload = await postReview("apply", {result_path: reviewDocument.result_path, review_path: reviewDocument.review_path, revision_output_directory: reviewValue("revision_output_directory"), source_revision_path: reviewSourceRevisionPath, confirmed: reviewForm.elements.namedItem("verified").checked}); appliedRevisionPath = payload.revision_path; const apply = document.querySelector("#apply-review"); apply.disabled = true; apply.title = "This saved review has already been applied."; const exportButton = document.querySelector("#export-review"); exportButton.disabled = false; exportButton.title = "Export publication files from the applied verified revision."; unlockTranslationHandoff(); persistReview(); await rememberReviewSession(); setReviewStatus("Verified immutable revision applied", payload); void refreshJobs(); showReviewSummary([["Publication", "Immutable revision written"], ["Revision", payload.revision_number], ["Revision file", shortName(payload.revision_path)], ["Warnings", payload.warnings?.length || 0]]); } catch (error) { setReviewStatus(error.message); await reportWorkflowError(reviewDocument.result_path, "review", error); } });
document.querySelector("#export-review").addEventListener("click", async () => { if (!reviewDocument || !appliedRevisionPath) return; const formats = [...reviewForm.querySelectorAll('input[name="format"]:checked')].map(item => item.value); try { const payload = await postReview("export", {result_path: reviewDocument.result_path, revision_path: appliedRevisionPath, export_output_directory: reviewValue("export_output_directory"), formats, ...guiExportPreferences()}); setReviewStatus("Verified exports completed", payload); await refreshExportDownloads("source"); showReviewSummary([["Revision", shortName(appliedRevisionPath)], ["Files written", payload.written?.length || 0], ["Files skipped", payload.skipped?.length || 0]]); await refreshJobs(); } catch (error) { setReviewStatus(error.message); await reportWorkflowError(reviewDocument.result_path, "original_export", error); } });
proceedToTranslation.addEventListener("click", () => { if (!reviewDocument || !appliedRevisionPath) return; const generate=document.querySelector("#generate-translation");delete generate.dataset.generatedFor;generate.dataset.allowRegenerationFor=reviewDocument.result_path; translationForm.elements.namedItem("result_path").value = reviewDocument.result_path; translationForm.elements.namedItem("source_revision_path").value = appliedRevisionPath; translationForm.elements.namedItem("output_root").value = reviewValue("project_output_directory"); translationForm.elements.namedItem("target_language").value = reviewDocument.language === "pl" ? "en" : "pl"; document.querySelector("#translation-status").textContent = "Verified transcript source loaded from the completed review step."; guiScrollTo(document.querySelector("#translation-heading"), {behavior: "smooth", block: "start"}); });
function parentPath(path) { const normalized = path.replace(/[\\/]+$/, ""); const separator = normalized.includes("\\") && !normalized.includes("/") ? "\\" : "/"; return normalized.split(/[\\/]/).slice(0, -1).join(separator) || separator; }
window.addEventListener("beforeunload", event => { if (!reviewDirty) return; event.preventDefault(); event.returnValue = ""; });
const translationResultElement = document.querySelector("#translation-result");
new MutationObserver(() => { try { const payload = JSON.parse(translationResultElement.textContent); const form = new FormData(translationForm); translationCandidate = {...payload, revision_path: String(form.get("source_revision_path") || ""), output_root: String(form.get("output_root") || "").replace(/[\\/]+$/, "")}; document.querySelector("#review-translation").disabled = false; } catch (_) { /* incomplete operation output */ } }).observe(translationResultElement, {childList: true, characterData: true, subtree: true});
function translationReviewRequest(extra = {}) { return {review_path: translationReview?.review_path || "", result_path: translationCandidate.result_path, revision_path: translationCandidate.revision_path, parent_translation_path: translationCandidate.candidate_path, ...extra}; }
function resizeTranslationTarget(input) { input.style.height = "auto"; input.style.height = `${Math.max(input.scrollHeight, 48)}px`; }
function renderTranslationReview(documentValue) { translationReview = documentValue; const editor = document.querySelector("#translation-review-editor"); editor.replaceChildren(); documentValue.units.forEach((unit, index) => { const article = document.createElement("fieldset"); article.className = "translation-unit"; const legend = document.createElement("legend"); legend.textContent = `Translation unit ${index + 1}`; const sourceLabel = document.createElement("p"); sourceLabel.className = "translation-source-label"; sourceLabel.textContent = "Source"; const source = document.createElement("p"); source.className = "translation-source"; source.textContent = unit.source_text; const label = document.createElement("label"); label.textContent = "Target translation"; const input = document.createElement("textarea"); input.dataset.unitId = unit.unit_id; input.value = unit.target_text; input.addEventListener("input", () => resizeTranslationTarget(input)); label.append(input); article.append(legend, sourceLabel, source, label); editor.append(article); resizeTranslationTarget(input); }); document.querySelector("#save-translation-review").disabled = false; document.querySelector("#preview-translation-review").disabled = false; document.querySelector("#translation-review-status").textContent = `${documentValue.job_id} · ${documentValue.direction.source_language} → ${documentValue.direction.target_language} · source: ${documentValue.source_verification}`; document.querySelector("#translation-review-result").textContent = JSON.stringify(documentValue, null, 2); }
document.querySelector("#review-translation").addEventListener("click", async () => { const root = translationCandidate.output_root; try { const payload = await queuePost("/api/v1/translation-reviews/prepare", translationReviewRequest({review_output_directory: `${root}/translation-reviews`})); renderTranslationReview(payload); guiScrollTo(document.querySelector("#translation-review-heading"), {behavior: "smooth"}); } catch (error) { document.querySelector("#translation-review-status").textContent = error.message; } });
document.querySelector("#save-translation-review").addEventListener("click", async () => { const targets = [...document.querySelectorAll("#translation-review-editor textarea")].map(item => ({unit_id: item.dataset.unitId, target_text: item.value})); try { renderTranslationReview(await queuePost("/api/v1/translation-reviews/save", translationReviewRequest({review_sha256: translationReview.review_sha256, targets}))); document.querySelector("#apply-translation-review").disabled = true; } catch (error) { document.querySelector("#translation-review-status").textContent = error.message; } });
document.querySelector("#preview-translation-review").addEventListener("click", async () => { try { const payload = await queuePost("/api/v1/translation-reviews/preview", translationReviewRequest()); document.querySelector("#translation-review-result").textContent = JSON.stringify(payload, null, 2); const summary = document.querySelector("#translation-review-summary"); const table = document.createElement("table"); table.className = "review-summary-table"; const rows = [["Validation", "Passed"], ["Publication", "None — preview only"], ["Units", payload.statistics.unit_count], ["Source tokens", payload.statistics.source_tokens], ["Target tokens", payload.statistics.target_tokens], ["Warnings", payload.warnings.length]]; const body = document.createElement("tbody"); for (const [label, value] of rows) { const row = document.createElement("tr"); const heading = document.createElement("th"); heading.scope = "row"; heading.textContent = label; const cell = document.createElement("td"); cell.textContent = String(value); row.append(heading, cell); body.append(row); } table.append(body); summary.replaceChildren(table); document.querySelector("#translation-review-status").textContent = "Preview passed: exact source lineage, complete target text, and immutable unit ownership validated. No translation was published."; document.querySelector("#apply-translation-review").disabled = false; } catch (error) { document.querySelector("#translation-review-status").textContent = error.message; } });
document.querySelector("#apply-translation-review").addEventListener("click", async () => { try { const root = translationCandidate.output_root; const payload = await queuePost("/api/v1/translation-reviews/apply", translationReviewRequest({translation_output_directory: `${root}/accepted-translations`, confirmed: document.querySelector("#translation-review-confirmed").checked})); appliedTranslation = payload.translation_path; document.querySelector("#translation-review-result").textContent = JSON.stringify(payload, null, 2); document.querySelector("#translation-review-status").textContent = "Verified manual translation applied."; document.querySelector("#export-translation-review").disabled = false; } catch (error) { document.querySelector("#translation-review-status").textContent = error.message; } });
document.querySelector("#export-translation-review").addEventListener("click", async () => { try { const root = translationCandidate.output_root; const formats = [...document.querySelectorAll('input[name="translation-format"]:checked')].map(item => item.value); const payload = await queuePost("/api/v1/translation-reviews/audit-export", translationReviewRequest({translation_path: appliedTranslation, audit_output_directory: `${root}/translation-audits`, export_output_directory: `${root}/exports`, formats})); document.querySelector("#translation-review-result").textContent = JSON.stringify(payload, null, 2); document.querySelector("#translation-review-status").textContent = "Verified translation audited and exported."; await refreshExportDownloads("translation"); } catch (error) { document.querySelector("#translation-review-status").textContent = error.message; } });
const dictionaryForm = document.querySelector("#dictionary-workflow");
let dictionaryProposal = null;
function renderDictionaryProposal(payload) { dictionaryProposal = payload; const editor = document.querySelector("#dictionary-editor"); editor.replaceChildren(); payload.candidates.forEach((candidate, index) => { const fieldset = document.createElement("fieldset"); fieldset.className = "dictionary-candidate"; const legend = document.createElement("legend"); legend.textContent = `${index + 1}. ${candidate.source} → ${candidate.target}`; const meta = document.createElement("p"); meta.textContent = `${candidate.occurrences} occurrence(s) across ${candidate.case_count} case(s)`; const select = document.createElement("select"); select.dataset.source = candidate.source; select.dataset.target = candidate.target; for (const status of ["pending", "approved", "rejected"]) { const option = document.createElement("option"); option.value = status; option.textContent = status; option.selected = candidate.status === status; select.append(option); } fieldset.append(legend, meta, select); candidate.evidence.forEach(example => { const details = document.createElement("details"); const summary = document.createElement("summary"); summary.textContent = `Example · ${example.job_id}`; const source = document.createElement("p"); source.textContent = `Before: ${example.source_context}`; const target = document.createElement("p"); target.textContent = `After: ${example.target_context}`; details.append(summary, source, target); fieldset.append(details); }); editor.append(fieldset); }); document.querySelector("#save-dictionary-decisions").disabled = false; document.querySelector("#publish-dictionary").disabled = payload.counts.pending !== 0; document.querySelector("#dictionary-status").textContent = `${payload.project_id}: ${payload.candidates.length} candidates; ${payload.counts.pending} pending, ${payload.counts.approved} approved, ${payload.counts.rejected} rejected.`; document.querySelector("#dictionary-result").textContent = JSON.stringify(payload, null, 2); }
dictionaryForm.addEventListener("submit", async event => { event.preventDefault(); const form = new FormData(dictionaryForm); const request = {canonical_directory: form.get("canonical_directory"), revision_directory: form.get("revision_directory"), output_root: form.get("output_root"), project_id: form.get("project_id"), minimum_occurrences: Number(form.get("minimum_occurrences")), previous_dictionary: form.get("previous_dictionary")}; try { renderDictionaryProposal(await queuePost("/api/v1/dictionaries/propose", request)); } catch (error) { document.querySelector("#dictionary-status").textContent = error.message; } });
document.querySelector("#save-dictionary-decisions").addEventListener("click", async () => { const decisions = [...document.querySelectorAll("#dictionary-editor select")].map(item => ({source: item.dataset.source, target: item.dataset.target, status: item.value})); try { renderDictionaryProposal(await queuePost("/api/v1/dictionaries/save", {proposal_path: dictionaryProposal.proposal_path, proposal_sha256: dictionaryProposal.proposal_sha256, decisions})); } catch (error) { document.querySelector("#dictionary-status").textContent = error.message; } });
document.querySelector("#publish-dictionary").addEventListener("click", async () => { const form = new FormData(dictionaryForm); try { const payload = await queuePost("/api/v1/dictionaries/publish", {proposal_path: dictionaryProposal.proposal_path, dictionary_id: document.querySelector("#dictionary-id").value, output_root: form.get("output_root"), confirmed: document.querySelector("#dictionary-publish-confirmed").checked}); document.querySelector("#dictionary-status").textContent = "Versioned project dictionary published."; document.querySelector("#dictionary-result").textContent = JSON.stringify(payload, null, 2); } catch (error) { document.querySelector("#dictionary-status").textContent = error.message; } });
const dictionaryEditor = document.querySelector("#dictionary-editor");
const dictionarySummary = document.querySelector("#dictionary-summary");
dictionaryForm.after(dictionarySummary);
const dictionaryViewControls = document.createElement("div");
dictionaryViewControls.className = "dictionary-view-controls";
dictionaryViewControls.innerHTML = '<label>Candidate filter<select id="dictionary-filter"><option value="all">Show all</option><option value="pending">Only pending</option><option value="rejected">Only rejected</option><option value="hide-approved">Hide approved</option></select></label><label>Occurrence display<select id="dictionary-occurrence-layout"><option value="list">List</option><option value="sequential">Previous / next</option></select></label>';
dictionaryEditor.before(dictionaryViewControls);
function refreshDictionaryCandidates() { if (!dictionaryProposal) return; const filter = document.querySelector("#dictionary-filter").value; const layout = document.querySelector("#dictionary-occurrence-layout").value; [...dictionaryEditor.querySelectorAll(".dictionary-candidate")].forEach((card, index) => { const candidate = dictionaryProposal.candidates[index]; card.hidden = filter === "pending" ? candidate.status !== "pending" : filter === "rejected" ? candidate.status !== "rejected" : filter === "hide-approved" ? candidate.status === "approved" : false; const evidence = [...card.querySelectorAll("details")]; let position = Number(card.dataset.evidencePosition || 0); position = Math.min(position, Math.max(0, evidence.length - 1)); card.dataset.evidencePosition = String(position); evidence.forEach((item, evidenceIndex) => { item.hidden = layout === "sequential" ? evidenceIndex !== position : evidenceIndex >= 5 && card.dataset.showAll !== "true"; item.open = !item.hidden; }); const navigation = card.querySelector(".dictionary-evidence-navigation"); if (navigation) { navigation.hidden = layout !== "sequential" || evidence.length < 2; navigation.querySelector("span").textContent = `${position + 1} / ${evidence.length}`; } const more = card.querySelector(".dictionary-show-more"); if (more) { more.hidden = layout !== "list" || evidence.length <= 5; more.textContent = card.dataset.showAll === "true" ? "Show fewer occurrences" : `Show ${evidence.length - 5} more occurrences`; } }); }
function enhanceDictionaryProposal() { if (!dictionaryProposal) return; const table = document.createElement("table"); table.className = "review-summary-table"; const rows = [["Candidates", dictionaryProposal.candidates.length], ["Approved", dictionaryProposal.counts.approved], ["Rejected", dictionaryProposal.counts.rejected], ["Pending", dictionaryProposal.counts.pending]]; const body = document.createElement("tbody"); for (const [label, value] of rows) { const row = document.createElement("tr"); const heading = document.createElement("th"); heading.scope = "row"; heading.textContent = label; const cell = document.createElement("td"); cell.textContent = String(value); row.append(heading, cell); body.append(row); } table.append(body); dictionarySummary.replaceChildren(table); [...dictionaryEditor.querySelectorAll(".dictionary-candidate")].forEach(card => { const evidence = card.querySelectorAll("details"); if (evidence.length > 5) { const more = document.createElement("button"); more.type = "button"; more.className = "dictionary-show-more"; more.addEventListener("click", () => { card.dataset.showAll = card.dataset.showAll === "true" ? "false" : "true"; refreshDictionaryCandidates(); }); card.append(more); } if (evidence.length > 1) { const navigation = document.createElement("div"); navigation.className = "actions dictionary-evidence-navigation"; const previous = document.createElement("button"); previous.type = "button"; previous.textContent = "Previous occurrence"; const position = document.createElement("span"); const next = document.createElement("button"); next.type = "button"; next.textContent = "Next occurrence"; previous.addEventListener("click", () => { card.dataset.evidencePosition = String(Math.max(0, Number(card.dataset.evidencePosition || 0) - 1)); refreshDictionaryCandidates(); }); next.addEventListener("click", () => { card.dataset.evidencePosition = String(Math.min(evidence.length - 1, Number(card.dataset.evidencePosition || 0) + 1)); refreshDictionaryCandidates(); }); navigation.append(previous, position, next); card.append(navigation); } }); refreshDictionaryCandidates(); }
document.querySelector("#dictionary-filter").addEventListener("change", refreshDictionaryCandidates);
document.querySelector("#dictionary-occurrence-layout").addEventListener("change", refreshDictionaryCandidates);
new MutationObserver(() => { if (dictionaryProposal && dictionaryEditor.children.length) enhanceDictionaryProposal(); }).observe(dictionaryEditor, {childList: true});
const dictionaryStatus = document.querySelector("#dictionary-status");
new MutationObserver(() => { const message = dictionaryStatus.textContent; const confirmation = document.querySelector("#dictionary-publish-confirmed"); const dictionaryId = document.querySelector("#dictionary-id"); confirmation.closest("label").classList.toggle("field-error", message.includes("confirmation is required")); confirmation.setAttribute("aria-invalid", String(message.includes("confirmation is required"))); dictionaryId.classList.toggle("field-error", message.includes("Dictionary ID is required")); dictionaryId.setAttribute("aria-invalid", String(message.includes("Dictionary ID is required"))); if (message === "Versioned project dictionary published.") dictionaryStatus.scrollIntoView({behavior: "smooth", block: "center"}); }).observe(dictionaryStatus, {childList: true, characterData: true, subtree: true});
function installDictionaryPicker(pathInputId, kind) { const pathInput = document.querySelector(pathInputId); const container = document.createElement("div"); container.className = "dictionary-picker"; const catalogLabel = document.createElement("label"); catalogLabel.textContent = "Dictionary catalog directory"; const catalogInput = document.createElement("input"); catalogInput.value = "dictionaries"; catalogInput.dataset.dictionaryCatalog = "true"; const refresh = document.createElement("button"); refresh.type = "button"; refresh.textContent = "Refresh dictionary list"; const selectLabel = document.createElement("label"); selectLabel.textContent = `Available ${kind} dictionaries`; const select = document.createElement("select"); const empty = document.createElement("option"); empty.value = ""; empty.textContent = "None / use direct path below"; select.append(empty); catalogLabel.append(catalogInput); selectLabel.append(select); container.append(catalogLabel, refresh, selectLabel); pathInput.before(container); refresh.addEventListener("click", async () => { try { const payload = await queuePost("/api/v1/dictionaries/catalog", {catalog_directory: catalogInput.value}); const selected = pathInput.value; select.replaceChildren(empty.cloneNode(true)); payload.items.filter(item => item.kind === kind).forEach(item => { const option = document.createElement("option"); option.value = item.path; const direction = kind === "translation" ? ` · ${item.source_language}→${item.target_language}` : ` · ${item.language}`; option.textContent = `${item.project_id} · ${item.dictionary_id}${direction}`; option.title = `Dictionary document format v${item.version}; edition is identified by the dictionary ID.`; select.append(option); }); if ([...select.options].some(option=>option.value===selected)) select.value=selected; } catch (error) { dictionaryStatus.textContent = error.message; } }); select.addEventListener("change", () => { pathInput.value = select.value; pathInput.dispatchEvent(new Event("input", {bubbles:true})); }); document.addEventListener("ewp-library-changed", () => refresh.click()); document.addEventListener("ewp-user-storage-ready", () => refresh.click()); document.addEventListener("ewp-session-ready", () => refresh.click(), {once:true}); if(csrfToken) refresh.click(); }
installDictionaryPicker("#correction-dictionary", "correction");
installDictionaryPicker("#translation-dictionary", "translation");
document.querySelectorAll(".dictionary-picker").forEach(picker => { const localStatus = document.createElement("p"); localStatus.className = "field-hint"; localStatus.setAttribute("role", "status"); localStatus.textContent = "Dictionary list not loaded."; picker.append(localStatus); const select = picker.querySelector("select"); new MutationObserver(() => { const count = Math.max(0, select.options.length - 1); localStatus.textContent = count ? `${count} compatible dictionary option(s) loaded.` : "No compatible dictionaries found in this catalog."; }).observe(select, {childList: true}); new MutationObserver(() => { if (dictionaryStatus.textContent.includes("GUI_DICTIONARY")) localStatus.textContent = dictionaryStatus.textContent; }).observe(dictionaryStatus, {childList: true, characterData: true, subtree: true}); });
function installConfirmationHighlight(statusSelector, confirmationSelector) { const status = document.querySelector(statusSelector); const confirmation = document.querySelector(confirmationSelector); const update = () => { const message = guiNodeSources.get(status.firstChild)?.source || status.textContent; const invalid = confirmation.dataset.guiConfirmationMissing === "true" || /GUI_[A-Z_]*CONFIRMATION_REQUIRED|confirmation is required/i.test(message); confirmation.closest("label").classList.toggle("field-error", invalid); confirmation.setAttribute("aria-invalid", String(invalid)); }; new MutationObserver(update).observe(status, {childList: true, characterData: true, subtree: true}); confirmation.addEventListener("change", () => { if (confirmation.checked) { confirmation.closest("label").classList.remove("field-error"); confirmation.setAttribute("aria-invalid", "false"); } }); }
installConfirmationHighlight("#review-status", '#review-workflow input[name="verified"]');
installConfirmationHighlight("#operation-status", '#workflow input[name="confirmed"]');
installConfirmationHighlight("#correction-status", '#correction-workflow input[name="confirmed"]');
installConfirmationHighlight("#translation-status", '#translation-workflow input[name="confirmed"]');
installConfirmationHighlight("#translation-review-status", "#translation-review-confirmed");
const workflowOutput = document.querySelector("#output-path");
const chooseOutputButton = document.createElement("button");
chooseOutputButton.type = "button";
chooseOutputButton.className = "path-browser-button";
chooseOutputButton.textContent = "Browse output folder…";
chooseOutputButton.title = "Choose a server-visible folder; no folder contents are uploaded.";
const chooseOutputFeedback = document.createElement("span");
chooseOutputFeedback.className = "feedback-anchor";
chooseOutputFeedback.append(chooseOutputButton);
workflowOutput.after(chooseOutputFeedback);
chooseOutputButton.addEventListener("click", async () => {
  try {
    const payload = await queuePost("/api/v1/select-output-directory", {}, {trigger: chooseOutputButton});
    if (!payload.path) { document.querySelector("#operation-status").textContent = "Output folder selection cancelled."; return; }
    workflowOutput.value = payload.path;
    workflowOutput.dispatchEvent(new Event("input", {bubbles: true}));
    workflowOutput.dispatchEvent(new Event("change", {bubbles: true}));
    document.querySelector("#operation-status").textContent = `Shared output folder selected: ${payload.path}`;
  } catch (error) { document.querySelector("#operation-status").textContent = error.message; }
});
const workflowActions = document.querySelector("#workflow .actions");
const workflowOptions = document.createElement("div");
workflowOptions.className = "workflow-options";
workflowOptions.innerHTML = '<label>Language<select name="language"><option value="pl" selected>Polish</option><option value="en">English</option><option value="auto">Auto-detect</option></select></label><label>Number of speakers<input name="speaker_count" type="number" min="1" max="6" step="1" value="2" required disabled></label><label class="confirmation"><input name="speaker_count_auto" type="checkbox" checked> Detect speaker count automatically</label><p class="field-hint">Choose 1–6 speakers when known. Speaker attribution usually becomes less accurate as the number of speakers increases. You can add more speakers during verification later.</p>';
workflowActions.before(workflowOptions);
const retainAudioLabel = document.createElement("label");
retainAudioLabel.className = "workspace-autosave";
retainAudioLabel.innerHTML = '<input id="retain-video-audio" type="checkbox" checked> <span>Keep extracted video audio for review in the project audio folder</span>';
const retainVideoAudio = retainAudioLabel.querySelector("input");
retainVideoAudio.addEventListener("change", () => { invalidateMediaPlan(); });
workflowOptions.before(retainAudioLabel);
const workflowSpeakerCount = document.querySelector('#workflow input[name="speaker_count"]');
const workflowAutoSpeakers = document.querySelector('#workflow input[name="speaker_count_auto"]');
document.querySelector('#workflow select[name="language"]').id = "workflow-language";
workflowSpeakerCount.id = "workflow-speaker-count";
workflowAutoSpeakers.id = "workflow-speaker-auto";
workflowAutoSpeakers.addEventListener("change", () => { workflowSpeakerCount.disabled = workflowAutoSpeakers.checked; });
workflowSpeakerCount.addEventListener("input", () => { if (workflowSpeakerCount.value.length > 1) workflowSpeakerCount.value = workflowSpeakerCount.value.slice(0, 1); });
document.querySelector("#workflow").addEventListener("submit", event => { const kind = event.submitter?.value; if (kind !== "dry-run" && kind !== "transcriptions") return; if (workflowOutput.value.trim()) return; event.preventDefault(); event.stopImmediatePropagation(); workflowOutput.classList.add("field-error"); workflowOutput.setAttribute("aria-invalid", "true"); document.querySelector("#operation-status").textContent = "GUI_OUTPUT_REQUIRED: Enter a shared output directory before dry-run or queue staging."; }, {capture: true});
workflowOutput.addEventListener("input", () => { if (!workflowOutput.value.trim()) return; workflowOutput.classList.remove("field-error"); workflowOutput.setAttribute("aria-invalid", "false"); });
function synchronizeDefaultWorkflowRoots() {
  const root = workflowOutput.value.trim().replace(/[\\/]+$/, "");
  correctionForm.elements.namedItem("output_root").value = root;
  reviewForm.elements.namedItem("project_output_directory").value = root;
  translationForm.elements.namedItem("output_root").value = root;
  if (!document.querySelector("#custom-review-paths").checked) updateReviewDirectories();
}
workflowOutput.addEventListener("change", synchronizeDefaultWorkflowRoots);
const mediaExtensions = ["wav", "mp3", "flac", "m4a", "ogg", "opus", "mp4", "mkv", "mov", "webm", "avi", "m4v"];
const workflowInput = document.querySelector("#input-path");
const nativeMediaInput = document.createElement("input");
nativeMediaInput.type = "file";
nativeMediaInput.multiple = true;
nativeMediaInput.accept = mediaExtensions.map(extension => `.${extension}`).join(",");
nativeMediaInput.hidden = true;
const nativeMediaButton = document.createElement("button");
nativeMediaButton.type = "button";
nativeMediaButton.className = "path-browser-button";
nativeMediaButton.textContent = "Choose audio or video files…";
nativeMediaButton.title = "Choose audio, video or saved canonical result JSON files.";
const selectedGuiAudio = [];
let activeGuiAudio = null;
const audioChoices = document.createElement("ul");
audioChoices.className = "gui-audio-list";
audioChoices.id = "gui-audio-choices";
function highlightDryRun() {
  const button = document.querySelector('#workflow button[value="dry-run"]');
  button.classList.add("next-required");
  button.focus();
  button.scrollIntoView({block:"nearest"});
}
function guiInputAlreadyStaged() {
  return guiQueuedInputPaths.has(workflowInput.value) || selectedGuiAudio.some(file => file.staged && file.path === workflowInput.value);
}
function guiAudioEpisodes() {
  const groups = new Map();
  const episodes = [];
  for (const file of selectedGuiAudio) {
    let episode = file.track_group && groups.get(file.track_group);
    if (!episode) {
      const name = file.track_group ? trackEpisodeId(file) : file.name;
      episode = {name, files:[], paths:[]};
      if (file.track_group) groups.set(file.track_group, episode);
      episodes.push(episode);
    }
    episode.files.push(file);
    episode.paths.push(file.path);
  }
  return episodes;
}
function rememberGuiAudioLanguage() {
  if (activeGuiAudio && !selectedGuiAudio.length) activeGuiAudio.files.forEach(file => { file.language = document.querySelector("#workflow-language").value; file.speaker_count = document.querySelector("#workflow-speaker-auto").checked ? "auto" : Number(document.querySelector("#workflow-speaker-count").value); });
}
for (const id of ["workflow-language", "workflow-speaker-count", "workflow-speaker-auto"]) document.getElementById(id).addEventListener("change", rememberGuiAudioLanguage);
function shortRecordingName(name, limit = 62) {
  const chars = Array.from(name);
  if (chars.length <= limit) return name;
  const tail = Math.floor((limit - 3) / 2);
  return chars.slice(0, limit - tail - 3).join("") + "..." + chars.slice(-tail).join("");
}
function appendRecordingNames(host, names) {
  for (const name of names) {
    const line = document.createElement("span");
    line.className = "gui-filename";
    line.dataset.guiContent = "true";
    line.title = name;
    line.setAttribute("aria-label", name);
    line.textContent = shortRecordingName(name);
    host.append(line);
  }
}
function selectGuiAudio(episode, announce = true) {
  guiPlanPreviewVisible=true;
  rememberGuiAudioLanguage();
  activeGuiAudio = episode;
  const language = episode.files[0].language || "pl";
  document.querySelector("#workflow-language").value = language;
  const speakers = episode.files[0].speaker_count ?? 2;
  document.querySelector("#workflow-speaker-auto").checked = speakers === "auto";
  document.querySelector("#workflow-speaker-count").disabled = speakers === "auto";
  if (speakers !== "auto") document.querySelector("#workflow-speaker-count").value = speakers;
  workflowInput.value = episode.paths[0];
  workflowInput.dispatchEvent(new Event("input", {bubbles:true}));
  document.querySelector("#workflow").elements.confirmed.checked = false;
  document.querySelector("#operation-summary").replaceChildren();
  document.querySelector("#operation-result").textContent = "";
  if (announce) {
    const status = document.querySelector("#operation-status");
    status.replaceChildren("Selected:");
    appendRecordingNames(status, selectedGuiAudio.filter(file=>!file.staged).map(file=>file.name));
    status.append("Review the processing plan before adding these jobs to the queue.");
  }
  renderGuiAudioChoices();
}
function renderGuiAudioChoices() {
  workflowInput.required=selectedGuiAudio.length===0;
  for (const button of document.querySelectorAll("#workflow button[value]")) button.disabled = typeof guiBatchBusy !== "undefined" && guiBatchBusy || (selectedGuiAudio.length ? !guiAudioEpisodes().some(item => !item.files.some(file => file.staged)) : guiInputAlreadyStaged());
  audioChoices.replaceChildren();
  document.querySelector(".workflow-options").hidden=selectedGuiAudio.length>0;
  for (const episode of guiAudioEpisodes()) {
    const row = document.createElement("li");
    const name = document.createElement("span");
    appendRecordingNames(name, episode.files.map(file => file.name));
    name.title = episode.paths.join("\n");
    const active = activeGuiAudio?.paths.join("|") === episode.paths.join("|");
    const staged = episode.files.some(file => file.staged);
    const settings=document.createElement("div");settings.className="gui-episode-settings";
    const languageLabel=document.createElement("label");languageLabel.textContent="Recording language";
    const language=document.createElement("select");language.dataset.episodeLanguage=episode.paths[0];
    for(const [value,label] of [["pl","Polish"],["en","English"],["auto","Auto-detect"]]) {const option=document.createElement("option");option.value=value;option.textContent=label;language.append(option);}
    language.value=episode.files[0].language || "pl";language.disabled=staged || guiBatchBusy;
    language.addEventListener("change",()=>{episode.files.forEach(file=>file.language=language.value);if(active) document.querySelector("#workflow-language").value=language.value; if(typeof invalidateMediaPlan==="function") invalidateMediaPlan();});
    languageLabel.append(language);
    const languageChoice=typeof createGuiLanguageChoice==="function" ? createGuiLanguageChoice(languageLabel) : languageLabel;
    const speakerLabel=document.createElement("label");speakerLabel.textContent="Speakers";
    const speakers=document.createElement("select");speakers.dataset.episodeSpeakers=episode.paths[0];
    for(const value of ["auto",1,2,3,4,5,6]) {const option=document.createElement("option");option.value=String(value);option.textContent=value==="auto" ? "Auto-detect" : String(value);speakers.append(option);}
    speakers.value=String(episode.files[0].speaker_count ?? 2);speakers.disabled=staged || guiBatchBusy;
    speakers.addEventListener("change",()=>{episode.files.forEach(file=>file.speaker_count=speakers.value==="auto" ? "auto" : Number(speakers.value));if(active) {document.querySelector("#workflow-speaker-auto").checked=speakers.value==="auto";if(speakers.value!=="auto")document.querySelector("#workflow-speaker-count").value=speakers.value;}if(typeof invalidateMediaPlan==="function")invalidateMediaPlan();});
    speakerLabel.append(speakers);settings.append(languageChoice,speakerLabel);
    const remove = document.createElement("button"); remove.type = "button"; remove.textContent = "Remove from list";
    remove.disabled = guiBatchBusy;
    remove.addEventListener("click", () => {
      for (const file of episode.files) selectedGuiAudio.splice(selectedGuiAudio.indexOf(file), 1);
      if (active) {
        activeGuiAudio=null;
        const remaining=guiAudioEpisodes(),next=remaining.find(item=>!item.files.some(file=>file.staged)) || remaining[0];
        if(next)selectGuiAudio(next,false);else workflowInput.value="";
      }
      if(typeof invalidateMediaPlan==="function")invalidateMediaPlan();
      renderGuiAudioChoices();
    });
    settings.append(remove);
    row.append(name, settings); if(typeof appendGuiMediaControls==="function") appendGuiMediaControls(row,episode); audioChoices.append(row);
  }
  if(typeof showSavedGuiPlans==="function")showSavedGuiPlans();
}
workflowInput.after(audioChoices);
let pendingGuiResultFiles=[];
let guiResultImportBusy=false;
let guiMediaImportBusy=false;
function mediaProgress() {
  const panel = document.createElement("dialog");
  panel.className = "gui-media-progress";
  panel.setAttribute("aria-labelledby", "media-progress-label");
  const label = document.createElement("p");
  label.id = "media-progress-label";
  label.className = "gui-status-working";
  label.setAttribute("role", "status");
  const name = document.createElement("div");
  panel.append(label, name);
  panel.addEventListener("cancel", event => event.preventDefault());
  return {
    show(index, total, filename) {
      label.textContent = `Processing ${index}/${total}, please wait…`;
      name.replaceChildren();
      if (filename) appendRecordingNames(name, [filename]);
      if (!panel.open) { document.body.append(panel); panel.showModal(); }
    },
    close() { if (panel.open) panel.close(); panel.remove(); },
  };
}
async function importPendingGuiResults() {
  const root=workflowOutput.value.trim();
  if(!pendingGuiResultFiles.length || !root || guiResultImportBusy) return;
  guiResultImportBusy=true;
  const status=document.querySelector("#operation-status");
  const progress=mediaProgress(), total=pendingGuiResultFiles.length;
  try {
    while(pendingGuiResultFiles.length) {
      const file=pendingGuiResultFiles.shift();
      progress.show(total-pendingGuiResultFiles.length,total,file.name);
      if (file.path) {
        await queuePost("/api/v1/import-canonical-path", {path: file.path, output_directory: root}, {trigger: nativeMediaButton});
      } else {
        await postSelectedFile("/api/v1/import-canonical-file", file, nativeMediaButton, {"X-EWP-Output-Directory": encodeURIComponent(root)});
      }
    }
    jobsSignature="";await refreshJobs();status.textContent="Saved results added to review queues.";
  } catch(error) {status.textContent=error.message;}
  finally {progress.close();guiResultImportBusy=false;}
}
workflowOutput.addEventListener("change",()=>{if(pendingGuiResultFiles.length)void importPendingGuiResults();});
async function addSelectedGuiFiles(files) {
  if(!files.length || guiMediaImportBusy || guiBatchBusy)return;
  const previous = new Set(selectedGuiAudio);
  guiMediaImportBusy=true;
  const status=document.querySelector("#operation-status");nativeMediaButton.disabled=true;
  const errors=[];let mediaAdded=0;
  const progress=mediaProgress();
  try {
    const count=files.filter(file=>!file.name.toLowerCase().endsWith(".json")).length;
    let index=0;
    for(const file of files) {
      if(file.name.toLowerCase().endsWith(".json")) {pendingGuiResultFiles.push(file);continue;}
      progress.show(++index,count,file.name);
      status.textContent=file.path ? `Checking recording: ${file.name}` : `Copying ${file.name} into this local GUI session…`;
      try {
        const payload = file.path
          ? await queuePost("/api/v1/selected-media/path", {path: file.path}, {trigger: nativeMediaButton})
          : await postSelectedFile("/api/v1/selected-media/upload", file, nativeMediaButton);
        if(selectedGuiAudio.some(existing=>existing.name===file.name && existing.source_sha256===payload.source_sha256))continue;
        selectedGuiAudio.push({name:file.name,path:payload.path,source_sha256:payload.source_sha256,language:document.querySelector("#workflow-language").value,speaker_count:document.querySelector("#workflow-speaker-auto").checked ? "auto" : Number(document.querySelector("#workflow-speaker-count").value)});mediaAdded+=1;
      } catch(error) {errors.push(error.message);}
    }
    progress.close();
    if (mediaAdded) await confirmTrackGroups(previous);
    const episodes=guiAudioEpisodes(), available=episodes.find(item=>!item.files.some(file=>file.staged));
    if(available && mediaAdded)selectGuiAudio(available);
    await readEpisodeMediaOptions(episodes);
    renderGuiAudioChoices();
    await importPendingGuiResults();
    if(pendingGuiResultFiles.length) status.textContent="Choose a shared output directory to add the selected saved results.";
    if(errors.length)status.textContent=errors.join("; ");
    else if(!mediaAdded && !files.some(file=>file.name.toLowerCase().endsWith(".json")))status.textContent="These files are already in the list.";
  }catch(error){status.textContent=error.message;}
  finally{
    progress.close();
    guiMediaImportBusy=false;
    nativeMediaButton.disabled=false;
    // Persist selected files as soon as their upload/settings are complete, without planning.
    document.dispatchEvent(new Event("ewp-workspace-changed"));
  }
}
async function chooseGuiMedia(dropped = null) {
  if (nativeMediaButton.disabled || guiMediaImportBusy || guiBatchBusy) return;
  if (!window.chrome?.webview) {
    if (dropped) await addSelectedGuiFiles(dropped);
    else nativeMediaInput.click();
    return;
  }
  nativeMediaButton.disabled = true;
  try {
    // Keep the large body out of WebView2's intercepted requests. The local server opens it.
    const files = await window.requestDesktopMedia(dropped);
    await addSelectedGuiFiles(files);
  } catch (error) {
    document.querySelector("#operation-status").textContent = error.message;
  } finally {
    nativeMediaButton.disabled = false;
  }
}
nativeMediaButton.addEventListener("click", () => void chooseGuiMedia());
nativeMediaInput.addEventListener("change", () => {
  const files = [...(nativeMediaInput.files || [])];
  nativeMediaInput.value = "";
  void addSelectedGuiFiles(files);
});
workflowInput.addEventListener("input", () => {
  if (activeGuiAudio && workflowInput.value !== activeGuiAudio.paths[0]) activeGuiAudio = null;
  renderGuiAudioChoices();
});
const nativeMediaFeedback = document.createElement("span");
nativeMediaFeedback.className = "feedback-anchor";
nativeMediaFeedback.append(nativeMediaButton, nativeMediaInput);
workflowInput.after(nativeMediaFeedback);
correctionForm.elements.namedItem("allow_remote_endpoint").id = "correction-allow-remote";
translationForm.elements.namedItem("allow_remote_endpoint").id = "translation-allow-remote";
const workspaceFieldIds = ["retain-video-audio", "gui-translation-applied-path", "gui-translation-review-path", "gui-translation-result-path", "gui-translation-revision-path", "gui-translation-parent-path", "gui-translation-target", "gui-speaker-colors", "gui-palette-profile", "input-path", "output-path", "workflow-language", "workflow-speaker-count", "workflow-speaker-auto", "correction-result-path", "correction-output-root", "correction-provider", "correction-model", "correction-provider-route", "correction-endpoint", "correction-reasoning", "correction-allow-remote", "correction-dictionary", "review-result-path", "review-project-path", "custom-review-paths", "review-output-path", "revision-output-path", "export-output-path", "translation-result-path", "translation-revision-path", "translation-output-root", "translation-target", "translation-model", "translation-provider-route", "translation-endpoint", "translation-allow-remote", "translation-output-mode", "translation-dictionary", "dictionary-canonical-directory", "dictionary-revision-directory", "dictionary-output-root", "dictionary-project-id", "dictionary-minimum", "dictionary-previous"];

function installTextProviderRoute(form, prefix) {
  const model=form.elements.namedItem("model"), provider=form.elements.namedItem("provider");
  const box=document.createElement("div"), label=document.createElement("label");
  box.className = "text-provider-route";
  const title=document.createElement("span"); title.textContent="Hosting provider for this model";
  const stored=document.createElement("input"); stored.type="hidden"; stored.id=`${prefix}-provider-route`;
  const select=document.createElement("select"), refresh=document.createElement("button"); refresh.type="button";
  select.id = `${prefix}-provider-choice`;
  refresh.textContent="Load providers for this model";
  const status=document.createElement("p"); status.setAttribute("role","status");
  const modelID = () => model.value.trim();
  const translation = prefix === "translation";
  const usesSchema = () => translation && form.elements.namedItem("output_mode").value === "json-schema";
  const usesReasoning = () => translation && Number(form.elements.namedItem("reasoning_max_tokens").value) > 0;
  let visibleModel = modelID(), lookup = 0;
  function display() {
    const current = modelID();
    if (visibleModel !== current) {
      visibleModel = current;
      status.textContent = "";
      form.elements.namedItem("confirmed").checked = false;
    }
    for(const option of [...select.options]) if(option.value && !option.value.startsWith(`${current}|`)) option.remove();
    if (!stored.value.startsWith(`${current}|`)) stored.value="";
    if (![...select.options].some(o=>o.value===stored.value) && stored.value) {
      const option=document.createElement("option"); option.value=stored.value; option.textContent=stored.value.split("|")[1]; select.append(option);
    }
    select.value=stored.value;
    select.disabled = select.options.length === 1;
    box.hidden=provider.value!=="openrouter";
  }
  const empty=document.createElement("option"); empty.value=""; empty.textContent="Choose a downstream provider"; select.append(empty);
  select.addEventListener("change",()=>{form.elements.namedItem("confirmed").checked=false;stored.value=select.value;stored.dispatchEvent(new Event("input",{bubbles:true}));});
  stored.addEventListener("change",display);
  // Preset/provider controls can change the model programmatically before bubbling here.
  for(const event of ["input","change"]) form.addEventListener(event,event => {
    // A select emits input before change: don't overwrite it before its handler saves the value.
    if (!box.contains(event.target)) display();
  });
  async function loadRoutes() {
    const requested = modelID(), schema = usesSchema(), reasoning = usesReasoning();
    if (!requested) {
      status.textContent = "Choose an OpenRouter model first.";
      return;
    }
    const currentLookup = ++lookup;
    const stillCurrent = () => lookup === currentLookup && modelID() === requested && usesSchema() === schema && usesReasoning() === reasoning;
    refresh.disabled = true;
    status.textContent = "Loading hosting providers…";
    try {
      const payload = await queuePost("/api/v1/providers/routes", {model: requested, translation, json_schema: schema, reasoning}, {feedback: false});
      if (!stillCurrent()) return;
      select.replaceChildren(empty.cloneNode(true));
      for(const route of payload.routes){const option=document.createElement("option");option.value=route.selection;option.textContent=`${route.name} · ${route.route}`;select.append(option);}
      if (stored.value && !payload.routes.some(route => route.selection === stored.value)) {
        stored.value = "";
        form.elements.namedItem("confirmed").checked = false;
        stored.dispatchEvent(new Event("input", {bubbles: true}));
      }
      display();
      status.textContent = payload.routes.length
        ? "Choose who will run this model. EwP sends text only after you confirm generation."
        : "No hosting providers are available for this model and output mode. Choose another model.";
    } catch(error) {
      if (stillCurrent()) status.textContent = error.message;
    } finally {
      if (lookup === currentLookup) refresh.disabled = false;
    }
  }
  refresh.addEventListener("click", loadRoutes);
  label.append(title,select); box.append(label,refresh,stored,status); model.after(box); display();
  return loadRoutes;
}
installTextProviderRoute(correctionForm,"correction");

const workspaceSection = document.createElement("section");
workspaceSection.setAttribute("aria-labelledby", "workspace-state-heading");
workspaceSection.innerHTML = '<h2 id="workspace-state-heading">Saved work state</h2><p>Save or restore workflow fields and durable queue sources across browsers and program restarts. Saving current work state first saves dirty review drafts in the chosen output folder; the workspace JSON does not embed transcript text, API keys, or confirmations.</p><label for="workspace-name">Workspace name</label><input id="workspace-name" maxlength="100" autocomplete="off"><label for="workspace-list">Saved workspaces</label><select id="workspace-list"><option value="">Save as a new workspace</option></select><label class="workspace-autosave" for="workspace-autosave"><input id="workspace-autosave" type="checkbox" checked disabled><span>Automatically save changes and restore the last work state at startup.</span></label><p id="workspace-autosave-status" class="field-hint" role="status">Automatic recovery is preparing. Work is saved locally, including before choosing an output directory.</p><div class="actions"><button type="button" id="save-workspace" class="primary">Save current work state</button><button type="button" id="load-workspace">Load selected work state</button><button type="button" id="refresh-workspaces">Refresh list</button></div><p id="workspace-status" role="status">No workspace state loaded.</p>';
document.querySelector("main").prepend(workspaceSection);
const workspaceList = document.querySelector("#workspace-list");
let workspaceListRequest=0,workspaceSelectionRevision=0;
workspaceList.addEventListener("change",()=>{workspaceSelectionRevision+=1;});
const workspaceName = document.querySelector("#workspace-name");
const workspaceDirectory = document.createElement("input");
workspaceDirectory.id = "workspace-directory";
workspaceDirectory.autocomplete = "off";
workspaceDirectory.placeholder = "Output directory";
const workspaceDirectoryLabel = document.createElement("label");
workspaceDirectoryLabel.htmlFor = workspaceDirectory.id;
workspaceDirectoryLabel.textContent = "Workspace storage directory (optional)";
const workspaceDirectoryHint = document.createElement("p");
workspaceDirectoryHint.className = "field-hint";
workspaceDirectoryHint.textContent = "Choose a directory for saved-work files and backups. Leave blank to use the managed workstate folder.";
const workspaceDirectoryGroup=document.createElement("div");workspaceDirectoryGroup.id="workspace-directory-group";
workspaceDirectoryHint.id="workspace-directory-hint";workspaceDirectory.setAttribute("aria-describedby",workspaceDirectoryHint.id);
workspaceDirectoryGroup.append(workspaceDirectoryLabel,workspaceDirectoryHint,workspaceDirectory);
document.querySelector('label[for="workspace-name"]').before(workspaceDirectoryGroup);
const workspaceStatus = document.querySelector("#workspace-status");
const workspaceFileLocation=document.createElement("p");workspaceFileLocation.id="workspace-file-location";workspaceFileLocation.className="field-hint";workspaceStatus.after(workspaceFileLocation);
function showWorkspaceFile(path) {
  workspaceFileLocation.replaceChildren();if(!path)return;
  const label=document.createElement("span");label.textContent="Saved work file:";
  const value=document.createElement("span");value.dataset.guiContent="true";value.textContent=` ${path}`;workspaceFileLocation.append(label,value);
}
function clearWorkspaceNameError(){workspaceName.classList.remove("field-error");workspaceName.setAttribute("aria-invalid","false");workspaceName.removeAttribute("aria-describedby");}
function collectPendingGuiMedia() {
  return selectedGuiAudio.filter(file => !file.staged).map(file => ({
    path:file.path, name:file.name, language:file.language || "pl",
    speaker_count:file.speaker_count ?? "auto",
    ...(file.source_sha256 ? {source_sha256:file.source_sha256} : {}),
    ...(file.track_group ? {track_group:file.track_group} : {}),
    ...recordingIdFields(file.recording_id),
    ...(file.stream_index!==undefined ? {stream_index:file.stream_index} : {}),
  }));
}
function editableGuiMedia(media) {
  const {recording_id_draft, ...fields} = media;
  if (recording_id_draft) fields.recording_id = recording_id_draft;
  return fields;
}
async function restorePendingGuiMedia(media,{keepStaged=false}={}) {
  guiSavedPlans=[];
  const staged=keepStaged ? selectedGuiAudio.filter(file=>file.staged) : [];
  selectedGuiAudio.splice(0,selectedGuiAudio.length,...staged,...(media || []).map(file=>{const restored={...editableGuiMedia(file),staged:false};if(restored.stream_index===null)delete restored.stream_index;return restored;}));
  activeGuiAudio=null;guiBatchPlan=null;
  document.querySelector("#operation-summary").replaceChildren();document.querySelector("#operation-result").textContent="";
  document.querySelector('#workflow input[name="confirmed"]').checked=false;
  if(media?.length)selectGuiAudio(guiAudioEpisodes().find(episode=>!episode.files.some(file=>file.staged)),false);
  else renderGuiAudioChoices();
}

function adoptSavedGuiMedia(saved, original, plans = [], originalPlanSignature = JSON.stringify(collectSavedGuiPlans())) {
  if (JSON.stringify(collectPendingGuiMedia()) !== JSON.stringify(original) ||
      JSON.stringify(collectSavedGuiPlans()) !== originalPlanSignature) return;
  const pending = selectedGuiAudio.filter(file => !file.staged);
  if (saved.length !== pending.length) return;
  const changedPaths = saved.some((media, index) => media.path !== pending[index].path);
  saved.forEach((media, index) => {
    const oldPath = pending[index].path;
    Object.assign(pending[index], editableGuiMedia(media));
    if (pending[index].stream_index === null) delete pending[index].stream_index;
    if (workflowInput.value === oldPath) workflowInput.value = media.path;
  });
  if (activeGuiAudio) activeGuiAudio.paths = activeGuiAudio.files.map(file => file.path);
  // A saved source path can change; approval applies only to the exact planned paths.
  if (changedPaths) {
    guiBatchPlan = null;
    document.querySelector('#workflow input[name="confirmed"]').checked = false;
  }
  adoptSavedGuiPlans(plans);
  if (changedPaths) renderGuiAudioChoices();
}

const workspaceAutosave = document.querySelector("#workspace-autosave");
const workspaceAutosaveStatus = document.querySelector("#workspace-autosave-status");
const loadWorkspaceButton = document.querySelector("#load-workspace");
loadWorkspaceButton.disabled = true;
const deleteWorkspaceButton = document.createElement("button");
deleteWorkspaceButton.type = "button";
deleteWorkspaceButton.id = "delete-workspace";
deleteWorkspaceButton.className = "secondary-action";
deleteWorkspaceButton.textContent = "Remove selected work state";
deleteWorkspaceButton.disabled = true;
document.querySelector("#refresh-workspaces").before(deleteWorkspaceButton);
const clearCurrentStateButton = document.createElement("button");
clearCurrentStateButton.type = "button";
clearCurrentStateButton.id = "clear-current-work-state";
clearCurrentStateButton.className = "secondary-action";
clearCurrentStateButton.textContent = "Clear current work state";
document.querySelector("#refresh-workspaces").after(clearCurrentStateButton);
const importWorkspaceInput = document.createElement("input");
importWorkspaceInput.type = "file";
importWorkspaceInput.accept = ".json,application/json";
importWorkspaceInput.hidden = true;
const importWorkspaceButton = document.createElement("button");
importWorkspaceButton.type = "button";
importWorkspaceButton.textContent = "Open saved work state file…";
const importWorkspaceFeedback = document.createElement("span");
importWorkspaceFeedback.className = "feedback-anchor";
importWorkspaceFeedback.append(importWorkspaceButton, importWorkspaceInput);
deleteWorkspaceButton.before(importWorkspaceFeedback);
importWorkspaceButton.addEventListener("click", () => importWorkspaceInput.click());
const workspaceRefreshButton=document.querySelector("#refresh-workspaces");
const workspaceActions=document.querySelector("#save-workspace").closest(".actions");workspaceActions.classList.add("workspace-primary-actions");
workspaceActions.replaceChildren(document.querySelector("#save-workspace"),loadWorkspaceButton,importWorkspaceFeedback);
const workspaceSecondary=document.createElement("div");workspaceSecondary.className="workspace-secondary-actions";
const workspaceRemoval=document.createElement("div");workspaceRemoval.className="workspace-removal-actions";workspaceRemoval.append(deleteWorkspaceButton,clearCurrentStateButton);
workspaceSecondary.append(workspaceRefreshButton,workspaceRemoval);workspaceActions.after(workspaceSecondary);

let lastWorkspaceStep = "workspace-heading";
let activeWorkspaceId = "";
let activeWorkspaceName = "";
let workspaceExplicitSaveBusy = false;
let userProfileBusy = false;
let activeWorkspaceStorageDirectory = "";
let activeWorkspaceKey = "";
let lastWorkspaceFingerprint = "";
let workspaceAutosaveBusy = false;
async function waitForWorkspaceAutosave() {
  const deadline = Date.now() + 30000;
  while (workspaceAutosaveBusy && Date.now() < deadline)
    await new Promise(resolve => setTimeout(resolve, 50));
  if (workspaceAutosaveBusy) throw new Error("GUI_WORKSPACE_BUSY: Wait for the current save to finish and try again.");
}
function collectWorkspaceFields() { checkpointGuiWorkspaceFields(); const fields = {}; for (const id of workspaceFieldIds) { const element = document.getElementById(id); if (!element) continue; fields[id] = element.type === "checkbox" ? element.checked : element.value; } return fields; }
function workspaceFingerprint() { return JSON.stringify({current_step: lastWorkspaceStep, fields: collectWorkspaceFields(), pending_media:collectPendingGuiMedia(), pending_plans:collectSavedGuiPlans(), queue: guiQueueJobs.map(job => [job.job_id, job.status, job.updated_at, job.result_path, job.workflow_errors, job.workflow_skips])}); }
function workspaceKey(workspaceId, storageDirectory) { return JSON.stringify([storageDirectory || "", workspaceId]); }
function selectedWorkspaceReference() {
  const option = workspaceList.selectedOptions[0];
  if (!option?.dataset.workspaceId) return null;
  return {workspaceId: option.dataset.workspaceId, storageDirectory: option.dataset.storageDirectory || "", key: option.value, queueCount:Number(option.dataset.queueCount || 0)};
}
function activateWorkspace(workspace, storageDirectory) { automaticRecoveryReady = true; activeWorkspaceId = workspace.workspace_id; activeWorkspaceName = workspace.name; activeWorkspaceStorageDirectory = storageDirectory || ""; activeWorkspaceKey = workspaceKey(activeWorkspaceId, activeWorkspaceStorageDirectory); workspaceAutosave.disabled = false; workspaceAutosave.checked = true; lastWorkspaceFingerprint = workspaceFingerprint(); workspaceAutosaveStatus.textContent = workspaceAutosave.checked ? "Auto-save active. Changes are saved within a few seconds." : "Auto-save is off for this active workspace."; document.dispatchEvent(new Event("ewp-active-project")); }
function showWorkspacePendingState() { if (activeWorkspaceId && workspaceAutosave.checked && !workspaceAutosave.disabled && workspaceFingerprint() !== lastWorkspaceFingerprint) workspaceAutosaveStatus.textContent = "Changes pending for auto-save. They will be validated within a few seconds."; }
for (const section of document.querySelectorAll("main > section")) { if (section === workspaceSection) continue; section.addEventListener("focusin", () => { lastWorkspaceStep = section.getAttribute("aria-labelledby") || lastWorkspaceStep; showWorkspacePendingState(); }); section.addEventListener("click", () => { lastWorkspaceStep = section.getAttribute("aria-labelledby") || lastWorkspaceStep; showWorkspacePendingState(); }); }
for (const id of workspaceFieldIds) { const element = document.getElementById(id); element?.addEventListener("input", showWorkspacePendingState); element?.addEventListener("change", showWorkspacePendingState); }
workspaceName.addEventListener("input", showWorkspacePendingState);
workspaceDirectory.addEventListener("input", showWorkspacePendingState);
let localModelRestoreDepth = 0;
async function applyWorkspaceFields(fields) { retainVideoAudio.checked = fields["retain-video-audio"] !== false; localModelRestoreDepth++; try { document.querySelectorAll("label.confirmation input[type=checkbox]:not(#user-profile-dictionaries)").forEach(element => { element.checked = false; }); for (const [id, value] of Object.entries(fields).sort(([a],[b]) => Number(b === "correction-provider" || b === "translation-provider") - Number(a === "correction-provider" || a === "translation-provider"))) { const element = document.getElementById(id); if (!element) continue; if (element.type === "checkbox") element.checked = value === true; else element.value = String(value); element.dispatchEvent(new Event("change", {bubbles: true})); element.dispatchEvent(new Event("input", {bubbles: true})); } await restoreWorkspaceReviewIfPresent(); await restoreGuiWorkspaceFields(); } finally { localModelRestoreDepth--; if(typeof guiUserStorageLocations !== "undefined" && guiUserStorageLocations) applyUserStorageLocations(guiUserStorageLocations); } }
async function restoreWorkspaceReviewIfPresent() { const root = reviewForm.elements.namedItem("project_output_directory").value; if (!root || reviewDocument) return; try { const payload = await postReview("session/restore", {project_output_directory: root, result_path: reviewValue("result_path")}); const session = payload.session; reviewForm.elements.namedItem("result_path").value = session.result_path; const standard = ["review_output_directory", "revision_output_directory", "export_output_directory"].every(name => session[name] === joinedPath(root, name.replace("_output_directory", "s"))); document.querySelector("#custom-review-paths").checked = !standard; for (const name of ["review_output_directory", "revision_output_directory", "export_output_directory"]) reviewForm.elements.namedItem(name).value = session[name]; updateReviewDirectories(); renderReview(payload); appliedRevisionPath = session.applied_revision_path || ""; if (appliedRevisionPath) { const exportButton = document.querySelector("#export-review"); exportButton.disabled = false; exportButton.title = "Export publication files from the applied verified revision."; } persistReview(); setReviewStatus(appliedRevisionPath ? "Saved applied review restored from workspace" : "Saved review restored from workspace; preview is required again", payload); showReviewSummary([["Publication", appliedRevisionPath ? "Immutable revision already written" : "None — restored editable draft"], ["Review file", shortName(payload.review_path)], ["Source", payload.source_verification]]); } catch (error) { if (!error.message.startsWith("GUI_REVIEW_SESSION_NOT_FOUND")) setReviewStatus(error.message); } }
let managedWorkspaceCatalog = "";
function workspaceStorageDirectory() {return workspaceDirectory.value.trim() || managedWorkspaceCatalog;}
async function workspacePost(path, body = {}, options = {}) { const {storageDirectory = workspaceStorageDirectory(), ...requestOptions} = options; return queuePost(path, {...body, storage_directory: storageDirectory}, requestOptions); }
const managedSourcesDetails = document.createElement("details");
managedSourcesDetails.id = "managed-sources";
managedSourcesDetails.innerHTML = '<summary>Managed source copies</summary><p class="field-hint">Inventory browser-selected copies under the shared output directory. Cleanup audits the current queue, the default workspace catalog, the selected custom workspace catalog, and workflow lineage in this output directory. Workspace catalogs stored elsewhere are unknown and must be checked separately.</p><div class="actions"><button type="button" id="refresh-managed-sources">Refresh source inventory</button><button type="button" id="cleanup-managed-sources" class="danger" disabled>Delete selected unreferenced copies</button></div><p id="managed-sources-status" role="status">Inventory has not been loaded.</p><div id="managed-sources-list"></div>';
workspaceStatus.after(managedSourcesDetails);
const managedSourcesStatus = document.querySelector("#managed-sources-status");
const managedSourcesList = document.querySelector("#managed-sources-list");
const cleanupManagedSourcesButton = document.querySelector("#cleanup-managed-sources");
const selectedManagedSources = new Set();
const managedSourcePaths = new Map();
function managedSourcesRequest(path, body = {}) { return queuePost(path, {output_directory: workflow.elements.namedItem("output_directory").value, storage_directory: workspaceStorageDirectory(), ...body}); }
function formatManagedSourceSize(value) { if (value < 1024) return `${value} B`; if (value < 1024 * 1024) return `${(value / 1024).toFixed(1)} KiB`; return `${(value / (1024 * 1024)).toFixed(1)} MiB`; }
function renderManagedSources(payload) {
  selectedManagedSources.clear();
  managedSourcePaths.clear();
  cleanupManagedSourcesButton.disabled = true;
  managedSourcesList.replaceChildren();
  if (!payload.sources.length) {
    managedSourcesList.innerHTML = "<p>No managed source copies exist under this output directory.</p>";
    managedSourcesStatus.textContent = `Inventory complete. ${payload.workspace_count} saved workspace${payload.workspace_count === 1 ? "" : "s"} audited.`;
    return;
  }
  const table = document.createElement("table");
  table.className = "queue-table";
  table.innerHTML = "<thead><tr><th>Select</th><th>Type</th><th>File</th><th>Size</th><th>Retention</th></tr></thead>";
  const body = document.createElement("tbody");
  for (const source of payload.sources) {
    managedSourcePaths.set(source.relative_path, source.path);
    const row = document.createElement("tr");
    const selection = document.createElement("td");
    const checkbox = document.createElement("input");
    checkbox.type = "checkbox";
    checkbox.disabled = !source.removable;
    checkbox.setAttribute("aria-label", `Select ${source.filename} for permanent managed-source cleanup`);
    checkbox.addEventListener("change", () => {
      if (checkbox.checked) selectedManagedSources.add(source.relative_path);
      else selectedManagedSources.delete(source.relative_path);
      cleanupManagedSourcesButton.disabled = selectedManagedSources.size === 0;
    });
    selection.append(checkbox);
    const type = document.createElement("td");
    type.textContent = source.category === "canonical" ? "Canonical JSON" : "Media";
    const file = document.createElement("td");
    file.textContent = source.filename;
    file.title = source.path;
    const size = document.createElement("td");
    size.textContent = formatManagedSourceSize(source.size_bytes);
    const retention = document.createElement("td");
    retention.textContent = source.removable ? "Unreferenced — eligible for cleanup" : source.references.join("; ");
    row.append(selection, type, file, size, retention);
    body.append(row);
  }
  table.append(body);
  managedSourcesList.append(table);
  const removable = payload.sources.filter(source => source.removable).length;
  managedSourcesStatus.textContent = `Inventory complete: ${payload.sources.length} managed cop${payload.sources.length === 1 ? "y" : "ies"}, ${removable} eligible; ${payload.workspace_count} saved workspace${payload.workspace_count === 1 ? "" : "s"} audited.`;
}
document.querySelector("#refresh-managed-sources").addEventListener("click", async () => {
  try {
    renderManagedSources(await queuePost(
      "/api/v1/managed-sources/inventory",
      {
        output_directory: workflow.elements.namedItem("output_directory").value,
        storage_directory: workspaceStorageDirectory(),
      },
      {trigger: document.querySelector("#refresh-managed-sources")},
    ));
  } catch (error) { managedSourcesStatus.textContent = error.message; }
});
cleanupManagedSourcesButton.addEventListener("click", async () => {
  const relativePaths = [...selectedManagedSources];
  if (!relativePaths.length) return;
  if (!window.confirm(`Permanently delete ${relativePaths.length} selected unreferenced managed source cop${relativePaths.length === 1 ? "y" : "ies"}? This cannot be undone by EWP Transcriber. Confirm that this output directory and any separate workspace catalogs are backed up.`)) return;
  try {
    const payload = await managedSourcesRequest("/api/v1/managed-sources/cleanup", {relative_paths: relativePaths, confirmed: true});
    const removedPaths = new Set(relativePaths.map(path => managedSourcePaths.get(path)).filter(Boolean));
    for (const id of ["correction-result-path", "review-result-path", "translation-result-path"]) {
      const input = document.getElementById(id);
      if (input && removedPaths.has(input.value)) input.value = "";
    }
    const refreshed = await managedSourcesRequest("/api/v1/managed-sources/inventory");
    renderManagedSources(refreshed);
    managedSourcesStatus.textContent = `${payload.removed.length} unreferenced managed source cop${payload.removed.length === 1 ? "y" : "ies"} permanently deleted. Publication artifacts were not changed.`;
  } catch (error) { managedSourcesStatus.textContent = error.message; }
});
function updateWorkspaceSelectionControls(resetName = false) { const selectedWorkspace = selectedWorkspaceReference(); workspaceName.readOnly=Boolean(selectedWorkspace) && !/^(Recovery|task|zadanie) \d{4}-/.test(workspaceList.selectedOptions[0]?.dataset.name || "");if(selectedWorkspace){if(resetName || workspaceName.readOnly || selectedWorkspace.key !== activeWorkspaceKey || !workspaceName.value.trim())displayWorkspaceName(workspaceList.selectedOptions[0].dataset.name || workspaceName.value);clearWorkspaceNameError();showWorkspaceFile(workspaceList.selectedOptions[0].dataset.workspaceFile);}else showWorkspaceFile(""); const available = selectedWorkspace && workspaceList.selectedOptions[0]?.dataset.available === "true"; loadWorkspaceButton.disabled = !available; loadWorkspaceButton.title = selectedWorkspace && !available ? "This saved workspace references unavailable paths. It can be removed or overwritten." : ""; deleteWorkspaceButton.disabled = !selectedWorkspace; workspaceAutosave.disabled = !automaticRecoveryReady && !activeWorkspaceId; }
async function refreshWorkspaces(selectedKey = workspaceList.value, options = {}) { const request=++workspaceListRequest,revision=workspaceSelectionRevision;const payload = await workspacePost("/api/v1/workspaces/list", {}, options);if(request!==workspaceListRequest)return;if(revision!==workspaceSelectionRevision)selectedKey=workspaceList.value;workspaceList.innerHTML = '<option value="">Save as a new workspace</option>'; for (const item of payload.workspaces) { const option = document.createElement("option"); option.value = workspaceKey(item.workspace_id, item.storage_directory); option.dataset.workspaceId = item.workspace_id; option.dataset.name=item.name;option.dataset.savedAt=item.saved_at;option.dataset.workspaceFile=item.workspace_file || ""; option.dataset.storageDirectory = item.storage_directory || ""; option.dataset.available = String(item.available); option.dataset.queueCount = String(item.queue_count || 0); option.textContent = `${item.name} · ${item.catalog} catalog · ${item.available ? "available" : "paths unavailable"} · ${new Date(item.saved_at).toLocaleString()}`; option.title = item.storage_directory || "Private default workspace catalog"; option.selected = option.value === selectedKey; workspaceList.append(option); } updateWorkspaceSelectionControls(); }
document.querySelector("#refresh-workspaces").addEventListener("click", async () => { try { await refreshWorkspaces(workspaceList.value); workspaceStatus.textContent = "Saved workspace list refreshed."; } catch (error) { workspaceStatus.textContent = error.message; } });
document.querySelector("#save-workspace").addEventListener("click", async () => {
  if(workspaceName.value.trim().length>100) {
    workspaceName.classList.add("field-error");workspaceName.setAttribute("aria-invalid","true");workspaceName.setAttribute("aria-describedby","workspace-status");
    workspaceStatus.textContent="GUI_WORKSPACE_REQUEST_INVALID: Workspace name must contain 1 to 100 characters";workspaceName.focus({preventScroll:true});return;
  }
  if (workspaceExplicitSaveBusy || workspaceRestoreBusy || userProfileBusy) return;
  workspaceExplicitSaveBusy = true;
  const fingerprint = workspaceFingerprint();
  const selectionRevision = workspaceSelectionRevision;
  const requestedWorkspace=selectedWorkspaceReference(),requestedName=workspaceName.value.trim() || defaultWorkspaceName();
  const pendingMedia = collectPendingGuiMedia();
  workspaceStatus.classList.add("gui-status-working");
  workspaceStatus.textContent = "Saving current work…";
  try {
    await waitForWorkspaceAutosave();
    if (reviewDocument && reviewDirty) await saveReviewDraft();
    if (translationReview && translationReviewDirty && !(await saveEnhancedTranslationReview())) {
      throw new Error("GUI_WORKSPACE_REVIEW_SAVE_FAILED: The open translation draft could not be saved.");
    }
    const selectedWorkspace = requestedWorkspace;
    const targetStorageDirectory = selectedWorkspace?.storageDirectory ?? workspaceStorageDirectory();
    const pendingPlans=collectSavedGuiPlans(), planSignature=JSON.stringify(pendingPlans);
    const payload = await workspacePost("/api/v1/workspaces/save", {
      workspace_id: selectedWorkspace?.workspaceId || "", name: requestedName,
      current_step: lastWorkspaceStep, fields: collectWorkspaceFields(), pending_media:pendingMedia, pending_plans:pendingPlans,
    }, {storageDirectory: targetStorageDirectory});
    const saved = payload.workspace;
    showWorkspaceFile(payload.workspace_file);
    adoptSavedGuiMedia(saved.pending_media || [], pendingMedia, saved.pending_plans || [], planSignature);
    for (const [id, value] of Object.entries(saved.fields)) {
      const element = document.getElementById(id);
      if (value === "" && element && element.type !== "checkbox" && fingerprint === workspaceFingerprint()) element.value = "";
    }
    const savedKey = workspaceKey(saved.workspace_id, targetStorageDirectory);
    const unchanged = fingerprint === workspaceFingerprint();
    const selectionUnchanged = selectionRevision === workspaceSelectionRevision;
    await refreshWorkspaces(selectionUnchanged ? savedKey : workspaceList.value, {feedback: false});
    if (selectionUnchanged) displayWorkspaceName(saved.name);
    activateWorkspace(saved, targetStorageDirectory);
    lastWorkspaceFingerprint = unchanged ? workspaceFingerprint() : fingerprint;
    const temporaryOmitted = payload.temporary_jobs_omitted || 0;
    const unavailableJobsOmitted = payload.unavailable_jobs_omitted || 0;
    const unavailableFieldsOmitted = payload.unavailable_fields_omitted || 0;
    const omissions = [];
    if (temporaryOmitted) omissions.push(`${temporaryOmitted} session-picked queue item${temporaryOmitted === 1 ? "" : "s"} omitted because their temporary source cannot survive a GUI restart.`);
    if (unavailableJobsOmitted) omissions.push(`${unavailableJobsOmitted} unavailable queue item${unavailableJobsOmitted === 1 ? "" : "s"} omitted; check missing source or result files before restoring it.`);
    if (unavailableFieldsOmitted) omissions.push(`${unavailableFieldsOmitted} stale file field${unavailableFieldsOmitted === 1 ? "" : "s"} cleared.`);
    workspaceStatus.textContent = `Workspace saved: ${saved.name}.`;
    for (const message of omissions) { const detail = document.createElement("span"); detail.textContent = message; workspaceStatus.append(" ", detail); }
  } catch (error) {
    workspaceStatus.textContent = error.message;
    if(error.message.includes("GUI_WORKSPACE_NAME_EXISTS")) {
      workspaceName.classList.add("field-error");workspaceName.setAttribute("aria-invalid","true");workspaceName.setAttribute("aria-describedby","workspace-status");workspaceName.focus({preventScroll:true});
    }
  } finally {
    workspaceStatus.classList.remove("gui-status-working");
    workspaceExplicitSaveBusy = false;
    scheduleAutomaticWorkspaceSave();
  }
});
document.querySelector("#load-workspace").addEventListener("click", loadSelectedWorkspace);
importWorkspaceInput.addEventListener("change", async () => { const file = importWorkspaceInput.files?.[0]; importWorkspaceInput.value = ""; if (!file) return; try { const targetStorageDirectory = workspaceStorageDirectory(); const payload = await postSelectedFile("/api/v1/import-workspace-file", file, importWorkspaceButton, {"X-EWP-Workspace-Directory": encodeURIComponent(targetStorageDirectory)}); workspaceName.value = payload.workspace.name; await refreshWorkspaces(workspaceKey(payload.workspace.workspace_id, targetStorageDirectory), {feedback: false}); workspaceStatus.textContent = `Saved work state file imported: ${payload.workspace.name}.`; } catch (error) { workspaceStatus.textContent = error.message; } });
deleteWorkspaceButton.addEventListener("click", () => {
  confirmWorkspaceRemoval(selectedWorkspaceReference(), workspaceList.selectedOptions[0]?.dataset.name);
});
function confirmWorkspaceRemoval(selectedWorkspace, name, onRemoved) {
  if (!selectedWorkspace || !name || workspaceExplicitSaveBusy || workspaceRestoreBusy || projectSwitchBusy) return;
  const pl = document.documentElement.lang === "pl";
  const dialog = document.createElement("dialog");
  dialog.id = "remove-workspace-dialog";
  dialog.className = "source-batch-dialog";
  dialog.dataset.guiContent = "true";
  dialog.setAttribute("aria-labelledby","remove-workspace-title");
  const heading = document.createElement("h2"), warning = document.createElement("p"), report = document.createElement("div");
  heading.id = "remove-workspace-title";
  const active = selectedWorkspace.key === activeWorkspaceKey;
  heading.textContent = onRemoved
    ? (pl ? `Usunąć projekt „${name}”?` : `Remove project “${name}”?`)
    : (pl ? `Usunąć zapis „${name}”?` : `Remove saved work “${name}”?`);
  if (active) heading.textContent = pl
    ? `Usunąć otwarty projekt „${name}”?`
    : `Remove the open project “${name}”?`;
  warning.textContent = pl ?
    "Najpierw wykonaj kopie wyeksportowanych transkrypcji i tłumaczeń. Usunięcie zapisu kasuje też jego pliki pośrednie, w tym szkice korekty i tłumaczenia, oraz dźwięk wyodrębniony z wideo. Pliki powiązane z innymi zapisami, oryginały, wyniki ASR i eksporty pozostaną na dysku." :
    "Back up exported transcripts and translations first. Removing this save also deletes its intermediate files, including review and translation drafts, and audio extracted from videos. Files shared with other saves, originals, ASR results and exports stay on disk.";
  if (onRemoved) warning.textContent += pl
    ? " Usunięte zostaną również niewspółdzielone kopie nagrań w katalogu media zarządzanym przez EwP."
    : " This also removes the project's unshared recording copies in the EwP managed media folder.";
  if (active) warning.textContent += pl
    ? " Po usunięciu tego projektu i zamknięciu okna otworzy się nowy, pusty projekt."
    : " After removal, closing this dialog will open a new, empty project.";
  report.setAttribute("role","status");
  report.style.overflowWrap = "anywhere";
  const buttons = document.createElement("div"), cancel = document.createElement("button"), confirm = document.createElement("button");
  buttons.className = "stage-queue-controls";
  cancel.type = confirm.type = "button";
  cancel.textContent = pl ? "Anuluj" : "Cancel";
  confirm.textContent = pl ? "Usuń zapis i jego pliki" : "Remove save and its files";
  if (onRemoved) confirm.textContent = pl ? "Usuń projekt i jego pliki" : "Remove project and its files";
  confirm.className = "danger";
  confirm.id = "confirm-remove-workspace";
  buttons.append(cancel,confirm);
  dialog.append(heading,warning,report,buttons);
  document.body.append(dialog);
  let reload = false;
  cancel.onclick = () => dialog.close();
  dialog.oncancel = event => { if (cancel.disabled) event.preventDefault(); };
  dialog.onclose = () => {
    dialog.remove();
    if (reload) {
      window.sessionStorage.setItem("ewp-clear-after-reload", "1");
      window.location.reload();
    }
  };
  confirm.onclick = async () => {
    if (!automaticRecoveryReady || workspaceRestoreBusy || workspaceExplicitSaveBusy || projectSwitchBusy ||
        guiMediaImportBusy || guiResultImportBusy || guiBatchBusy || guiQueueStarting || pendingGuiResultFiles.length ||
        guiQueueJobs.some(job => ["running","queued","cancel_requested"].includes(job.status)) ||
        document.querySelector('[data-generation-busy="true"]')) {
      report.textContent = pl ? "Zakończ bieżącą operację przed usunięciem zapisu." : "Finish the current operation before removing this save.";
      return;
    }
    cancel.disabled = confirm.disabled = true;
    report.classList.add("gui-status-working");
    report.textContent = pl ? "Sprawdzam powiązania plików…" : "Checking files shared with other saves…";
    try {
      await waitForWorkspaceAutosave();
      await workspaceLocationWrites;
      if (!await saveAutomaticWorkspace(true, true, true) || reviewDirty || translationReviewDirty ||
          workspaceFingerprint() !== lastWorkspaceFingerprint)
        throw new Error(workspaceAutosaveStatus.textContent);
      workspaceExplicitSaveBusy = true;
      if (active !== (selectedWorkspace.key === activeWorkspaceKey))
        throw new Error(pl ? "Otwarty projekt się zmienił. Wybierz zapis ponownie." : "The open project changed. Select the save again.");
      const result = await workspacePost("/api/v1/workspaces/delete", {
        workspace_id:selectedWorkspace.workspaceId, expected_name:name, active, confirmed:true, remove_media_copies:Boolean(onRemoved)
      }, {storageDirectory:selectedWorkspace.storageDirectory, feedback:false});
      if (active) {
        reload = true;
        clearTimeout(automaticRecoveryTimer);
        automaticRecoveryReady = workspaceAutosave.checked = false;
        activeWorkspaceId = activeWorkspaceKey = activeWorkspaceName = activeWorkspaceStorageDirectory = "";
        localStorage.removeItem(reviewStorageKey);
        localStorage.removeItem(translationReviewStorageKey);
      }
      confirm.remove();
      cancel.textContent = pl ? "Zamknij" : "Close";
      warning.remove();
      heading.textContent = pl ? `Usunięto zapis „${name}”` : `Removed saved work “${name}”`;
      report.textContent = pl ? "Plik zapisu projektu usunięto z dysku. Projekt zniknął z listy zapisów." : "The project save file was deleted from disk and removed from the list.";
      const line = text => { const p = document.createElement("p"); p.textContent = text; report.append(p); };
      if (result.incomplete) {
        if (result.unavailable_catalogs) line(pl
          ? `Liczba niedostępnych katalogów zapisów: ${result.unavailable_catalogs}.`
          : `Unavailable save folders: ${result.unavailable_catalogs}.`);
        line(pl ? "Zachowano wszystkie pliki robocze i kopie nagrań. Nie można było sprawdzić, czy korzystają z nich inne projekty." : "All working files and recording copies were kept because other projects may use them.");
      } else {
        line(pl ? `Liczba usuniętych plików roboczych i kopii nagrań: ${result.removed.length}.` : `Working files and recording copies removed: ${result.removed.length}.`);
      }
      if (active) {
        line(pl ? "Zamknięto otwarty projekt. Po zamknięciu tego okna otworzy się nowy, pusty projekt." : "The open project was closed. Close this dialog to open a new, empty project.");
        cancel.textContent = pl ? "Otwórz pusty projekt" : "Open empty project";
      }
      for (const {name:file, workspaces} of result.retained) {
        for (const other of workspaces) line(pl ? `Plik ${file} nie został usunięty, bo jest z nim powiązany zapis ${other}.` : `File ${file} was kept because it is linked to saved work ${other}.`);
      }
      for (const file of result.failed) line(pl ? `Nie udało się bezpiecznie usunąć pliku ${file}.` : `Could not safely remove ${file}.`);
      if (!active) {
        onRemoved?.();
        await refreshWorkspaces(activeWorkspaceKey, {feedback:false});
        workspaceStatus.textContent = "Saved work state removed.";
      }
    } catch (error) { report.textContent = error.message; }
    finally {
      report.classList.remove("gui-status-working");
      workspaceExplicitSaveBusy = false;
      cancel.disabled = confirm.disabled = false;
      cancel.focus();
    }
  };
  dialog.showModal();
  cancel.focus();
}
clearCurrentStateButton.addEventListener("click", async () => {
  if (!window.confirm("Clear the current queue and unsaved browser work, then start with a blank slate? Saved work states, transcripts, reviews, revisions, exports, and dictionaries will not be deleted. Active transcription must finish first.")) return;
  try {
    const payload = await queuePost("/api/v1/transcriptions/clear-current", {confirmed: true}, {trigger: clearCurrentStateButton});
    activeWorkspaceId = "";
    activeWorkspaceStorageDirectory = "";
    activeWorkspaceKey = "";
    workspaceAutosave.disabled = true;
    for (const storage of [window.localStorage, window.sessionStorage]) {
      for (let index = storage.length - 1; index >= 0; index -= 1) {
        const key = storage.key(index);
        if (key?.startsWith("ewp-")) storage.removeItem(key);
      }
    }
    window.sessionStorage.setItem("ewp-clear-after-reload", "1");
    workspaceStatus.textContent = `Cleared ${payload.cleared} queue item${payload.cleared === 1 ? "" : "s"}; reloading the blank work area.`;
    reviewDirty = false;
    translationReviewDirty = false;
    window.location.reload();
  } catch (error) { workspaceStatus.textContent = error.message; }
});
workspaceList.addEventListener("change", () => updateWorkspaceSelectionControls(true));
workspaceAutosave.addEventListener("change", () => { workspaceAutosaveStatus.textContent = workspaceAutosave.checked ? "Auto-save active. Changes are saved within a few seconds." : "Auto-save is off for this active workspace."; });
// Automatic persistence is initialized after local locations and the complete GUI adapters.

const restoreReviewButton = document.querySelector("#restore-review");
const restoredReviewButton = restoreReviewButton.cloneNode(true);
restoreReviewButton.replaceWith(restoredReviewButton);
restoredReviewButton.addEventListener("click", () => {
  const resultPath = reviewValue("result_path");
  const outputRoot = reviewValue("project_output_directory");
  if (!resultPath || !outputRoot) {
    setReviewStatus("GUI_REVIEW_SESSION_INPUT_REQUIRED: Choose a canonical result and review output root first.");
    return;
  }
  openManualReviewForResult(resultPath, outputRoot, reviewSourceRevisionPath);
});
const refreshJobsForWorkspace = refreshJobs;
refreshJobs = async function() {
  const previousSignature = jobsSignature;
  const payload = await refreshJobsForWorkspace();
  if (jobsSignature !== previousSignature) showWorkspacePendingState();
  return payload;
};
const stageQueueSelections = {correction: new Set(), translation: new Set()};
const stageQueueStateLabels = {
  pending: "not started",
  complete: "completed",
  failed: "error",
  skipped: "skipped",
};
let stageQueueJobs = [];
const stageQueueDefinitions = [
  {
    id: "correction",
    heading: "Correction queue",
    description: "Choose completed recordings for export or optional correction, or open one recording to work on it individually.",
    insertBefore: correctionForm,
    selectable: false,
    actionLabel: "Reopen correction",
  },
  {
    id: "review",
    heading: "Review and verified export queue",
    description: "Open one recording's saved review or prepare its own editable review. This never changes another recording's draft.",
    insertBefore: reviewForm,
    selectable: false,
    actionLabel: "Reopen review / export",
  },
  {
    id: "translation",
    heading: "Translation queue",
    description: "Choose one verified source to reopen its optional translation stage. Selection lasts only for this page and does not start provider work.",
    insertBefore: translationForm,
    selectable: true,
    actionLabel: "Reopen translation",
  },
  {
    id: "semantic-review",
    heading: "Semantic review and translated export queue",
    description: "Reopen a non-final translation candidate in its own semantic review. Final publication still requires preview and manual verification.",
    insertBefore: document.querySelector("#translation-review-editor"),
    selectable: false,
    actionLabel: "Reopen semantic review",
  },
];

function installStageQueues() {
  for (const definition of stageQueueDefinitions) {
    const surface = document.createElement("section");
    surface.id = `stage-queue-${definition.id}`;
    surface.className = "stage-queue";
    surface.setAttribute("aria-labelledby", `stage-queue-${definition.id}-heading`);
    const heading = document.createElement("h3");
    heading.id = `stage-queue-${definition.id}-heading`;
    heading.textContent = definition.heading;
    const count = document.createElement("span");
    count.className = "stage-queue-summary";
    count.dataset.stageQueueCount = definition.id;
    heading.append(count);
    const intro = document.createElement("p");
    intro.className = "stage-queue-intro";
    intro.textContent = definition.description;
    const legend = document.createElement("p");
    legend.className = "workflow-progress";
    legend.append(
      "Legend:",
      workflowIndicator("not started", {state: "pending"}),
      workflowIndicator("completed", {state: "complete"}),
      workflowIndicator("error", {state: "failed"}),
      workflowIndicator("skipped", {state: "skipped"}),
    );
    const controls = document.createElement("div");
    controls.className = "stage-queue-controls";
    const importInput = document.createElement("input");
    importInput.type = "file";
    importInput.accept = ".json,application/json";
    importInput.multiple = true;
    importInput.hidden = true;
    const importButton = document.createElement("button");
    importButton.type = "button";
    importButton.textContent = "Add saved results…";
    importButton.title = "Choose completed canonical result JSON files with the browser's native file picker.";
    importButton.addEventListener("click", () => importInput.click());
    let pendingFiles = [];
    let importBusy = false;
    async function importPendingFiles() {
      if (!pendingFiles.length || importBusy) return;
      const outputRoot = workflowOutput.value.trim();
      if (!outputRoot) {
        localStatus.textContent = `GUI_OUTPUT_REQUIRED: ${pendingFiles.length} selected file${pendingFiles.length === 1 ? "" : "s"} retained. Choose a durable shared output folder in Inspect and plan; import will continue when the path is set.`;
        return;
      }
      const files = pendingFiles;
      pendingFiles = [];
      importBusy = true;
      let added = 0;
      const errors = [];
      try {
        for (const file of files) {
          try {
            const payload = await postSelectedFile(
              "/api/v1/import-canonical-file", file, importButton,
              {"X-EWP-Output-Directory": encodeURIComponent(outputRoot)},
            );
            if (payload.imported) added += 1;
          } catch (error) {
            errors.push(`${file.name}: ${error.message}`);
          }
        }
        jobsSignature = "";
        await refreshJobs();
        localStatus.textContent = `${added} saved result${added === 1 ? "" : "s"} added. ${errors.length ? `${errors.length} failed: ${errors.join("; ")}` : ""}`;
      } finally {
        importBusy = false;
        if (pendingFiles.length) void importPendingFiles();
      }
    }
    importInput.addEventListener("change", () => {
      pendingFiles = [...(importInput.files || [])];
      importInput.value = "";
      void importPendingFiles();
    });
    workflowOutput.addEventListener("change", () => { void importPendingFiles(); });
    const importFeedback = document.createElement("span");
    importFeedback.className = "feedback-anchor";
    importFeedback.append(importButton, importInput);
    controls.append(importFeedback);
    const localStatus = document.createElement("p");
    localStatus.className = "stage-queue-status";
    localStatus.setAttribute("role", "status");
    if (definition.selectable) {
      const selectAll = document.createElement("button");
      selectAll.type = "button";
      selectAll.textContent = "Select all actionable items";
      selectAll.dataset.stageQueueSelectAll = definition.id;
      selectAll.addEventListener("click", () => selectAllStageQueueItems(definition.id));
      const selectionCount = document.createElement("span");
      selectionCount.className = "stage-queue-count";
      selectionCount.dataset.stageQueueSelectionCount = definition.id;
      controls.append(selectAll, selectionCount);
    }
    const items = document.createElement("div");
    items.className = "stage-queue-items";
    items.dataset.stageQueueItems = definition.id;
    surface.append(heading, intro, controls, localStatus, items, legend);
    definition.insertBefore.before(surface);
  }
}

function queueItemsForStage(jobs, stage) {
  return jobs.filter(job => {
    if (job.status !== "completed" || !job.result_path) return false;
    if (stage === "semantic-review") return true;
    return true;
  });
}

function stageState(job, stage) {
  if (stage === "review") return job.workflow?.review || {state: "pending"};
  if (stage === "translation") return job.workflow?.assisted_translation || {state: "pending"};
  if (stage === "semantic-review") {
    const translation = job.workflow?.translation || {state: "pending"};
    return translation;
  }
  return job.workflow?.[stage] || {state: "pending"};
}

function stageQueueItemIsActionable(job, stage) {
  return ["pending", "failed"].includes(stageState(job, stage).state);
}

function stageQueueItemDetails(job, stage) {
  const focused = new Set({
    correction: ["correction"],
    review: ["review", "original_export"],
    translation: ["assisted_translation"],
    "semantic-review": ["translation", "translated_export"],
  }[stage]);
  const workflow = job.workflow || {};
  return [
    ["transcription", "ASR", workflow.transcription],
    ["correction", "Correction", workflow.correction],
    ["review", "Review", workflow.review],
    ["original_export", "Original export", workflow.original_export],
    ["assisted_translation", "LLM translation", workflow.assisted_translation],
    ["translation", "Translation", workflow.translation],
    ["translated_export", "Translated export", workflow.translated_export],
  ].map(([name, label, value]) => {
    const indicator = workflowIndicator(label, value);
    if (focused.has(name)) indicator.classList.add("workflow-stage-focus");
    else indicator.classList.add("workflow-stage-muted");
    return indicator;
  });
}

for(const [form,statusId,code] of [[correctionForm,"correction-status","GUI_CORRECTION_CONFIRMATION_REQUIRED"],[translationForm,"translation-status","GUI_TRANSLATION_CONFIRMATION_REQUIRED"]]) {
  form.addEventListener("submit",event=>{
    if(!requireGuiVerification(form.elements.namedItem("confirmed"),document.getElementById(statusId),"Confirm the API disclosure and manual review requirements before generating a candidate.",code)) {event.preventDefault();event.stopImmediatePropagation();}
  },true);
}


correctionForm.addEventListener("submit", event => {
  const selected = selectedSourceJobs();
  if (!selected.length) return;
  event.preventDefault();
  event.stopImmediatePropagation();
  const eligible = selected.filter(job => stageQueueItemIsActionable(job, "correction"));
  if (!eligible.length) {
    document.querySelector("#correction-status").textContent = "Select recordings still eligible for correction.";
    return;
  }
  void startSelectedCorrection(eligible, new FormData(correctionForm));
}, true);

translationForm.addEventListener("submit", async event => {
  const selected = stageQueueJobs.filter(job => (
    stageQueueSelections.translation.has(job.job_id)
    && stageQueueItemIsActionable(job, "translation")
  ));
  if (!selected.length) {
    if (!String(translationForm.elements.namedItem("result_path").value || "").trim()) {
      event.preventDefault();
      event.stopImmediatePropagation();
      document.querySelector("#translation-status").textContent = "Select actionable queue items or reopen one translation before generating a candidate.";
    }
    return;
  }
  event.preventDefault();
  event.stopImmediatePropagation();
  const submit = document.querySelector("#generate-translation");
  const form = new FormData(translationForm);
  const status = document.querySelector("#translation-status");
  const summary = document.querySelector("#translation-summary");
  const cloud = form.get("provider") === "openrouter";
  const completed = [];
  const failed = [];
  submit.dataset.generationBusy="true";submit.disabled = true;
  translationCandidate = null;
  document.querySelector("#review-translation").disabled = true;
  document.querySelector("#translation-result").textContent = "";
  summary.replaceChildren();
  try {
    for (const [index, job] of selected.entries()) {
      const root = job.output_directory;
      status.textContent = `Generating translation ${index + 1} of ${selected.length}: ${shortName(job.result_path)}…`;
      const request = {
        result_path: job.result_path,
        source_revision_path: job.workflow?.review?.path || "",
        output_directory: `${root}/translation-candidates`,
        resume_directory: `${root}/translation-state`,
        target_language: form.get("target_language"),
        provider: form.get("provider"),
        model: form.get("model"),
        endpoint: form.get("endpoint"),
        allow_remote_endpoint: form.get("allow_remote_endpoint") === "on",
        allow_cloud: cloud,
        reasoning_max_tokens: cloud ? Number(form.get("reasoning_max_tokens")) || null : null,
        output_mode: form.get("output_mode"),
        dictionary_path: form.get("dictionary_path"),
        confirmed: form.get("confirmed") === "on",
      };
      try {
        const payload = await queuePost("/api/v1/translations/generate", request, {trigger: submit});
        await reportWorkflowSuccess(String(job.result_path), "assisted_translation");
        completed.push([shortName(job.result_path), shortName(payload.candidate_path)]);
        translationCandidate = {
          ...payload, revision_path: request.source_revision_path,
          output_root: root, target_language: request.target_language,
        };
      } catch (error) {
        failed.push([shortName(job.result_path), error.message]);
        await reportWorkflowError(String(job.result_path), "assisted_translation", error);
      } finally {
        stageQueueSelections.translation.delete(job.job_id);
      }
    }
  } finally {
    submit.disabled = false;
    jobsSignature = "";
    await refreshJobs();
  }
  const table = document.createElement("table");
  table.className = "review-summary-table";
  const body = document.createElement("tbody");
  for (const [name, outcome, detail] of [
    ...completed.map(([name, candidate]) => [name, "Candidate", candidate]),
    ...failed.map(([name, message]) => [name, "Error", message]),
  ]) {
    const row = document.createElement("tr");
    for (const value of [name, outcome, detail]) {
      const cell = document.createElement("td");
      cell.textContent = String(value);
      row.append(cell);
    }
    body.append(row);
  }
  table.append(body);
  summary.append(table);
  document.querySelector("#review-translation").disabled = !translationCandidate;
  status.textContent = `Translation batch finished: ${completed.length} candidate${completed.length === 1 ? "" : "s"}, ${failed.length} error${failed.length === 1 ? "" : "s"}. Open each candidate from its semantic review queue row.`;
  translationForm.elements.namedItem("result_path").value = "";
  translationForm.elements.namedItem("source_revision_path").value = "";
  translationForm.elements.namedItem("output_root").value = "";
  delete submit.dataset.generationBusy;refreshGuiTranslationDirection();
}, true);

async function openStageQueueItem(job, stage) {
  guiActiveResult = job.result_path || "";
  showGuiStage(stage);
  const resultPath = job.result_path;
  const outputRoot = job.output_directory;
  const optionalStage = stage === "translation" ? "assisted_translation" : stage;
  if (["correction", "assisted_translation"].includes(optionalStage) && job.workflow?.[optionalStage]?.state === "skipped") {
    try {
      await queuePost("/api/v1/transcriptions/workflow-reopen", {result_path: resultPath, stage: optionalStage});
      jobsSignature = "";
      await refreshJobs();
    } catch (error) {
      document.querySelector(stage === "correction" ? "#correction-status" : "#translation-status").textContent = error.message;
      return;
    }
  }
  if (stage === "correction") {
    clearCorrectionForResult(resultPath, outputRoot, job.workflow);
    guiScrollTo(document.querySelector("#correction-heading"), {behavior: "smooth", block: "start"});
    return;
  }
  if (stage === "review") {
    void openManualReviewForResult(resultPath, outputRoot, job.workflow?.correction?.path || "");
    return;
  }
  if (stage === "translation") {
    const generate=document.querySelector("#generate-translation");delete generate.dataset.generatedFor;generate.dataset.allowRegenerationFor=resultPath;
    translationCandidate = null;
    translationForm.elements.namedItem("result_path").value = resultPath;
    translationForm.elements.namedItem("source_revision_path").value = job.workflow?.review?.path || "";
    translationForm.elements.namedItem("output_root").value = outputRoot;
    translationForm.elements.namedItem("confirmed").checked = false;
    translationForm.elements.namedItem("allow_remote_endpoint").checked = false;
    document.querySelector("#review-translation").disabled = true;
    document.querySelector("#translation-result").textContent = "";
    document.querySelector("#translation-summary").replaceChildren();
    document.querySelector("#translation-status").textContent = "Selected queue output loaded; review provider settings and consent before generating a non-final translation candidate.";
    refreshGuiTranslationDirection();
    guiScrollTo(document.querySelector("#translation-heading"), {behavior: "smooth", block: "start"});
    return;
  }
  const candidatePath = job.workflow?.assisted_translation?.candidate_path || "";
  const requestedCandidate = {
    result_path: resultPath,
    revision_path: job.workflow?.review?.path || "",
    candidate_path: candidatePath,
    output_root: outputRoot,
    target_language: job.language === "pl" ? "en" : job.language === "en" ? "pl" : String(translationForm.elements.namedItem("target_language").value || ""),
  };
  void openEnhancedTranslationReview(requestedCandidate);
}

function selectAllStageQueueItems(stage) {
  const definition = stageQueueDefinitions.find(item => item.id === stage);
  if (!definition) return;
  const actionable = queueItemsForStage(stageQueueJobs, stage)
    .filter(job => stageQueueItemIsActionable(job, stage));
  const selected = stageQueueSelections[stage];
  const allSelected = actionable.length > 0 && actionable.every(job => selected.has(job.job_id));
  if (allSelected) actionable.forEach(job => selected.delete(job.job_id));
  else actionable.forEach(job => selected.add(job.job_id));
  renderStageQueues(stageQueueJobs);
}

function renderStageQueues(jobs) {
  stageQueueJobs = jobs;
  document.dispatchEvent(new CustomEvent("ewp-jobs", {detail: jobs}));
  for (const definition of stageQueueDefinitions) {
    const items = queueItemsForStage(jobs, definition.id);
    const container = document.querySelector(`[data-stage-queue-items="${definition.id}"]`);
    const count = document.querySelector(`[data-stage-queue-count="${definition.id}"]`);
    count.textContent = `(${items.length} item${items.length === 1 ? "" : "s"})`;
    container.replaceChildren();
    if (!items.length) {
      const empty = document.createElement("p");
      empty.className = "stage-queue-empty";
      empty.textContent = "No completed canonical results are available in this GUI queue yet.";
      container.append(empty);
    }
    for (const job of items) {
      const item = document.createElement("article");
      item.className = "stage-queue-item";
      item.dataset.resultPath = job.result_path || "";
      if (definition.id === "correction" || definition.id === "review") {
        item.append(sourceSelectionCheckbox(job));
      } else if (definition.selectable) {
        const checkbox = document.createElement("input");
        checkbox.type = "checkbox";
        checkbox.id = `stage-queue-${definition.id}-${job.job_id}`;
        checkbox.checked = stageQueueSelections[definition.id].has(job.job_id);
        checkbox.disabled = !stageQueueItemIsActionable(job, definition.id);
        checkbox.setAttribute("aria-label", `Select ${job.planned_job_id} for a future bulk ${definition.heading.toLowerCase()} operation`);
        checkbox.addEventListener("change", () => {
          if (checkbox.checked) stageQueueSelections[definition.id].add(job.job_id);
          else stageQueueSelections[definition.id].delete(job.job_id);
          renderStageQueues(jobs);
        });
        item.append(checkbox);
      } else {
        const spacer = document.createElement("span");
        spacer.setAttribute("aria-hidden", "true");
        item.append(spacer);
      }
      const content = document.createElement("div");
      const heading = document.createElement("h4");
      heading.textContent = job.planned_job_id;
      const path = document.createElement("p");
      path.textContent = shortName(job.result_path);
      path.title = job.result_path;
      const progress = document.createElement("div");
      progress.className = "workflow-progress";
      progress.append(...stageQueueItemDetails(job, definition.id));
      content.append(heading, path, progress);
      const workflowStage = job.workflow?.[definition.id === "translation" ? "assisted_translation" : definition.id];
      const stageError = workflowStage?.state === "failed"
        ? job.workflow_errors?.[definition.id === "translation" ? "assisted_translation" : definition.id]
        : "";
      if (stageError) {
        const error = document.createElement("p");
        error.className = "stage-queue-error";
        error.textContent = `Error: ${stageError}`;
        content.append(error);
      }
      const open = document.createElement("button");
      open.type = "button";
      open.textContent = definition.actionLabel;
      open.addEventListener("click", () => openStageQueueItem(job, definition.id));
      item.append(content, open);
      container.append(item);
    }
    if (definition.selectable) {
      const actionable = items.filter(job => stageQueueItemIsActionable(job, definition.id));
      const selectionCount = document.querySelector(`[data-stage-queue-selection-count="${definition.id}"]`);
      const selected = actionable.filter(job => stageQueueSelections[definition.id].has(job.job_id)).length;
      selectionCount.textContent = `${selected} selected; batch execution will remain per-item consent gated.`;
      const selectAll = document.querySelector(`[data-stage-queue-select-all="${definition.id}"]`);
      selectAll.disabled = actionable.length === 0;
      selectAll.textContent = actionable.length > 0 && actionable.every(job => stageQueueSelections[definition.id].has(job.job_id)) ? "Clear selected actionable items" : "Select all actionable items";
    }
  }
  if (typeof syncGuiRecordingSelection === "function") syncGuiRecordingSelection();
}

installStageQueues();
const refreshJobsForStageQueues = refreshJobs;
let stageQueueSignature = "";
refreshJobs = async function() {
  const payload = await refreshJobsForStageQueues();
  const jobs = payload?.jobs || [];
  const signature = JSON.stringify(jobs.map(job => [job.job_id, job.status, job.result_path, job.workflow, job.workflow_errors]));
  if (signature !== stageQueueSignature) {
    stageQueueSignature = signature;
    renderStageQueues(jobs);
    updateBatchQueueControls();
  }
  return payload;
};
document.addEventListener("ewp-jobs",()=>{if(typeof refreshGuiTranslationDirection==="function")refreshGuiTranslationDirection();});
function installFeedbackSlots() {
  const selectors = [
    "#restore-review", "#save-review", "#preview-review",
    "#apply-review", "#export-review", "#review-correction", "#skip-correction", "#generate-correction",
    "#skip-translation", "#generate-translation",
    "#review-translation", "#save-translation-review", "#preview-translation-review",
    "#apply-translation-review", "#export-translation-review", "#proceed-next-output",
    "#refresh-managed-sources", "#cleanup-managed-sources",
  ];
  for (const selector of selectors) {
    const button = document.querySelector(selector);
    if (!button || button.parentElement?.classList.contains("feedback-anchor")) continue;
    const host = document.createElement("span");
    host.className = "feedback-anchor";
    if (button.classList.contains("primary")) host.classList.add("feedback-primary-anchor");
    button.before(host);
    host.append(button);
  }
}
installFeedbackSlots();
const clearedWorkspaceAtStartup = window.sessionStorage.getItem("ewp-clear-after-reload") === "1";
if (clearedWorkspaceAtStartup) {
  window.sessionStorage.removeItem("ewp-clear-after-reload");
  document.querySelectorAll("form").forEach(form => form.reset());
  workspaceName.value = "";
  workspaceDirectory.value = "";
}
start();

// Temporary pipeline workspaces are separate from durable browser-selected source copies.
const tempWorkdirs = document.createElement("details");
tempWorkdirs.id = "temporary-workdirs";
tempWorkdirs.innerHTML = `<summary>Temporary work directories</summary><p class="field-hint">Only the configured temporary root is inspected. Active jobs, referenced paths, legacy workdirs and unknown artifacts are protected. Durable media copies are separate; use Managed source copies to remove unreferenced sources. References cover the current queue and the default and selected workspace catalogs; check other catalogs separately.</p><div class="actions"><label>Retention reason<select id="workdir-reason"><option value="">All</option><option value="failed">Failed</option><option value="cancelled">Cancelled</option><option value="successful-retained">Successful, retained</option><option value="active">Active</option><option value="interrupted">Interrupted</option></select></label><label>Minimum age (days)<input id="workdir-age" type="number" min="0" value="0"></label><button type="button" id="workdir-refresh">Refresh temporary inventory</button></div><div id="workdir-list"></div><div class="actions"><button type="button" id="workdir-preview" disabled>Preview cleanup</button><button type="button" id="workdir-delete" disabled>Confirm deletion</button></div><p id="workdir-status" role="status"></p>`;
dependencyPanel.after(tempWorkdirs);
let workdirPreview = "";
let workdirInventoryRequest = 0;
let workdirPreviewRequest = 0;
const workdirRequest = (action, fields={}) => queuePost(`/api/v1/workdirs/${action}`, {...fields, storage_directory:workspaceStorageDirectory(), fields:collectWorkspaceFields()});
function invalidateWorkdirPreview() { workdirPreviewRequest += 1; workdirPreview = ""; document.querySelector("#workdir-delete").disabled = true; }
async function refreshWorkdirs() {
  invalidateWorkdirPreview();
  const status = document.querySelector("#workdir-status"), list = document.querySelector("#workdir-list");
  const request = ++workdirInventoryRequest;
  list.querySelectorAll("input").forEach(input=>{ input.disabled = true; });
  document.querySelector("#workdir-preview").disabled = true;
  status.textContent = "Refreshing temporary inventory…";
  try {
    const data = await workdirRequest("inventory", {reason:document.querySelector("#workdir-reason").value, older_than_days:Number(document.querySelector("#workdir-age").value)});
    if (request !== workdirInventoryRequest) return;
    list.replaceChildren();
    for (const item of data.entries) {
      const row = document.createElement("label"); row.className = "workdir-row";
      const box = document.createElement("input"); box.type = "checkbox"; box.value = item.id; box.disabled = !item.removable;
      box.addEventListener("change", () => { invalidateWorkdirPreview(); document.querySelector("#workdir-preview").disabled = !list.querySelector("input:checked"); });
      const description = document.createElement("span");
      const identity = document.createElement("span"); identity.setAttribute("data-gui-content", ""); identity.textContent = item.job_id;
      const reason = document.createElement("span"); reason.className = "workdir-retention-reason"; reason.textContent = ({failed:"Failed", cancelled:"Cancelled", "successful-retained":"Successful, retained", active:"Active", interrupted:"Interrupted", "legacy-unknown":"Legacy: creation time unknown"})[item.reason] || item.reason;
      const metadata = document.createElement("span"); metadata.setAttribute("data-gui-content", ""); metadata.textContent = ` · ${item.created_at || "—"} · ${(item.size_bytes / 1048576).toFixed(1)} MiB`;
      description.append(identity, " · ", reason, metadata);
      row.append(box, description);
      if (item.blocker) { const note = document.createElement("small"); note.textContent = ({active:"Active — protected", referenced:"Referenced — protected", "legacy-unknown":"Legacy owner unknown — protected", "unknown-artifact":"Unknown artifact — protected", "unsafe-entry":"Unsafe entry — protected"})[item.blocker]; row.append(note); }
      list.append(row);
    }
    document.querySelector("#workdir-preview").disabled = true;
    status.textContent = data.entries.length ? "Select unprotected temporary directories, then preview cleanup." : "No temporary work directories match these filters.";
  } catch (error) { if (request === workdirInventoryRequest) status.textContent = error.message; }
}
document.querySelector("#workdir-refresh").addEventListener("click", refreshWorkdirs);
for (const id of ["workdir-reason", "workdir-age"]) document.getElementById(id).addEventListener("change", refreshWorkdirs);
document.querySelector("#workdir-preview").addEventListener("click", async () => { invalidateWorkdirPreview(); const request = workdirPreviewRequest; try {
  const data = await workdirRequest("preview", {ids:[...document.querySelectorAll("#workdir-list input:checked")].map(box=>box.value)});
  if (request !== workdirPreviewRequest) return;
  workdirPreview = data.preview_token;
  document.querySelector("#workdir-status").textContent = `${data.entries.length} temporary directories selected; ${(data.size_bytes/1048576).toFixed(1)} MiB. Confirm deletion within five minutes.`;
  document.querySelector("#workdir-delete").disabled = false;
} catch (error) { document.querySelector("#workdir-status").textContent = error.message; } });
document.querySelector("#workdir-delete").addEventListener("click", async () => { const token = workdirPreview; invalidateWorkdirPreview(); try {
  const data = await workdirRequest("cleanup", {preview_token:token, confirmed:true});
  await refreshWorkdirs();
  document.querySelector("#workdir-status").textContent = data.failed ? `Cleanup stopped. Removed: ${data.removed.length}. Refresh the inventory before retrying.` : `Temporary directories removed: ${data.removed.length}.`;
} catch (error) { document.querySelector("#workdir-status").textContent = error.message; } });

function createExportDownloads(kind, buttonId) {
  const details = document.createElement("details"); details.id = `${kind}-export-downloads`;
  const summary = document.createElement("summary"); summary.textContent = "Existing export downloads";
  const hint = document.createElement("p"); hint.className = "field-hint"; hint.textContent = "Download a file. Exports are also saved in the selected destination folder.";
  const refreshHint=document.createElement("p");refreshHint.className="field-hint";refreshHint.textContent="Refreshing checks whether exports already exist in the selected directory.";
  const locationHint=document.createElement("p");locationHint.className="field-hint";locationHint.textContent="Translations are saved in the exports folder.";
  const button = document.createElement("button"); button.type = "button"; button.textContent = "Refresh existing exports";
  button.id = `${kind}-refresh-downloads`; button.addEventListener("click", () => refreshExportDownloads(kind));
  const status = document.createElement("p"); status.role = "status"; status.className = "field-hint";
  const list = document.createElement("ul"); list.className = "export-download-list";
  details.append(summary, hint, refreshHint);if(kind==="translation")details.append(locationHint);details.append(button, status, list); document.getElementById(buttonId).after(details);
}
createExportDownloads("source", "export-review");
createExportDownloads("translation", "export-translation-review");
async function refreshExportDownloads(kind) {
  const panel = document.getElementById(`${kind}-export-downloads`), list = panel.querySelector("ul"), status = panel.querySelector('[role="status"]');
  list.replaceChildren(); panel.open = true;
  const source = kind === "source";
  const request = source ? {result_path:reviewDocument?.result_path || reviewValue("result_path"), revision_path:appliedRevisionPath, export_output_directory:reviewValue("export_output_directory")} : {result_path:translationCandidate?.result_path || "", revision_path:translationCandidate?.revision_path || "", translation_path:appliedTranslation || "", export_output_directory:translationCandidate?.output_root ? `${translationCandidate.output_root}/exports` : ""};
  try {
    const payload = await queuePost("/api/v1/exports/list", request);
    for (const artifact of payload.exports) {
      const item = document.createElement("li"), link = document.createElement("a");
      link.href = artifact.url; link.download = artifact.filename; link.textContent = artifact.filename; link.setAttribute("data-gui-content", "");
      const detail = document.createElement("small"); detail.textContent = ` · ${(artifact.size_bytes/1024).toFixed(1)} KiB · SHA-256 ${artifact.sha256}`; detail.setAttribute("data-gui-content", "");
      item.append(link, detail); list.append(item);
    }
    status.textContent = payload.unavailable.length ? "Some published exports are missing or changed and cannot be downloaded." : payload.exports.length ? "Verified existing exports are ready to download." : "No verified exports found for this applied version. Export it first. Legacy exports with a custom palette may require their original settings.";
  } catch (error) { status.textContent = error.message; }
}

workspaceName.addEventListener("input",()=>{if(workspaceName.value.trim() && workspaceName.value.trim().length<=100){workspaceName.classList.remove("field-error");workspaceName.setAttribute("aria-invalid","false");}});
workspaceDirectory.addEventListener("input",()=>{workspaceDirectory.classList.remove("field-error");workspaceDirectory.setAttribute("aria-invalid","false");});
document.addEventListener("ewp-stage",event=>{if(event.detail?.stage==="saved")void refreshWorkspaces(workspaceList.value,{feedback:false}).catch(error=>{workspaceStatus.textContent=error.message;});});
