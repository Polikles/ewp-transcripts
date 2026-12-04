# Per-version release checklist template

Review status, 2026-12-03: the report and residual limits are owner-accepted. Final EN/PL v20
reports reflect the maintainer's PL edits. EN/PL privacy policy v2 is also approved. The report/
policy approval prerequisite is COMPLETE. Reports/policy are public; policy effective2026-12-03.
Final0.27.0 attestations and publisher checks are verified; explicit app-publication approval
and the exact-source tag are COMPLETE. Owner manual dispatch and independent public download checks are COMPLETE for0.27.0.
See [actual publication](checkpoints/2026-12-03-first-public-release.md); Pages is deployed and live EN/PL/resource/download-link checks are complete.
Current implementation and actual trial status: [checkpoint](checkpoints/2026-12-03-release-provenance.md).


Copy this template into a dated per-version release record; do not tick this reusable template
as proof of a release. Follow [release policy](RELEASE_POLICY.md) and [version policy](VERSIONING.md).
The build/Windows/attestation workflow enforces artifact gates; this reusable checklist does
not replace those checks or the manual maintainer publication decision.

## Identity and decision

- Version / source commit / workflow run / platform assets:
- Owner scope and publish decision:
- Signing status (early unsigned releases are permitted):
- Required first-release gates: verified attestations; owner-approved general report AND privacy policy.
- Gate evidence/approval references (these requirements cannot be silently waived):

## Before publication

- [ ] Dated component update/advisory/compatibility review recorded for feature work and this
      delivery, including SDK/native/ML/support/bundled tools and any owned runtime. Retained
      isolation cost/security-servicing decisions match [maintenance policy](COMPONENT_MAINTENANCE.md).
- [ ] Unique version, clean reviewed source, matching changelog AND release description.
- [ ] README, EN/PL instructions/offline mirrors and hardware requirements match actual package.
- [ ] Package README.txt is UTF-8 with one complete English block first, then one complete
      Polish block. Review installer/README.txt.in and rendered output: substituted version,
      filenames, version-specific documentation/release links, signing status and known limits.
- [ ] Licenses/notices/dependency and asset attribution match actual package; no project comments
      masquerade as license terms. No unapproved translation/rewrite of original licenses.
- [ ] FIRST RELEASE: owner has approved the general cybersecurity report AND privacy policy;
      approval/version/source references recorded. Later releases review changes against that baseline.
      Private reports are not copied to Git before owner approval. Framework mapping is separate.
- [ ] Record the privacy-policy version, source, public location and actual first-publication/
      later-modification date. Its effective date is independent of the application release;
      do not substitute the approval date. Keep EN/PL and the public policy metadata aligned.
- [ ] Privacy/security description matches changes; open findings and accepted limitations recorded.
- [ ] Relevant static/unit/integration/dependency/security and native lifecycle checks have evidence.
- [ ] Full profile export/import/transfer scenario: available Windows/WSL pair, dictionaries/palettes,
      missing media/paths, idempotent import, credential/consent exclusion, paused queue. Record
      exact tested scope or owner-approved exception; do not label unavailable scope PASS.
- [ ] Actual browser200% zoom: navigation, dialogs, queue, review, LEFT player and focus/scroll.
- [ ] Native/package manifests, committed payload, versions, final sizes and all hashes verified.
- [ ] Actual final distributed bytes have verified attestations; expected repository/workflow/
      commit/digest checked. REL-01 MUST be implemented before first release; no missing pass inferred.
- [ ] Unsigned/signed status, relevant warnings and verification steps are accurate and visible.
- [ ] Bootstrap URLs and embedded hashes prepared for this exact immutable public version.
- [ ] Versioned releases/ metadata links to the actual Release assets; retention/archival follows the accepted design.
- [ ] Owner explicitly approves publication after reviewing the complete candidate/evidence,
      through the owner-only [manual publication workflow](PUBLISHING.md) or an explicitly recorded decision.

## After publication

- [ ] Public version/tag/assets match the approved candidate; no asset was replaced in place.
- [ ] Independent actual downloads match hashes, provenance and manifests.
- [ ] Windows/Ubuntu bootstrap URLs retrieve the intended version and exact payload.
- [ ] Release notes, latest/versioned download links and repo index are correct.
- [ ] Required GitHub Pages site links the latest installer/Releases/privacy/verification once deployed;
      first-site deployment follows first release under the current owner sequence.
- [ ] Required content-free evidence retained independently of7-day CI expiry; previous versions intact.

## Complete renderer initialization regression

- [ ] Execute the complete served app.js in a disposable real browser against exact final bundled
      application files; syntax checks alone do not catch DOM/order failures. Optional tool:
      `tools/check_gui_security_startup.py --url <loopback> --output <scratch> --confirm-disposable-service`.
      Record navigation/version/autorecovery, EN/PL light/dark stages, provider route invalidation/
      persistence, literal hostile labels and JS save-before-close. Synthetic provider replies only.
- [ ] Verify the corresponding actual native Windows startup/close and required real workflow cases;
      model/native probes and Linux browser checks do not substitute for WPF/workstation execution.

## Recorded limits

- Physical AMD/other NVIDIA: unavailable; no tests currently planned. Do not silently add a gate.
- Corpus accuracy: deferred pending suitable annotated material, no scheduled campaign.
- Artist package → integration/test → illustrated documentation; no release-blocking dependency.
- Actual failures, owner-accepted exceptions, remediation owner and follow-up IDs:
