"use strict";

const externalReviewFallback = document.createElement("details");
externalReviewFallback.className = "help external-review-fallback";
externalReviewFallback.innerHTML = `<summary>External correction (fallback)</summary>
  <p>Use this when the transcript was edited outside EwP. Choose one UTF-8 TXT file for the open recording.</p>
  <p>Only text is imported. EwP uses its original speaker blocks, speaker assignments and time anchors. Long edits, repeated phrases and moved passages may need manual placement.</p>
  <p role="status" class="external-file-status"></p>`;
document.querySelector("#review-editor").before(externalReviewFallback);
const externalFile = document.createElement("input");
externalFile.type = "file";
externalFile.accept = ".txt,text/plain";
externalFile.hidden = true;
const externalStatus = externalReviewFallback.querySelector(".external-file-status");
const chooseExternal = sourceButton("Compare external correction", () => {
  if (!reviewDocument) {
    externalStatus.textContent = "Open the review for the recording you want to correct first.";
    return;
  }
  externalFile.click();
});
externalReviewFallback.append(chooseExternal, externalFile);

const externalComparison = document.createElement("dialog");
externalComparison.id = "external-correction-dialog";
externalComparison.className = "source-batch-dialog external-correction-dialog";
externalComparison.setAttribute("aria-labelledby", "external-correction-title");
externalComparison.innerHTML = `<h2 id="external-correction-title">Compare external correction</h2>
  <p class="external-comparison-note" role="status"></p>
  <label class="external-section-label">Transcript section <select class="external-section-target"></select></label>
  <div class="external-text-columns">
    <div><h3>EwP text (editable)</h3><div class="external-editable-blocks"></div></div>
    <label>External text (reference)<textarea class="external-reference" readonly rows="12"></textarea></label>
  </div>
  <details class="external-differences"><summary>Text differences</summary><ul></ul></details>
  <label class="external-confirmation"><input type="checkbox"> I checked the unresolved differences</label>
  <p class="external-comparison-status" role="status"></p><div class="stage-queue-controls"></div>`;
document.body.append(externalComparison);

const comparisonNote = externalComparison.querySelector(".external-comparison-note");
const comparisonSection = externalComparison.querySelector(".external-section-target");
const comparisonLeft = externalComparison.querySelector(".external-editable-blocks");
const comparisonRight = externalComparison.querySelector(".external-reference");
const comparisonDiff = externalComparison.querySelector(".external-differences");
const comparisonCheck = externalComparison.querySelector(".external-confirmation");
const comparisonStatus = externalComparison.querySelector(".external-comparison-status");
const applyExternal = sourceButton("Save text to review draft", saveExternalComparison);
const closeExternal = sourceButton("Cancel", () => externalComparison.close());
externalComparison.querySelector(".stage-queue-controls").append(applyExternal, closeExternal);
externalComparison.addEventListener("close", () => { externalEdit = null; chooseExternal.focus(); });
externalComparison.addEventListener("cancel", event => { if (applyExternal.disabled) event.preventDefault(); });
comparisonSection.addEventListener("change", () => showExternalSection(Number(comparisonSection.value)));
let externalEdit = null;

externalFile.addEventListener("change", async () => {
  const file = externalFile.files[0];
  externalFile.value = "";
  if (!file || !reviewDocument) return;
  chooseExternal.disabled = true;
  externalStatus.textContent = "Comparing external text…";
  try {
    if (file.size > 750000) throw new Error(guiUiText("Choose a UTF-8 TXT file of up to 750 kB."));
    if (reviewDirty) await saveReviewDraft();
    const active = reviewDocument;
    const raw = await file.arrayBuffer();
    const text = new TextDecoder("utf-8", {fatal: true}).decode(raw);
    const result = await postReview("external-preview", {
      text, result_path: active.result_path, review_path: active.review_path,
      review_sha256: active.review_sha256,
    });
    if (active !== reviewDocument || reviewDirty) throw new Error(guiUiText("The active review changed. Open the comparison again."));
    openExternalComparison(active, result);
    externalStatus.textContent = "";
  } catch (error) {
    externalStatus.textContent = error instanceof TypeError ? "Choose a valid UTF-8 TXT file." : error.message;
  } finally {
    chooseExternal.disabled = false;
  }
});

