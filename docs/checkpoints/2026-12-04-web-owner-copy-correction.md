# Maintainer-supplied website copy correction — 2026-12-04

Status: authorized EN/PL source correction prepared; new Pages execution/live verification pending.

The maintainer replaces the website backup section with supplied Polish wording and asks for
the corresponding English wording. Remove the unsigned-installer sentence from the download
verification paragraph in both languages. These are explicit edits to website copy; they do not
change the binary's actual signing status, released files, privacy policy or version metadata.

Polish approved heading: **Zawsze rób kopie zapasowe**.

> Przed aktualizacją zawsze rób kopie nagrań, wyników i zapisanej pracy. Eksport profilu programu nie zawiera nagrań, wyników ani zapisanych kluczy API.
>
> Ze względu na różnice w zapisywanym formacie pracy nie zalecam przywracania wcześniejszych wersji niż 0.27.2.

English counterpart: **Always keep backups**.

> Always back up your recordings, results and saved work before updating. An exported app profile does not include recordings, results or saved API keys.
>
> Because of differences in the saved-work format, I do not recommend reverting to versions earlier than 0.27.2.

No additional website wording, layout, resources, links, version or checksum changes are part
of this correction. The internal format-number explanation is removed. Prior deployment and
evidence remain historical records, not rewritten as if these new words were already live.

## Permanent content rule

AGENTS.md (top and permanent scope rules), WORK_POLICY.md, docs/PAGES.md and release policy
now prohibit website content changes without the maintainer's prior knowledge and explicit
approval. The only automatic exceptions are displayed version number and links to new releases.
Translations, headings, warnings, technical explanations, layout and other values are not
implicitly authorized by a release or a download-link update. Public copy must stand alone
without implementation notes or private development context. The current edit is already
authorized by the supplied instruction; do not request another approval for it.

## Verification and handoff

Use the existing Pages/navigation suites and a disposable static build. Compare extracted
Polish text to the supplied wording and English to its counterpart; assert removed sentences
and format-number explanation are absent. Review the diff for exactly the requested copy slots.
Keep the published0.27.2 assets/index/latest untouched; no app rebuild/native/GPU campaign or
new dependencies/Actions. This is copy/governance work, not new component qualification.
Final result: static build and exact extracted EN/PL text PASS; existing Pages/navigation9PASS.
Only the two HTML output hashes differ; the other15 resources/version/download/checksum remain
unchanged. The first navigation run referenced the not-yet-generated evidence file; after its
creation all9 checks pass. No functional application failure or new test campaign.
Machine results and output resource hashes: [evidence](2026-12-04-web-owner-copy-correction.evidence.json).

After the source push, owner starts a NEW Publish project website workflow on main. Existing
tools cannot dispatch that owner-only workflow. Send its URL; then compare the live EN/PL text
and all output bytes, preserving current0.27.2 download identity. The previous live site remains
until this deployment; do not claim the source edit is already published.

## Deployment completed

The maintainer confirms the correction works. Discovered Pages run47361144771 on the exact
source4c84400a9a2e6eb41fd4609a3ed646a2dc837d78 completed SUCCESS. All17 live public resources
match the approved preview bytes/hashes. Thus the exact supplied PL copy, matching EN,
removed sentences and unchanged0.27.2 version/download/checksum are verified live.
[Live evidence](2026-12-04-web-owner-copy-live.evidence.json). Copy correction COMPLETE;
no owner action remains. Permanent content-approval rule remains in force. Next proposed
product item is GUI-ZOOM-01, not another website rewrite. No new app feature/build/test added.
