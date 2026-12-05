# GitHub Actions: workflows, permissions and costs

The development VM cannot qualify WPF/WebView2, native Windows paths or process lifetime.
Standard GitHub-hosted Windows runners provide model-free platform checks. They do not prove
physical GPU inference, recognition accuracy or all offline/network behavior. GitHub and
third-party Actions remain external build-service dependencies.

## Build and native validation

The Installer build and Windows startup workflow has four jobs:

| Job | Runner | Scope | Timeout |
| --- | --- | --- | --- |
| windows-ollama-wrapper | windows-latest | PowerShell5.1 SelfTest and ten synthetic wrapper cases, including correction-only success and unchanged-typo failure; no app/model installation | 5 minutes |
| build | ubuntu-latest | Pinned tooling, filesystem tests and versioned bundles/Windows EXE | 25 minutes |
| windows-startup | windows-latest | Exact downloaded payload, WPF wizard/desktop, filesystem/process checks and AMD DLL import without GPU inference | 10 minutes |
| attest | ubuntu-latest | After required checks: final-byte attestations, identity/digest verification and candidate index | 15 minutes |

The wrapper runs before build so a diagnostic-script failure does not waste an EXE build. It adds a small standard Windows job; it installs only the pinned test tool, with no paid service or model inference.

Build/native/wrapper jobs have contents-read only. The final job alone receives id-token-write and
attestations-write. Full commit pins bind Actions; checkout does not persist Git credentials.
Public-repository guards, per-ref concurrency and seven-day artifact retention bound execution.
The workflow does not use GPU/larger runners, Actions cache, custom VM images or model/provider
inference. Temporary uv/NuGet files remain job-local. See [attestation procedure](ATTESTATION_WORKFLOW.md).

## Standalone diagnostic scripts

The **Ollama diagnostic script checks** workflow uses one standard `windows-latest` runner,
with a five-minute timeout and contents-read only. It runs on changes to that workflow,
the correction diagnostic v2/v3 kits or their inventory regression tests. The pinned checkout does
not retain Git credentials. Only the pinned pytest test tool is installed.

Tests run Windows PowerShell 5.1 with synthetic managed inventories, temporary Python
environments and a synthetic helper. They cover Windows/POSIX path separators, invalid
inventories, isolated argument forwarding and the metadata-only archive. Twenty cases include
the v3 wrapper's disabled bytecode writes and unchanged inventory guards. No model, application
installer, network capture, firewall change or public release is produced. No artifact/cache
upload is configured. Real model inference remains a separate workstation test.

## Manual publication and website

[Publish reviewed release](PUBLISHING.md) is owner/main/public-repository/manual only, with an
explicit false-by-default approval. Its 20-minute job receives contents-write/actions-read,
reuses verified bytes and checks server readback before publishing. It does not rebuild or
silently replace assets. Publication receipts are retained for seven days.

[Pages publication](PAGES.md) is a separate owner-only manual workflow. Build/deploy jobs use
5/10-minute timeouts and one-day artifact retention. Build has contents-read/pages-read;
deploy alone has pages-write/id-token-write. It uploads only generated static output and binds
the exact artifact name from the completed build. Source pushes do not publish Pages.

## Billing boundary

GitHub documents standard hosted runner compute as free in public repositories; larger runners
can be billed even there. Private/internal compute follows separate allowances and overage rules.
Artifact/cache storage is accounted separately and has plan-dependent allowances; free compute
is not proof of unlimited storage or a zero account invoice. Review actual usage in account
Billing and recheck terms before changing visibility, runner type, storage or CI services.
These rules were checked against [GitHub Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)
on 2026-12-04; this documentation does not inspect account invoices or change billing settings.

Project policy keeps paid-spend limits at zero. Account budget settings and any stop-usage option
are managed by the repository owner; workflow YAML cannot enforce an account-level budget.
[GitHub budgets](https://docs.github.com/en/billing/how-tos/set-up-budgets) explains those controls.
Review and approve any potentially billable service/runner/storage change before use.

## Retention and changes

Preserve reviewed candidate bytes, provenance and release evidence independently of expiring CI
artifacts. A historical archive inventory is [dated evidence](evidence/2026-11-26-actions-cost-audit.json),
not an account billing audit. Changing retention for new uploads does not erase accrued usage.

Documentation-only commits may use [skip ci] when cloud execution adds no required qualification;
this must not bypass checks needed for changed application/runtime behavior. Changing the repository
to private requires a billing review before enabling workflows there. No new paid allowance or
account-wide credential is part of the current workflow design.
