# Release 0.29.9 published and independently verified — 2026-12-07

Status: release and website publication COMPLETE. The handoff below records the earlier sequence; see [live closure](2026-12-07-release-0299-pages-live.md).

## Publication and source identity

The owner ran [publisher 47812979491](https://github.com/Polikles/ewp-transcripts/actions/runs/47812979491),
which completed successfully. [Release 0.29.9](https://github.com/Polikles/ewp-transcripts/releases/tag/v0.29.9)
(ID 472217667) became public at **2026-12-07T11:45:48Z**, with 11 assets and the exact approved
concise English description. Its cumulative changelog covers all work since public 0.28.2.
The current public baseline for future releases is now 0.29.9.

The annotated tag object `9715df35e0c2b9f0a33e9e61475803e183a9d48f` targets attested application
source `59500b3607384145623f7532a543682e780d4a0d`, built in run 47807316169. The publisher
workflow used later metadata source `d772a19456f11b9d80745ddb2778b37fe1e03851`; it did not
rebuild the application, replace assets or move the tag. Owner approval is preserved in
[APPROVAL.md](../../releases/0.29.9/APPROVAL.md).

## Independent verification

- Downloaded all **11 public assets anonymously**, without cookies, Authorization, a token or
  proxy credentials. HTTP 200, sizes and SHA256 values match the reviewed candidate, API and receipt.
- Verified all **nine final-byte attested subjects**, expected repository/workflow/source/run and
  hosted-runner policy with checksum-verified GitHub CLI 2.106.1 and isolated configuration.
- Checked the actual downloaded manifest, checksums and bootstrap scripts. Both referenced platform
  archives were actually downloaded and matched their pinned hashes; scripts were not executed.
- Public Release description matches approved body SHA256
  `765846b8f9d5c30d82a4b5880ed652cd37e56761a85de1dc86094e2839ef0204`.
  Downloaded package README matches the reviewed EN-then-PL file.
- Installer `EwP-Setup-0.29.9.exe`: **142497614 bytes**, SHA256
  `e05456abccb31d1f3c3b219a46fa6374083f73bbdbf75774085f74c99c94e9e2`.

The first local verifier invocation pointed to all 11 public files rather than its exact nine-file
payload directory and refused that directory. A separate directory containing the same nine
unchanged files passed verification. This preparation error did not require a public artifact change.

[Public verification record](../../releases/0.29.9/post-publication-verification.json) and
[original publisher receipt](../../releases/0.29.9/publication-receipt.json) retain the evidence.
The receipt's original pending-download statement describes publisher-time scope; the separate
post-publication record establishes the completed independent checks.
Integrity/provenance checks are not a new inference-quality or network-isolation verdict. Existing
owner/native functional passes and their limits remain in the preparation records. Approved security
report v20, privacy policy v2, effective date and historical artifacts remain unchanged.

## Repository and website handoff

Published index, latest metadata, release catalog and root README now select 0.29.9 with the actual
publication date. The exact original unpublished build index remains unchanged as candidate-index.json;
the CI archive, review ZIP, tag, released files and their checksums remain immutable. Ollama E05 is
complete. Advanced prompts, the described EN/PL workflow diagram and other backlog topics stay later.

The guarded public Pages build passed. Its EN/PL HTML and all 14 assets are byte-identical to the
approved private 0.29.9 preview; the public build's release.json uses actual published metadata.
Source site text, layout, CSS/JS and brand assets are unchanged. Only the approved version, links
and existing installer checksum are substituted. The 18-file output includes .nojekyll; 17 publicly
served resources have retained hashes for the later live comparison. Relevant Pages/release/
publisher/distribution tests: **181 PASS**. README relative links and diff checks pass.
[Paired evidence](2026-12-07-release-0299-published.evidence.json).

The owner must start a **NEW Run workflow on main** at
[Publish project website](https://github.com/Polikles/ewp-transcripts/actions/workflows/pages.yml)
after this metadata push. Do not rerun an older deployment or the already successful publisher.
This update is already approved; no further content decision or application test is required.
Connected tools cannot dispatch a new owner-only workflow. Send its run URL, then compare live
EN/PL, all 17 resources, version/tag/download links and installer checksum before closing the website
update. The live site remains at the previously deployed version until that action.

Polish owner instructions: `/home/linuch/project-ewp/RELEASE-0.29.9-DLA-WLASCICIELA.txt`.
Content-free proof and methods also remain outside Git in
`deliveries/ewp-0.29.9-public-release-verified`; identical candidate bytes remain durably retained.

## Website deployment completed

Owner Pages47815464486 succeeded on source87e9003eec5c56d1308df649101869973a40e814.
Both build/deploy jobs and all17live EN/PL resource/version/tag/download/hash checks PASS.
Anonymous installer HEAD200/142497614B. [Live verification and closure](2026-12-07-release-0299-pages-live.md).
No remaining owner publication action or new Pages run is required for the closing evidence commit.
