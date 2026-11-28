# Current status — local Windows security candidate0.26.3, 2026-11-28

Active checkpoint: docs/checkpoints/2026-11-28-native-security-test-candidate.md.
Previous evidence: docs/checkpoints/2026-11-28-security-hardening.md.
The current product remains **0.26.2**, source040e0084fec778f4ee82dbff590b3a38d217fc5b,
native run45970090999 PASS. Delivery: /home/linuch/project-ewp/deliveries/ewp-0.26.2-installers.
Local1261 passed/20 Windows skips, native48 wizard groups/18 filesystem cases/6 desktop cycles,
AMD DLL import,189 visual previews; all6 product hashes and92 previous products verified.
See docs/checkpoints/2026-11-27-nvidia-docs-audit-evidence.json. Owner accepts theme, Snap and size.

Source now identifies internal candidate0.26.3; local packaging is in progress. No push or Actions.
The following old1315-test evidence belongs to V3; current candidate verification is in the active checkpoint.
Delivered0.26.2 remains unchanged. Unreleased source updates selected support-library pins while
preserving the ML/model family; this is a candidate, not a newly qualified installer. Full current quality gate:1315 passed/20 skipped/2 existing fork
warnings; Ruff/format/mypy pass (127 source files). Separate integration18 passed/4 deselected.
Actual offline CPU imports and verified private FFmpeg/TorchCodec WAV decoding pass; CUDA is absent. No paid calls, private recordings, GPU qualification, native CI,
attestation/distribution work or push. SpendUSD0.0291461230985028369 unchanged.

## Owner decisions now authoritative

- Early public releases MAY BE UNSIGNED; signing no longer blocks them. Later free OSS signing
  research, potentially SignPath + owner-approved Actions; private procedure/keys outside Git.
- Verified attestations AND owner-approved general report/privacy policy are first-release gates;
  framework mapping follows separately. Formal per-version release checklist remains required.
- General cybersecurity/privacy review FIRST local EN outside Git, then owner review/approval;
  framework applicability/mapping follows. Only approved reports go under docs/security/.
  Include development VM authentication/authorization per channel (PAT/Deploy Keys/SSH/App/MCP),
  capability mapping, secret lifecycle, OS/agent boundaries and compromise risks, without secret values.
- Existing technical privacy requirements/guides are not a complete user-facing privacy policy;
  policy preparation is tracked explicitly, with truthful data flows and owner/contact decisions.
- Quick update AFTER first release. Storage ACCEPTED: Release assets plus releases/ metadata,
  links/checksums, no LFS. Required Pages follows first release.
- MSIX/Store is a separate post-release channel research task, including individual account,
  Store updates/signing, model-free/cloud-first initial app, optional local-model wizard, installed
  CLI and shared EXE/Store tiers; compatible6–8 GB/older NVIDIA experimental, implementation pending.
- Publisher/privacy/security contact approved: Damian Szczęch, szczech.dam+transcripts@gmail.com.
- Remove highlighting, separate reader tests and old5.12–5.14 research/benchmark programs.
  Bound audio repair; separate poor-audio mode plus one-file repaired/composite export. Optional
  sound detection is research with uncertain accuracy, not promised high-accuracy recognition.
- Profile transfer and200% browser zoom become upcoming-release scenarios. Physical AMD/other
  NVIDIA tests unavailable and not planned; corpus accuracy deferrals have no scheduled date.
- Artist integration/test is the dependency only for complete illustrated docs, not release.

Current result: v1 archived as Markdown in separate local commit673dc25, plus policy TXT draft.
Owner authorized sequential F01–F09 hardening and Windows scenarios. Implemented default-off known
telemetry/checks/warnings, bounded no-redirect HTTP and loopback proxy bypass, safe dynamic labels,
private state/minimal identifiers, deny-only cloud policy, explicit model-bound text-provider routing
and the new F10 missing-tokenizer no-download guard. Current tests/evidence in the active checkpoint.

Owner accepts trusted single-user physical-machine scope/per-OS-user credentials; confirms owner-only
project Hyper-V VM/SSH access. For OpenRouter: retain variable-provider ASR with warning, require
only deny (no mandatory ZDR), explicit downstream text-provider choice. Route changes affect exact
consent and resume/provenance; model changes invalidate selections. Owner places assessed ML residuals under the general third-party software/vendor trust boundary;
no separate ML gate. Advisory assessment retains145 initial rows, not165 proven exploits.

V2 intermediate comparison report is ready under docs/security/archive/2026-11-28-security-privacy-review-EN-v2.md
in local commit94c3c0c. Owner then authorized safe defaults and whole-stack compatibility checks.
V3 records selected security-library updates, cache-only local adapters, explicit tokenizer
preparation and automatic/offline synthetic model checks after local installation/maintenance.
NEXT: review V3 and execute the prepared Windows/GPU/egress scenarios on a candidate before
final report/policy acceptance. The stable WhisperX constraint still prevents a Torch-only update. Windows/PowerShell/GUI/native/
real inference/network checks remain pending. Final EN+PL report must retain initial/new findings,
before/after scope/actions/tests and explicit tradeoffs. NO PUSH until final report. Privacy TXT stays
DRAFT; stages4–5 REL-01/REL-02 and framework studies wait for acceptance of1–3.

Owner sequencing2026-11-28 (latest): ML-family residuals are the same assessed third-party
software/vendor trust boundary; no separate ML-risk acceptance gate is requested. Preserve known
findings, hardening and honest limitations. Final report/privacy approval follows Windows tests.
NOW: finish native-component review and build a local Windows test package/instructions/scripts;
owner downloads from this VM, runs tests, returns results. Then fixes and a new EN report; ONLY
AFTER owner accepts that report prepare PL and updated EN/PL policy. Attestations/public release
preparation come afterward. NO PUSH/Actions. Do not produce the next formal report before results.
