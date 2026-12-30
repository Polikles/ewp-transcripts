"use strict";

// This bridge exposes only save/readiness results; the native management secret never enters JS.
if (window.chrome?.webview) {
  const mediaRequests = new Map();
  window.requestDesktopMedia = files => new Promise((resolve, reject) => {
    const id = crypto.randomUUID();
    const failure = () => {
      mediaRequests.delete(id);
      reject(new Error("Could not select the files. Try Add files again."));
    };
    const timeout = setTimeout(failure, files ? 10000 : 600000);
    mediaRequests.set(id, response => {
      clearTimeout(timeout);
      mediaRequests.delete(id);
      if (response.error || !Array.isArray(response.files)) failure();
      else resolve(response.files);
    });
    try {
      if (files) window.chrome.webview.postMessageWithAdditionalObjects({type:"drop-media", id}, files);
      else window.chrome.webview.postMessage({type:"pick-media", id});
    } catch { clearTimeout(timeout); failure(); }
  });
  const privacyRequests = new Map();
  window.checkNativeRuntimePrivacy = () => new Promise((resolve, reject) => {
    const id = crypto.randomUUID();
    const timeout = setTimeout(() => { privacyRequests.delete(id); reject(new Error("Native privacy check timed out.")); }, 5000);
    privacyRequests.set(id, result => { clearTimeout(timeout); resolve(result); });
    window.chrome.webview.postMessage({type:"privacy-check", id});
  });
  window.queryNativeNetworkFilter = enabled => new Promise((resolve, reject) => {
    const id = crypto.randomUUID();
    const timeout = setTimeout(() => { privacyRequests.delete(id); reject(new Error("The filter operation did not return a confirmed result. Refresh its status before trying again.")); }, 180000);
    privacyRequests.set(id, response => { clearTimeout(timeout); resolve(response); });
    window.chrome.webview.postMessage(enabled === "verify" ? {type:"network-filter-verify", id} : typeof enabled === "boolean"
      ? {type:"network-filter-change", id, enabled} : {type:"network-filter-status", id});
  });
  const editableFingerprint = fingerprint => {
    const value = JSON.parse(fingerprint || "{}");
    delete value.queue; // Live queue metrics are checkpointed by the backend on shutdown.
    return JSON.stringify(value);
  };
  const appearance = () => ({
    theme: document.documentElement.dataset.theme === "dark" ? "dark" : "light",
    themePreference: ["light","dark"].includes(guiPreferences.theme) ? guiPreferences.theme : "system",
    titleBarMode: ["system","application","custom"].includes(guiPreferences.titleBarMode) ? guiPreferences.titleBarMode : "system",
    titleBarColor: /^#[a-f0-9]{6}$/i.test(guiPreferences.titleBarColor || "") ? guiPreferences.titleBarColor : "#24485c",
    locale: document.documentElement.lang === "pl" ? "pl" : "en",
  });
  const sendAppearance = () => window.chrome.webview.postMessage({type:"appearance",...appearance()});
  document.addEventListener("ewp-preferences-changed",sendAppearance);
  sendAppearance();
  const desktopStatus = () => ({
    ...appearance(),
    ready: automaticRecoveryReady && !workspaceRestoreBusy,
    busy: projectSwitchBusy || guiBatchBusy || guiQueueStarting || workspaceRestoreBusy || workspaceExplicitSaveBusy || userProfileBusy || guiMediaImportBusy || guiResultImportBusy ||
      queuePauseSaving || correctionBatchRequest || ["running", "pausing"].includes(correctionBatchSnapshot?.status) ||
      guiQueueJobs.some(job => ["queued", "running", "cancel_requested"].includes(job.status)) ||
      Boolean(document.querySelector('[data-generation-busy="true"], button[aria-busy="true"]')),
    dirty: reviewDirty || translationReviewDirty || workspaceFingerprint() !== lastWorkspaceFingerprint,
    pending_count: collectPendingGuiMedia().length,
  });
  window.chrome.webview.addEventListener("message", async event => {
    const message = event.data;
    if (message?.type === "media-result") {
      mediaRequests.get(message.id)?.(message);
      return;
    }
    if (message?.type === "zoom-state") {
      document.dispatchEvent(new CustomEvent("ewp-native-zoom", {detail:message})); return;
    }
    if (["privacy-result", "network-filter-result"].includes(message?.type) && privacyRequests.has(message.id)) {
      privacyRequests.get(message.id)(message); privacyRequests.delete(message.id); return;
    }
    if (!message || !["status", "prepare-close"].includes(message.type) ||
        typeof message.id !== "string" || message.id.length > 100) return;
    let ok = true;
    if (message.type === "prepare-close") {
      const deadline = Date.now() + 30000;
      while ((!automaticRecoveryReady || projectSwitchBusy || workspaceRestoreBusy || workspaceAutosaveBusy || workspaceExplicitSaveBusy || userProfileBusy || guiBatchBusy || guiQueueStarting || guiMediaImportBusy || guiResultImportBusy) && Date.now() < deadline)
        await new Promise(resolve => setTimeout(resolve, 100));
      ok = automaticRecoveryReady && !projectSwitchBusy && !workspaceRestoreBusy && !workspaceAutosaveBusy && !workspaceExplicitSaveBusy && !userProfileBusy && !guiBatchBusy && !guiQueueStarting && !guiMediaImportBusy && !guiResultImportBusy;
      if (ok) {
        ok = false;
        for (let attempt = 0; attempt < 3; attempt += 1) {
          if ((await saveAutomaticWorkspace(true, true, queuePauseState !== "ready")) !== true) break;
          if (!reviewDirty && !translationReviewDirty &&
              editableFingerprint(workspaceFingerprint()) === editableFingerprint(lastWorkspaceFingerprint)) {
            ok = true;
            break;
          }
        }
      }
    }
    window.chrome.webview.postMessage({type:"lifecycle-result", id:message.id, ok, ...desktopStatus()});
  });
}

