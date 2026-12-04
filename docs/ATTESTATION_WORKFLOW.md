# Build provenance and release preparation

The build workflow creates final-byte attestations and verifies their expected source/workflow
identity. A parsed JSON bundle or local unit test is not cryptographic verification. Use
[the download guide](VERIFY_DOWNLOADS.md) for user-facing verification.

## Jobs and authority

`.github/workflows/distribution.yml` uses standard GitHub-hosted Ubuntu and Windows runners
in the public repository. Build and native tests have only `contents: read`. Only the final
`attest` job receives `id-token: write` and `attestations: write`, after BOTH predecessors
succeed. Actions are pinned to full commits. Checkout does not persist Git credentials.
Attestation is restricted to `Polikles/ewp-transcripts`, `refs/heads/main`, and trusted push
or manual workflow events. Pull requests/forks cannot use this route to mint accepted releases.

The job uses GitHub's short-lived OIDC identity and ephemeral workflow token; it needs no PAT,
developer certificate, signing key or new repository secret. Provenance is public. Do not put
recordings, transcripts, private logs, credentials or private review evidence in its inputs.

The distribution workflow has no `contents: write`, publication command, tag creation or release trigger.
A push can publish source/documents and run CI; it does not publish an application Release.
The maintainer must separately approve the concrete version, notes, checks and final bytes.
A protected environment with mandatory other-person approval is not assumed to work for a
solo maintainer. The publication gate is the explicit owner dispatch described in
[owner-controlled publication](PUBLISHING.md). Its separate manual job receives repository-scoped
write permission only after that guard; ordinary pushes do not publish.

## Exact files and validation

The build produces eight files: Windows/Ubuntu ZIPs, Ubuntu tar.gz, Windows EXE, Windows/Ubuntu
bootstrap scripts, `SHA256SUMS.txt` and `README.txt`. Before upload, the validator checks the
exact member set, hashes, version, clean source SHA, ZIP manifests/content, safe archive names
and regular files, tar/embedded ZIP correspondence and bootstrap digests. It never executes
downloaded payloads. Bounded archive reads do not extract files.

The producer exports a SHA256 fingerprint of the canonical map of all eight filenames/hashes
as a job output. Windows and attestation jobs independently compare downloads against it;
rewriting a downloaded checksum file together with the payload does not satisfy this check.
Windows checks the EXE file version and runs the existing model-free native tests. Native tests
do not establish GPU/model correctness or privacy/network isolation.

After those tests, `tools/release_artifacts.py prepare` checks the real GitHub context,
checkout SHA and version, and creates `release-manifest.json` with source/ref/run identity,
original payload fingerprint and eight hashes. Nine explicit checksum subjects go to pinned
`actions/attest` v4.2.2. Automatic artifact discovery, registry push and storage records are
disabled. The resulting local Sigstore JSON bundle is preserved as `attestation.sigstore.json`.

`index` invokes `gh attestation verify` on EACH of the nine files, enforcing repository,
workflow, signer/source SHA, main ref, SLSA provenance type and GitHub-hosted execution. It also
checks the verified subject digest and rehashes inputs/bundle before completing. Missing flags,
errors, mismatches or empty/unrecognized verification output stop the job. Inspecting JSON,
hashes or a previous PASS report alone never substitutes for cryptographic verification.

## Candidate layout and durable assets

The seven-day `verified-release-candidate` CI artifact has this layout:

```text
payload/                       eight original files + release-manifest.json
provenance/attestation.sigstore.json
index/<version>/release.json    status: unpublished-candidate; publication_approved: false
index/<version>/RELEASE_SHA256SUMS.txt
index/<version>/verification.json
```

The index has ten asset entries: the nine attested files plus their Sigstore bundle. Its URLs
describe the FUTURE `v<version>` Release and may not resolve before publication. The bundle
cannot attest itself; its hash is recorded separately. `RELEASE_SHA256SUMS.txt` covers ten
assets, while the original attested `SHA256SUMS.txt` retains its six build-output entries.
No EXE, archive or private input is committed as a Git blob.

