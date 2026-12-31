"use strict";

const projectSelector = document.createElement("button");
projectSelector.type = "button";
projectSelector.id = "gui-project-selector";
projectSelector.setAttribute("aria-haspopup", "dialog");
projectSelector.innerHTML = '<span>Project</span>: <strong data-gui-content></strong>';
document.querySelector("#gui-queue-drop").before(projectSelector);
function updateProjectSelector() {
  const name = activeWorkspaceName || defaultWorkspaceName();
  projectSelector.querySelector("strong").textContent = shortRecordingName(name, 34);
  projectSelector.title = name;
}
queueMicrotask(updateProjectSelector);
document.addEventListener("ewp-active-project", updateProjectSelector);
const projectPicker = document.createElement("dialog");
projectPicker.id = "gui-project-picker";
projectPicker.setAttribute("aria-labelledby","project-picker-heading");
projectPicker.innerHTML = `
  <h2 id="project-picker-heading">Saved projects</h2>
  <p>Current work is saved before switching. Opening a project does not start processing.</p>
  <div id="saved-project-list"></div>
  <button type="button" id="new-project">New project</button>
  <form id="create-project" hidden>
    <label>Project name<input id="new-project-name" maxlength="100" required autocomplete="off"></label>
    <label>Results folder<input id="new-project-output" required autocomplete="off"></label>
    <div class="actions">
      <button id="new-project-browse" type="button">Choose folder</button>
      <button class="primary" type="submit">Create project</button>
    </div>
  </form>
  <p role="status"></p><button id="cancel-project" type="button">Cancel</button>`;
document.body.append(projectPicker);
const newProjectForm = projectPicker.querySelector("form");
const projectPickerStatus = projectPicker.querySelector("[role=status]");
const newProjectOutput = projectPicker.querySelector("#new-project-output");
let projectSwitchBusy = false;
projectPicker.addEventListener("cancel", event => { if (projectSwitchBusy) event.preventDefault(); });
projectPicker.querySelector("#cancel-project").onclick = () => projectPicker.close();
projectPicker.querySelector("#new-project").onclick = () => {
  newProjectForm.hidden = false;
  projectPicker.querySelector("#new-project-name").focus();
};
projectPicker.querySelector("#new-project-browse").onclick = async () => {
  try {
    const choice = await queuePost("/api/v1/select-path", {kind:"directory"}, {feedback:false});
    if (choice.path) newProjectOutput.value = choice.path;
  } catch (error) { projectPickerStatus.textContent = error.message; }
};
async function switchGuiProject(selected) {
  if (projectSwitchBusy) return;
  if (!automaticRecoveryReady || workspaceRestoreBusy || workspaceExplicitSaveBusy || userProfileBusy ||
      guiMediaImportBusy || guiResultImportBusy || guiBatchBusy || guiQueueStarting || pendingGuiResultFiles.length ||
      guiQueueJobs.some(job=>["running","queued","cancel_requested"].includes(job.status)) ||
      document.querySelector('[data-generation-busy="true"]')) {
    projectPickerStatus.textContent = "Finish the current operation before switching projects.";
    return;
  }
  projectSwitchBusy = true;
  projectPickerStatus.classList.add("gui-status-working");
  const controls = [...projectPicker.querySelectorAll("button:not(:disabled),input")];
  controls.forEach(control=>control.disabled=true);
  try {
    projectPickerStatus.textContent = "Saving current work…";
    await waitForWorkspaceAutosave();
    await workspaceLocationWrites;
    if (!await saveAutomaticWorkspace(true, true, true) || reviewDirty || translationReviewDirty ||
        workspaceFingerprint() !== lastWorkspaceFingerprint)
      throw new Error(workspaceAutosaveStatus.textContent || "Save the current work before switching.");
    if (!selected) {
      const created = await workspacePost("/api/v1/workspaces/new-project", {
        name:projectPicker.querySelector("#new-project-name").value.trim(),
        output_directory:newProjectOutput.value.trim(),
      }, {feedback:false, storageDirectory:""});
      selected = {workspaceId:created.workspace_id,storageDirectory:created.storage_directory,queueCount:0};
    }
    if (!await loadSelectedWorkspace(selected)) throw new Error(workspaceStatus.textContent);
    await refreshWorkspaces(activeWorkspaceKey, {feedback:false});
    showGuiStage("workspace");
    projectPicker.close();
  } catch (error) { projectPickerStatus.textContent = error.message; }
  finally {
    controls.forEach(control=>control.disabled=false);
    projectSwitchBusy = false;
    projectPickerStatus.classList.remove("gui-status-working");
  }
}
newProjectForm.addEventListener("submit", event=>{event.preventDefault(); void switchGuiProject(null);});
let projectListRequest = 0;
projectSelector.addEventListener("click", async () => {
  const request = ++projectListRequest;
  const list = projectPicker.querySelector("#saved-project-list");
  list.replaceChildren();
  newProjectForm.reset();
  newProjectForm.hidden = true;
  newProjectOutput.value = workflowOutput.value.trim();
  projectPickerStatus.classList.add("gui-status-working");
  projectPickerStatus.textContent = "Loading";
  projectPicker.showModal();
  try {
    const payload = await workspacePost("/api/v1/workspaces/list", {}, {feedback:false});
    if (request !== projectListRequest || !projectPicker.open || projectSwitchBusy) return;
    for (const item of payload.workspaces.sort((a,b)=>b.saved_at.localeCompare(a.saved_at))) {
      const button = document.createElement("button");
      button.type = "button";
      button.dataset.guiContent = "true";
      button.textContent = item.name;
      button.title = item.workspace_file;
      const active = workspaceKey(item.workspace_id,item.storage_directory) === activeWorkspaceKey;
      button.disabled = active || !item.available;
      if (active) button.setAttribute("aria-current","true");
      const reference = {
        workspaceId:item.workspace_id, storageDirectory:item.storage_directory, queueCount:item.queue_count,
        key:workspaceKey(item.workspace_id,item.storage_directory),
      };
      button.onclick = () => void switchGuiProject(reference);
      const row = document.createElement("div"), remove = document.createElement("button");
      row.className = "saved-project-row";
      remove.type = "button";
      remove.textContent = "Remove project";
      remove.className = "remove-project";
      remove.setAttribute("aria-label", guiUiText("Remove project") + " · " + item.name);
      remove.onclick = () => confirmWorkspaceRemoval(reference, item.name, () => row.remove());
      row.append(button, remove);
      if (!item.available) {
        const note = document.createElement("small");
        note.textContent = "Some project files are unavailable.";
        row.append(note);
      }
      list.append(row);
    }
    projectPickerStatus.textContent = "";
  } catch (error) {
    if (request === projectListRequest && !projectSwitchBusy) projectPickerStatus.textContent = error.message;
  } finally {
    if (request === projectListRequest && !projectSwitchBusy) projectPickerStatus.classList.remove("gui-status-working");
  }
});

