# F11 further-isolation research — 2026-12-02

Owner explicitly authorizes researching several further isolation options and asks precisely
what the requests concern. This resolves the pending choice to expand research in the previous
[Windows result checkpoint](2026-12-02-f11-hardening-review.md); it does NOT accept the residual.

[Research note](../security/F11_ISOLATION_OPTIONS.md) separates empirical V11/V12 observations,
source facts, official OS/runtime contracts and proposed engineering choices. Profile/picture
GETs are identified; unknown response fields/token origin/internal trigger remain explicit.
No fresh raw/credential/account inspection or active auth use. Distinguish updater5592-byte
JSON and profile/image traffic. Empty synthetic host reproduction needs no recording/transcript.

Reviewed existing DesktopWindow/AppConfig/OwnedBackend/frontend/playback/Python cloud adapters.
Frontend is loopback-only by intended resource/API paths; cloud operations use Python. This
supports an independent network boundary for the renderer in principle, not full parity proof.
Current host starts Python: whole-host AppContainer would constrain that child and needs split.

Compared five candidates: complete dedicated Fixed Version runtime + narrow Windows enforcement;
AppContainer UI/backend split; precise WFP instance binding; App Control AppId tags; alternate
renderer. First bounded design candidate is dedicated runtime + enforcement before creation,
ordinary persistent profile. It is not a fix or measured result. Fixed runtime needs project-
owned security patching/extra footprint; AppContainer needs localhost/files/clipboard/lifecycle
work. Ordinary executable firewall matching is path, not parent PID; dynamic WFP cleanup is
fail-open if browser survives controller. MSIX packaging alone does not impose sandboxing.
AppId tags need proof of EwP-only child matching and actual host support, not all-MS binary tags.

Official Microsoft docs reviewed2026-12-02; public issue5760+one comment fetched read-only via
GitHub connector, still open/last update2026-11-07. Others' proxy/flag results are not our tests.
No vendor message/issue/comment sent. The source note links primary references and a six-stage
future pilot contract covering control/effective denial/IPv4+IPv6/UDP/DNS/broker limits,
loopback/audio/storage/backend separation/cleanup and update obligation. No silent global
firewall/defaults/runtime downgrade/unsupported production flag/driver project.

Validation: affected local links/JSON/diff and previous formal-report/delivery immutability
checked. No product change, Windows execution, new kit or broad Python/model gate claimed;
no workstation action needed yet. ENv12/local51f8a21 remains latest formal report, immutable.
W02/W04 complete; offline deferred. Next technical work is a small synthetic isolation pilot
if implementing the selected candidate, with separately qualified Windows behavior; no new
release gate or migration introduced by research. No F11 acceptance, final policy/PL,
attestations/release/Store publication, push/Actions/paid calls. Spend unchanged.

Final local checks PASS: affected local Markdown links and evidence JSON; every archived formal
report compared byte-for-byte to d0df9a6; original hardening kit and returned ZIP digests unchanged;
no src/desktop/installer/tools/dependency modifications; git diff --check. No broad gate repeat
for documentation/design-only research. Owned temporary note-generation scratch removed.
