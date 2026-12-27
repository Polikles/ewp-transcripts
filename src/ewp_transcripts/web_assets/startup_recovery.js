"use strict";

let automaticRecoveryReady = false;
let automaticRecoveryTimer = null;
let automaticRecoveryDatecode = new Date().toISOString().slice(0, 23).replaceAll(":", "-");
function defaultWorkspaceName() {
  return `${document.documentElement.lang === "pl" ? "zadanie" : "task"} ${automaticRecoveryDatecode}`;
}
function displayWorkspaceName(name) {
  const automatic = /^(task|zadanie) (\d{4}-.*)$/.exec(name);
  if (automatic) { automaticRecoveryDatecode = automatic[2]; workspaceName.value = ""; updateDefaultWorkspaceName(); }
  else workspaceName.value = name;
}
function updateDefaultWorkspaceName() { const name = defaultWorkspaceName(); if (workspaceName.placeholder !== name) workspaceName.placeholder = name; }
updateDefaultWorkspaceName();
new MutationObserver(updateDefaultWorkspaceName).observe(document.documentElement, {attributes:true, attributeFilter:["lang"]});

async function initializeAutomaticRecovery() {
  if (automaticRecoveryReady || workspaceRestoreBusy) return;
  const initial = workspaceFingerprint();
  const payload = await workspacePost("/api/v1/workspaces/recovery", {}, {feedback:false, storageDirectory:""});
  let reference = payload.reference;
  const choices = [...workspaceList.options].filter(option => option.dataset.workspaceId);
  if (!reference && !clearedWorkspaceAtStartup) {
    const latest = choices.sort((a, b) => String(b.dataset.savedAt).localeCompare(String(a.dataset.savedAt)))[0];
    if (latest) reference = {workspace_id:latest.dataset.workspaceId, storage_directory:latest.dataset.storageDirectory || ""};
  }
  if (workspaceFingerprint() !== initial || reviewDirty || translationReviewDirty || selectedGuiAudio.length) {
    // New input takes precedence over recovery, but must still be auto-saved.
    automaticRecoveryReady = true;
    workspaceAutosave.checked = true;
    workspaceAutosave.disabled = false;
    await saveAutomaticWorkspace(true);
    return;
  }
  if (reference) {
    const key = workspaceKey(reference.workspace_id, reference.storage_directory);
    const option = choices.find(item => item.value === key);
    if (!option || option.dataset.available !== "true") {
      // Deleting outputs must not permanently disable autosave or native save-close.
      // Only a confirmed missing file may reuse its identity. An existing unavailable
      // or damaged checkpoint stays intact while current work gets a new identity.
      const missing = payload.reference_file_exists === false;
      activeWorkspaceId = missing ? reference.workspace_id : "";
      activeWorkspaceStorageDirectory = reference.storage_directory || workspaceStorageDirectory();
      automaticRecoveryReady = true;
      workspaceAutosave.checked = true;
      workspaceAutosave.disabled = false;
      if (await saveAutomaticWorkspace(true)) workspaceAutosaveStatus.textContent = missing
        ? "The previous saved-work file was missing. Current work was saved automatically."
        : "Previous work could not be restored. Its saved file was preserved; current work was saved as a new workspace.";
      return;
    }
    workspaceList.value = key;
    updateWorkspaceSelectionControls();
    await loadSelectedWorkspace();
    if (activeWorkspaceKey !== key) return;
  }
  automaticRecoveryReady = true;
  workspaceAutosave.checked = true;
  workspaceAutosave.disabled = false;
  if (!activeWorkspaceId) await saveAutomaticWorkspace(true);
  workspaceAutosaveStatus.textContent = "Auto-save active. Changes are saved within a few seconds.";
}

