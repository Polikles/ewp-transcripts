# Security hardening and internal review — 2026-11-28

Owner reviewed the v1 draft and supplied D1–D9 decisions; archived Markdown/policy TXT in local
commit673dc25. Each report revision gets its own commit. NO PUSH until final report, with final
EN and matching PL versions. Intermediate reports remain in docs/security/archive/. No framework
mapping, attestation/distribution implementation or public release before acceptance of stages1–3.

This batch implements supported default-off dependency telemetry, Settings/CLI and queue/job
checks with content-free repair warnings; bounded no-redirect provider/readiness HTTP including
translation readiness, loopback proxy bypass; literal candidate labels; private atomic owned state
and fewer default recording identifiers. New F10 guards the observed missing-NLTK inference download.

Owner cloud decisions: retain ASR with variable-provider disclosure; require data_collection=deny,
not mandatory ZDR; explicit text-provider choice bound to model. Implement fixed only/order routing,
no fallback, saved choice/provenance, route-bound consent/resume and no transfer without a choice.
Public provider metadata lookup is explicit, unauthenticated and CSRF-guarded. Cost estimates cover
all ASR catalog routes rather than a provider allowlist the endpoint does not enforce.

Current model-free quality gate PASS:1298 passed/20 skips/2 existing fork warnings; Ruff/format/
mypy PASS (125 source files). Real loopback transport regression covers seven paths, without real
keys/audio/paid providers. Separate initial-batch integration18 passed/4 deselected; final all-test
gate reruns integration with the later routing changes. Evidence JSON links exact source hashes.

F08 assessment covers145 unique package/advisory-ID rows from165 original records/143 alias groups,
with function/path-specific relevance, conditional production exposure and honest unknowns. No pins
changed. Actual pyannote checkpoint path uses weights_only=False and Lightning loading. WhisperX3.8.6
requires Torch~=2.8.0/TorchAudio~=2.8.0/TorchVision~=0.23.0 and codec<0.8: a Torch2.10+ fix cannot be
treated as an isolated compatible patch. Propose a separately qualified dependency update, not a
blanket risk acceptance. Native binary advisory coverage remains incomplete.

Windows scenarios/script prepared: ACL metadata, synthetic credential entry and bounded TCP sampling;
no real key retrieval. PowerShell parsing/execution, real GUI/native controls and complete GPU/
network inference remain pending on the owner's workstation. No new EXE/build/CI/paid inference;
public provider metadata/documentation were inspected without a key or text.
Original0.26.2 deliveries/pins/licenses/brand and spendUSD0.0291461230985028369 preserved.

V2 comparison ready at docs/security/archive/2026-11-28-security-privacy-review-EN-v2.md, in a separate
local report commit. NEXT: owner selects dependency-update scope,
then qualify a concrete internal candidate on available Windows/GPU and incorporate results into
subsequent review. Final report/policy approval and push remain pending. Do not turn pending checks
or static advisory exclusions into a universal safety claim. Third-party code remains a boundary.