// A machine setting exposed only by the owned Windows window, never by the loopback API.
if (window.chrome?.webview && document.querySelector("#telemetry-panel")) {
  const panel = document.createElement("div");
  panel.id = "native-network-filter";
  panel.innerHTML = `<label class="confirmation"><input type="checkbox" role="switch" id="native-network-filter-toggle" disabled> <span>Block external connections from the main EwP window (experimental)</span></label>
    <p>This setting applies to EwP windows on this computer. Helper processes are outside its scope. Changing it requires administrator permission from the same Windows account.</p>
    <button type="button" id="native-network-filter-refresh">Refresh filter status</button><button type="button" id="native-network-filter-verify" hidden>Verify policy with administrator permission</button><button type="button" id="native-network-filter-disable" hidden>Try disabling the filter</button><p id="native-network-filter-status" role="status">Checking filter configuration…</p>`;
  document.querySelector("#telemetry-panel").append(panel);
  const toggle = panel.querySelector("input");
  const refresh = panel.querySelector("#native-network-filter-refresh");
  const verify = panel.querySelector("#native-network-filter-verify");
  const disable = panel.querySelector("#native-network-filter-disable");
  const status = panel.querySelector('[role="status"]');
  let saved = {status:"unavailable", desired:false, configured:false};
  let busy = false;
  let message = "Checking filter configuration…";
  const render = () => {
    toggle.disabled = refresh.disabled = verify.disabled = disable.disabled = busy;
    verify.hidden = saved.status !== "policy-check-required";
    disable.hidden = ["configured", "disabled", "policy-check-required"].includes(saved.status);
    toggle.checked = saved.desired === true;
    toggle.indeterminate = !["configured", "disabled", "policy-check-required"].includes(saved.status);
    status.textContent = guiUiText(message);
  };
  const update = async (change, enabled, verifyPolicy = false) => {
    if (busy) return;
    busy = true;
    message = change ? "Changing filter configuration…" : "Checking filter configuration…";
    render();
    try {
      const response = await window.queryNativeNetworkFilter(verifyPolicy ? "verify" : change ? enabled : undefined);
      const result = response.result;
      if (result?.status === "cancelled") {
        message = "The change was cancelled. The previous filter setting was kept.";
      } else {
        if (!result || !["configured", "disabled", "policy-check-required", "needs-repair", "unavailable"].includes(result.status) ||
            typeof result.desired !== "boolean" || typeof result.configured !== "boolean" ||
            result.configured !== (result.status === "configured") || result.configured && !result.desired || result.status === "policy-check-required" && (!result.desired || result.configured || result.managed !== true || result.stage !== "policy-inventory" || result.code !== -2147024891)) throw new Error("The filter operation did not return a confirmed result. Refresh its status before trying again.");
        saved = result;
        message = result.configured
          ? (response.restart_required ? "Filter configured. Save your work and restart EwP to apply it to a new window."
              : "Filter is enabled.")
          : result.status === "policy-check-required" && response.restart_required ? "Save your work and restart EwP. Verification requires administrator permission."
              : result.status === "policy-check-required" ? "Filter is enabled in settings. Verification requires administrator permission."
              : result.status === "disabled" ? "Filter disabled. If a connection problem persists, restart EwP."
              : "The filter state could not be confirmed. You can try switching it off; administrator permission is required.";
      }
    } catch (error) {
      saved = {...saved, status:"unavailable", configured:false};
      message = error.message;
    } finally { busy = false; render(); }
  };
  toggle.addEventListener("change", () => { const enabled = toggle.checked; void update(true, enabled); });
  refresh.addEventListener("click", () => void update(false));
  verify.addEventListener("click", () => void update(false, undefined, true));
  disable.addEventListener("click", () => void update(true, false));
  document.addEventListener("ewp-preferences-changed", render);
  void update(false);
}