async function saveAutomaticWorkspace(force = false, closing = false, requireFullQueue = false) {
  if (!csrfToken || workspaceRestoreBusy || workspaceAutosaveBusy || workspaceExplicitSaveBusy || userProfileBusy || guiBatchBusy || guiQueueStarting ||
      (!closing && (!workspaceAutosave.checked || workspaceAutosave.disabled)) || (!force && !automaticRecoveryReady)) return false;
  const fingerprint = workspaceFingerprint();
  const previousSelection = workspaceList.value;
  const selectionRevision = workspaceSelectionRevision;
  const hadActiveWorkspace = Boolean(activeWorkspaceId);
  const autosaveEnabled = workspaceAutosave.checked;
  if (!force && fingerprint === lastWorkspaceFingerprint && !reviewDirty && !translationReviewDirty) return true;
  workspaceAutosaveBusy = true;
  let saveSucceeded = false;
  try {
    if (reviewDocument && reviewDirty) await saveReviewDraft();
    if (translationReview && translationReviewDirty && !(await saveEnhancedTranslationReview()))
      throw new Error("GUI_WORKSPACE_REVIEW_SAVE_FAILED: The open translation draft could not be saved.");
    const storage = activeWorkspaceId ? activeWorkspaceStorageDirectory : workspaceStorageDirectory();
    const name = activeWorkspaceId && activeWorkspaceName ? activeWorkspaceName : defaultWorkspaceName();
    const media = collectPendingGuiMedia();
    const fields = collectWorkspaceFields();
    const plans=collectSavedGuiPlans(), planSignature=JSON.stringify(plans);
    const payload = await workspacePost("/api/v1/workspaces/save", {
      workspace_id:activeWorkspaceId, name, current_step:lastWorkspaceStep,
      fields, pending_media:media, pending_plans:plans, autosave:autosaveEnabled,
    }, {feedback:false, storageDirectory:storage});
    const saved = payload.workspace;
    if (requireFullQueue && (payload.temporary_jobs_omitted > 0 || payload.unavailable_jobs_omitted > 0)) {
      throw new Error("Some queue entries could not be saved. Check their media and result paths.");
    }
    const unchanged = fingerprint === workspaceFingerprint();
    adoptSavedGuiMedia(saved.pending_media || [], media, saved.pending_plans || [], planSignature);
    // Match explicit Save when deleted outputs made old file references unavailable.
    // Never clear a value the user changed while this request was in flight.
    for (const [id, value] of Object.entries(saved.fields)) {
      const element = document.getElementById(id);
      if (value === "" && element && element.type !== "checkbox" && element.value === fields[id])
        element.value = "";
    }
    if (unchanged && selectionRevision === workspaceSelectionRevision &&
        (!hadActiveWorkspace || previousSelection === activeWorkspaceKey)) displayWorkspaceName(saved.name);
    activateWorkspace(saved, storage);
    lastWorkspaceFingerprint = unchanged ? workspaceFingerprint() : fingerprint;
    showWorkspaceFile(payload.workspace_file);
    await refreshWorkspaces(selectionRevision !== workspaceSelectionRevision ? workspaceList.value :
      (hadActiveWorkspace ? previousSelection : activeWorkspaceKey), {feedback:false});
    workspaceAutosaveStatus.textContent = "Auto-save completed. No credential, confirmation, or editor text was stored.";
    saveSucceeded = true;
  } catch (error) {
    workspaceAutosaveStatus.textContent = `Auto-save could not save the tracked changes and will retry: ${error.message}`;
  } finally {
    if (closing) workspaceAutosave.checked = autosaveEnabled;
    workspaceAutosaveBusy = false;
    if (saveSucceeded && automaticRecoveryReady && workspaceAutosave.checked && workspaceFingerprint() !== lastWorkspaceFingerprint)
      scheduleAutomaticWorkspaceSave();
  }
  return saveSucceeded;
}

function scheduleAutomaticWorkspaceSave() {
  if (automaticRecoveryTimer !== null) clearTimeout(automaticRecoveryTimer);
  automaticRecoveryTimer = setTimeout(() => { void saveAutomaticWorkspace(); }, 500);
}
for (const event of ["input", "change", "ewp-stage"]) document.addEventListener(event, scheduleAutomaticWorkspaceSave);
document.addEventListener("ewp-workspace-changed", () => { void saveAutomaticWorkspace(); });
document.addEventListener("visibilitychange", () => { if (document.hidden) void saveAutomaticWorkspace(); });
setInterval(() => { void saveAutomaticWorkspace(); }, 15000);
workspaceAutosave.addEventListener("change", () => {
  void workspacePost("/api/v1/workspaces/recovery", {enabled:workspaceAutosave.checked}, {feedback:false, storageDirectory:""});
});
window.addEventListener("beforeunload", event => {
  if (workspaceAutosaveBusy || workspaceExplicitSaveBusy || userProfileBusy || workspaceAutosave.checked && workspaceFingerprint() !== lastWorkspaceFingerprint ||
      guiQueueJobs.some(job => ["queued", "running", "cancel_requested"].includes(job.status))) {
    event.preventDefault(); event.returnValue = "";
  }
});
