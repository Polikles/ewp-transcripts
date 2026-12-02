# F11 hardening study — 2026-12-01

Owner authorized investigating ways to reduce native OneAuth/profile-image requests while
preserving all EwP functionality. EN v11/raw evidence remains unchanged; no residual acceptance,
production default change, final policy, publication or Actions is authorized/inferred here.

## Expanded research — 2026-12-02

Owner authorized examining more isolation possibilities. [Request-purpose and options note](F11_ISOLATION_OPTIONS.md)
compares five candidates and the real source boundaries. Dedicated runtime + Windows enforcement
is a bounded first design candidate, not an implemented/tested fix. ENv12 remains latest formal
report; no residual acceptance, production change or new Windows test request follows.

## Actual Windows return — 2026-12-02

**Plain InPrivate rejected as blocker/persistence-preserving fix.** Owner's synthetic SelfTest
passes and all four runs complete. [Reviewed evidence](../checkpoints/2026-12-02-f11-hardening-review.md)
and [ENv12](archive/2026-12-02-security-privacy-review-EN-v12.md) supersede the pending-measurement
language in the original experiment design below. Original source checks remain historical.

| Run | Effective mode | Target request events | Before storage marker |
|---|---|---|---|
| A1 | regular |0 | absent |
| B1 | InPrivate |4 | absent |
| B2 | InPrivate |4 | absent |
| A2 | regular |4 | regular-marker |

Same runtime158.0.4370.45, explicit SSO-off, page/storage ready, scope/loss/read/socket counters0,
normal STOP. Each nonempty case has two profile/two image Event104 records and four401 response
events, zero declared response lengths. No new header/UsageLog data requested/reviewed. Both
private sessions made the target requests and their marker did not survive restart; ordinary
marker did. A1 empty prevents a rate-reduction comparison, not observing failure to suppress.
No forced cleanup/all-API/whole-app/.NET10 qualification or zero-egress claim. Metadata ZIP only,
independently checked; no further raw file/probe/reinstall/model test required for this hypothesis.

