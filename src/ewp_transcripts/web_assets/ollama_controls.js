/* Metadata discovery on explicit local-provider selection or refresh; no model pulls. */
// Readiness is shared by local and cloud providers; only the key control is cloud-only.
correctionProviderSettings.append(providerActions, providerCheckResult);
translationProviderSettings.append(translationProviderActions, translationCheckResult);
providerCheckButton.id = "correction-check-provider";
providerCheckStatus.id = "correction-check-status";
function updateCorrectionKeyVisibility() {
  openRouterKeyButton.hidden = correctionForm.elements.namedItem("provider").value !== "openrouter";
}
correctionForm.elements.namedItem("provider").addEventListener("change", updateCorrectionKeyVisibility);
updateCorrectionKeyVisibility();
function updateTranslationKeyVisibility() {
  translationSetKeyButton.hidden = translationProvider.value !== "openrouter";
}
translationProvider.addEventListener("change", updateTranslationKeyVisibility);
updateTranslationKeyVisibility();
const correctionApiDisclosure = correctionForm.elements.namedItem("confirmed").closest("label");
const originalCorrectionDisclosure = correctionApiDisclosure.lastChild.textContent;
const freshCorrectionLabel = document.createElement("label");
freshCorrectionLabel.className = "confirmation";
const freshCorrection = document.createElement("input");
freshCorrection.type = "checkbox";
freshCorrection.name = "fresh_generation";
freshCorrectionLabel.append(freshCorrection, document.createTextNode(" Start a new correction attempt without saved model responses."));
document.getElementById("generate-correction").before(freshCorrectionLabel);
function resetFreshCorrection() {
  freshCorrection.checked = false;
  freshCorrectionLabel.hidden = correctionForm.elements.namedItem("provider").value !== "ollama";
}
correctionForm.elements.namedItem("provider").addEventListener("change", resetFreshCorrection);
resetFreshCorrection();
correctionForm.elements.namedItem("provider").addEventListener("change", () => {
  correctionApiDisclosure.lastChild.textContent = correctionForm.elements.namedItem("provider").value === "ollama"
    ? " I understand that transcript text is sent to a separately operated Ollama server. I must review its privacy settings and manually verify the correction."
    : originalCorrectionDisclosure;
});