const projectPanel = document.createElement("details");
projectPanel.id = "gui-projects";
projectPanel.innerHTML = `<summary>Projects and locations</summary>
  <p class="field-hint">Recent projects and named directories are references. Removing an entry never deletes recordings or results. Imported paths are checked on this computer.</p>
  <label>Project name (optional)<input id="project-name" maxlength="100"></label>
  <button type="button" id="project-remember">Remember current project</button>
  <div id="project-recent"></div>
  <h3>Named locations</h3>
  <label>Location name<input id="location-name" maxlength="80"></label>
  <label>Location type<select id="location-kind"><option value="input">Input directory</option><option value="output">Output directory</option></select></label>
  <label>Directory path<input id="location-path" autocomplete="off"></label>
  <button type="button" id="location-save">Save location</button><div id="location-list"></div>
  <h3>Find saved canonical results</h3>
  <p class="field-hint">Scan only the chosen directory, up to 500 entries. Select results to add to review queues; no transcription starts.</p>
  <label>Canonical result directory<input id="project-scan-path" autocomplete="off"></label>
  <div class="actions"><button type="button" id="project-scan">Find saved results</button>
    <button type="button" id="project-scan-add" disabled>Add selected results to queues</button></div>
  <div id="project-scan-results"></div><p id="project-status" role="status"></p>`;
