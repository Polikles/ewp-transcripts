# Windows profile transfer: saved-work conflicts — 2026-12-03

## Result and owner decision

Owner tested the [0.27.0 profile smoke trial](2026-12-03-profile-transfer-smoke.md).
**PARTIAL FAIL:** imported personalization values matched the fixture after intentionally
changing the previous preferences. General profile operations were reported as working,
but close-time saving and reimport after a saved-work modification failed. Do not mark the
whole profile-transfer requirement complete. No new Windows test or private profile is needed
to capture these findings. Per the agreed test decision, corrections are AFTER first release.
The installed application, candidate artifact, approved security reports and policy remain
unchanged. No rebuild, Actions run, public tag or Release was performed.

## Windows observations

1. After profile import the Saved workspaces selector showed Save as a new workspace.
   Closing failed with the Polish save-work error and `GUI_WORKSPACE_NAME_EXISTS` because
   a record with that name already existed. Selecting the test record and saving allowed close.
2. Reimport of the original profile then failed with
   `GUI_PROFILE_INVALID: Imported workspace conflicts with an existing saved record`.
   The owner also saw a duplicate saved-work entry. Deleting the conflicting test record
   manually allowed import again. The owner additionally reports the conflict importing the
   earlier own-profile backup; that particular private document was not collected/replayed.
3. Owner reproduction: import fixture, select `EwP TEST - brak nagrania`, attempt close,
   then reimport the fixture or earlier profile. This is a saved-work/active-state issue,
   distinct from the known lowercase HEX palette case, and occurs with the canonical fixture.

## Local examination and bounded reproduction

[Evidence](2026-12-03-profile-workspace-conflicts.evidence.json) records an isolated temporary
Linux controller run using the unchanged synthetic fixture. No Windows GUI close was automated.
The actual current implementation reproduces:

- Create a new workspace under the imported name without its identity →
  `GuiWorkspaceNameExists` (API code `GUI_WORKSPACE_NAME_EXISTS`).
- Save into the imported identity → succeeds and changes the saved document (timestamp and,
  in this fixture, stale missing-path cleanup).
- Reimport the original fixture → `Imported workspace conflicts with an existing saved record`.
- Export the modified saved record and import that export → two same-name records with
  distinct IDs. This proves a duplicate-producing path; it does not establish the exact order
  that produced the owner's observed duplicate after the failed import.
- Delete only the synthetic records in isolated test state and reimport the fixture → succeeds.
  This is reproduction evidence, not advice to delete valuable working state.

The importer derives a destination UUID from the serialized incoming workspace, including
its original identity and timestamp, then requires an existing destination to match the
entire imported document. A legitimate subsequent save changes that document, so reimport of
the old snapshot is rejected. Exporting the changed/imported record changes the input used
to derive an identity; importing can create a second same-name record. Direct import writes
bypass `ensure_name_available`, which normal workspace creation uses to prevent ambiguous names.

The UI has two identities: selected destination for explicit Save and active identity/catalog
for autosave/close. `applyUserProfile` calls `refreshWorkspaces()` without preserving selection;
the default becomes Save as new. Selecting another entry can change the name field, while
`saveAutomaticWorkspace` still uses the active identity. Explicit Save uses the selected
identity. This code explains why dropdown choice, name and close-time target can disagree;
the exact owner GUI sequence is recorded as Windows evidence rather than claimed locally run.

The earlier 23 PASS checks and unchanged repeated-import fixture checks remain valid for
unmodified records. They did not cover import → ordinary save/close → reimport or GUI selection
versus active autosave identity. They cannot be treated as evidence that these sequences pass.

## Post-release fixes and acceptance criteria

- **GUI-PROFILE-02:** Keep active save identity/catalog/name and the selector consistent across
  profile import/refresh and close. Selecting a record is not loading it. Import must not
  silently overwrite another workspace or start processing. A normal close after import must
  save current work without a duplicate-name error or manual selector repair.
- **GUI-PROFILE-03:** Reconcile imported identities and subsequent local edits. Repeated import
  before/after save/restart/export must not create ambiguous duplicates. Preserve local edits;
  if snapshots really conflict, provide a controlled resolution instead of partial writes,
  silent replacement or an unexplained generic invalid-profile error. Preflight affected
  records before publishing import mutations; preserve dictionary/palette behavior.
- Keep separate **GUI-PROFILE-01** palette case-normalization correction and **GUI-ZOOM-01**
  percentage/reset work in the post-release list.

Future regression must cover both save-as-new and existing selectors, selected versus loaded
workspace, default/custom catalogs, missing-media cleanup, close/restart, unchanged reimport,
reimport after editing, and backup-profile restore. Retest the original synthetic fixture plus
a synthetic exported modified record. Do not collect the owner's real private profile by default.

Focused verification after the documentation update: **58 PASS** (existing profile tests,
Markdown navigation and publication guards); `git diff --check` clean. Application behavior is
not fixed by these documentation checks. Release-note drafts EN/PL disclose the known profile
bugs; the immutable installer/test packet and approved security reports are unchanged.

## Next

No additional owner tests are requested now. Record preferences PASS and workspace transfer
FAIL/deferred in the release checklist and current plan. General release preparation can
continue under the existing owner decision; public publication still needs separate approval.
