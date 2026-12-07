"use strict";

function downloadGuiFile(filename, payload, type = "application/json") {
  const url = URL.createObjectURL(new Blob([payload], {type}));
  const link = document.createElement("a"); link.href = url; link.download = filename; link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
const userProfilePanel = document.createElement("div"); userProfilePanel.id = "gui-user-profile";
userProfilePanel.innerHTML = `<h3>User preferences</h3>
  <label class="gui-preference"><input type="checkbox" id="gui-show-eta"> Show estimated remaining time (ETA)</label>
  <p class="field-hint">ETA is off by default. Estimates become available after 3 successful transcriptions with comparable language, models and track configuration on this computer. Timing history stays on this computer and is not transferred with a profile.</p>
  <h3>User profile</h3>
  <p class="field-hint">One JSON file contains preferences, current workflow settings, saved workspace manifests, custom palettes, project references and optionally dictionaries from the selected library and referenced workspaces. Media, transcripts, API keys, permissions and running jobs are excluded. Other workspace catalogs must be selected before saving. Referenced recordings and outputs must be transferred separately.</p>
  <label class="confirmation"><input type="checkbox" id="user-profile-dictionaries" checked> Include dictionaries in profile</label><label>Profile name<input id="user-profile-name" maxlength="100" value="My profile" autocomplete="off"></label>
  <div class="actions"><button type="button" id="user-profile-save">Save profile</button><button type="button" id="user-profile-load">Load saved profile</button><button type="button" id="user-profile-export">Export profile…</button><button type="button" id="user-profile-import">Import profile…</button><input type="file" id="user-profile-file" accept=".json,application/json" hidden></div>
  <p id="user-profile-status" role="status"></p>`;
document.querySelector("#dependency-panel").before(userProfilePanel);
const etaPreference = document.querySelector("#gui-show-eta");
etaPreference.checked = guiPreferences.showEta === true;
etaPreference.addEventListener("change", () => { guiPreferences.showEta = etaPreference.checked; saveGuiPreferences(); jobsSignature = ""; void refreshJobs(); });
const userProfileStatus = document.querySelector("#user-profile-status");
function collectGuiPreferences() {
  return {defaultPalette:guiPreferences.defaultPalette || "configured", titleBarMode:guiPreferences.titleBarMode || "system", titleBarColor:guiPreferences.titleBarColor || "#24485c", locale:guiLocale, theme:document.querySelector("#gui-theme").value, showEta:etaPreference.checked,
    playbackSpeed:Number(guiPreferences.playbackSpeed || 1), reviewLayout:localStorage.getItem("ewp-review-layout") || "one",
    translationLayout:localStorage.getItem("ewp-translation-review-layout") || "few", dictionaryDirectory:document.querySelector("#library-directory").value};
}
async function saveUserProfile(trigger) {
  return queuePost("/api/v1/profile/save", {name:document.querySelector("#user-profile-name").value,
    preferences:collectGuiPreferences(), fields:collectWorkspaceFields(), storage_directory:workspaceStorageDirectory(),
    dictionary_directory:document.querySelector("#library-directory").value, include_dictionaries:document.querySelector("#user-profile-dictionaries").checked}, {trigger});
}
let guiUserStorageLocations = null;
async function applyUserProfile(payload) {
  const profile = payload.profile, preferences = profile.preferences;
  guiPreferences = {...preferences}; guiLocale = preferences.locale;
  document.querySelector("#gui-export-palette").value = preferences.defaultPalette || "configured";
  document.querySelector("#gui-locale").value = guiLocale;
  document.querySelector("#gui-theme").value = preferences.theme; applyGuiTheme();
  etaPreference.checked = preferences.showEta; playbackAudio.playbackRate = preferences.playbackSpeed;
  localStorage.setItem("ewp-review-layout", preferences.reviewLayout);
  document.querySelector("#review-layout").value = preferences.reviewLayout; updateReviewSections();
  localStorage.setItem("ewp-translation-review-layout", preferences.translationLayout);
  document.querySelectorAll(".translation-review-layout").forEach(element=>{ element.value = preferences.translationLayout; element.dispatchEvent(new Event("change")); });
  document.querySelector("#library-directory").value = preferences.dictionaryDirectory;
  if(guiUserStorageLocations) applyUserStorageLocations(guiUserStorageLocations);
  document.querySelector("#user-profile-name").value = profile.name;
  saveGuiPreferences(); translateGui();
  await refreshWorkspaces(workspaceList.value, {feedback:false});
  if (typeof refreshProjectCatalog === "function") await refreshProjectCatalog();
  await loadGuiColorProfiles();
  document.querySelector("#library-refresh").click();
  jobsSignature = ""; await refreshJobs();
  userProfileStatus.textContent = "Profile loaded. Open Saved work & cleanup to select a restored workspace. Missing recordings or outputs must be restored before loading that workspace. The active queue and editor are unchanged.";
  for (const [count, text] of [
    [payload.preserved_workspaces, "Existing saved work was preserved."],
    [payload.consolidated_workspaces, "Repeated workspace snapshots were merged using the latest save."],
    [payload.recovered_snapshots, "Different snapshots with the same save time were preserved as separate workspaces."],
    [payload.renamed_workspaces, "Distinct workspaces with the same name received a unique name."]
  ]) {
    if (count) { const note=document.createElement("span"); note.textContent=text; userProfileStatus.append(" ",note); }
  }
}
async function withUserProfileOperation(operation) {
  if (userProfileBusy) return;
  userProfileBusy = true;
  const buttons = [...userProfilePanel.querySelectorAll("button")];
  buttons.forEach(button => { button.disabled = true; });
  try {
    const deadline = Date.now() + 30000;
    while ((workspaceAutosaveBusy || workspaceExplicitSaveBusy || workspaceRestoreBusy) && Date.now() < deadline)
      await new Promise(resolve => setTimeout(resolve, 50));
    if (workspaceAutosaveBusy || workspaceExplicitSaveBusy || workspaceRestoreBusy)
      throw new Error("GUI_PROFILE_BUSY: Wait for the saved-work operation to finish and try again.");
    await operation();
  } catch (error) { userProfileStatus.textContent = error.message; }
  finally {
    userProfileBusy = false;
    buttons.forEach(button => { button.disabled = false; });
    scheduleAutomaticWorkspaceSave();
  }
}
for (const action of ["save", "load", "export"]) {
  document.querySelector(`#user-profile-${action}`).addEventListener("click", event => {
    const button = event.currentTarget;
    void withUserProfileOperation(async () => {
      const payload = action === "load" ? await queuePost("/api/v1/profile/load", {}, {trigger:button}) : await saveUserProfile(button);
      if (action === "load") await applyUserProfile(payload);
      else if (action === "export") { downloadGuiFile(payload.filename || "user-profile.json", JSON.stringify(payload.profile, null, 2) + "\n"); userProfileStatus.textContent = "Profile saved and exported as one JSON file."; }
      else userProfileStatus.textContent = "Profile saved on this computer.";
    });
  });
}
document.querySelector("#user-profile-import").addEventListener("click", () => document.querySelector("#user-profile-file").click());
document.querySelector("#user-profile-file").addEventListener("change", event => {
  const file = event.target.files?.[0]; event.target.value = ""; if (!file) return;
  void withUserProfileOperation(async () => {
    if (file.size > 16 * 1024 * 1024) throw new Error("GUI_PROFILE_INVALID: User profile exceeds the 16 MiB limit");
    await applyUserProfile(await queuePost("/api/v1/profile/import", {profile:JSON.parse(await file.text())}, {trigger:document.querySelector("#user-profile-import")}));
  });
});
// Display choices persist immediately in the browser; portable profile snapshots are explicit.
document.querySelector("#library-directory").value = guiPreferences.dictionaryDirectory || "dictionaries";
document.querySelector("#library-directory").addEventListener("change", event => { guiPreferences.dictionaryDirectory = event.target.value; saveGuiPreferences(); });

function applyUserStorageLocations(locations) {
  guiUserStorageLocations = locations;
  const profileName = document.querySelector("#user-profile-name");
  if(locations.profile_name && (!profileName.value || profileName.value === "My profile")) profileName.value = locations.profile_name;
  const legacy = value => !value || value === "dictionaries" || /[\\/](?:outputs[\\/]dictionaries|profile-dictionaries)$/.test(value) || /[\\/]versions[\\/][^\\/]+[\\/]app[\\/]dictionaries$/.test(value);
  const library = document.querySelector("#library-directory");
  if (legacy(library.value)) {
    library.value = locations.dictionaries;
    guiPreferences.dictionaryDirectory = locations.dictionaries;
    saveGuiPreferences();
  }
  for (const input of document.querySelectorAll("[data-dictionary-catalog]")) {
    if (legacy(input.value)) input.value = locations.dictionaries;
  }
  const output = dictionaryForm.elements.namedItem("output_root");
  if (!output.value || output.value === workflowOutput.value || legacy(output.value)) output.value = locations.dictionaries;
  document.dispatchEvent(new Event("ewp-user-storage-ready"));
}
