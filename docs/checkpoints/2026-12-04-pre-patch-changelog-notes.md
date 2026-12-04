# Pre-patch work notes retained from Unreleased

Historical development/publication notes before consolidation into product changes.

## Unreleased

- Verify the documentation-aligned website deployment: owner run47319742647, all17 public
  resources matching source and the expected installer link. Close the pending site update.

- Review public documentation end to end: separate current user/technical/maintainer guidance
  from archived work notes, reconcile README edits, hardware advice (8+ cores, 32 GB RAM,
  RTX 30xx+ with 12+ GB VRAM), singular Polish author voice and version/link/spacing consistency.
  Correct stale unpublished-beta, dependency-baseline and ASR-routing descriptions; synchronize
  all EN/PL offline guides and add documentation writing rules. Runtime hardware support and
  previously released files are unchanged. Website recommendation copy needs a new Pages deploy.

- Restructure the package README into complete English and Polish blocks, in that order, using
  a UTF-8 template with automatic version substitution. Add standalone version-specific help,
  verification/privacy links and concise hardware/processing guidance. Existing public0.27.0
  files remain unchanged; the next package build will use the revised README.

- Verify WEB-02 publication in owner Pages run47306271732: all17 live files match generated
  bytes and the installer link responds. Record package README EN→PL as the next review task.

- Integrate the maintainer's revised EN/PL website copy and layout, local licensed typography
  and a saved system/light/dark theme. Clarify variable cloud-ASR providers and the unsigned
  installer. Hardware wording is recommendations only; application support is unchanged.
  Local browser checks pass; a new manual Pages deployment is required.

- Prioritize website copy/appearance and release README review. The next package README must
  contain a complete English block followed by a complete Polish block. Record later task
  ordering as a proposal; this planning update changes no published assets or site content.

- Record the successful Pages deployment and independent EN/PL/resource/download-link checks.
  Link the live project site from README; defer copy and appearance review per maintainer feedback.

- Fix Pages deployment handoff after the uploaded artifact was temporarily absent from the
  deployment service listing: separate build/deploy jobs and bind the exact run/attempt-specific
  artifact name. A deploy-only retry reuses the completed upload; no new credentials or app build.

- Prepare the static EN/PL GitHub Pages site, built only from verified public release metadata,
  with installer/manual/hardware/privacy links and known limitations. Owner Settings activation
  and manual site deployment remain pending; no application rebuild.

- Record maintainer approval for public0.27.0 and push/verify its exact attested source tag.
  Prepare the owner workflow instructions; actual Release assets await manual dispatch.

- Reconcile completed report/policy publication, final-artifact attestations and manual publisher
  preparation in the release plan. Keep public app approval/dispatch and anonymous download
  checks pending; record profile saved-work defects as post-release corrections.

- Record the owner Windows profile trial as partial failure: personalization imports correctly,
  but saved-work selection/close and reimport of edited records conflict and can produce duplicate
  names. Reproduce controller failure paths and defer GUI-PROFILE-02/03 after the first release,
  without changing the existing installer or requesting another owner test.

- Prepare a short synthetic profile-transfer smoke test for Windows0.27.0, with backup/restore
  instructions and explicit missing-media/merge semantics. Record native zoom acceptance at an
  unknown percentage. Schedule a zoom indicator/reset and palette-case import correction after
  the first release; the installed application and attested package are unchanged.

- Add an owner-only manual publication workflow. It rechecks the reviewed candidate and an
  owner-approved existing source tag, creates a draft and uploads eleven files, downloads and verifies them before
  publication, and refuses existing releases or mismatched data. No PAT or automatic dispatch.
  This workflow revision does not rebuild or relabel the already attested0.27.0 package.
