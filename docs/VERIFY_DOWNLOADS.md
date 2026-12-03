# Verify a download

These instructions apply to the release format. Download links work after the corresponding
version is published. An unpublished CI candidate can be checked with its supplied bundle and
independently reviewed source SHA. Initial EXEs are unsigned.
Provenance verification does not remove Windows warnings or establish that software is safe.

Download the installer, `attestation.sigstore.json` and `release-manifest.json` from the SAME
GitHub Release in [Polikles/ewp-transcripts](https://github.com/Polikles/ewp-transcripts/releases).
Obtain the expected version and full 40-character source commit independently from the reviewed
release/tag, rather than trusting a manifest supplied alongside an unknown file. Install a
current [official GitHub CLI](https://cli.github.com/) with `gh attestation verify` support (2.106.0 or newer recommended; minimum2.102.0).

In PowerShell, replace the example values with the actual version/source:

```powershell
$ewpVersion = 'X.Y.Z'
$ewpExpectedSource = '<full source commit from the reviewed release>'
gh attestation verify ".\EwP-Setup-$ewpVersion.exe" --repo Polikles/ewp-transcripts --signer-workflow Polikles/ewp-transcripts/.github/workflows/distribution.yml --signer-digest $ewpExpectedSource --source-digest $ewpExpectedSource --source-ref refs/heads/main --deny-self-hosted-runners --predicate-type https://slsa.dev/provenance/v1 --bundle .\attestation.sigstore.json
if ($LASTEXITCODE -ne 0) { throw 'Provenance verification failed; stop here' }
```

Run the same command with `release-manifest.json` in place of the EXE, and for any bootstrap/ZIP
you intend to use. Check the manifest version/source and matching file hash. To additionally
check the repository currently owning the name, repeat without `--bundle` using GitHub's online
lookup. Local bundle verification checks the identity at issuance and cannot detect later renames.
Verification may need trusted-root downloads or API authentication; it is not guaranteed offline.
Never paste API/HF keys into these commands and do not disable system security to run the EXE.

For the complete downloaded candidate layout and a reviewed source checkout, Python 3.12 plus
GitHub CLI can verify all nine subjects and write a NEW evidence file:

```powershell
python tools/release_artifacts.py verify --directory .\candidate\payload --bundle .\candidate\provenance\attestation.sigstore.json --version $ewpVersion --source $ewpExpectedSource --output .\verified-now.json
if ($LASTEXITCODE -ne 0) { throw 'Candidate verification failed; stop here' }
```

Do not treat a downloaded `verification.json`, a checksum match alone or JSON parsing as signature
verification. A successful check ties those exact bytes to the declared workflow/source identity;
it does not independently audit the code or dependencies. Keep the bundle with archived downloads.
See [maintainer procedure and boundaries](https://github.com/Polikles/ewp-transcripts/blob/main/docs/ATTESTATION_WORKFLOW.md) and
[GitHub CLI verification documentation](https://cli.github.com/manual/gh_attestation_verify).
