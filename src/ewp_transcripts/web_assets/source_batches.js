"use strict";

let queuePauseState = "ready";
let queuePauseSaved = false;
let queuePauseSaving = false;
let queuePauseRequest = false;

function sourceButton(label, action) {
  const button = document.createElement("button");
  button.type = "button";
  button.textContent = label;
  button.addEventListener("click", action);
  return button;
}

const pauseQueue = sourceButton("Pause after this recording", async () => {
  if (queuePauseRequest) return;
  queuePauseRequest = true;
  pauseQueue.disabled = true;
  try {
    await queuePost("/api/v1/transcriptions/pause", {}, {trigger: pauseQueue});
    resetGuiCloudConsent();
    await refreshJobs();
  } catch (error) {
    pauseQueueStatus.textContent = error.message;
  } finally {
    queuePauseRequest = false;
    pauseQueue.disabled = queuePauseState !== "ready";
  }
});
pauseQueue.id = "pause-transcriptions";
pauseQueue.hidden = true;
const pauseQueueStatus = document.createElement("p");
pauseQueueStatus.setAttribute("role", "status");
pauseQueueStatus.id = "transcription-pause-status";
const queueActions = document.createElement("div");
queueActions.id = "transcription-queue-actions";
const startQueue = document.querySelector("#start-queue");
startQueue.before(queueActions, pauseQueueStatus);
queueActions.append(startQueue, pauseQueue);

async function savePausedQueue(state) {
  if (queuePauseSaving || !automaticRecoveryReady || workspaceRestoreBusy || workspaceAutosaveBusy) return;
  queuePauseSaving = true;
  try {
    const saved = await saveAutomaticWorkspace(true, true, true);
    if (queuePauseState === state && state === "paused") {
      queuePauseSaved = saved;
      pauseQueueStatus.textContent = saved
        ? "Queue paused and saved. You can close EwP and resume after restarting."
        : "Queue paused. Waiting for a successful save before it is safe to close.";
    }
  } finally {
    queuePauseSaving = false;
    updateGuiQueueStart();
  }
}

function updateQueuePause(state) {
  const changed = queuePauseState !== state;
  queuePauseState = state;
  if (changed) queuePauseSaved = false;
  pauseQueue.hidden = state !== "ready" || !guiQueueJobs.some(job => ["queued", "running"].includes(job.status));
  pauseQueue.disabled = queuePauseRequest || guiQueueStarting;
  if (state === "ready") {
    if (changed) pauseQueueStatus.textContent = "";
    return;
  }
  if (state === "pausing") {
    pauseQueueStatus.textContent = "Pausing after the current recording. EwP will finish and validate it first.";
    if (changed) void savePausedQueue(state);
  } else if (!queuePauseSaved && !queuePauseSaving) {
    void savePausedQueue(state);
  }
}

function completedSourceJobs() {
  return guiQueueJobs.filter(job => job.status === "completed" && job.result_path);
}

function selectedSourceJobs() {
  return completedSourceJobs().filter(job => stageQueueSelections.correction.has(job.job_id));
}

function setSourceSelection(jobId, checked) {
  if (checked) stageQueueSelections.correction.add(jobId);
  else stageQueueSelections.correction.delete(jobId);
  updateBatchQueueControls();
}

function toggleSourceSelection() {
  const jobs = completedSourceJobs();
  const select = !jobs.every(job => stageQueueSelections.correction.has(job.job_id));
  for (const job of jobs) {
    if (select) stageQueueSelections.correction.add(job.job_id);
    else stageQueueSelections.correction.delete(job.job_id);
  }
  updateBatchQueueControls();
}

function sourceSelectionCheckbox(job) {
  const input = document.createElement("input");
  input.type = "checkbox";
  input.dataset.sourceBatchJob = job.job_id;
  input.setAttribute("aria-label", `${guiUiText("Select completed recording")} ${job.planned_job_id}`);
  input.checked = stageQueueSelections.correction.has(job.job_id);
  input.addEventListener("change", () => setSourceSelection(job.job_id, input.checked));
  return input;
}

function eligibleSourceJobs(selected, kind) {
  if (kind === "llm") return selected.filter(job => job.workflow?.correction?.path);
  if (kind === "manual") return selected.filter(job => job.workflow?.review?.path);
  return selected;
}

