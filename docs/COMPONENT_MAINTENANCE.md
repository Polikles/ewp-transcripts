# Component updates and maintenance cost

This maintainer process covers functional development and versioned deliveries. It does not
perform dependency checks during the installed application's local processing queue.

## Required review during feature work

At the start of each functional work batch and before its versioned delivery, review relevant
component releases/security advisories and reconcile the inventory of the complete shipped set.
Record the review date, in-use/pinned version, available supported updates, applicability,
decision and evidence in the task checkpoint. Pure wording/bookkeeping changes do not trigger
a full dependency campaign. A credible security notice can require review outside feature work.

Cover Python/support and coordinated ML libraries, native .NET host/toolchain, WebView2 SDK
and runtime, FFmpeg and bundled native redistributables. Keep model revisions and asset/licence
identities explicit. Stable ML-family compatibility constraints stay binding; do not blindly
upgrade one member or assume newest equals compatible/safe. Check the installed Evergreen
version when it matters; its vendor-managed servicing is separate from application dependencies.

For optional separately installed text servers such as Ollama, record the reviewed API/server
version and relevant advisories without treating them as bundled dependencies. The user services
that server and its models independently. Recheck adapter compatibility and local-only controls
when its API changes; document vendor logs, network behavior and model-management boundaries.
Do not silently install, update, pull models or substitute a cloud provider.

For each candidate: assess the reachable advisory/behavior change, compatibility of the set,
privacy controls and required workflow. Apply authorized compatible updates with the relevant
checks; record a justified deferral and recheck condition for incompatible/unsupported options.
Bring material workflow/security/maintenance tradeoffs to the maintainer rather than silently accepting
them. No new broad model/hardware/benchmark campaign or paid provider test follows automatically.
No claim of recent advisory coverage is allowed without dated sources/actual checks.

## If EwP ships its own browser runtime

A complete Fixed Version copy is NOT automatically updated by Evergreen. A successful isolation
experiment does not settle servicing. Before adoption document official source/signature/digest
verification, supported version, patch owner, update delivery, compatibility tests, narrow-rule
path refresh, rollback/cleanup and handling of urgent vulnerabilities between feature releases.
Do not freeze it silently, disable the shared Evergreen updater or modify other apps' runtimes.
Checking this copy for updates is REQUIRED during EACH feature batch and release preparation;
urgent patch review must not wait indefinitely for the next feature. A later automatic updater
would need its own approved design and user-facing online/offline behavior; none exists yet.
Microsoft explains the [Fixed Version servicing tradeoff](https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/evergreen-vs-fixed-version). Dated review2026-12-02 also notes
[159 preview's ACL requirement](https://learn.microsoft.com/en-us/microsoft-edge/webview2/release-notes/runtime/159)
for unpackaged app-managed Fixed Version runtimes. If that fallback is adopted, installation,
runtime updates and repair must preserve required ACLs and qualify sandbox compatibility.
This requirement is recorded before adoption; no separate runtime is shipped by the tag trial.

## Cost must be explicit if a mitigation is retained

| Cost | AppId / finer-filtering route | Dedicated-runtime fallback |
|---|---|---|
| Package/disk/download | Small scripts/policy metadata for this readiness stage; final integration overhead not measured | Complete runtime files exceed250 MB per Microsoft; compressed installer/download delta must be measured, not equated with that figure |
| Windows operations | Capability differences, parent/child scope, elevation, policy lifecycle, possible activation/restart and owned rollback | Scoped executable rules, installation/update/repair/removal and version/path transitions |
| Engineering | Prove effective tags/denial before browser traffic and no impact on other WebViews/cloud/storage | Same network/workflow proof plus independent runtime verification and servicing |
| Continuing security | Recheck OS/runtime behavior and selector compatibility after component changes | Maintain runtime security patches in addition to those OS/selector checks |
| Regression | Local API/audio/seek, persistence, closing, allowed Python cloud transport and unrelated app control | Same, including runtime patch/rollback behavior |

These are cost categories, not an assertion that AppId is proven cheaper overall or that either
route works. No invented hourly/dollar estimate or accepted production tradeoff. If successful,
record actual size/download/running requirements, maintenance burden and maintainer decision in the
technical design/report and release notes where relevant. Preserve their failure/limitation
history; cost comparisons can be revisited alongside other isolation options.

Runtime-size reference: [official distribution guidance](https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/distribution).

## Review record

Use the active checkpoint/evidence, with fields: date; component/version in use; authoritative
upstream release/advisory/source/date; reachable effect; compatibility checks; update or justified
deferral; residual/cost/maintainer decision if needed; next trigger. Before publication verify that
inventory/licences/notices/README/help reflect actual final package, per the release checklist.
This policy does not claim that every third-party component is safe or independently audited.
