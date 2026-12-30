"use strict";

// A filename prefix is only a suggestion. The group token records the exact approved subset.
function trackPrefix(file) {
  const stem = file.name.replace(/\.[^.]+$/, "").normalize("NFC");
  const hyphen = stem.lastIndexOf("-");
  return hyphen > 0 && hyphen < stem.length - 1 ? stem.slice(0, hyphen).trim() : "";
}

function trackEpisodeId(file) {
  const prefix = trackPrefix(file).replace(/[\x00-\x1f<>:"/\\|?*]/g, "_").replace(/[. ]+$/, "");
  if (!prefix || /^(con|prn|aux|nul|com[1-9]|lpt[1-9])(\.|$)/i.test(prefix))
    return "episode-" + file.source_sha256.slice(0, 12);
  const characters = Array.from(prefix);
  return characters.length <= 100 ? prefix : characters.slice(0, 87).join("") + "-" + file.source_sha256.slice(0, 12);
}

function chooseEpisodeTracks(files) {
  const dialog = document.createElement("dialog");
  dialog.id = "episode-tracks";
  dialog.className = "source-batch-dialog";
  dialog.setAttribute("aria-labelledby", "episode-tracks-title");
  dialog.innerHTML = `<h2 id="episode-tracks-title">Are these tracks from one episode?</h2>
    <p>Combine only synchronized tracks that start together. Other files stay separate.</p>
    <div class="track-options"></div>
    <div class="stage-queue-controls">
      <button type="button" id="keep-tracks-separate" autofocus>Keep separate</button>
      <button type="button" id="combine-tracks" class="primary">Combine into one episode</button>
    </div>`;
  const options = dialog.querySelector(".track-options");
  const combine = dialog.querySelector("#combine-tracks");
  const inputs = files.map(file => {
    const label = document.createElement("label");
    const check = document.createElement("input");
    check.type = "checkbox";
    check.checked = files.length <= 6 || Boolean(file.track_group);
    check.hidden = files.length === 2;
    check.disabled = check.hidden;
    const name = document.createElement("span");
    name.dataset.guiContent = "true";
    name.textContent = file.name;
    label.append(check, name);
    options.append(label);
    return check;
  });
  const selected = () => files.filter((_, i) => inputs[i].checked);
  if (files.length > 2) {
    const hint = document.createElement("p");
    hint.textContent = "Select 2 to 6 tracks. Unchecked files stay separate.";
    options.before(hint);
    const update = () => {
      const count = selected().length;
      combine.disabled = count < 2 || count > 6;
    };
    options.addEventListener("change", update);
    update();
  }
  document.body.append(dialog);
  return new Promise(resolve => {
    dialog.querySelector("#keep-tracks-separate").onclick = () => dialog.close("separate");
    combine.onclick = () => dialog.close("combine");
    dialog.addEventListener("close", () => {
      dialog.remove();
      resolve(dialog.returnValue === "combine" ? selected() : dialog.returnValue === "separate" ? [] : null);
    }, {once:true});
    dialog.showModal();
  });
}

async function confirmTrackGroups(previous) {
  const candidates = new Map();
  for (const file of selectedGuiAudio) {
    if (file.staged) continue;
    const key = trackPrefix(file).toLowerCase();
    if (!key) continue;
    if (!candidates.has(key)) candidates.set(key, []);
    candidates.get(key).push(file);
  }
  for (const files of candidates.values()) {
    if (files.length < 2 || files.every(file => previous.has(file))) continue;
    const selected = await chooseEpisodeTracks(files);
    if (!selected || !files.every(file => selectedGuiAudio.includes(file) && !file.staged)) continue;
    for (const file of files) delete file.track_group;
    if (selected.length) {
      const group = crypto.randomUUID();
      const {language, speaker_count} = selected[0];
      for (const file of selected) Object.assign(file, {track_group:group, language, speaker_count});
    }
  }
}

// Ordinary media needs no stream/identity panel. Reveal only choices that are necessary.
const mediaOptionsPanel=document.createElement("div");mediaOptionsPanel.id="gui-media-options";mediaOptionsPanel.hidden=true;
document.querySelector(".workflow-options").after(mediaOptionsPanel);
let directMediaStreams={},directMediaIdentity="",directMediaPath="";
function invalidateMediaPlan() {guiBatchPlan=null;guiPlanPreviewVisible=true;showSavedGuiPlans();document.querySelector('#workflow input[name="confirmed"]').checked=false;}
function appendStreamChoice(host,file,disabled=false) {
  if(!file.streams || file.streams.length<2)return;
  const warning=document.createElement("p");warning.className="notice";
  warning.textContent="Multiple audio streams found. Choose the stream to transcribe.";
  const label=document.createElement("label");const name=document.createElement("span");name.dataset.guiContent="true";name.textContent=file.name;label.append(name);
  const select=document.createElement("select");select.dataset.sourcePath=file.path;
  const empty=document.createElement("option");empty.value="";empty.textContent="Choose an audio stream";select.append(empty);
  for(const stream of file.streams) {const option=document.createElement("option");option.value=String(stream.index);option.textContent=`${stream.index} · ${stream.language || "—"} · ${stream.title || stream.codec} · ${stream.channels} ch`;select.append(option);}
  select.value=file.stream_index===undefined ? "" : String(file.stream_index);select.disabled=disabled;
  select.addEventListener("change",()=>{file.stream_index=select.value==="" ? undefined : Number(select.value);invalidateMediaPlan();});
  label.append(select);host.append(warning,label);
}
function recordingIdFields(value) {
  if (!value) return {};
  // Keep the text editable across restarts. Planning still validates the submitted ID.
  const invalid = /[\x00-\x1f<>:"/\\|?*]|[. ]$/.test(value) ||
    /^(con|prn|aux|nul|com[1-9]|lpt[1-9])(\.|$)/i.test(value);
  return invalid ? {recording_id_draft:value} : {recording_id:value};
}
function appendGuiMediaControls(row,episode) {
  for(const file of episode.files) appendStreamChoice(row,file,file.staged || guiBatchBusy);
  if(episode.files.some(file=>file.needs_recording_id || file.recording_id)) {
    const label=document.createElement("label");label.textContent="Recording ID (distinct for same-name recordings)";
    const input=document.createElement("input");input.maxLength=100;input.value=episode.files[0].recording_id || "";input.disabled=episode.files.some(file=>file.staged) || guiBatchBusy;
    const markInvalid=()=>input.setAttribute("aria-invalid",String(Boolean(recordingIdFields(input.value.trim()).recording_id_draft)));
    markInvalid();
    input.addEventListener("input",()=>{episode.files.forEach(file=>file.recording_id=input.value.trim());markInvalid();invalidateMediaPlan();});label.append(input);row.append(label);
  }
}
function drawMediaOptions() {
  mediaOptionsPanel.replaceChildren();mediaOptionsPanel.hidden=Boolean(selectedGuiAudio.length) || !directMediaStreams.streams || directMediaStreams.streams.length<2;
  if(!mediaOptionsPanel.hidden)appendStreamChoice(mediaOptionsPanel,directMediaStreams,guiBatchBusy);
}
async function readEpisodeMediaOptions(episodes) {
  const files=episodes.flatMap(episode=>episode.files).filter(file=>!file.streams && !file.staged);
  const progress=mediaProgress();
  try {
    for (const [index,file] of files.entries()) {
      progress.show(index+1,files.length,file.name);
      const payload=await queuePost("/api/v1/media/probe",{path:file.path},{feedback:false});
      file.streams=payload.streams;file.duration_ms=payload.duration_ms;
    }
  } finally { progress.close(); }
}
async function prepareGuiMediaBatch() {
  let missing=false;
  const episodes=guiAudioEpisodes().filter(item=>!item.files.some(file=>file.staged));
  await readEpisodeMediaOptions(episodes);
  for(const episode of episodes) {
    if(episode.files.some(file=>file.streams.length>1 && file.stream_index===undefined))missing=true;
  }
  renderGuiAudioChoices();
  if(missing)throw new Error("GUI_AUDIO_STREAM_REQUIRED: Choose an audio stream before planning this episode.");
}
async function prepareDirectGuiMedia() {
  const path=workflowInput.value.trim();if(!path)return true;
  const progress=mediaProgress();
  try {
    if(directMediaPath!==path) {
      progress.show(1,1,shortName(path));
      const payload=await queuePost("/api/v1/media/probe",{path},{feedback:false});
      directMediaStreams={...payload};directMediaPath=path;
    }
    drawMediaOptions();
    if(directMediaStreams.streams.length>1 && directMediaStreams.stream_index===undefined)throw new Error("GUI_AUDIO_STREAM_REQUIRED: Choose an audio stream before planning this episode.");
    return true;
  }catch(error){document.querySelector("#operation-status").textContent=error.message;return false;}
  finally { progress.close(); }
}
function decorateGuiMediaRequest(request,episode=null) {
  const files=episode?.files || activeGuiAudio?.files;
  const identity=files?.[0]?.recording_id || (!files ? directMediaIdentity : "");
  if(identity) {if(request.group_paths)request.group_id=identity;else request.recording_id=identity;}
  const streams={};
  if(files)files.forEach(file=>{if(file.stream_index!==undefined)streams[file.path]=file.stream_index;});
  else if(directMediaPath===request.path && directMediaStreams.stream_index!==undefined)streams[request.path]=directMediaStreams.stream_index;
  if(Object.keys(streams).length)request.selected_streams=streams;
  return request;
}
workflowInput.addEventListener("input",()=>{if(!activeGuiAudio && workflowInput.value!==directMediaPath){directMediaStreams={};directMediaPath="";drawMediaOptions();}});
nativeMediaInput.accept="";
