/* Explicit local-model discovery. No startup/model-change network requests or model pulls. */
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
  label.textContent = "Installed Ollama models";
  const select = document.createElement("select");
  select.id = label.htmlFor;
  const refresh = document.createElement("button");
  refresh.type = "button";
  refresh.id = `${prefix}-ollama-refresh`;
  refresh.textContent = "Load local models";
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
  box.append(label, select, refresh, status, hint, guide);
  model.after(box);
  let generation = 0;
  function reset() {
    generation += 1;
    select.replaceChildren();
    const empty = document.createElement("option");
    empty.value = "";
    empty.textContent = "Choose an installed local model";
    select.append(empty);
    status.textContent = "Local model list not loaded";
    box.hidden = provider.value !== "ollama";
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
  refresh.addEventListener("click", async () => {
    const current = ++generation;
    const address = endpoint.value.trim();
    const allowRemote = remote.checked;
    refresh.disabled = true;
    status.textContent = "Reading local model metadata";
    try {
      const result = await queuePost("/api/v1/ollama/models", {
        endpoint: address, allow_remote_endpoint: allowRemote,
      });
      if (current !== generation || provider.value !== "ollama" || endpoint.value.trim() !== address || remote.checked !== allowRemote) return;
      select.replaceChildren();
      const empty = document.createElement("option");
      empty.value = "";
      empty.textContent = "Choose an installed local model";
      select.append(empty);
      for (const item of result.models) {
        const option = document.createElement("option");
        option.value = item.id;
        option.textContent = item.id;
        option.setAttribute("data-gui-content", "");
        select.append(option);
      }
      select.value = model.value;
      status.textContent = result.models.length ? "Local model list loaded; choose a model and check connection" : "No local models found. Download a text model in Ollama, then reload this list.";
    } catch (error) {
      if (current === generation) status.textContent = error.message;
    } finally {
      refresh.disabled = false;
    }
  });
  reset();
}

installOllamaControls(correctionForm, "correction");
installOllamaControls(translationForm, "translation");
