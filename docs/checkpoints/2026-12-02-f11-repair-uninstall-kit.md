# F11 — scoped read-only repair/uninstall maintenance kit

2026-12-02. Owner explicitly keeps ONLY repair and uninstall for this additional Windows series.
Current update and pre-public rollback trials are removed. FIRST PUBLIC RELEASE is the future
rollback reference; do not revive the old0.26.8/legacy-version proposal. Existing cleanup code/
negative regressions remain, but excluded Windows branches are not claimed qualified. Product
0.26.9/c0ea13f and all existing installer packets are unchanged. No new application build.

## User contract and privilege split

New Test-EwPFilterMaintenance.ps1 with common library, synthetic tests and pinned0.26.9 reference.
Four stages only: Start / BeforeRepair / AfterRepair / AfterUninstall. Start runs ORDINARY
same-account Windows PowerShell5.1 x64, validates exact managed candidate/native hash and enabled
filter, creates a fresh user/SYSTEM-private session and binds its root/owner/owned GUID/CIP hash.
Subsequent stages run as ADMIN of THAT SAME Windows account; path, protected ACL/SID and strict
phase checks precede continuation. This grants no service/task/API or automatic UAC capability.
Actual EwP/installer are launched normally from Explorer, never from the collector's admin shell.

The collector does not execute maintenance or the installed native binary. It imports ONLY17
hash-pinned AST-selected read definitions, not the complete reference's mutation functions.
Custom CiTool launcher accepts ONLY -lp -json at the absolute System32 path/working directory,
strips known secrets/runtime hooks from child environment, bounds time/output and never updates/
removes policy. NetSecurity queries use exact owned name in PersistentStore/ActiveStore, all
existing rule/profile/compiled-file/active-policy guards retained. No wildcard/prefix deletion,
firewall/audit changes, new trace, browser/process scan, paid call or audio/model processing.

## Evidence and preservation

BeforeRepair performs full privileged configuration reads and captures private owned identity,
other policy IDs, recorded model/default work/output file presence/sizes. AfterRepair verifies
same root/install/model/filter identity and an ACTUAL freshly published runtime slot at the same
0.26.9 version; a mere unchanged installation cannot pass as a repair. This matches manager.py's
fresh-slot repair behavior. Update the private current-native path after successful repair so
removal checks examine the repaired runtime, not the now-obsolete original path.

AfterUninstall independently checks exact-own-rule absence in both stores, own policy absence,
known machine control artifacts and root/current native application-file removal. Other baseline
policy IDs must remain; a missing other policy triggers review, not attribution to EwP. Empty
protected machine directory/zero-byte .operation.lock may remain. No all-other-firewall inventory
or broad comparison/rollback test is introduced. Actual files-before-wizard-close ordering still
uses the owner's observation plus installer report/source ordering, not invented from final absence.

Models/work are NOT opened/hashed: compare recorded model snapshot paths and default root/per-user
work-state/outputs file metadata. Existing work sizes may refresh during ordinary post-repair
startup, reported without failing; uninstall comparison is strict against the post-repair closed-
app snapshot. Equal-size content substitution is outside this check, as are custom external work
locations. File/tree/session bounds, fixed storage, no reparse traversal. Only a pinned native
PE and compiled control file are hashed. No key-store access. User leaves removal of models/key
UNCHECKED in the existing uninstaller, saves both reports, and collects after removal BEFORE any
reinstall. Do not prescribe a reinstall/model download as part of this test.

PRIVATE-session.json contains account/root/owned IDs and file names/sizes; never upload it.
Protected at creation for current user+SYSTEM, including files and archive; atomic replacement
uses the proven NullString.Value path. Exclusive private collector lock serializes observations.
Strict successful phase progression, failed attempts retained without advancing to destructive
next step; export failures stop with bounded safe diagnostics. Exceptions export fixed taxonomy/
condition and numeric codes, not text/FQID/stack. Cumulative allowlisted metadata goes into a
single-JSON timestamped ZIP; only LAST ZIP plus two installer reports/observations are requested.

