# Installer self-test model-cache failure — 2026-12-01

Active follow-up to 2026-11-29-windows-security-feedback.md. Raw incoming results stay private in
incoming/windows-0.26.4. No owner media/credentials/cache contents are needed or inspected.

Returned0.26.4 JSON: InvalidDataException, `Self-test failed: HF gate initially closed`;
installer exit2, wrapper FAIL. Packet digests and actual Windows PowerShell5.1 parsing PASS.
The earlier `host result permits next` assertion was passed; this failure occurs on the models
page. It is not an installation/update transaction: SetupOnly calls the wizard self-test only.

Code explanation: SelfTest expected a missing gated model/token requirement but left
ModelMissingBytes pointing to ModelEntry.MissingBytes(), which checks the owner's real snapshot
files. Complete cached pyannote correctly makes DownloadModels exclude it, NeedsHf false and
Next available without a token. That valid production behavior contradicted the synthetic test's
missing-model assumption. The same issue could affect later optional-model assertions when cached.
The uploaded report does not include a model-file inventory; cache applicability is established
from the assertion, source logic and owner's previously successful complete pinned-model check.

Correction (Unreleased test source only): set missing bytes to model.Bytes before resetting the
initial test operation; explicitly test cached/no-token then missing/required-token; restore the
prior synthetic probe after model-maintenance cached/reinstall checks. No change to production
model selection, HF validation, runtime/dependencies, model pins or existing0.26.4 binary bytes.
Do not overwrite or rebuild0.26.4 just to change a self-test. A next requested native build must
qualify the corrected fixture on Windows; local Python tests are not a WPF execution claim.

Owner guidance: this specifically reviewed failure is a test-fixture error, not evidence that a
fresh installation is required. Continue the existing0.26.4 Update flow, retain installation/models,
then check GUI/sidebar/version/save-close and complete remaining Windows real-speech/offline/
network scenarios if the GUI works. No blanket bypass for other failures is authorized. A fresh
install can reuse the same external HF cache and would not reliably fix this fixture assumption.

No new report version, policy/PL translation, push/Actions/attestations/public release. V1–V4 and
all previous deliveries remain immutable. Final EN approval remains pending Windows results.

## Additional check outcome

The full local gate initially reported1322 passes and2 failures: the previous delivery's last
documentation update had appended retention text to EN/PL docs without mirroring packaged help.
These two help resources are now synchronized byte-for-byte; this is unrelated to the native
HF-gate assertion and does not change installed model/credential/GUI behavior. The prior final
gate had preceded that last docs edit; retain this limitation in the next report rather than
rewriting archived V4. No0.26.4 artifact has been altered. Corrected WPF self-test execution is
still pending a future native build/test; passing Python checks are not a substitute.

Final local gate:1324 PASS,20 skips,2 existing fork warnings; Ruff/format/mypy127 files PASS.
No actual corrected WPF execution/build. Uploaded packet bytes still match SHA256
5ef96639e9fc655e1587c203bf9257524b81a94c24b24f80c36f80bce66363ed.
Content-free evidence in the matching checkpoint JSON; full logs private outside Git.
