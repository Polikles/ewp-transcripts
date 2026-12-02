# F11 AppId trial v1 compiler failure and v2 correction — 2026-12-02

Owner SelfTest passed, but the live trial failed before policy activation or launching the
measurement windows. This is a diagnostic-package defect, not evidence that AppId tagging is
ineffective. F11 remains OPEN. Earlier deliveries and ENv12/local51f8a21 remain unchanged.

## Returned evidence

ZIP474 bytes, SHA256 `0b689e1b63dd78bfcbdb642acb508b92431c64841465765ce8e19b615b9d20c3`;
CRC passes, exactly trial-result.json, no extra members. Phase prepare-tag-policy,
Microsoft.SecureBoot.UserConfig.CIPolicyException, HResult -2146233088, status FAILED,
roles empty, no policyAcceptedByTool. Source ordering locates that exception at
ConvertFrom-CIPolicy: prior checks succeeded, compilation did not complete, activation code
was not reached. No target/control tag observation occurred. Source ordering does support the earlier success
path: managed-host/preflight, protected directory and same-account elevated-helper/parent checks,
C# inspector load/elevation query and built-in ConfigCI import passed. That is not a class39
marker read, policy deployment/removal or qualification of all UAC/failure/watchdog branches.

Private XML1616 bytes, SHA256
`3a1323e6b73a60cbf7b376418746907dba4a9b18555dc820a4f1f81c46ad81e5`.
It retains the intended AppID Tagging Policy scope but lacks Signer.Name. The public template
sanitizer removed Name alongside optional FriendlyName fields. Microsoft's
[SiPolicy XSD](https://github.com/MicrosoftDocs/WDAC-Toolkit/blob/main/WDAC-Policy-Wizard/app/Resources/policyTemplates/cipolicy.xsd)
declares Signer.Name required. This is a confirmed invalid template; the generic exception alone
does not identify every possible compiler problem. v2 still needs actual Windows validation.

The v1 cleanupConfirmed=true came from the NOT-ACTIVATED branch, not from observed policy removal.
No activation attempt was made, so no v1 trial-policy removal/reinstall is needed for this run.
The ZIP has no cleanup.json, consistent with guarded removal never being called. It does not
qualify deployment, CiTool removal or watchdog behavior. No network rules were changed.

## Correction and tests

- Restore required Signer.Name with the neutral public label `EwP F11 Microsoft WebView2`.
  Keep original GUID/path labels private; publisher certificate and selector are unchanged.
- Require this label in the scope guard; new regression rejects the actual returned defective
  XML. The same guard accepts the returned XML after only the neutral label is restored.
- Validate the whole candidate against the installed Windows cipolicy.xsd before compilation.
  SelfTest also checks that local schema on Windows, without UAC/compilation/activation.
  Microsoft documents its [system schema location](https://learn.microsoft.com/en-us/windows/security/application-security/application-control/app-control-for-business/deployment/audit-appcontrol-policies).
  Both readers disable DTD/external resolution, bound input sizes, and export only numeric
  issue locations/severity, never raw compiler/schema messages, paths or values.
- Separate prepare/schema-validation/compilation/activation phases and report explicit
  activationAttempted, policyCompilationCompleted, policySchemaValidated and cleanupMode.
  NOT_ACTIVATED is now printed separately from confirmed owned-policy removal.
- Independent minimal XSD fixtures check required-attribute rejection, valid acceptance,
  unknown-attribute rejection, private-value exclusion and DTD refusal. They exercise the
  validation engine; they do not substitute for the owner's current Windows schema/compiler.

Portable PowerShell7.6.10/Linux SelfTest, eight ASTs, unchanged C#5 inspector mocks, actual bad
XML regression and instantiated watchdog quoting pass. Repository gate:1344 passed/20 skipped/2 existing warnings, Ruff/format/mypy PASS.
Delivery checks are recorded in the paired evidence/receipt. Actual Windows full-schema check/compilation, tagging, UAC,
control scope, inherited markers and cleanup remain PENDING. No production app/model/installer
change or full model/offline/reinstall test is requested.

## Prior-note erratum

The earlier technical checkpoint incorrectly described AppIDTags as having an empty namespace.
Re-reading the actual original draft, public v1 template and returned Windows XML shows both
AppIDTags and AppIDTag in urn:schemas-microsoft-com:sipolicy in all three serialized files.
The in-memory construction was mistaken for a serialized namespace boundary. This was not a
namespace failure observed on Windows. The old evidence's mixed_namespace_preserved wording is
superseded by this explicit correction; archived formal reports are not rewritten.

## Component review and next step

Same-day [component review](2026-12-02-f11-appid-tags.md) remains applicable: SDK1.0.4370.26,
existing Evergreen158 candidate, built-in Windows ConfigCI/.NET XML APIs; no added dependency or
runtime download. The additional schema and compiler references above were checked2026-12-02.
No new whole-stack CVE audit or update guarantee is claimed;145 frozen advisory rows unchanged.
Mandatory per-feature component/advisory/compatibility review, explicit cost and owned-runtime
159 ACL servicing requirement remain binding. AppId-first, dedicated runtime fallback unchanged.

Owner extracts NEW v2 kit, runs SelfTest, then repeats ONLY this short tag trial using existing
InstallRoot. Launch EwP normally from desktop ONLY after the ready prompt; same-account UAC
helper, ordinary app/control, no queue or keys. Return ONLY metadata ZIP to incoming/f11-appid-tags-v2.
Keep kit/run files until cleanup confirmed. [PL instructions](../../tools/security/CZYTAJ-F11-TAGI.txt)
include guarded recovery. No repeat readiness/InPrivate/model/installer/offline campaign.
No owner risk acceptance, new formal report, PL/policy/attestations, push or Actions inferred.

Carry the failed v1 trial, its limited scope, v2 correction and later Windows outcomes into the
next formal EN comparison; a package fix does not close F11 or prove effective isolation.

Final v2 delivery:355184 bytes,13 exact members, sourcebc1afa73c67b765880241c950aade29c62262f6a.
[Receipt](2026-12-02-f11-appid-tags-v2-delivery.json) records digest and member hashes. Extracted
SelfTest passes UTC/Warsaw; tamper/missing/duplicate/link/oversize/unsupported-OS rejection passes.
Windows installed-schema/compiler and effective marker/filtering behavior remain pending.