function installOllamaControls(form, prefix) {
  const provider = form.elements.namedItem("provider");
  const model = form.elements.namedItem("model");
  const endpoint = form.elements.namedItem("endpoint");
  const remote = form.elements.namedItem("allow_remote_endpoint");
  const confirmation = form.elements.namedItem("confirmed");
  const box = document.createElement("div");
  box.className = "ollama-model-controls";
  box.id = `${prefix}-ollama-model-controls`;
  const label = document.createElement("label");
  label.htmlFor = `${prefix}-ollama-models`;
  label.textContent = "Available local models";
  const select = document.createElement("select");
  select.id = label.htmlFor;
  const refresh = document.createElement("button");
  refresh.type = "button";
  refresh.id = `${prefix}-ollama-refresh`;
  refresh.textContent = "Refresh model list";
  const start = document.createElement("button");
  start.type = "button";
  start.id = `${prefix}-ollama-start`;
  start.textContent = "Start Ollama";
  const actions = document.createElement("div");
  actions.className = "actions ollama-model-actions";
  actions.append(refresh, start);
  const status = document.createElement("p");
  status.id = `${prefix}-ollama-status`;
  status.setAttribute("role", "status");
  const hint = document.createElement("p");
  hint.className = "field-hint";
  hint.textContent = "Ollama must be installed and running separately. This check reads model metadata only; it sends no transcript and downloads no model.";
  const guide = document.createElement("a");
  guide.href = "/help/ollama";
  guide.target = "_blank";
  guide.rel = "noopener noreferrer";
  guide.textContent = "Install and configure Ollama";
  box.append(label, select, actions, status, hint, guide);
  model.after(box);
  let generation = 0;
  let loading = false;
  let loaded = false;
  function reset() {
    generation += 1;
    loading = loaded = false;
    select.replaceChildren();
    const empty = document.createElement("option");
    empty.value = "";
    empty.textContent = "Choose an installed local model";
    select.append(empty);
    status.textContent = "Local model list not loaded";
    box.hidden = !["ollama", "lm-studio"].includes(provider.value);
    refresh.disabled = false;
    hint.hidden = guide.hidden = provider.value !== "ollama";
    start.hidden = provider.value !== "ollama";
    confirmation.checked = false;
  }
  for (const node of [provider, endpoint, remote]) {
    node.addEventListener("change", reset);
    if (node === endpoint) node.addEventListener("input", reset);
  }
  model.addEventListener("input", () => {
    select.value = model.value;
    confirmation.checked = false;
  });
  select.addEventListener("change", () => {
    if (!select.value) return;
    model.value = select.value;
    model.dispatchEvent(new Event("input", {bubbles: true}));
    model.dispatchEvent(new Event("change", {bubbles: true}));
  });
  async function loadModels() {
    if (!["ollama", "lm-studio"].includes(provider.value)) return;
    const current = ++generation;
    const selectedProvider = provider.value;
    const address = endpoint.value.trim();
    const allowRemote = remote.checked;
    loading = true;
    refresh.disabled = true;
    status.textContent = "Reading local model metadata";
    try {
      const result = await queuePost(selectedProvider === "ollama" ? "/api/v1/ollama/models" : "/api/v1/local-models", {
        provider: selectedProvider, endpoint: address, allow_remote_endpoint: allowRemote,
      });
      if (current !== generation || provider.value !== selectedProvider || endpoint.value.trim() !== address || remote.checked !== allowRemote) return;
      select.replaceChildren();
      const empty = document.createElement("option");
      empty.value = "";
      empty.textContent = "Choose an installed local model";
      select.append(empty);
      const models = [...result.models].sort((a,b) => a.id < b.id ? -1 : a.id > b.id ? 1 : 0);
      for (const item of models) {
        const option = document.createElement("option");
        option.value = item.id;
        option.textContent = item.id;
        option.setAttribute("data-gui-content", "");
        select.append(option);
      }
      const selected = models.find(item => item.id === model.value) || models[0];
      select.value = selected?.id || "";
      if (selected && model.value !== selected.id) select.dispatchEvent(new Event("change", {bubbles:true}));
      loaded = true;
      status.textContent = models.length ? "Local model list loaded; check connection" : "No local models found. Install or load a text model in the selected server, then refresh this list.";
    } catch (error) {
      if (current === generation) status.textContent = error.message;
    } finally {
      if (current === generation) { refresh.disabled = false; loading = false; }
    }
  }
  refresh.addEventListener("click", loadModels);
  start.addEventListener("click", async () => {
    const current = generation;
    const address = endpoint.value.trim();
    start.disabled = refresh.disabled = true;
    status.textContent = "Starting Ollama…";
    try {
      await queuePost("/api/v1/ollama/start", {endpoint: address});
      if (current !== generation || provider.value !== "ollama" || endpoint.value.trim() !== address) return;
      await loadModels();
    } catch (error) {
      if (current === generation) status.textContent = error.message;
    } finally {
      start.disabled = false;
      if (!loading) refresh.disabled = false;
    }
  });
  const settings = form.querySelector("details.provider-settings");
  settings.addEventListener("toggle", () => {
    // Opening the settings is an explicit discovery action after restoration.
    // Do not probe a remote server automatically, or reset valid model consent.
    if (!settings.open || localModelRestoreDepth || loaded || loading) return;
    try {
      if (["127.0.0.1", "localhost", "[::1]"].includes(new URL(endpoint.value).hostname)) loadModels();
    } catch (_) { /* Explicit refresh/check reports malformed addresses. */ }
  });
  provider.addEventListener("change", () => {
    // Programmatic workspace/profile restoration must preserve its model/address
    // without initiating a server request or choosing a different model.
    if (localModelRestoreDepth || !["ollama", "lm-studio"].includes(provider.value)) return;
    model.value = "";
    const expected = generation;
    setTimeout(() => {
      if (expected !== generation || localModelRestoreDepth || loading || loaded) return;
      try {
        const address = new URL(endpoint.value);
        if (["127.0.0.1", "localhost", "[::1]"].includes(address.hostname)) loadModels();
      } catch (_) { /* Invalid addresses are reported by explicit refresh/check. */ }
    }, 0);
  });
  reset();
}

installOllamaControls(correctionForm, "correction");
installOllamaControls(translationForm, "translation");