Do not migrate production to plain InPrivate or build a persistence adapter for it based on this
result. Other remedies remain unproven, not impossible. Genuinely app-scoped containment/vendor
remedy/renderer alternatives would require separately bounded scope and functional evidence;
owner has not accepted the residual or authorized an automatic architecture/release gate.
Microsoft's [flags cautions](https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/webview-features-flags)
and [security-tools guidance](https://learn.microsoft.com/en-us/deployedge/webview2-security-tools)
were rechecked2026-12-02: keep production flags out and preserve runtime initialization/security
updates. Vendor guidance is context, not proof EwP needs the observed account requests.

## Original source/API study and experiment design — 2026-12-01

| Option | Current evidence | Functionality / boundary |
|---|---|---|
| OS-account SSO off | EwP leaves the documented false default; the probe explicitly sets false | Already expected off. The observed traffic and external report5760 do not establish this as a background-native-network block. |
| Page/resource/navigation controls | EwP already limits page resources to loopback and disables known reputation/crash/password/autofill features | These protect app/page paths, not all browser-process native WinINet calls. Keep them. |
| Supported InPrivate controller option | Documented API, not an efficacy guarantee for OneAuth. Windows measurement still needed | Off-record profile changes persistence. Source uses localStorage for preferences, palettes, layouts and translation recovery. A blind switch cannot satisfy the preservation requirement. |
| Undocumented WAM/identity flags | Public5760 reports effectiveness differences between older runtimes | No stable production boundary; not used in this experiment or shipped as a fix. |
| Shared WebView firewall/global policies/security-update freeze | Would change other apps or runtime maintenance; no app-specific validated remedy shown | Outside this bounded study; preserve cloud operations and vendor security updates. |

No supported API found in the reviewed documentation guarantees suppression of the observed
native identity requests while retaining persistent browser state. This is a bounded search
result, not proof no possible remedy exists. SSO-off is not the same promise as no native
account discovery. A profile/data-store adapter is worth considering only if InPrivate actually
reduces the measured requests. No such adapter or silent production migration is implemented.

## Concrete experiment

A small standalone WPF/.NET Framework4.8 host uses the SAME pinned WebView2 SDK1.0.4370.26
and installed Evergreen runtime, with explicit SSO-off and the existing relevant app privacy/
page controls. It displays synthetic local content at one loopback origin, writes only a
fixed canary and uses a fresh dedicated browser data directory. It does not launch EwP/Python,
read its work/profile/credential store, invoke ASR or change global networking. The .NET host
framework differs from production .NET10: positive findings require a later real-app candidate
before claiming parity. A small diagnostic host avoids rebuilding/reinstalling the app prematurely.

Order: regularA1 → InPrivateB1 → InPrivateB2 → regularA2,35s each default. Both regular controls
must reproduce the identified request categories before a reduction candidate is reported.
InPrivate mode is read back from CoreWebView2.Profile; runtime must be unchanged. The same
loopback port/origin and synthetic browser directory allow checking A2's regular canary and B2's
private canary after complete host/browser exits. No real data is migrated or cleared. Missing
baseline, slow startup gap>3s, mode mismatch, schema/loss/socket errors or runtime change are
inconclusive. Presence of identified requests in InPrivate disproves that simple mitigation
for this observed configuration. Reduction is a candidate, never zero-egress/feature-parity PASS.

The ordinary launcher starts an elevated same-account collector via explicit UAC; WPF children
stay ordinary-user. Protected fresh LOCALAPPDATA storage, live parent/SID/token/birth checks,
no alternate-account elevation, PID reuse following or forced termination. Observe only the
synthetic main-browser instance. Independent own-session watchdog plus finally cleanup; no
general capture fallback. Source filters combine PID with eventIDs101/103/104/203/305, excluding
request/response header and UsageLog events210/211/1057. Reject unsupported filter setup.
Retained-event scope is checked again. Raw metadata can still be identifying and stays local.
Known fixed profile/image path categories only, safe response codes/public hosts/IPv4 samples;
no arbitrary URL paths/query/userinfo/header values, profile directories or SID in the results ZIP.
Parent/connection handles are used locally to associate route with substrate.office.com.

Explicit allowlist export: summary plus four probe/four trace JSON files; failure archives
use a fixed JSON-only list. Never zip the run folder recursively. No raw ETL/browser profile.
The launcher closes only its own synthetic windows normally; original app/models are untouched.
See [Polish instructions](../../tools/security/CZYTAJ-F11-HARDENING.txt).

## Source-side validation and qualification limits

Pinned NuGet contentHash is checked with NuGet.Packaging, signature-content integrity and
cryptographic signature checks. A signed archive's SHA512 differs from its NuGet contentHash;
the first naive comparison was rejected and corrected, without changing the existing lock.
Only net462 Core/WPF and x64 loader DLLs enter the kit, with the vendor license. No application
dependency or ML/model pin changes. No independent certificate-chain audit claimed.

PowerShell AST/source tests, C#5 compilation against NET48 reference assemblies, actual loopback
HTTP/CSP/marker checks, synthetic unmanaged PID+eventID filter/no-fallback tests and classifier/
privacy canaries pass locally. Normal Python gate1344PASS/20skips/2warnings; integration19PASS
after approved loopback run (sandbox initially blocked the listener). Actual Windows5.1 WPF/
UAC/ETW/filter support, browser exit and storage/network effects remain pending. A successful
compile/mock is not actual Windows qualification. No repeated model or disconnected-app campaign.

Original planned next step (now resolved by the rejection above): after returned results, either
reject plain InPrivate or prepare a narrowly scoped real-app
persistence-compatible candidate if justified. Preserve backend/autosave/CLI/keys and browser-mode
behavior; validate the affected native/browser persistence cases before any default change.
Keep original findings, tradeoffs, Windows failures/corrections and frozen145 advisory rows in
the later EN report. Owner final EN approval still precedes PL/policy/attestations/release.

## Primary references

- [WebView2 profile/controller options](https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/multi-profile-support).
- [Controller option creation and off-record profile behavior](https://learn.microsoft.com/en-us/dotnet/api/microsoft.web.webview2.core.corewebview2environment.createcorewebview2controlleroptions?view=webview2-dotnet-1.0.4370.26).
- [SSO property/default](https://learn.microsoft.com/en-us/dotnet/api/microsoft.web.webview2.core.corewebview2environmentoptions.allowsinglesignonusingosprimaryaccount?view=webview2-dotnet-1.0.4370.26).
- [WebView2 flags and production cautions](https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/webview-features-flags).
- [Other users' report5760, not a vendor resolution](https://github.com/MicrosoftEdge/WebView2Feedback/issues/5760).
- [ETW event-ID filter layout](https://learn.microsoft.com/en-us/windows/win32/api/evntprov/ns-evntprov-event_filter_event_id).
- [NuGet contentHash versus signed archive hash](https://github.com/NuGet/Home/issues/10787).