Before a public release, retain the exact ten assets and both index reports outside temporary
CI storage, and publish the bundle/checksums with the matching Release assets. Record reviewed
release notes and the completed checklist under `releases/<version>/`. Do not overwrite an
existing version. Keep at least 2–3 versions downloadable; arrange older archival separately.
Checksums/JSON metadata are not independently signed merely because they contain signed hashes.

## Qualification and final publication sequence

1. Review exact clean source/version, notes, licenses/notices and packaged policy. Run quality,
   integration and relevant native checks; retain accepted security limits and prior UI tests.
2. Push reviewed source to main and inspect the complete build → Windows → attest run. Record
   run URL, source, versions, original fingerprint, bundle hash and verification results. No
   automatic release follows. Do not label local verifier mocks as live qualification.
3. Download the candidate into a fresh directory; verify it again with independent expected
   source and trusted GitHub CLI. Preserve the results before CI retention expires.
4. Prepare the versioned release record/notes and actual package inventory, with unsigned status,
   hardware/cloud recommendations and known limits. Obtain the maintainer's release decision.
5. Only after that decision, tag the exact attested source and publish the unchanged ten assets,
   release checksums and notes through GitHub Releases. Add the approved index/notes in Git;
   distinguish published status from the original immutable candidate record.
6. Independently download public assets, verify all hashes/provenance and both bootstrap URLs.
   Record the actual policy publication date independently. Deploy Pages after first release.

For user verification see [EN](VERIFY_DOWNLOADS.md) and [PL](VERIFY_DOWNLOADS_PL.md).

## Costs, servicing and limits

Only standard public-repository runners are allowed here; owner budgets stay at zero. No larger
runner, private-repository execution, paid signing service, registry storage or LFS is enabled.
Seven-day artifact retention reduces temporary storage, but is not a permanent archive. Check
current GitHub billing before changing repository visibility, runner/storage type or retention.
Build/native timeouts are 25/10 minutes; the extra attestation job is bounded to 15 minutes.
Record actual duration and bytes from the real run rather than inventing a cost estimate.

The pinned attestation action is Node24-based. Review action/CLI/runner security and compatibility
updates during feature/release work under [component maintenance](COMPONENT_MAINTENANCE.md).
The GitHub-hosted runner supplies Python and GitHub CLI; the CLI version is logged and required
features must pass the actual trial. The verifier rejects versions before 2.102.0 because of
known exact-workflow/ref policy bugs; current2.106.0 is recommended. See the checkpoint for
reachability of the newer CLI advisories. It is not a pinned, independently reproducible VM image.
Changing actions/verifier/source requires a fresh attested candidate and focused regression.
The unchanged .NET/WebView2/ML/model pins are not upgraded merely to add provenance.

Attestations establish identity/digest, not Authenticode, safety of dependencies, independent
audit, absence of malware or full build reproducibility. A compromised trusted workflow/source
can still produce an attested malicious artifact. GitHub/OIDC/Sigstore and upstream Actions/CLI
are trust boundaries. Public-repository attestations/transparency metadata must be treated as
public and durable. Local `--bundle` verification cannot detect a later repository-name takeover;
online GitHub lookup adds a check against the repository currently using that name. Offline
verification may require independently acquired trusted roots. No unconditional offline claim.

Primary sources checked 2026-12-03:

- [GitHub attestation permissions and use](https://docs.github.com/en/actions/how-tos/secure-your-work/use-artifact-attestations/use-artifact-attestations)
- [Pinned action inputs and Node24 runtime](https://github.com/actions/attest/blob/1e69f48acb82d1966a394da916b4c1698aa569d6/action.yml)
- [GitHub CLI identity checks and trust limits](https://cli.github.com/manual/gh_attestation_verify)
- [Runner environment variables](https://docs.github.com/en/actions/reference/workflows-and-actions/variables)
- [GitHub Actions billing](https://docs.github.com/en/actions/concepts/billing-and-usage)
