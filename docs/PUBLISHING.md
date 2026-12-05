# Owner-controlled publication

The build/Windows/attestation workflow prepares and verifies a candidate. The separate
`.github/workflows/release.yml` workflow publishes already built bytes; it never rebuilds them.
Only a manual dispatch from the repository owner on public `Polikles/ewp-transcripts` main,
including an explicit **approve_publication=true**, can enter its publication job. The default
is false. Pushes, pull requests, schedules, tags and dispatch by other actors cannot start it.
Reruns also require the triggering actor to be the owner. Concurrency never cancels a publication
already in progress. This explicit action is the maintainer's release decision under the policy.

The publisher uses a repository-scoped ephemeral workflow token. SSH source/tag access is a
separate mechanism; an SSH Deploy Key is not an API token.

## Review and trigger

Use a fresh reviewed candidate. The publisher refuses a version whose index is already marked
published or whose Release/draft already exists. Never republish or overwrite an earlier version.
Website deployment is separate: [Pages](PAGES.md).

1. Review releases/<version>/CHECKLIST.md, candidate/source/verification results, actual signing
   status and known limits. RELEASE_BODY.md is the proposed public description: concise English
   changelog and instructions link, with only essential caveats. Full manuals are linked.
   Signing status is verified in the candidate index, manifest and package README; the
   Release description does not need to repeat a particular signing-status keyword.
2. Obtain publication approval and push the exact source tag v<version> before the manual job.
   Tag the attested application source, not a later tooling/publication commit. Never force-move it.
3. As the repository owner, open [Publish reviewed release](https://github.com/Polikles/ewp-transcripts/actions/workflows/release.yml).
4. Choose Run workflow on main, enter the exact reviewed version and check approve_publication.
   The checked-in default is not permission to republish that version.
5. Run the workflow to authorize public publication of the exact reviewed assets.
6. Retain the receipt and independently check anonymous downloads, bootstrap URLs and metadata.
   An authenticated draft download does not substitute for the final public check. Update Pages.

Keep exact candidate/provenance copies beyond temporary CI retention. If staging expires before
publication, arrange reviewed restaging of those same bytes, rather than rebuilding under an
already assigned version.

## Enforced sequence

`tools/publish_release.py resolve` validates the reviewed, unpublished version index and emits
only a numeric run ID for artifact download. `check` is read-only and can qualify the actual
download without authorization to publish. The mutating command additionally requires `--approve`
and the exact owner/manual/hosted/main workflow context. GitHub CLI **2.106.0+** is required here:
this route also uses API/release commands covered by newer CLI security fixes.

Before any remote write it verifies all nine signatures, all ten reviewed asset identities,
the signed run/attempt, the downloaded index and release checksums, and independently checks the
original successful main run through GitHub. It refuses an existing Release OR draft for that
version and a missing tag or a tag pointing to another commit. It never uses `--clobber`, deletes a release/tag,
replaces old assets, changes a tag forcibly or guesses a fallback source.

After those checks, it creates a **draft** Release using the existing verified source tag and
uploads eleven files: the nine attested files, Sigstore bundle and `RELEASE_SHA256SUMS.txt`.
It checks the uploaded names/sizes/states, downloads every server asset into a fresh directory,
compares hashes and cryptographically verifies the downloaded nine subjects again. Only then
does it switch the draft to public and record tag/source/owner/run/publication time and hashes.
Unsuccessful checks before that switch leave a draft/tag for inspection. No automatic cleanup
or blind retry follows a failure.

After the final API switch, publication may already have happened even if a subsequent response,
receipt write or artifact upload fails. **Inspect the actual Release/tag before retrying.** The
workflow refuses an existing release rather than repairing or overwriting it automatically.
Local/read-only verification does not itself publish a release; inspect actual remote state after the manual operation.

## Permissions, cost and trust

Only this explicitly dispatched job gets `contents: write` and `actions: read`. It has no OIDC,
attestation-write, account-wide PAT, developer certificate or persistent Git credentials. Its
ephemeral GitHub token is repository-scoped and is not placed in manifests, command arguments or
the receipt. Referenced Actions are pinned. The job uses a standard public Ubuntu runner,
20-minute timeout and 7-day receipt retention; paid budgets stay zero. It uploads/downloads the
existing distribution, with no ML inference, models, new signing service or paid provider call.
Keep the final assets/provenance independently of temporary CI retention.

The guard prevents routine accidental/nonowner execution. It does **not** protect against an
attacker who can change trusted main/workflows or compromise the maintainer account/VM. Source
write access and GitHub/Actions/CLI are trust boundaries; workflow-controlled checks are not an
independent audit. An attestation remains digest/build identity evidence, not Authenticode or a
malware/privacy guarantee. Account-level repository permissions and mutable Release settings are
not independently qualified here. The workflow's no-overwrite rule is not a claim that every
GitHub administrator is technically unable to change public assets.

Official interfaces checked2026-12-03:

- [GitHub CLI release creation](https://cli.github.com/manual/gh_release_create)
- [Release download/output behavior](https://cli.github.com/manual/gh_release_download)
- [Release draft/public state](https://cli.github.com/manual/gh_release_edit)
- [Verification policy](https://cli.github.com/manual/gh_attestation_verify)
- [CLI2.106.0 security fixes](https://github.com/cli/cli/releases/tag/v2.106.0)

## GitHub workflow-permission constraint

The official [Release API](https://docs.github.com/en/rest/releases/releases#create-a-release)
requires Workflows-write when an explicit target has different workflow files relative to the
default branch. `GITHUB_TOKEN` cannot be granted that permission. The [update endpoint](https://docs.github.com/en/rest/releases/releases#update-a-release)
has the same constraint. The attested app source can predate a publisher workflow change; do not silently tag a newer
main commit or broaden credentials to bypass that source binding.

Therefore tag creation is an owner-approved SSH step BEFORE the manual job. The publisher checks
that tag's exact commit, leaves the Release API's unused `target_commitish` at its default, and
checks the tag again before/after publication. Per the documented API contract, an existing tag
determines release source; the unused default does not move it. Missing/wrong tags stop before any
Release write. This permission/interface review was performed2026-12-03; a synthetic regression
checks the missing-tag failure and no explicit target override. No PAT/workflow-write privilege
or unqualified live mutation is claimed. Post-publication Pages must be dispatched/updated
separately: [GITHUB_TOKEN events](https://docs.github.com/en/actions/concepts/security/github_token)
generally do not start a recursive workflow run.
