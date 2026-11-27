# Current status — local security review draft ready, 2026-11-27

Active checkpoint: docs/checkpoints/2026-11-27-security-review-local.md.
The current product remains **0.26.2**, source040e0084fec778f4ee82dbff590b3a38d217fc5b,
native run45970090999 PASS. Delivery: /home/linuch/project-ewp/deliveries/ewp-0.26.2-installers.
Local1261 passed/20 Windows skips, native48 wizard groups/18 filesystem cases/6 desktop cycles,
AMD DLL import,189 visual previews; all6 product hashes and92 previous products verified.
See docs/checkpoints/2026-11-27-nvidia-docs-audit-evidence.json. Owner accepts theme, Snap and size.

This task produced a private local EN review draft and updated status/sequence docs. No app/installer code, pins, binaries, remote settings, CI
permissions, signing services, certificate purchases, attestations or public releases were changed.
No new physical GPU/model/provider tests; spend USD0.0291461230985028369 unchanged.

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

Current result: SEC-01 general English review draft, evidence and an unapproved policy appendix
are ready outside Git in workspace-sibling private-reviews/. Detailed content remains private.
Existing model-free suite rerun:1261 passed/20 skipped/2 warnings; bounded synthetic checks and
non-secret VM/access metadata support the review, without actual recordings/provider/GPU operations.
Owner reviews the report and chooses remediation/risk exceptions next. No acceptance is inferred.
Then implement only agreed fixes and reconcile/approve PRIV-01. Only after acceptance of1–3,
start REL-01/REL-02; later final-source delta review/release checks and explicit publication approval.
The local portable plan and docs/EXECUTION_ORDER.md reflect this sequence. Post-release optional
priorities remain proposals. All six prior policy answers remain settled.

LATEST owner instruction: proceed with stages1–3 SEQUENTIALLY. General security report first,
including dev VM; owner chooses risk acceptance/fixes from findings. No automatic remediation.
Privacy draft remains unapproved until that process. Stages4–5 REL-01/REL-02 WAIT for acceptance
of1–3; prior parallel suggestions are superseded. Current work is local EN review material only,
outside Git. No detailed findings/report/policy content is to be published before owner approval.
