# Per-version release checklist

Copy this template into a dated per-version release record; do not tick this reusable template
as proof of a release. Follow [release policy](RELEASE_POLICY.md) and [version policy](VERSIONING.md).
The build/Windows/attestation workflow enforces artifact gates; this reusable checklist does
not replace those checks or the manual maintainer publication decision.

## Identity and decision

- Last PUBLIC release baseline: version / tag / source commit (not the last internal candidate):
- Version / source commit / workflow run / platform assets:
- Owner scope and publish decision:
- Actual signing status and verification mechanism:
- Security/privacy baseline and material changes requiring review:
- Gate evidence/approval references (these requirements cannot be silently waived):

## Before publication

- [ ] Dated component update/advisory/compatibility review recorded for feature work and this
      delivery, including SDK/native/ML/support/bundled tools and any owned runtime. Retained
      isolation cost/security-servicing decisions match [maintenance policy](COMPONENT_MAINTENANCE.md).
- [ ] Unique version, clean reviewed source, matching changelog AND release description.
- [ ] Both public changelog and concise EN Release description cover ALL changes since the
      recorded last PUBLIC release. Review its tag..candidate source range and every intervening
      internal-candidate changelog section; group changes for readability without omitting them.
- [ ] GitHub Release body is concise English: mainly version changes and instructions link;
      no interleaved EN/PL manual. Package README/manuals remain EN then PL.
- [ ] README, EN/PL instructions/offline mirrors and hardware requirements match actual package.
- [ ] Package README.txt is UTF-8 with one complete English block first, then one complete
      Polish block. Review installer/README.txt.in and rendered output: substituted version,
      filenames, version-specific documentation/release links, signing status and known limits.
- [ ] Licenses/notices/dependency and asset attribution match actual package; no project comments
      masquerade as license terms. No unapproved translation/rewrite of original licenses.
- [ ] Compare changed data handling with the published security report and privacy policy.
      Review material changes before publication; keep private draft inputs out of Git.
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
- [ ] Required content-free evidence retained independently of 7-day CI expiry; previous versions intact.

## Complete renderer initialization regression

- [ ] Execute the complete served app.js in a disposable real browser against exact final bundled
      application files; syntax checks alone do not catch DOM/order failures. Optional tool:
      `tools/check_gui_security_startup.py --url <loopback> --output <scratch> --confirm-disposable-service`.
      Record navigation/version/autorecovery, EN/PL light/dark stages, provider route invalidation/
      persistence, literal hostile labels and JS save-before-close. Synthetic provider replies only.
- [ ] Verify the corresponding actual native Windows startup/close and required real workflow cases;
      model/native probes and Linux browser checks do not substitute for WPF/workstation execution.

## Recorded limits for this version

- Unavailable platform/hardware/material and resulting unperformed checks:
- Observed failures, compatibility/migration limits and known issues:
- Accepted exceptions, approval reference and follow-up task IDs:
