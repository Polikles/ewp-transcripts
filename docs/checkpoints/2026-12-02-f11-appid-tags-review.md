# F11 AppId actual scope and owner-selected narrow filter — 2026-12-02

Actual v4 measurement succeeds diagnostically: main EwP browser tagged, all five measured
children untagged; unrelated control main+five children untagged. All12 reads succeed. This
fails full-group coverage, not the marker reader. Normal owned policy removal is confirmed.
EN v13 DRAFT archived alone/local a60eb1a; V1–V12 and145 advisory rows unchanged.

## Evidence

Returned ZIP950 bytes, SHA256 `0f642133832f4de7aedcf307ad165cf5ffbdb36537da6cdaecfdcef85c683ac9`;
CRC/exact trial-result.json + cleanup.json and independently recomputed scope result PASS.
Main marker present/expected value/not disabled, flags65=0x41. Five target children and all six
control processes report absent. Runtime158.0.4370.45, same executable verified, target found
after6.47 seconds. Schema/compile/tool update/list and cleanup pass; no firewall or HTTP capture.

Bit0x1 is consistent with the non-inheritable flag in
[Chromium's NT attribute implementation](https://chromium.googlesource.com/chromium/src/+/refs/tags/145.0.7632.1/base/win/access_token.cc).
This is an inference, not exact vendor/kernel provenance proof. Other bits are not treated as
Firewall matching proof. The data does not identify which child is a networking service.
One snapshot/direct children is not every future descendant or unrelated app. Reserved class39
works for these12 reads; that is not a supported production ABI guarantee.

Official [tag debugging](https://learn.microsoft.com/en-us/windows/security/application-security/application-control/app-control-for-business/appidtagging/debugging-operational-guide-appid-tagging-policies)
requires checking actual process tags; listing alone was never enough. Current
[creation guide](https://learn.microsoft.com/en-us/windows/security/application-security/application-control/app-control-for-business/appidtagging/design-create-appid-tagging-policies)
and [cmdlet](https://learn.microsoft.com/en-us/powershell/module/configci/new-cipolicy?view=windowsserver2025-ps)
do not establish a supported recursive-inheritance switch. Public issue369's full2024 example
was re-read through the GitHub connector, read-only; it is not evidence that all descendants
will inherit. No token mutation, sandbox weakening or shared-runtime-wide rule is adopted.

## Owner decision and concrete next candidate

Owner explicitly chooses **narrow main-browser filtering first**, before dedicated runtime.
Earlier WinINet evidence attributed the identified profile/image exchanges to that main browser.
This authorizes a different, narrower experiment, not full-group isolation or F11 risk acceptance.

The optional MainFilter mode creates one fresh owned AppId rule before browser creation,
initially DISABLED; verifies exact tag/direction/action/program/profile/address filters; then
enables it and verifies PersistentStore/ActiveStore presence. Tag key uses dots/alphanumerics:
the [Firewall CSP](https://learn.microsoft.com/en-us/windows/client-management/mdm/firewall-csp#mdmstore-firewallrules-firewallrulename-policyappid)
allows a restricted identifier set. Rule uses PolicyAppId key, as illustrated in Microsoft's
[Intune support example](https://techcommunity.microsoft.com/blog/intunecustomersuccess/new-settings-in-microsoft-intune-to-enhance-windows-defender-firewall-management/3803857/replies/4030599).
No ServiceName, no program-path-only fallback, no global/profile/default-policy change.

Outbound remote ranges cover IPv4 outside127/8 and IPv6 starting::2, leaving native loopback
127/8 and::1 out. IPv4-mapped aliases fall in the IPv6 range; current GUI uses literal
127.0.0.1:8765. No broad block plus overlapping allow: explicit block wins per
[Firewall precedence](https://learn.microsoft.com/en-us/windows/security/operating-system-security/network-security/windows-firewall/rules).
Children/Python/cloud transport/OS brokers are outside tag scope. Other EwP copies with the
same PE identity can match while active; user must not open another copy during trial.

Main-only PID+event-ID-filtered WinINet ETW starts as soon as the attributed browser is found,
before the ordinary unrelated control. Reuse qualified native filter API, IDs101/103/104/203/305,
not headers210/211 or UsageLog1057. Private circular ETL64MiB, independent120-second trace
watchdog; own policy/rule watchdog300seconds. Metadata reduction counts only fixed known routes,
numeric HTTP/error counters and sampled non-loopback main TCP connections. No PID/IP/SID/
path/header/key/body/token dump in export. Startup gap is explicit, no unfiltered fallback.

After marker/control scope checks observe60seconds, allow owner to check current GUI/local
player without queue/cloud/keys, then stop trace and remove ONLY owned rule before tag policy.
Protected same-account journal, fresh identity absence and CIP hash bind removal; rule identity
includes unique Name+Group+Local source. Cleanup can remove its own disabled/partially verified
rule without trusting unexpected filter formatting; unknown/system policy ownership is refused.
Rule/trace recovery and crash/reboot caveats are in [PL instructions](../../tools/security/CZYTAJ-F11-FILTR.txt).

## Evidence limits / maintenance

MAIN_FILTER_OBSERVED_REVIEW_REQUIRED is a measurement result, never a packet-denial/isolation
PASS. Rule presence, negative socket samples and no response in finite ETW are distinct facts.
Response count is all main WinINet HTTP responses, not automatically identified target replies.
Unresolved early handles, startup gap, dropped/circular buffers or read errors limit evidence.
No WinHTTP, child/broker/DNS/UDP packet trace; block covers main UDP but sampler measures TCP.
Evergreen updater is untouched; effects on other main-native component connections still need
assessment before adoption. No silent update freeze or guaranteed functionality/privacy claim.

Same-day [component review](2026-12-02-f11-appid-tags.md) remains applicable: no app/library/SDK/
model/runtime upgrade/download. New use of built-in NetSecurity checked against current Microsoft
Firewall/CSP references above. Mandatory per-feature update/advisory/compatibility review and
explicit costs remain, including owned runtime if fallback is later adopted. Fixed runtime is
still unshipped; its servicing159+ ACL requirement remains recorded. New native firewall/store/
ETW orchestration is pending owner Windows execution; portable mocks do not qualify it.

No repeated tag-only/model/reinstall/offline test or new private-file request. New small bounded
filter kit + own recovery is the next owner test. F11 remains OPEN. Final EN approval still
precedes PL/policy/attestations/release. No push/Actions/vendor contact/paid calls.

## Local candidate verification

Full repository gate:1344 passed/20 skipped/2 existing warnings, Ruff/format/mypy clean.
Portable PS7.6.10 SelfTest includes the real rule lifecycle function bodies behind synthetic
OS-boundary replacements: ledger before mutation, disabled verification before enable, normal
removal, partial shape/enable failure cleanup, refusal of preexisting/foreign rules. Real summary
function on synthetic ETW events tests known routes/errors, header-event refusal and private
query/header canary exclusion. C#5 marker/native controller mocks, exact desktop launch contract,
actual prior bad XML and immutable v3 empty-poll regression all pass. Six new/changed script ASTs,
owned-only firewall call sites and both instantiated watchdog scripts parse. These results do
not qualify Windows CIM enum/filter normalization, kernel matching, UAC, actual enforcement,
trace/firewall/watchdog lifecycle or GUI/player compatibility. Delivery receipt records final
source/ZIP/extracted checks. No change to prior formal findings or frozen advisory appendix.

## Delivery

[Delivery receipt](2026-12-02-f11-main-filter-delivery.json), source `31b0320e30d2f8fc11a92bf63e0ce70033829904`;
ZIP373655 bytes/SHA256 `326bf3e85d1412e528a3c3581eeab578572f231007962b35660a111b2709c152`. All18 exact members/CRC/source
blobs/manifest, extracted MainFilter SelfTest UTC/Warsaw, legacy SelfTest, six fail-closed
cases and original private-identity/path exclusion pass. Integration19passed/4deselected;
initial sandbox-only local socket PermissionError resolved by approved unrestricted rerun.
Owner Windows main-filter test remains pending; no software reinstall or raw-file request.