## Local verification and limitations

Portable PS7.6.10 (pinned cached archive) tests actual atomic create/repeated update, failed-commit
cleanup, metadata-only preservation/differing size/missing files, wrong account/order/excluded
stages, changed filter ID, missing rule/policy/other-policy detection and refusal of an unperformed
repair. Actual one-JSON archive rejects path/SID/GUID/content canaries. Runtime code's Windows
readers are mocked for synthetic phases; no OS policy operation is performed. Windows private
ACL/locked-file assertions are included, but remain PENDING actual Windows execution. ZIP
assemblies are explicitly loaded for .NET Framework instead of relying on incidental module loads.
Synthetic SelfTest lives in a function so its variables cannot overwrite ValidateSet-bound entry
parameters. This fixes a development-test scope collision; it is not a claim about the older
retired read-probe SelfTest's unknown Windows failure.

A separate test-only copy drives the ACTUAL entry script through4 stages/3 private reloads,
fresh repaired runtime location and a deliberately failed removal observation, then recovery:
5 cumulative snapshots, unchanged phase on failure, one-member archive/private exclusion PASS.
Only OS/native-candidate boundaries/path root in this fixture are mocked; NO operational test
bypass is shipped. UTC and Europe/Warsaw portable tests PASS. AST audit: three parsable scripts,
17 selected read definitions, no mutating OS command/maintenance launcher. Source SelfTest PASS.
Standard gate1348PASS/20skips/2existing fork warnings/Ruff+324 format/mypy127 and integration19PASS/
4deselected after approved sandbox socket retries. No new app dependency/pin/broad advisory scan.
Actual PowerShell5.1/ACL/CiTool/repair/uninstall observations await owner; portable tests do not
qualify them. No network enforcement, forced interruption or third-party safety proof follows.

## Delivery and next steps

Build immutable small source-only packet from committed sources, include reference/README/LICENSE/
SHA manifest, independently check source identity/CRC/member set/hashes and extracted SelfTest.
Deliver ONE complete instruction, no new EXE. Owner performs only the four collector stages and
manual repair/uninstall steps; models/key/work preserved by selection. Send latest metadata ZIP,
repair/removal reports and brief GUI/timing observations to incoming/f11-repair-uninstall-v1.
Stop after FAIL, do not automatically rerun destructive maintenance or edit policies.

Per owner, consolidated EN report/rest of work follows these additional results, not now.
ENv18/a9279a5 remains latest immutable formal snapshot; current scope decision and0.26.9 manual
PASS enter the next comparison. F01–F11/145 dated advisory rows/prior reports and packages frozen.
EN/risk acceptance before PL/privacy, then attestations/release. F11 OPEN; no push/Actions/paid
call/default-on adoption. Reviewed methods/evidence retained privately; disposable tooling removed
once packet verification completes. Checked public PS/SDK build archives may remain cached.

## Delivery verified

Source2406bc9e392538507625de3057c31bd8117580dc. Workspace
`deliveries/ewp-f11-repair-uninstall-v1/EwP-F11-repair-uninstall-v1.zip`,36371B,
SHA256810170d6852b75ce1009b0dc32da6c795dfc6ecde094b0f7283fabe262365478.
[Evidence](2026-12-02-f11-repair-uninstall-evidence.json),
[delivery receipt](2026-12-02-f11-repair-uninstall-delivery.json).
7 exact members/source identities/CRC/manifest hashes PASS; extracted portable SelfTest PASS
also in Europe/Warsaw. Actual entry fixture repeated after publication-path/failed-history
checks and timezone adjustment PASS. Added deterministic failure categories/guarded export
errors; no raw exception text. No Windows execution claimed. No new installer.
Owner follows CZYTAJ in the packet, same-account role split, stops on FAIL, preserves models/key/
work, and sends ONLY last cumulative ZIP+2maintenance reports+observations. App/installer launched
normally from Explorer. Uninstall leaves program removed; optional reinstall only AFTER the final
absence check, not required as part of this series. EN report/rest explicitly follow results.