function makeSourceBatchToolbar(stage) {
  const toolbar = document.createElement("div");
  toolbar.className = "source-batch-toolbar stage-queue-controls";
  toolbar.dataset.sourceStage = stage;
  const select = sourceButton(stage === "workspace" ? "Select completed recordings" : "Select all", toggleSourceSelection);
  select.dataset.sourceBatchAction = "select";
  toolbar.append(select);
  function addExport(kind, label) {
    const button = sourceButton(label, event => openSourceExport(kind, event.currentTarget));
    button.dataset.sourceBatchAction = kind;
    button.dataset.exportSource = kind;
    toolbar.append(button);
  }
  if (stage === "review") {
    addExport("unreviewed", "Export without manual review");
    addExport("manual", "Batch export after review");
  } else {
    addExport("asr", "Export ASR results");
    if (stage === "correction") addExport("llm", "Export LLM-corrected results");
  }
  const count = document.createElement("span");
  count.setAttribute("role", "status");
  const countValue = document.createElement("span");
  countValue.dataset.sourceBatchCount = "";
  countValue.dataset.guiContent = "true";
  count.append("Selected recordings", " ", countValue);
  if (stage === "correction") {
    const correction = sourceButton("Send to LLM correction", () => {
      showGuiStage("correction", true);
      guiScrollTo(correctionForm, {behavior: "smooth", block: "start"});
    });
    correction.dataset.sourceBatchAction = "correct";
    toolbar.append(correction);
  }
  toolbar.append(count);
  return toolbar;
}

function updateBatchQueueControls() {
  const all = completedSourceJobs();
  const selected = selectedSourceJobs();
  const selectedIds = stageQueueSelections.correction;
  for (const box of document.querySelectorAll("[data-source-batch-job]")) box.checked = selectedIds.has(box.dataset.sourceBatchJob);
  for (const toolbar of document.querySelectorAll(".source-batch-toolbar")) {
    const select = toolbar.querySelector('[data-source-batch-action="select"]');
    select.disabled = all.length === 0;
    const workspace = toolbar.dataset.sourceStage === "workspace";
    select.textContent = all.length && selected.length === all.length
      ? (workspace ? "Clear completed selection" : "Deselect all")
      : (workspace ? "Select completed recordings" : "Select all");
    for (const button of toolbar.querySelectorAll("[data-export-source]")) {
      button.disabled = !eligibleSourceJobs(selected, button.dataset.exportSource).length;
    }
    const correct = toolbar.querySelector('[data-source-batch-action="correct"]');
    if (correct) correct.disabled = !selected.some(job => stageQueueItemIsActionable(job, "correction"));
    toolbar.querySelector("[data-source-batch-count]").textContent = `${selected.length} / ${all.length}`;
  }
  document.dispatchEvent(new CustomEvent("ewp-source-selection"));
}

const workspaceBatchToolbar = makeSourceBatchToolbar("workspace");
document.querySelector("#transcription-jobs").before(workspaceBatchToolbar);
for (const stage of ["correction", "review"]) {
  const queue = document.getElementById(`stage-queue-${stage}`);
  queue.querySelector(".stage-queue-items").before(makeSourceBatchToolbar(stage));
}

const sourceExportDialog = document.createElement("dialog");
sourceExportDialog.id = "source-batch-export-dialog";
sourceExportDialog.className = "source-batch-dialog";
sourceExportDialog.setAttribute("aria-labelledby", "source-batch-export-title");
sourceExportDialog.innerHTML = `<h2 id="source-batch-export-title">Export recordings</h2>
  <p class="batch-export-note"></p><form class="batch-export-form">
  <fieldset><legend>Export formats</legend></fieldset></form>
  <p class="batch-export-status" role="status"></p><ul class="batch-export-results"></ul>
  <div class="stage-queue-controls"></div>`;
const exportFormatForm = sourceExportDialog.querySelector("form");
for (const [value, name] of [["txt", "TXT"], ["srt", "SRT"], ["vtt", "VTT"], ["ytt", "YTT"], ["html", "HTML"], ["segments", "Segments JSON"]]) {
  const label = document.createElement("label"), format = document.createElement("input");
  format.type = "checkbox"; format.name = "format"; format.value = value;
  format.defaultChecked = ["txt", "srt"].includes(value);
  label.append(format, ` ${name}`);
  exportFormatForm.querySelector("fieldset").append(label, " ");
}
const exportNote = sourceExportDialog.querySelector(".batch-export-note");
const exportStatus = sourceExportDialog.querySelector(".batch-export-status");
const exportResults = sourceExportDialog.querySelector(".batch-export-results");
const exportConfirm = sourceButton("Skip correction for this export", () => {
  exportFormatForm.hidden = false;
  exportRun.hidden = false;
  exportConfirm.hidden = true;
  exportFormatForm.querySelector("input").focus();
});
const exportRun = sourceButton("Export selected recordings", runSourceExport);
const exportClose = sourceButton("Close", () => sourceExportDialog.close());
sourceExportDialog.querySelector(".stage-queue-controls").append(exportConfirm, exportRun, exportClose);
sourceExportDialog.addEventListener("cancel", event => { if (exportRun.disabled) event.preventDefault(); });
sourceExportDialog.addEventListener("close", () => sourceExportInvoker?.focus());
document.body.append(sourceExportDialog);
let sourceExportJobs = [], sourceExportKind = "asr", sourceExportInvoker = null;

