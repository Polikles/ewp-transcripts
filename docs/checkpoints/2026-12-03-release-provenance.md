# REL-01 / REL-02 — release provenance preparation, 2026-12-03

## Authority and current state

The maintainer approved the corrected final report EN/PL v20 and privacy policy EN/PL v2,
then authorized continued work until a decision/action is needed. The earlier restriction on
attestation work before that approval is satisfied. Source push was deferred until the final
report; that report is accepted. Application Release/tag publication still requires a separate
explicit decision on a concrete candidate. No signing service, paid budget or private key is added.

Internal candidate **0.26.10** is distinct from the immutable, owner-tested 0.26.9. Its changes
are CI provenance, release metadata/verification tools and packaging public documents. The GUI,
model revisions, ML/runtime pins and experimental/default-OFF main-browser filter are unchanged.
The initial public application version has not yet been chosen.

## Implementation

- `tools/release_artifacts.py`: eight-file build validation and producer fingerprint; strict
  ZIP/tar/bootstrap/source checks; GitHub-only manifest/explicit subjects; nine cryptographic
  verifier calls with expected repository/workflow/signer/source/ref/hosted-runner policy;
  digest/verified-output checks; unpublished ten-asset index; refuses overwrite and publication.
- Workflow: build fingerprint output → Windows download/version checks → isolated attestation
  job after successful build AND Windows tests. All Actions pinned. OIDC/attestation write only
  in the final trusted main/public-repository job. No `contents: write`, release or tag operation.
- Public policy/report/verification/installation documents are an explicit packaging allowlist.
  Archives/private evidence are excluded. Unit fixture checks that a tracked retired draft is
  excluded and approved documents are included with exact content and bundle hashes.
- EN/PL verification instructions, maintainer procedure, costs, servicing and release storage
  documentation. Metadata stays `unpublished-candidate` until a later approved publication.

## Local checks and live trial

Focused tests initially passed 127 cases. The first full run found two references to this not-yet
written checkpoint plus stale editable-install version metadata after the bump; these are local
preparation defects, not evidence of an application regression. Integration initially hit the
sandbox's prohibition on loopback sockets; rerun outside that restriction is required.
Final local gate: Ruff/format/mypy clean, **1378 PASS /20 skipped /2 pre-existing fork warnings**.
Integration rerun with ordinary loopback permission: **19 PASS /4 deselected**. Editable package
rebuilt through the locked installer, now0.26.10; no application dependency version changed.
Thirty release-tool boundary/policy tests pass within the full gate. No new committed blob reaches
GitHub's100MiB limit. Actual source/run IDs and download verification will be recorded after CI.
**Real issuance/crypto/native qualification PENDING**;
the verifier fixtures exercise control flow and policy, not actual signature validity.

## Dated component and compatibility review

Review date 2026-12-03; scope is build/attestation tooling and shipped-document selection. The
complete shipped set remains inventoried in `installer/toolchain.json`, `uv.lock`, model
manifests and the approved v20 report. No new application runtime library is added. Existing
native/ML components were reviewed during the prior 2026-12-02 filter delivery; this change
does not claim a new full advisory scan or broader GPU/offline qualification.

| Component | In-use / supported update evidence | Decision and compatibility evidence |
| --- | --- | --- |
| GitHub attestation action | New `actions/attest` v4.2.2, full SHA `1e69f48acb82d1966a394da916b4c1698aa569d6`; current v4 and version tag resolved with public `git ls-remote` | Pin exact commit; official action.yml confirms Node24, explicit checksums, local bundle output and registry/storage controls. Actual runner execution pending. |
| Existing checkout/upload/download | Keep existing pinned v7.0.1/v7.0.2/v8.0.2 | No action-family migration; same standard hosted runners. New workflow tests check full-SHA pins, gates and permissions. |
| GitHub CLI / hosted image | Runner-provided; official current manual documents all required flags and JSON schema | Log actual version in CI; unknown/missing features fail closed. Record live version before qualifying; no claim of pinned runner reproducibility. |
| Python / tests | Standard-library tool; synthetic tests use existing PyYAML6.0.3 and pytest9.1.1 | No `uv.lock` dependency change. Isolated CI test env pins those two packages. Python3.12 target retained; local typing/static/full tests required. |
| .NET/WebView2/ML/models/uv | Existing committed pins retained | No native behavior or library adaptation in this batch; existing native model-free CI is rerun. No automatic broad ML upgrade, model download or paid provider test. Review relevant updates again before an actual public package. |

These are scoped source/compatibility decisions, not a claim that upstream packages are safe.
GitHub/Actions/CLI/OIDC/Sigstore are added trust boundaries. Exact primary evidence:

