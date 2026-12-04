# Documentation-aligned site deployed and verified — 2026-12-04

## Deployment

[Run47319742647](https://github.com/Polikles/ewp-transcripts/actions/runs/47319742647)
completed SUCCESS on main/source100ed44acdbdf1e57679f44a39d5a4f0826c7cb4, attempt1,
actor Polikles, workflow_dispatch. Build144995860539 completed10:51:09Z;
deploy144995951777 completed10:51:24Z. All steps passed. The maintainer confirms deployment worked.

- [English website](https://polikles.github.io/ewp-transcripts/)
- [Polish website](https://polikles.github.io/ewp-transcripts/pl/)

## Independent checks

All17 public resources returned200 and match locally rendered source bytes and SHA-256:
both language routes, stylesheet/theme script, four fonts, three font notices, four SVGs,
asset notice and release metadata. The hidden .nojekyll build marker is excluded from upload.
Matching EN/PL HTML now includes the shared recommendations:8+ CPU cores,32 GB RAM,
NVIDIA RTX30xx or newer with12+ GB VRAM, SSD25GB+ and cloud guidance below12GB. Old RTX20xx
recommendation copy is absent. This is a wording change, not a runtime/preflight support change.

Both languages retain the exact verified0.27.0 installer URL/hash. An anonymous HEAD returns200
and142416718 bytes; it does not repeat the prior full download or cryptographic qualification.
The restricted shell's DNS lookup failed; the same bounded public HTTPS check passed with
network permission and normal TLS verification. No application or provider operation ran.

[Paired evidence](2026-12-04-docs-site-live.evidence.json) records actual resource hashes and
job metadata. Scope is live HTTP/content and installer-link verification, not a fresh browser
visual audit, app/Windows/GPU/offline test or whole-system egress observation. Prior source
documentation checks and finite layout qualification retain their original scope.

## Closure and resume

The site now reflects the [documentation review](2026-12-04-public-documentation-review.md).
WEB-02 provided-copy integration and technical publication are complete. Further design comments
are ordinary follow-up, not a newly invented publication gate. No more Pages action is pending.

App0.27.0 binaries/tag/attestations, security reports and policies remain unchanged. Current source
documentation/help/README applies to the next package; published tags keep their own dated text.
No new app Release, rebuild, workflow dispatch or repeated workstation tests were required here.
The later profile/zoom/installer/research order remains a proposal and is not started by this closure.

Existing Pages/CLI/documentation-navigation checks:11 PASS; diff whitespace check clean. This is
documentation-only bookkeeping; the prior1424-pass gate is retained, not newly rerun or expanded.