function openSourceExport(kind, invoker) {
  const selected = selectedSourceJobs();
  sourceExportJobs = eligibleSourceJobs(selected, kind).map(job => job.job_id);
  if (!sourceExportJobs.length) return;
  sourceExportKind = kind;
  sourceExportInvoker = invoker;
  exportFormatForm.reset();
  exportFormatForm.hidden = kind === "asr";
  exportConfirm.hidden = kind !== "asr";
  exportRun.hidden = kind === "asr";
  exportStatus.textContent = "";
  exportResults.replaceChildren();
  exportNote.textContent = {
    asr: "Export the selected ASR results without correction. You can still correct these recordings later.",
    llm: "Export the selected LLM correction drafts to the unreviewed correction folder.",
    unreviewed: "Use the latest LLM correction for each recording if available, otherwise use ASR. Manual edits are excluded.",
    manual: "Export the latest saved, verified revision of each recording. Drafts are excluded.",
  }[kind];
  if (sourceExportJobs.length < selected.length) {
    const subset = document.createElement("strong");
    subset.dataset.guiContent = "true";
    subset.textContent = ` ${guiUiText("Ready for this export")} ${sourceExportJobs.length} / ${selected.length}. ${guiUiText("Other selected recordings will be skipped.")}`;
    exportNote.append(subset);
  }
  sourceExportDialog.showModal();
  (kind === "asr" ? exportConfirm : exportFormatForm.querySelector("input")).focus();
}

async function runSourceExport() {
  const formats = new FormData(exportFormatForm).getAll("format");
  if (!formats.length) {
    exportStatus.textContent = "Choose at least one export format.";
    return;
  }
  exportRun.disabled = exportClose.disabled = true;
  exportStatus.textContent = "Exporting selected recordings…";
  exportResults.replaceChildren();
  try {
    const result = await queuePost("/api/v1/exports/batch", {
      job_ids: sourceExportJobs, source: sourceExportKind, formats, confirmed: true,
    }, {trigger: exportRun});
    exportStatus.textContent = "Batch export finished. Check the report for each recording.";
    for (const item of result.items) {
      const line = document.createElement("li");
      const title = document.createElement("strong");
      title.dataset.guiContent = "true";
      title.textContent = item.recording;
      if (item.source === "asr" || item.source === "llm") title.textContent += " · " + item.source.toUpperCase();
      line.append(title);
      if (item.error) line.append(` — ${guiUiText(item.error)}`);
      for (const format of item.formats) {
        const detail = document.createElement("div");
        const path = [...(format.written || []), ...(format.skipped || [])].join(", ");
        detail.dataset.guiContent = "true";
        detail.textContent = `${format.format.toUpperCase()} · ${guiUiText(format.error || (format.written?.length ? "Written" : "Skipped"))}${path ? ` · ${path}` : ""}`;
        line.append(detail);
      }
      exportResults.append(line);
    }
    if (sourceExportKind === "manual") await refreshJobs();
  } catch (error) {
    exportStatus.textContent = error.message;
  } finally {
    exportRun.disabled = exportClose.disabled = false;
  }
}

const correctionBatchPanel = document.createElement("section");
correctionBatchPanel.id = "source-correction-batch";
correctionBatchPanel.hidden = true;
correctionBatchPanel.innerHTML = `<h3>Correction batch</h3><div class="batch-active-model" data-gui-content></div>
  <p role="status" class="batch-correction-status"></p><div class="stage-queue-controls"></div>
  <details><summary>Recording results</summary><ul></ul></details>`;