- [Pinned action](https://github.com/actions/attest/blob/1e69f48acb82d1966a394da916b4c1698aa569d6/action.yml)
- [Verification policy, signed fields and local-bundle identity limits](https://cli.github.com/manual/gh_attestation_verify)
- [GitHub-supported attestation permissions](https://docs.github.com/en/actions/how-tos/secure-your-work/use-artifact-attestations/use-artifact-attestations)
- [Hosted-runner environment](https://docs.github.com/en/actions/reference/workflows-and-actions/variables)
- [Billing](https://docs.github.com/en/actions/concepts/billing-and-usage)

## Costs and residual limits

Standard public Ubuntu/Windows runners only, 25/10/15-minute job timeouts, three seven-day
artifacts, unchanged zero paid budgets. New candidate storage duplicates the final payload in
a separately verifiable archive; measure actual bytes/durations from the live run. No LFS,
registry storage, GPU runner, signing subscription or billing setting is enabled. Keep durable
release assets/provenance outside expiring CI storage. Details: [procedure](../ATTESTATION_WORKFLOW.md).

Attestations are not Authenticode, independent code audit, malware/privacy proof or guaranteed
reproducibility. Existing reports retain accepted offline/third-party/F11 limitations. Full
profile-transfer and real browser200% release scenarios remain separate checklist entries;
do not silently mark them PASS or demand unchanged ASR/maintenance trials again.

## Next steps

Finish local gate → commit reviewed source → controlled public-main CI trial → inspect native
and real attestation/verification output → preserve/reverify exact candidate outside CI expiry →
prepare concrete release notes/checklist and remaining decisions. No public application Release,
tag or Pages deployment until its agreed step. Policy public publication/date is independent of
application release and must be recorded when source/docs actually become public.

## Public source/policy event and trial start

Source `0410674` was pushed successfully to the public main branch on2026-12-03. This publishes
accepted final EN/PL report v20, archived history and approved EN/PL policy v2; it is NOT an
application Release/tag. First public policy location is
[EN](https://github.com/Polikles/ewp-transcripts/blob/0410674/docs/security/privacy-policy-EN-v2.txt) /
[PL](https://github.com/Polikles/ewp-transcripts/blob/0410674/docs/security/privacy-policy-PL-v2.txt).
The first effective date is therefore **2026-12-03**. A follow-up administrative header change
records that actual event; substantive approved policy text is unchanged. Earlier delivery ZIPs
remain immutable. The first trial stopped before producing any artifact. Its successor will therefore include
publication-current policy metadata. No previously produced candidate bytes were relabeled.

Controlled standard-public run [47133316451](https://github.com/Polikles/ewp-transcripts/actions/runs/47133316451)
started automatically from that source (run45). Isolated tests:165PASS/1FAIL, missing
`ewp_transcripts.telemetry` import because only the local editable install supplied `src` on
Python's search path. No build, Windows execution or attestation took place. Fix: explicit
workflow `PYTHONPATH=${{ github.workspace }}/src`, plus regression assertion and a `python -S`
source import with site-packages absent (PASS). Repeat the focused model-free test set and
controlled run from the corrected clean source. This does not install ML libraries in CI.

## Trial46 validator correction and CLI advisory check

[Run47133733138](https://github.com/Polikles/ewp-transcripts/actions/runs/47133733138), source
`fc70c49ae270b976f828bbd835a6e6acf40083e2`:166 isolated tests PASS, native build succeeds,
then pre-upload validation stops with Bootstrap version/digest mismatch. The validator wrongly
required BOTH platform digests in each bootstrap. Actual templates correctly contain only their
own platform's URL/digest. Correct the validator to require that exact platform/version URL and
payload hash; the synthetic fixture now renders the REAL committed templates. No package was
uploaded or executed on Windows, no attestation minted, no public artifact replaced.

CLI advisory review2026-12-03 found directly applicable exact-ref and exact-workflow validation
bugs [GHSA-4mq3-hpgx-9cx8](https://github.com/cli/cli/security/advisories/GHSA-4mq3-hpgx-9cx8) and
[GHSA-wjmr-j3rp-mh2g](https://github.com/cli/cli/security/advisories/GHSA-wjmr-j3rp-mh2g), both
fixed in2.102.0. Production verification now checks/reports the actual CLI version and rejects
older or unknown versions. All tests distinguish this mocked version check from real CLI proof.
The current official [CLI2.106.0 release](https://github.com/cli/cli/releases/tag/v2.106.0) fixes
seven additional low-severity issues: terminal-output/API-debug controls, agent-task/codespace/
skill commands and Codespace cookies. This workflow uses none of those commands/debug options,
captures verifier output without printing it, and parses bounded JSON. Runner CLI>=2.102.0 is
retained subject to its actual logged version; recommend current2.106.0 for maintainer/user
verification. This is a scoped reachability decision, not a blanket CLI safety guarantee.
[actions/attest published advisories](https://github.com/actions/attest/security/advisories)
listed none at review; absence does not prove security. Existing pins remain unchanged.

## Trial47 Windows fixture correction and first-public candidate

Run47134449727, source9756d81c82960818bdd0ac2e896101ac51120a73: build170PASS,
actual final payload validation/upload PASS. Original artifact15740046524,267791130B,
SHA256d02ac2d93b475666932c798d0c662e9cd9f60ac87e1ab3b2542abcfbee16f4c9,
was independently downloaded through the GitHub connector and matched its API digest. Windows
payload/source/version checks and WPF wizard self-test PASS. Filesystem tests:5PASS/6SKIP/7FAIL.
The seven synthetic installations declared version1.0.0 (therefore filter-aware) but omitted
`control/EwP.Transcripts.exe`. Production correctly refused unverifiable filter cleanup. One
secondary deferred-wizard assertion follows the same primary failure. No product guard is relaxed.

Correct those fixtures by copying the actual built native host into their control directory
and including its digest in their inventory, so the real maintenance entry point runs before
removal. They refuse to operate if an existing computer filter ledger is present. This qualifies
only never-configured-filter cleanup on a disposable runner; owner's enabled-filter maintenance
passes remain separate. Existing unit regressions retain missing-host refusal and failure before
model/program removal. No real legacy-version rollback/update campaign is introduced.

Prepare0.27.0 as the first-public feature candidate under VERSIONING, with version-current README,
neutral unsigned package wording and EN/PL release notes/checklist. No public Release/tag is made.
Actual0.27.0 hashes/CI/native/crypto checks remain pending its clean source. New version avoids
reusing internal0.26.10 trial identities. Owner0.26.9 behavior/pins/default-OFF filter remain.

An isolated official CLI2.106.0 was downloaded from its GitHub Release and checked against its
published checksum: Linux amd64 tar SHA256
`a476449fa9625413c54a3734eded62e9e480e49f421ff08e7f3b3879c059a033`.
Version executable check PASS. This is maintainer verification tooling in temporary storage,
not a shipped application dependency. No CLI login, PAT read or credential-store action.

## Trial48 native self-test synchronization

Run47136456964, source67fe12b5cdb166070f728195dce729121eb9c6e9: build/static payload/wizard
PASS. Corrected real-host filesystem tests now12PASS/6SKIP. The desktop's first save phase passes
(all rendered checks, close/save, controls); restore phase retains pending media and window/theme
but fails the artificial Wait assertion. The small synthetic evidence archive15739163789,
8352534B/SHA2562812fdf0c1e90f9e8232b7081c75385205578bf71ce6fe66ff2bd33ae4799fd0,
was downloaded and checked before examining the report. It contains synthetic work only.

Test harness race: `poll.Stop()` prevents later timer ticks but does not drain an in-flight
async Poll. That real idle-state reply can clear the test's synthetic waiting state during
CloseApplication's awaits; the backend intentionally has no real running job. Add a bounded
`PauseTestPolling` await before both artificial-busy sequences. Production polling/close logic
and real user jobs are unchanged. Qualify through another actual Windows run, not by weakening
an assertion or raising an arbitrary sleep.

Also restrict the source-test PYTHONPATH to its one build step; the native test must not import
checkout source ahead of its bundled-app .pth. Add a direct packaged __file__ location assertion
and remove inherited PYTHONPATH from the native test host. Current source contents were the
same, but they must not mask future packaging defects. Release notes are now selected by the
actual candidate version, so a later package cannot silently ship this release's notes.

## First complete live provenance qualification — trial49

[Run47137723392](https://github.com/Polikles/ewp-transcripts/actions/runs/47137723392),
source6531c1c913602af76106b5976cf4c69e66a8b2b0: ALL THREE JOBS PASS. Windows real wizard,
18 filesystem cases, six-phase desktop lifecycle test and AMD library-import test PASS. These
remain model-free/synthetic; no AMD GPU inference or complete network-isolation proof is implied.
The attestation job used actual CLI2.106.0, issued
[attestation75853735](https://github.com/Polikles/ewp-transcripts/attestations/75853735), then
successfully verified all nine final subjects with expected workflow/source/ref/hosted policy.
Verified candidate artifact15740652353,267823305B, API/archive SHA256
ede653e6148346db37754ee3871280c6cd597dff35635b1ef291c571cb96e665.
Original package15740386655,267811570B/SHA25639bfb8f9a17c1066698e76f17e6670c68394bd2a643c5a97774795b9505545a1.
Native evidence15739664712,17425404B/SHA256f825ccdae66d7b0bb9e39b31be7e619795c1080c0501c4e2a25aabfd7fc13527.
This qualifies REL-01 implementation, not publication or another build's bytes.

Final packaging review keeps draft release notes in the repository review record rather than
installed files; approved policies/reports and user verification/installation text remain
allowlisted. Publication wording in packaged user text is made valid for candidates and actual
published releases. Regenerate and re-attest the exact final0.27.0 bytes from that new source;
do not reuse trial49's hashes or label it the final delivery. No GUI/runtime/model behavior change.
