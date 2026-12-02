# F11 main-filter v4 completed: promising finite reduction; existing-log check next — 2026-12-02

Owner SelfTest/installed schema and full main-filter trial complete. Owner explicitly confirms
GUI/workflow/settings and local player/playback/seeking work. No product/installer/default/
model/runtime/SDK change. F11 remains OPEN, no production deployment or risk acceptance.
ENv14 DRAFT archived ALONE/local14d4580; V1–V13 and145 advisory appendix rows remain immutable.

## Independently reviewed evidence

Metadata ZIP2067bytes SHA256 `8b24c04e1ea82b8c23ef95753203d79100149fc6045cedb3e1ca291032e170fe`;
CRC/exact four JSON files PASS. Three guard snapshots each18/18 true (disabled, enabled
PersistentStore, enabled ActiveStore), source Local/Package null in each. Current null
representation is now observed; do not rewrite unrecorded raw v3 data. Rule verified before
app creation; normal own rule/policy absence and trace STOP confirmed. Forced cleanup/reboot/
watchdog paths remain unqualified. Runtime158.0.4370.45, discovery7.42seconds, expected desktop
host/direct browser without ambiguity. All12 marker reads succeed: own main correct/flags65,
five children absent; unrelated control main+five children absent. Full-group coverage fails.

ETW74.86seconds, startupgap1.7116seconds;13 native events, zero response203, four known request
handles (two image/two profile). TCP24 finite rounds over roughly60seconds, zero Established
non-loopback samples. All read/scope/socket/loss counters0, cap false. Non-loopback is not a
public-IP classifier; finite samples can miss short sessions and do not cover UDP/brokers.

Existing private metadata-only ETL327680bytes SHA256
`d7a2f1d827088c9d3c79789063250d8587d9beecf523b7da2ce506b1072df343` reviewed locally without
networking,512MiB/20-second bounds. Same standalone Dissect3.14/cstruct4.7/util3.24/defusedxml0.7.1
pins as prior review, temporary venv only; no app dependency change. Public package fetch is
separate and precedes any private parsing; raw reader has sockets disabled/default sandbox.
Verified manifest SHA d62889612efe8e03f82c9c91d58e448a45c7dead891b17103932386b32e1df29 matches
previous Windows field/type schemas. All13 complete payloads consumed:101x4,103x4,104x4,305x1,
one PID, four OneAuth-classified roots, known route/handle correlation only. Event span27.025ms.
305 is DNS query STOP with an address list, not an error event; no error-code values exist here.
No headers/body/new credentials read or exported. Addresses/handles/PID/user-agent/raw paths
stay private. DNS result may be cache or resolver activity, not DNS-egress/no-egress proof.

Compared with earlier unfiltered native capture (same runtime,121.89s, four401 responses and
repeated Established rows), current data supports a suppression hypothesis. It is not paired
randomized A/B or a kernel verdict. [WinINet lifecycle](https://learn.microsoft.com/en-us/windows/win32/wininet/http-sessions)
separates request-handle creation from actual sending. Do not call these four current entries
four sent requests. No universal no-disclosure/zero-retention/whole-group statement follows.

## Concrete next check: existing Windows log only

Prepared Read-EwPWfpLog.ps1, core/tests and PL instructions. Same-account admin read access to
Security is needed, not app elevation or system configuration change. Read original completed
trial/ACL/SID/GUID/trace summary. Derive single PID from same provider/allowed-ID metadata ETL,
original file creation/write interval <=180s and within10s of reported observation; reject bad
scope/loss/multiple PIDs/wildcard paths. Do not search more broadly if original timestamps fail.

Query Security5157 with provider+PID+time restriction BEFORE reading fields, <=2001 records;
recheck provider/event/time/PID/app basename afterward. [Microsoft FilterOrigin](https://learn.microsoft.com/en-us/windows/security/operating-system-security/network-security/windows-firewall/filter-origin-documentation)
can name the originating rule on supported systems. Only exact own fresh rule name is attributed;
legacy runtime filter IDs are not resolved against unrelated current state. Export only status/
counters, never PID/SID/rule ID/IP/path/computer name/XML/EVTX. One explicitly named JSON per ZIP.
No auditpol/netsh/CI/firewall mutation, process launch, new capture or activation. No matching
records is inconclusive; logging may have been off/cleared. No automatic audit enablement.
Positive origin-match would prove those specific WFP denials, not every egress or request body.

Pure tests exercise decimal/hex PID, provider/time/app/origin scope, missing/foreign origin,
loopback mapping, duplicate fields/DTD, query grammar/time cap and actual ZIP raw canary exclusion.
Three ASTs audited: only scoped log reads, no capture/system mutation commands. Actual Windows
log availability/XPath/filetime/ACL/export paths remain pending; portable checks do not qualify
Windows behavior. Full repository gate rerun after this checkpoint resolves its earlier
mid-edit missing-link failure. Final delivery receipt records exact source/ZIP/negative cases.

Same-day component/update/advisory/compatibility review remains applicable: no product dependency
change; primary Microsoft WinINet/WFP references above checked. Mandatory component servicing/
cost policy remains, including own runtime if later chosen. Persistent production policy/UAC/
recovery/update/uninstall/hidden component behavior still require explicit lifecycle assessment;
GUI success alone does not authorize deployment. Dedicated runtime remains a fallback, not next
by default. No unchanged main-filter/tag/model/reinstall/offline test or new raw-file request.

Owner: new read-only kit SelfTest; actual same-account ADMIN query against ORIGINAL v4 run,
EwP can stay closed. ONLY one-JSON metadataZIP to incoming/f11-wfp-log-v1 + terminal status.
No manual logging changes. EN review/risk acceptance -> PL+EN/PL policy -> attestations/release.
NO PUSH/Actions/paid calls. Stage1–3/final privacy/report acceptance remain pending.

## Delivery verified

[Read-only kit receipt](2026-12-02-f11-wfp-log-delivery.json), source `e6fb40fe0b0fc1fd8831d583135671338b5bcdb8`;
ZIP21848bytes SHA256 `ef0f1f8b89ad177c3b240ee9476e3eb90bda7ac1a6e6b33e5ed46059c35ca40e`. All7 exact members/CRC/manifest/source match,
extracted SelfTest UTC/Warsaw, six fail-closed cases and original private-identity exclusion PASS.
Full gate1344passed/20skipped/2existing warnings after pending doc link creation and approved
unrestricted rerun of sandbox-blocked socket tests. No application/integration-area change.
Actual Windows read-only check remains pending; no fresh activation or raw upload needed.

## Owner read-only preflight follow-up — 2026-12-02

Owner existing-log SelfTest PASS. Actual call stopped at preflight/RuntimeException
-2146233087. Owner explicitly confirms it was NOT run elevated and will rerun as same-account
administrator. Source checks this role before trial-directory/log access; this explains the
stop without asserting any result about logs or filtering. No new kit, activation, self-test
repeat or raw upload needed. Reuse unchanged WFP-log-v1 actual command with original v4
RunDirectory in same-account admin PowerShell. Await only metadataZIP/terminal result.
Generic preflight message is an observability limitation; improve fixed reason codes if a
future helper revision is needed, without printing paths/SIDs or bypassing the admin gate.
ENv14 and prior findings/deliveries unchanged; F11 OPEN, no risk acceptance/push/Actions.