correctionForm.before(correctionBatchPanel);
const correctionBatchPause = sourceButton("Pause after this recording", () => {
  void correctionBatchAction("pause").catch(() => {});
});
const correctionBatchResume = sourceButton("Resume correction batch", resumeCorrectionBatch);
const correctionBatchDiscard = sourceButton("Discard pending corrections", () => {
  if (window.confirm("Discard the pending corrections in this batch? Existing candidates stay available.")) {
    void correctionBatchAction("discard", {confirmed: true}).catch(() => {});
  }
});
correctionBatchPanel.querySelector(".stage-queue-controls").append(correctionBatchPause, correctionBatchResume, correctionBatchDiscard);
let correctionBatchSnapshot = null;
let correctionBatchRequest = false;
let correctionBatchSignature = "";

async function correctionBatchAction(action, body = {}, feedback = true) {
  if (!csrfToken || correctionBatchRequest) return;
  correctionBatchRequest = true;
  try {
    const snapshot = await queuePost(`/api/v1/corrections/batch/${action}`, body, {feedback});
    renderCorrectionBatch(snapshot);
  } catch (error) {
    if (feedback) correctionBatchPanel.querySelector(".batch-correction-status").textContent = error.message;
    throw error;
  } finally {
    correctionBatchRequest = false;
  }
}

function renderCorrectionBatch(snapshot) {
  if (snapshot.status === "empty") return;
  const signature = JSON.stringify(snapshot);
  if (signature === correctionBatchSignature) return;
  const previous = correctionBatchSnapshot;
  correctionBatchSnapshot = snapshot;
  correctionBatchSignature = signature;
  correctionBatchPanel.hidden = false;
  correctionBatchPanel.querySelector(".batch-active-model").textContent = `${snapshot.settings.provider} · ${snapshot.settings.model}`;
  correctionBatchPanel.querySelector(".batch-correction-status").textContent = snapshot.fault || ({
    running: "Correction batch is running.", pausing: "Pausing after the current correction.",
    paused: "Correction batch is paused.", finished: "Correction batch finished. Check the results for each recording.",
  }[snapshot.status] || "");
  correctionBatchPause.hidden = snapshot.status !== "running";
  correctionBatchResume.hidden = correctionBatchDiscard.hidden = snapshot.status !== "paused";
  const records = correctionBatchPanel.querySelector("ul");
  records.replaceChildren();
  for (const item of snapshot.items) {
    const line = document.createElement("li"), name = document.createElement("strong");
    name.dataset.guiContent = "true"; name.textContent = item.recording;
    line.append(name, ` — ${guiUiText(item.status.toUpperCase())}`);
    if (item.error) line.append(` · ${guiUiText(item.error)}`);
    records.append(line);
  }
  if (previous?.status !== snapshot.status || snapshot.items.some((item, index) => previous?.items[index]?.status !== item.status)) {
    jobsSignature = "";
    void refreshJobs().catch(() => {});
  }
}

async function startSelectedCorrection(selected, form) {
  const status = document.querySelector("#correction-status");
  const provider = form.get("provider");
  const reasoning = form.get("reasoning_max_tokens");
  try {
    await correctionBatchAction("start", {
      job_ids: selected.map(job => job.job_id),
      settings: {
        provider, model: form.get("model"), endpoint: form.get("endpoint") || "",
        provider_route: document.querySelector("#correction-provider-route").value,
        reasoning_max_tokens: reasoning ? Number(reasoning) : null,
        dictionary_path: form.get("dictionary_path") || "", project_id: form.get("project_id") || "",
        fresh_generation: form.get("fresh_generation") === "on",
      },
      confirmed: form.get("confirmed") === "on",
      allow_remote_endpoint: form.get("allow_remote_endpoint") === "on",
    });
    for (const job of selected) stageQueueSelections.correction.delete(job.job_id);
    if (correctionForm.elements.namedItem("fresh_generation")) correctionForm.elements.namedItem("fresh_generation").checked = false;
    updateBatchQueueControls();
    status.textContent = "Correction batch started. Follow progress above.";
  } catch (error) {
    status.textContent = error.message;
  }
}

function resumeCorrectionBatch() {
  if (!correctionBatchSnapshot || !window.confirm("Resume correction with the displayed provider and model? Selected pending text will be sent to that provider. Remote or cloud processing may be billable.")) return;
  const endpoint = correctionBatchSnapshot.settings.endpoint;
  const parsed = endpoint ? URL.parse(endpoint) : null;
  const remote = parsed && !["127.0.0.1", "localhost", "[::1]"].includes(parsed.hostname);
  void correctionBatchAction("resume", {confirmed: true, allow_remote_endpoint: Boolean(remote)}).catch(() => {});
}

setInterval(() => { void correctionBatchAction("status", {}, false).catch(() => {}); }, 2000);