workspaceSection.append(projectPanel);
const projectStatus = document.querySelector("#project-status");
let scannedProjectResults = [];
function setProjectField(id, value) {
  if (id === "input-path") { selectedGuiAudio.length = 0; activeGuiAudio = null; guiBatchPlan = []; renderGuiAudioChoices(); }
  const element = document.getElementById(id);
  element.value = value; element.dispatchEvent(new Event("input", {bubbles:true}));
  element.dispatchEvent(new Event("change", {bubbles:true}));
}
function projectAction(label, action) {
  const button = document.createElement("button"); button.type = "button"; button.textContent = label;
  button.addEventListener("click", async () => {
    button.disabled = true;
    try { await action(); } catch (error) { projectStatus.textContent = error.message; }
    finally { button.disabled = false; }
  });
  return button;
}
async function refreshProjectCatalog() {
  if (!csrfToken) return;
  const payload = await queuePost("/api/v1/projects/list", {}, {quiet:true});
  const recent = document.querySelector("#project-recent"); recent.replaceChildren();
  for (const item of payload.recent) {
    const row = document.createElement("div"); row.className = "library-item";
    const text = document.createElement("span"); text.textContent = `${item.name} · ${shortName(item.result_path) || item.output_root}`;
    row.append(text);
    const open = projectAction("Open project", async () => {
      await preserveActiveReviewBeforeSwitch();
      setProjectField("output-path", item.output_root);
      document.querySelector("#project-name").value = item.name;
      if (item.result_path) {
        await openManualReviewForResult(item.result_path, item.output_root);
        showGuiStage("review");
      } else showGuiStage("workspace");
    });
    open.disabled = !item.available;
    row.append(open, projectAction("Remove from list", async () => {
      await queuePost("/api/v1/projects/forget", {id:item.id}); await refreshProjectCatalog();
    }));
    if (!item.available) { const hint=document.createElement("small"); hint.textContent="Paths unavailable"; row.append(hint); }
    recent.append(row);
  }
  const locations = document.querySelector("#location-list"); locations.replaceChildren();
  for (const item of payload.locations) {
    const row = document.createElement("div"); row.className = "library-item";
    const text = document.createElement("span"); text.textContent = `${item.name} · ${item.path}`;
    row.append(text, projectAction("Use location", async () => {
      if (item.kind === "output") await preserveActiveReviewBeforeSwitch();
      setProjectField(item.kind === "input" ? "input-path" : "output-path", item.path);
      showGuiStage("workspace");
    }), projectAction("Remove from list", async () => {
      await queuePost("/api/v1/projects/location", {...item, remove:true}); await refreshProjectCatalog();
    }));
    locations.append(row);
  }
}
async function rememberCurrentProject() {
  await queuePost("/api/v1/projects/remember", {
    output_root:workflowOutput.value, result_path:reviewDocument?.result_path || "",
    name:document.querySelector("#project-name").value,
  });
  await refreshProjectCatalog();
}
document.querySelector("#project-remember").addEventListener("click", async () => {
  try { await rememberCurrentProject(); projectStatus.textContent="Project reference saved."; }
  catch (error) { projectStatus.textContent=error.message; }
});
document.querySelector("#location-save").addEventListener("click", async () => {
  try {
    await queuePost("/api/v1/projects/location", {name:document.querySelector("#location-name").value,
      kind:document.querySelector("#location-kind").value, path:document.querySelector("#location-path").value});
    await refreshProjectCatalog(); projectStatus.textContent="Location saved.";
  } catch (error) { projectStatus.textContent=error.message; }
});
document.querySelector("#project-scan").addEventListener("click", async event => {
  const button=event.currentTarget; button.disabled=true; projectStatus.textContent="Scanning saved results…";
  scannedProjectResults=[]; document.querySelector("#project-scan-add").disabled=true;
  const host=document.querySelector("#project-scan-results"); host.replaceChildren();
  try {
    const payload=await queuePost("/api/v1/projects/scan", {directory:document.querySelector("#project-scan-path").value}, {trigger:button});
    scannedProjectResults=payload.items;
    for (const [index,item] of payload.items.entries()) {
      const label=document.createElement("label"); label.className="confirmation";
      const check=document.createElement("input"); check.type="checkbox"; check.value=String(index);
      check.addEventListener("change",()=>{document.querySelector("#project-scan-add").disabled=!host.querySelector("input:checked");});
      label.append(check, ` ${item.job_id} · ${shortName(item.path)} · ${item.language}`); host.append(label);
    }
    const label=document.createElement("span"); label.textContent="Canonical results found:";
    projectStatus.replaceChildren(label, ` ${payload.items.length}`);
    if (payload.truncated) { const note=document.createElement("span"); note.textContent="Scan limit reached; choose a smaller directory."; projectStatus.append(" · ",note); }
  } catch (error) { projectStatus.textContent=error.message; }
  finally { button.disabled=false; }
});
document.querySelector("#project-scan-path").addEventListener("input",()=>{
  scannedProjectResults=[]; document.querySelector("#project-scan-add").disabled=true;
  document.querySelector("#project-scan-results").replaceChildren();
});
document.querySelector("#project-scan-add").addEventListener("click", async event => {
  const button=event.currentTarget; button.disabled=true;
  try {
    const items=[...document.querySelectorAll("#project-scan-results input:checked")].map(input=>scannedProjectResults[Number(input.value)]);
    await queuePost("/api/v1/projects/import-results", {items, output_root:workflowOutput.value}, {trigger:button});
    await refreshJobs(); projectStatus.textContent="Selected results added to review queues.";
  } catch(error) { projectStatus.textContent=error.message; }
  finally { button.disabled=false; }
});
const rememberSessionBeforeProjects = rememberReviewSession;
rememberReviewSession = async function(...args) {
  const payload = await rememberSessionBeforeProjects(...args);
  if (reviewDocument && reviewValue("project_output_directory")) {
    try {
      await queuePost("/api/v1/projects/remember", {output_root:reviewValue("project_output_directory"), result_path:reviewDocument.result_path});
      await refreshProjectCatalog();
    } catch(error) { projectStatus.textContent=error.message; }
  }
  return payload;
};
if (csrfToken) void refreshProjectCatalog().catch(error=>{projectStatus.textContent=error.message;});
else document.addEventListener("ewp-session-ready",()=>{void refreshProjectCatalog().catch(error=>{projectStatus.textContent=error.message;});},{once:true});

