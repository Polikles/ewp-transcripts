# F11 AppId v2 return and desktop-target correction — 2026-12-02

Owner's installed-Windows-schema SelfTest is PASS. The returned live trial now passes schema
validation, compilation, CiTool update/list acceptance and guarded owned-policy removal with
confirmed absence. This qualifies that Windows success path, not effective tagging/enforcement.
It failed in wait-target before any marker rows or unrelated control measurement. F11 stays OPEN.

## Evidence and bounds

Returned ZIP730 bytes, SHA256 `753b19a92be22002525e3738c0c83cb2fa08d40d4ee668dfdab4f4113229a6e8`;
CRC/exact two JSON files PASS: trial-result.json and cleanup.json. Private XML1650 bytes,
SHA256 `bb98eecfbbabfd2966760edc00cedcbe2126bf496f6393f1652f44e5a45a30ef`.
DTD-disabled bounded parsing and normalized comparison show the reviewed v2 template, changing
only the per-trial GUID and marker key. Original identity/raw XML stay private.

| Observation | Result / meaning |
|---|---|
| policySchemaValidated / schemaIssues | true / empty; actual installed schema accepts candidate |
| policyCompilationCompleted | true; v1 required-Name defect is corrected on Windows |
| activationAttempted / policyAcceptedByTool | true / true; update succeeded and own GUID was listed, not proof tags applied |
| failure | wait-target, System.Management.Automation.RuntimeException, HResult -2146233087 |
| roles | empty; no target/control marker or class39 read result |
| cleanupMode / cleanupConfirmed | OWNED_POLICY_REMOVAL / true, unlike v1 NOT_ACTIVATED branch |
| cleanup.json | confirmed=true, ownPolicyStillListed=false, noRebootRequested=true |
| networking | no firewall rules; no enforcement or network-silence measurement |

The generic wait-target exception does not distinguish timeout, parent change or later target
checks, and v2 exports no discovery history. It does not show whether/when the owner opened EwP.
Independent source inspection finds a deterministic blocker: v2 expects the running EXE at
versions/<active>/control/EwP.Transcripts.exe. Actual installer native_executable(), generated
launch.ps1 and desktop launch use <InstallRoot>/EwP.Transcripts.exe. Installation copies the
native EXE there; the versioned control copy is retained payload. The native Program uses its
base directory as installation root. A normal desktop launch therefore cannot satisfy v2's
expected exact path. This is a diagnostic-package defect, not unsupported AppId evidence.

## v3 correction and tests

- Share an explicit managed-host resolver: desktop root EXE and separate retained payload.
  Preflight checks both OriginalFilename values/plain paths, and exports neither path. The
  worker still accepts only the exact desktop path, fresh creation time, own SID, ordinary
  privilege and expected direct browser. No name-only/broad discovery fallback.
- Synthetic selection tests reject the retained copy and stale instance, preserve multiple
  candidates as ambiguous and accept the current desktop instance. The checked resolver is
  compared with the actual installer manager.native_executable() result on a synthetic tree;
  AST check ensures the production launcher uses that result. No synthetic EXE is executed.
- Add three discovery booleans and elapsed seconds, fixed timeout/parent-change failure codes,
  and a distinct validate-target-instance phase. No PID/path/SID/command line is added to the
  return ZIP. Metadata limits, policy scope, reserved marker-reader caveat and recovery stay.

Portable SelfTest and eight PowerShell ASTs, unchanged C#5 inspector mocks/schema tests,
watchdog quoting and real installer/diagnostic launch contract pass. Full gate:1344 passed/20 skipped/2 existing warnings, Ruff/format/mypy PASS. Extracted
delivery checks are recorded in paired evidence/receipt. Actual v3 discovery, marker reads,
inheritance/negative control and effective network enforcement still require Windows evidence.
The v2 normal cleanup path passed; forced-exit/watchdog/reboot cleanup is not thereby qualified.

## Next / maintenance

Owner extracts NEW v3 kit and repeats only SelfTest + this short tag trial with the current
installation. Close EwP normally first; same-account helper UAC; start ordinary desktop EwP
ONLY after the ready prompt, no queue or keys. Return only printed metadata ZIP to
incoming/f11-appid-tags-v3. [PL instructions](../../tools/security/CZYTAJ-F11-TAGI.txt) retain
the cleanup confirmation/guarded recovery requirement. No installer/model/InPrivate/readiness/
disconnected-workflow repeat or production app change is needed.

Same-day [component review](2026-12-02-f11-appid-tags.md) remains applicable: no dependency,
SDK, runtime or model change; built-in CIM and current launch code only. Mandatory each-feature
component/advisory/compatibility review and explicit maintenance cost remain, including owned
runtime if later adopted. AppId-first/runtime fallback order unchanged. No F11 risk acceptance,
PL/policy/attestations, push, Actions or paid calls. ENv12 and145 frozen advisory rows unchanged.
Carry v1/v2 limited outcomes, fixes and later observations into the next formal EN comparison.

Final v3 delivery:356284 bytes,13 exact members, sourcea6b4348b72014174d055fa72cbf14a380b504025.
[Receipt](2026-12-02-f11-appid-tags-v3-delivery.json) records digest/member hashes. Extracted
SelfTest passes UTC/Warsaw; tamper/missing/duplicate/link/oversize/unsupported-OS rejection passes.
Windows v3 target/marker/control validation pending. Keep verified public PowerShell7.6.10
archive in /tmp/ewp-security-tooling-cache for this feedback loop to avoid repeated73MB downloads;
extracted temporary tooling is removed. Development cache only, not a shipped dependency/runtime.
