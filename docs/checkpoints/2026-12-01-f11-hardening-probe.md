# F11 supported-hardening study / standalone probe — 2026-12-01

Owner explicitly chooses investigating reduction of the observed native identity requests
without losing or restricting EwP functionality. Supersedes the pending owner choice in
[private ETL review](2026-12-01-f11-etl-review.md). Existing native evidence and EN v11 remain
immutable. This work does not imply acceptance of the residual or approval of the final report.

## Findings and selected bounded experiment

See [source/API study](../security/F11_HARDENING.md). OS-account SSO is documented default-false,
not a guarantee that native identity calls stop. App page/resource controls cannot intercept
all native WinINet calls. No reviewed supported API guarantees blocking these requests without
persistence effects. InPrivate is documented and worth testing, not a proven remedy. Existing
preferences/palettes/layouts and translation recovery use localStorage. Do not silently switch
production to an off-record profile or adopt undocumented WAM flags/global firewall/policies.

A small separate WPF/.NET Framework4.8 host uses the SAME pinned WebView2 SDK1.0.4370.26 and
installed runtime; it differs from production .NET10. Four automatic runs: regularA1, privateB1,
privateB2, regularA2, same loopback origin and fresh protected synthetic profile,35s each. Safe
fixed localStorage canary demonstrates retention differences. No EwP launch/workspace/profile/
credential store/Python/model/provider operation. Existing installation and browser mode unchanged.

Normal-user parent launches ordinary hosts. Explicit UAC starts ONLY same-account collector.
Parent/host/browser identity/birth/token/ancestry checks, independent timed own-session stop,
64MiB circular ETL, PID+eventID source filters101/103/104/203/305, no header or UsageLog capture
requested; reject unsupported filters without broad fallback. Fixed path categories tied to
substrate connection handle; no arbitrary paths/query/auth/handles/SID in nine-file success ZIP.
Failure archive has fixed JSON-only allowlist; raw/profile never recursively archived.
Both regular controls must reproduce before reporting a reduction candidate. Slow startup gap,
loss/error/schema/association/runtime issues are inconclusive. No zero-egress/feature-parity claim.

## Validation

- Full Python gate:1344 passed/20 skipped/2 existing warnings; Ruff/format/mypy pass. Integration
  19 passed/4 deselected after approved loopback run (restricted sandbox initially denied listener).
- Official public tooling fetched in isolated scratch after approved retry of DNS restriction;
  no private data submitted. Existing SDK NuGet contentHash verified through NuGet.Packaging,
  signature-content integrity and cryptographic signature checked, no independent chain audit.
  Signed archive SHA512 differs from canonical NuGet contentHash; naive comparison rejected,
  corrected method preserves original lock. Only three pinned SDK runtime files redistributed.
- C#5/NET48 reference compilation for host/page/controller PASS; five PowerShell ASTs and
  instantiated watchdog AST PASS. Actual synthetic loopback HTTP/CSP/marker/404 checks PASS.
- Unmanaged PID+eventID descriptors and unsupported-enable/no-fallback mocks PASS; existing
  decoder/status/backwards privacy tests and real three-file archive canary PASS.
- New probe classifier/fixed-route privacy and REAL success/failure archive canaries PASS;
  extracted-kit SelfTest and final integrity/negative-case results are in the delivery receipt.
- Actual Windows5.1 WPF/UAC/ETW filter support, process shutdown, network effect and persistence
  remain PENDING. These source tests cannot qualify vendor/runtime behavior or full app parity.

## Handoff

Small diagnostic-only ZIP: deliveries/ewp-f11-hardening-probe-v1/EwP-F11-hardening-probe-v1.zip.
[PL instructions](../../tools/security/CZYTAJ-F11-HARDENING.txt) contain two ordinary-PowerShell
commands: new synthetic SelfTest, then automatic probe with collector-only UAC. Return ONLY
printed metadata/failure ZIP to incoming/f11-hardening-v1. Do not repeat W02/W04/model/reinstall/
disconnected tests. Do not request private ETL/profile by default. Windows results will decide
whether InPrivate is rejected or justifies a real-app persistence-compatible candidate.

No product/dependency/model version change, no installer rebuild, no final policy/PL/attestations,
push/Actions/publication/vendor message or paid request. Spend USD0.0291461230985028369 unchanged.
ENv11/c3be29c and145 frozen advisory rows unchanged; next formal EN after meaningful evidence,
with original findings/remediation/tradeoffs/tests retained. Owner EN acceptance precedes PL/
EN+PL policy, then attestations/release. W02/W04 complete; full disconnected workflow deferred.

F11 hardening diagnostic v1 delivery READY2026-12-01: clean source4d8c004eee971843e6937f7ac4e063f07b2d0e94.
ZIP324080B SHA2568eef6fa6926e3e1336f29af92d2307edd0c5d88a7810c01e748e0dd4bca80f59,
19 exact members/CRC/manifest/source match PASS. Actual extracted kit SelfTest PASS in UTC and
Europe/Warsaw; tamper/missing/duplicate/link/oversize/unsupportedOS fail-closed checks PASS.
Receipt docs/checkpoints/2026-12-01-f11-hardening-delivery.json. Ordinary SelfTest then automatic
four-window probe with collector-only same-account UAC; ONLY printed metadata/failure ZIP to
incoming/f11-hardening-v1. Windows effects/UAC/WPF/filter support remain PENDING, no production
InPrivate switch or feature-parity claim. Source/method evidence retained content-free privately;
owned temporary tooling/reference packages removed after validation. Formal ENv11 unchanged.