// Last directories are local server preferences, not workspace approval or provider credentials.
let restoringWorkspaceLocations=false,workspaceLocationWrites=Promise.resolve();
let defaultWorkflowOutput = "";
workflowOutput.addEventListener("change", () => {
  if (!workflowOutput.value.trim() && defaultWorkflowOutput) workflowOutput.value = defaultWorkflowOutput;
});
function rememberWorkspaceLocations() {
  if(!csrfToken || restoringWorkspaceLocations || workspaceRestoreBusy)return;
  const fields={remember:true,output_directory:workflowOutput.value.trim(),workspace_directory:workspaceDirectory.value.trim()};
  workspaceLocationWrites=workspaceLocationWrites.catch(()=>{}).then(()=>queuePost("/api/v1/workspaces/locations",fields,{feedback:false}));
  void workspaceLocationWrites.catch(error=>{workspaceStatus.textContent=error.message;});
}
for(const input of [workflowOutput,workspaceDirectory])input.addEventListener("change",()=>{
  if(restoringWorkspaceLocations || workspaceRestoreBusy)return;
  rememberWorkspaceLocations();
  void workspaceLocationWrites.then(()=>refreshWorkspaces(workspaceList.value,{feedback:false})).catch(error=>{workspaceStatus.textContent=error.message;});
});
async function restoreWorkspaceLocations() {
  const initialOutput=workflowOutput.value,initialStorage=workspaceDirectory.value;
  try {
    const payload=await queuePost("/api/v1/workspaces/locations",{},{feedback:false});
    managedWorkspaceCatalog = payload.locations.managed_catalog || "";
    defaultWorkflowOutput = payload.locations.output_directory || "";
    if (payload.locations.user_storage) applyUserStorageLocations(payload.locations.user_storage);
    for(const model of payload.locations.local_asr_models || []) {
      const option=[...document.querySelector("#local-asr-model").options].find(item=>item.value===model.id);
      if(option){option.textContent=model.name + (model.installed ? "" : (guiLocale === "pl" ? " · niezainstalowany" : " · not installed")); option.dataset.guiContent="true";}
    }
    const untouched=!initialOutput && !initialStorage && workflowOutput.value===initialOutput && workspaceDirectory.value===initialStorage;
    restoringWorkspaceLocations=true;
    if(untouched && !initialOutput && workflowOutput.value===initialOutput && payload.locations.output_directory) {
      workflowOutput.value=payload.locations.output_directory;
      workflowOutput.dispatchEvent(new Event("input",{bubbles:true}));workflowOutput.dispatchEvent(new Event("change",{bubbles:true}));
    }
    if(untouched && !initialStorage && workspaceDirectory.value===initialStorage && payload.locations.storage_directory) {
      workspaceDirectory.value=payload.locations.storage_directory;
      workspaceDirectory.dispatchEvent(new Event("change",{bubbles:true}));
    }
    await refreshWorkspaces(workspaceList.value,{feedback:false});
    await initializeAutomaticRecovery();
    if (payload.locations.user_storage) applyUserStorageLocations(payload.locations.user_storage);
  }catch(error){workspaceStatus.textContent=error.message;}
  finally{restoringWorkspaceLocations=false;}
}
if(csrfToken)void restoreWorkspaceLocations();
else document.addEventListener("ewp-session-ready",()=>{void restoreWorkspaceLocations();},{once:true});
