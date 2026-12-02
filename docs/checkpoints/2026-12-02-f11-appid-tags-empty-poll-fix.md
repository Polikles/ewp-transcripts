# F11 v3 absent-process failure and v4 polling fix — 2026-12-02

Owner's Windows-schema SelfTest passed. The live v3 trial again compiled/updated/listed the
owned tag policy and confirmed guarded removal, but failed in wait-target before any marker
measurement. F11 remains OPEN; this is a diagnostic script defect, not an AppId failure result.

## Returned evidence and exact reproduction

ZIP795 bytes, SHA256 `706c570e546e19e234a8536f0fd07db577fcd51c6c5681c0c4891a46427584cf`;
CRC/exact trial-result.json + cleanup.json PASS. Private XML1650 bytes, SHA256
`d127637530f75bc466a3b29c5ad5267b8352c44eb41fa9e3858895394cec0df9`.
Extra private run files were supplied; their payloads are not needed/exported for this diagnosis.

Result: FAILED / wait-target / System.Management.Automation.PropertyNotFoundException /
HResult -2146233087. Schema validation, compilation and tool acceptance are true; all three
targetDiscovery booleans are false, roles empty. cleanupMode=OWNED_POLICY_REMOVAL,
cleanupConfirmed=true; cleanup.json confirms ownPolicyStillListed=false/noRebootRequested=true.
The console shows the ready prompt then failure within roughly4 seconds, not the100-second
timeout. No native marker/control/network measurement occurred; no firewall rules changed.

Loading the immutable v3 packet's actual selector and passing no process reproduces the exact
exception class/HResult: PowerShell receives null from an empty parenthesized CIM query and
the strict-mode predicate accesses its Name property. This is the expected interval after
activation while the owner has not yet started EwP, not an invalid installation/user action.
The earlier portable selection tests covered real/wrong/stale/ambiguous rows but missed null.

## v4 correction and broader tests

- Reject null rows before property access. Normalize the live query's result to an array.
- Move the actual target polling snapshot into a shared function, with the live default fixed
  CIM queries. Pure tests pass a deterministic query callback; no Windows process/policy/network
  API is called by these simulations. The elevated helper does not accept a callback from input.
- Exercise absent process, empty/null arrays, process-only startup, delayed browser readiness,
  multiple hosts/browsers, stale browser birth and failed query. Preserve exact root path/fresh
  instance/own SID/ordinary-user checks and ambiguity rejection. Also reject a browser born
  before its supposed host, protecting against stale ParentProcessId reuse.
- On errors export only an allowlisted own-script basename and bounded numeric line, alongside
  existing phase/type/HResult. Never full paths, source lines, messages, stack, PID/SID or tokens.
  Canary test verifies message/path exclusion. Metadata ZIP allowlist/recovery unchanged.

The new tests fail against the frozen v3 selector and pass against v4. Existing installer launch
contract, schema/bounds/ownership/classification/archive tests, C#5 inspector mocks and watchdog
quoting pass locally. Actual Windows marker ABI, scope/inheritance/negative control remain
unqualified; earlier successful normal cleanup does not qualify forced-exit/watchdog/reboot paths.
Repository gate:1344 passed/20 skipped/2 existing warnings, Ruff/format/mypy PASS.
Extracted-kit results are in paired evidence/receipt. No production app change.

## Next / reporting

Owner extracts NEW v4, runs SelfTest, then repeats only the short current-install tag trial.
Close EwP normally first; same-account helper UAC; ordinary desktop EwP ONLY when prompted.
Return only printed metadata ZIP to incoming/f11-appid-tags-v4; retain kit/run until cleanup is
confirmed. [PL instructions](../../tools/security/CZYTAJ-F11-TAGI.txt) include guarded recovery.
No installer/model/readiness/InPrivate/full-offline repeat or extra private-file request.

Same-day [component review](2026-12-02-f11-appid-tags.md) still applies: no library/SDK/runtime/
model update, no new downloaded component. Reused checksum-verified cached official PS7.6.10
for portable tests only. Mandatory each-feature component/advisory/compatibility review and
cost policy remain; dedicated runtime stays fallback. No isolated-network PASS/risk acceptance,
PL/policy/attestations, push/Actions/paid calls. ENv12 and145 frozen advisory rows unchanged.
Next formal comparison must retain these failed trials, causes, coverage gaps, fixes and actual
Windows outcomes instead of treating synthetic SelfTest success as end-to-end qualification.

Final v4 delivery:357480 bytes,13 exact members, sourcea1aee553c952dde0f65af9aee530eb51dab94665.
[Receipt](2026-12-02-f11-appid-tags-v4-delivery.json) records digest/member hashes. Extracted
SelfTest passes UTC/Warsaw; tamper/missing/duplicate/link/oversize/unsupported-OS rejection passes.
Windows v4 actual marker/control results remain pending. Verified public PowerShell archive
remains in /tmp/ewp-security-tooling-cache; extracted temporary tooling is removed after checks.
