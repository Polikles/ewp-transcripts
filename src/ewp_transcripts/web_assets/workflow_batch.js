"use strict";

function guiBatchRequests() {
  rememberGuiAudioLanguage();
  return guiAudioEpisodes().filter(episode => !episode.files.some(file => file.staged)).map(episode => {
    const request = {path:episode.paths[0], output_directory:workflowOutput.value.trim(), project_audio:retainVideoAudio.checked, language:episode.files[0].language || "pl", speaker_count:episode.files[0].speaker_count ?? 2};
    if (episode.paths.length > 1) Object.assign(request, {group_paths:[...episode.paths], group_id:episode.name});
    if (typeof decorateGuiMediaRequest === "function") decorateGuiMediaRequest(request,episode);
    return {episode, request};
  });
}
// Only non-secret previews persist. Restored previews require explicit local revalidation.
function guiPlanKey(request) {
  const canonical = value => Array.isArray(value) ? value.map(canonical) :
    value && typeof value === "object" ? Object.fromEntries(Object.keys(value).sort().map(key=>[key,canonical(value[key])])) : value;
  return JSON.stringify(canonical(request));
}
function matchingGuiPlans(entries = guiBatchRequests()) {
  return entries.map(item=>guiSavedPlans.find(saved=>guiPlanKey(saved.snapshot.request)===guiPlanKey(item.request)) || null);
}
function collectSavedGuiPlans() { return matchingGuiPlans().filter(Boolean).map(item=>item.snapshot); }
function guiSnapshotResult(snapshot) {
  return {jobs:snapshot.jobs.map(job=>({...job,warnings:job.warning_codes.map(code=>({code}))})),
    inspection:{episodes:snapshot.jobs.map(job=>({job_id:job.job_id,sources:Object.keys(snapshot.sources).map(path=>({fingerprint:{filename:shortName(path)}}))}))}};
}
function rebuildGuiBatchPlan() {
  const entries=guiBatchRequests(), saved=matchingGuiPlans(entries);
  guiBatchPlan=entries.length && saved.every(Boolean) ? {signature:JSON.stringify(entries.map(item=>item.request)),results:saved.map(item=>guiSnapshotResult(item.snapshot))} : null;
  return {entries,saved};
}
function showSavedGuiPlans() {
  const {entries,saved}=rebuildGuiBatchPlan();
  if(!guiPlanPreviewVisible || guiBatchBusy)return;
  const present=saved.map((item,index)=>item ? {item,request:entries[index].request} : null).filter(Boolean);
  if(!present.length) {document.querySelector("#operation-summary").replaceChildren();document.querySelector("#operation-result").textContent="";if(guiSavedPlans.length)document.querySelector("#operation-status").textContent="Some recordings have no current plan. Plan the remaining recordings before adding jobs.";return;}
  const combined={jobs:present.flatMap(({item,request})=>guiSnapshotResult(item.snapshot).jobs.map(job=>({...job,gui_language:request.language,gui_speaker_count:request.speaker_count}))),
    inspection:{episodes:present.flatMap(({item})=>guiSnapshotResult(item.snapshot).inspection.episodes)}};
  showSummary("dry-run",combined);
  document.querySelector("#operation-result").textContent=JSON.stringify(present.map(({item})=>item.snapshot),null,2);
  document.querySelector("#operation-status").textContent=present.length===entries.length ? "Saved processing plans are available. Review them before adding jobs." : "Some recordings have no current plan. Plan the remaining recordings before adding jobs.";
}
function restoreSavedGuiPlans(snapshots) {
  guiSavedPlans=(snapshots || []).map(snapshot=>({snapshot,needsValidation:true}));
  guiPlanPreviewVisible=true;showSavedGuiPlans();
}
function adoptSavedGuiPlans(snapshots) {
  guiSavedPlans=(snapshots || []).map(snapshot=>({snapshot,needsValidation:guiSavedPlans.find(item=>guiPlanKey(item.snapshot)===guiPlanKey(snapshot))?.needsValidation ?? true}));
  rebuildGuiBatchPlan();
}
async function runGuiBatch(kind, trigger) {
  if (guiBatchBusy || guiMediaImportBusy) return;
  // Restored selections need a fresh probe. Keep the close guard active from
  // the first asynchronous read through the last planning response.
  guiBatchBusy = true;
  if(kind !== "transcriptions" && typeof prepareGuiMediaBatch === "function") {
    try { await prepareGuiMediaBatch(); } catch(error) {
      guiBatchBusy = false;
      renderGuiAudioChoices();
      document.querySelector("#operation-status").textContent=error.message;
      return;
    }
  }
  const entries = guiBatchRequests(), signature = JSON.stringify(entries.map(item=>item.request));
  const status = document.querySelector("#operation-status"), technical = document.querySelector("#operation-result");
  const form = document.querySelector("#workflow");
  if (!entries.length) { guiBatchBusy = false; renderGuiAudioChoices(); return; }
  status.classList.add("gui-status-working");
  const locked = [...form.querySelectorAll('input, select, button[type="reset"], .path-browser-button')].map(element=>[element, element.disabled]);
  locked.forEach(([element])=>{ element.disabled = true; });
  renderGuiAudioChoices(); setGuiWorking(true, trigger);
  let succeeded = false;
  const progress = mediaProgress();
  try {
    if (kind === "transcriptions") {
      rebuildGuiBatchPlan();
      if (!guiBatchPlan || guiBatchPlan.signature !== signature) throw new Error("GUI_DRY_RUN_REQUIRED: Run and review dry-run for this exact input, output, language, and speaker count before adding it to the queue.");
      if (!form.elements.confirmed.checked) throw new Error("GUI_CONFIRMATION_REQUIRED: Check 'I reviewed the plan' before adding jobs to the queue.");
      const plan = guiBatchPlan; const savedPlans=matchingGuiPlans(entries); guiBatchPlan = null;
      let added = 0, skipped = 0;
      // Each item retains the server's exact plan and hash validation. A failed item
      // stops staging; successful preceding items remain visible and are never duplicated.
      for (let index = 0; index < entries.length; index += 1) {
        const {episode, request} = entries[index];
        progress.show(index+1, entries.length, episode.name);
        const saved=savedPlans[index];
        if(saved.needsValidation) {
          try { await queuePost("/api/v1/plans/revalidate",{snapshot:saved.snapshot,confirmed:true},{feedback:false}); }
          catch(error) { if(error.message.startsWith("GUI_PLAN_CHANGED_REVIEW_REQUIRED"))guiSavedPlans=guiSavedPlans.filter(item=>guiPlanKey(item.snapshot.request)!==guiPlanKey(saved.snapshot.request)); throw error; }
          saved.needsValidation=false;
        }
        if (plan.results[index].jobs.every(job=>job.decision === "skip")) { skipped += 1; continue; }
        const job = await queuePost("/api/v1/transcriptions", {...request, confirmed:true}, {feedback:false});
        episode.files.forEach(file => {
          const durable = episode.files.length === 1 ? job.input_path : Object.keys(job.group_sources || {}).find(path=>shortName(path) === file.name);
          if (durable) file.path = durable;
          file.staged = true;
        });
        episode.paths = episode.files.map(file=>file.path);
        added += 1;
      }
      status.textContent = `Added to staged queue: ${added}. Already completed: ${skipped}.`;
      document.querySelector("#operation-summary").replaceChildren(); technical.textContent = "";
      await refreshJobs();
    } else {
      guiBatchPlan = null; guiPlanPreviewVisible=kind==="dry-run"; form.elements.confirmed.checked = false;
      const results = [], snapshots = [];
      for (const {episode, request} of entries) {
        progress.show(results.length+1, entries.length, episode.name);
        status.textContent = `${kind === "inspect" ? "Inspecting" : "Planning"} ${results.length + 1} / ${entries.length}: ${episode.name}`;
        const operation = await queuePost(`/api/v1/${kind}`, request, {feedback:false});
        if (operation.status !== "completed") throw new Error(`${operation.error?.code || "GUI_RESPONSE_INVALID"}: ${operation.error?.message || "The local service returned no result."}`);
        results.push(operation.result);
        if(operation.plan_snapshot) snapshots.push({snapshot:operation.plan_snapshot,needsValidation:false});
      }
      if (JSON.stringify(guiBatchRequests().map(item=>item.request)) !== signature) throw new Error("GUI_BATCH_CHANGED: Selection or settings changed during planning. Inspect and plan the current list again.");
      const identifiers=results.flatMap(item=>item.jobs || []).map(job=>job.job_id);
      if(new Set(identifiers).size!==identifiers.length) {entries.forEach(({episode})=>episode.files.forEach(file=>file.needs_recording_id=true));renderGuiAudioChoices();throw new Error("GUI_RECORDING_ID_COLLISION: Choose distinct recording IDs for same-name episodes before planning again.");}
      const combined = {episodes:results.flatMap(item=>item.episodes || []), discovery:{files:results.flatMap(item=>item.discovery?.files || []), skipped:results.flatMap(item=>item.discovery?.skipped || [])}, jobs:results.flatMap((item,index)=>(item.jobs || []).map(job=>({...job,gui_language:entries[index].request.language,gui_speaker_count:entries[index].request.speaker_count}))), inspection:{episodes:results.flatMap(item=>item.inspection?.episodes || [])}};
      const languages = [...new Set(entries.map(item=>item.request.language))].join(", ");
      const speakers = [...new Set(entries.map(item=>item.request.speaker_count))].join(", ");
      showSummary(kind, combined, {language:languages, speaker_count:speakers});
      technical.textContent = JSON.stringify(results, null, 2);
      status.textContent = kind === "inspect" ? "Inspection completed" : "Dry-run completed";
      if (kind === "dry-run") {
        guiSavedPlans=snapshots;
        guiBatchPlan = {signature, results};
        document.querySelector('#workflow button[value="dry-run"]').classList.remove("next-required");
      }
    }
    succeeded = true;
  } catch (error) {
    if (!error.message.startsWith("GUI_CONFIRMATION_REQUIRED")) guiBatchPlan = null;
    status.textContent = error.message;
    if (error.message.startsWith("GUI_DRY_RUN_REQUIRED")) highlightDryRun();
    if (kind === "transcriptions") await refreshJobs();
  } finally {
    progress.close();
    form.elements.confirmed.checked = false;
    locked.forEach(([element, disabled])=>{ element.disabled = disabled; });
    guiBatchBusy = false; guiPlanPreviewVisible=false; scheduleAutomaticWorkspaceSave(); status.classList.remove("gui-status-working"); renderGuiAudioChoices(); setGuiWorking(false, trigger, succeeded);
  }
}
for(const event of ['input','change']) document.querySelector('#workflow').addEventListener(event,event=>{
  if(guiBatchBusy || event.target.name==='confirmed')return;
  guiPlanPreviewVisible=true;showSavedGuiPlans();
});
