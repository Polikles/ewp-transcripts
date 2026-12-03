# F11 — Windows repair and uninstall pass; EN v19 ready for owner review

2026-12-03. Application 0.26.9/source c0ea13f937b8464be0f18570b9966bb716088676 and
all installers remain unchanged. The owner returns the requested final cumulative metadata
ZIP, repair report and uninstall report, plus SelfTest/GUI/ordering observations.
[Reviewed evidence](2026-12-03-f11-maintenance-review-evidence.json).

## Independent review

The 875-byte ZIP (SHA256 bb9a8729b53ff0236c06b97bcec26beb9e53aa5eb411cc356de4ed303bbc66b1)
passes CRC, exact one-JSON membership, bounded schema, exact stage/result/check sequences,
monotonic UTC times and counter validation. Start has 2 checks, BeforeRepair 5, AfterRepair 7,
AfterUninstall 5: all 19 pass, with no error or failed entry in the supplied history.
The terminal SelfTest PASS is corroborated against the pinned kit source, including its Windows
private ACL/locked-file assertions; mocked OS boundaries in that test remain synthetic.
The actual four-stage run now exercises the Windows readers and private same-account continuation.

AfterRepair proves a newly published same-version runtime and retained installation/model/filter
identity. Full privileged configuration passes, including exact owned GUID/compiled-policy hash.
Previously inventoried other policy IDs remain. AfterUninstall independently verifies owned-rule
absence in both firewall stores, owned-policy absence in live inventory, known control-file and
root/current-native application-file absence. This does not inventory every unrelated firewall
rule, compare all policy contents or prove a network denial.

Both post-operation records have modelFiles=106, workFiles=22, missing=0, changed=0 and
workRefreshed=0. Only recorded paths/presence/size were checked, not model/media/work contents,
equal-size modifications or arbitrary external work locations. No credential-store read occurs.
PRIVATE-session.json was not requested or received. Raw setup reports remain private.

The 13,524-byte repair report SHA256
aaf8d3b36331040bba6ff7464206c708575787fe21a5e77508a280febaa8f111
records operation repair/0.26.9, doctor ready=true with 11 pass entries, preserved pinned models,
completed synthetic ASR/PL alignment/EN alignment/diarization and automatic diagnostics, followed
by installation ready. Offline synthetic workers are not a complete disconnected GUI trial;
installation/repair preparation still uses online downloads. That installation-time cost is
accepted to improve later offline readiness, not to promise all vendor code is silent.

The 1,604-byte removal report SHA256
0016cd52872f59009263801a12717c9aaf0588c5d4f573c44d27b0c5a0562ea1
records filter status removed/code0/Success=true BEFORE program-file removal and the final
application-removed marker. The owner separately confirms files disappeared before the wizard
closed, with only its final file removed on close and outputs/saved work retained. This manual
observation supplies ordering evidence that the final absence snapshot alone cannot establish.
The report preserves an unrelated desktop shortcut by design; do not claim all shortcuts removed.
Owner confirms the instructed GUI elements PASS. No new defect is exposed by this series.

## Report and active scope

[EN v19](../security/archive/2026-12-03-security-privacy-review-EN-v19.md) consolidates the earlier
0.26.9 UI PASS and these maintenance results while retaining F01–F11, before/after history,
failures, tradeoffs and the exact 145 Appendix A advisory rows. Each prior archived file stays
immutable; this new report gets its own local commit. No application/version/installer change.

The tested UI and normal repair/uninstall branches are complete. Current update/pre-public
rollback trials stay excluded per owner; FIRST PUBLIC RELEASE is the future transition baseline.
No repeat SelfTest/ASR/models/configuration/repair/uninstall/trace or new private-file request.
No fresh broad advisory scan or code-suite rerun is claimed for evidence/docs-only work.
No network capture, new public connection, policy change, paid call, push or Actions occurs here.

F11 remains historically CONFIRMED with limited mitigation and residual acceptance OPEN:
main browser only, computer-scoped matching copies, five measured children/Python/OS brokers
outside, no direct WFP-denial or comprehensive egress proof, future vendor behavior unguaranteed.
Manual/default-OFF experimental behavior is retained. The next step is owner EN/residual review;
only after acceptance prepare PL and updated EN/PL privacy policy, then their approval precedes
attestations/release. ML-family risks remain the agreed third-party boundary, not a new gate.
Full disconnected app workflow remains deferred; excluded/unavailable cases are not claimed passed.

## Verification

Review script uses Python standard library only, bounded ZIP/JSON inputs and allowlisted derived
facts. Source semantics and report markers/order are checked without opening model/media/work
contents or the key store. Only content-free evidence/Markdown enter Git. Check all new local
links, JSON, report finding/Appendix preservation, prior archive hashes, pinned collector/source
identity, unchanged existing deliveries and diff hygiene; no repeat unchanged application suite.
Reviewed method and input receipts are retained privately under the dated workspace review folder.