function showExternalSection(index) {
  if (!externalEdit || !externalEdit.anchors[index]) return;
  comparisonSection.value = String(index);
  comparisonLeft.replaceChildren();
  for (const block of externalEdit.anchors[index].blocks) {
    const label = document.createElement("label");
    const speaker = document.createElement("span");
    speaker.dataset.guiContent = "true";
    speaker.textContent = externalEdit.active.speaker_labels[block.speaker_id] || block.speaker_id;
    const field = document.createElement("textarea");
    field.rows = 3;
    field.value = block.text;
    field.addEventListener("input", () => { block.text = field.value; });
    label.append(speaker, field);
    comparisonLeft.append(label);
  }
}

function openExternalComparison(active, result) {
  const anchors = structuredClone(active.anchors);
  for (const change of result.changes) anchors[change.anchor].blocks[change.block].text = change.after;
  externalEdit = {active, anchors, conflicts: result.conflicts};
  comparisonStatus.textContent = "";
  comparisonNote.textContent = result.conflicts.length
    ? "Some edits could not be placed safely. Inspect the differences and edit the EwP blocks on the left."
    : result.changes.length ? "Review the suggested changes on the left before saving." : "No text differences were detected.";
  comparisonRight.value = result.external;
  comparisonCheck.hidden = !result.conflicts.length;
  comparisonCheck.querySelector("input").checked = false;
  comparisonSection.replaceChildren();
  anchors.forEach((_, index) => {
    const option = document.createElement("option");
    option.value = String(index); option.textContent = String(index + 1);
    comparisonSection.append(option);
  });
  const differences = comparisonDiff.querySelector("ul");
  differences.replaceChildren();
  comparisonDiff.open = result.conflicts.length > 0;
  comparisonDiff.hidden = !result.conflicts.length && !result.changes.length;
  for (const difference of [...result.conflicts, ...result.changes]) {
    const li = document.createElement("li");
    const jump = sourceButton("Show section", () => showExternalSection(difference.anchor));
    const section = document.createElement("span");
    section.textContent = ` ${difference.anchor + 1}`;
    jump.append(section);
    li.append(jump);
    if (difference.reason) {
      const notice = document.createElement("p");
      notice.textContent = difference.reason === "speaker_headers"
        ? "Speaker headings differ. Place the text manually within EwP’s blocks."
        : "Exact placement is unclear. The external text was left for manual review.";
      li.append(notice);
    }
    for (const [tag, value] of [["del", difference.before], ["ins", difference.after]]) {
      if (!value) continue;
      const excerpt = document.createElement(tag);
      excerpt.dataset.guiContent = "true";
      excerpt.textContent = value;
      li.append(excerpt);
    }
    differences.append(li);
  }
  showExternalSection((result.conflicts[0] || result.changes[0])?.anchor || 0);
  externalComparison.showModal();
}

async function saveExternalComparison() {
  if (!externalEdit) return;
  const {active, anchors, conflicts} = externalEdit;
  if (conflicts.length && !comparisonCheck.querySelector("input").checked) {
    comparisonStatus.textContent = "Check the unresolved differences before saving.";
    return;
  }
  if (active !== reviewDocument || reviewDirty) {
    comparisonStatus.textContent = "The active review changed. Open the comparison again.";
    return;
  }
  applyExternal.disabled = closeExternal.disabled = true;
  try {
    const saved = await postReview("external-apply", {
      result_path: active.result_path, review_path: active.review_path,
      review_sha256: active.review_sha256, anchors, confirmed: true,
    });
    if (active !== reviewDocument) throw new Error(guiUiText("The active review changed. Open the comparison again."));
    renderReview(saved);
    persistReview();
    await rememberReviewSession();
    externalComparison.close();
    setReviewStatus("External correction saved to the review draft. Preview and verify it before applying a revision.");
  } catch (error) {
    comparisonStatus.textContent = error.message;
  } finally {
    applyExternal.disabled = closeExternal.disabled = false;
  }
}
