# Independent MSIX / Microsoft Store channel — post-release research plan

STORE-01 is research/planning AFTER first public EXE release, not a completed package or Store
submission. EXE distribution continues independently. The proposed channel targets an Individual developer account. Eligibility and packaging rules
require review before implementation.

## Intended path and feasibility work

1. Assess full desktop MSIX for WPF/WebView2/Python/native GPU dependencies. Inventory all executable
   dependencies versus downloadable model/data assets; check current Store rules on dynamic code,
   permissions/capabilities, writable package paths and offline behavior. Do not simply wrap the
   EXE installer and assume its runtime/bootstrap/model mechanisms are Store-compliant.
2. Define Store package identity/publisher/version/build, signing and certification path. Microsoft
   documents Store signing/hosting/updates for MSIX, unlike publisher-managed EXE/MSI submissions.
   A directly downloaded standalone MSIX is a separate trust/update path; Store signing is not
   a promise that an arbitrary unsigned sideloaded MSIX installs or auto-updates.
3. The proposed initial Store package has NO speech models: cloud ASR and optional cloud
   correction are available first, with user-provided keys/consent. A Settings wizard can add local
   models on qualifying hardware. This does not remove existing review/export functions. Store
   listing separately states cloud-mode and fully local hardware/network/disk requirements.
4. Add a Settings-accessible optional local-model wizard: detect capability, explain tiers,
   explicit download/model/terms/token choice, measured progress/retry/cancel, verified revisions,
   diagnostics, repair/removal and safe cache locations. No silent downloads or upload consent.
5. Store updates own the app package; separate writable state/models/outputs so updates/removal,
   rollback/version compatibility and offline snapshots retain deliberate behavior. Research
   what Store uninstall removes versus intentionally external user files and credential entries.
6. Preserve usable CLI in the installed distribution for the planned tool pipeline. Research
   execution aliases/terminal invocation, subprocess/runtime paths, exit codes and headless use;
   review CLI/docs after implementation. GUI-only packaging is not acceptable.
7. Plan EXE/Store coexistence or explicit migration: duplicate installs/identity, shortcut/port/lock
   ownership, workspaces, OS keys, cache sharing and separation, safe transition/rollback. Store and
   standalone updaters must not modify one another's managed app files.
8. Prototype/build validation, Store certification checklist and user scenarios; release/update
   delivery and version migration tests. No automated Store submission or account creation here.

## Hardware and model setup

The Store listing and optional local-model wizard must use the same public
[hardware recommendations](HARDWARE.md#recommended-configuration) as the EXE channel:
8+ CPU cores, 32 GB RAM, NVIDIA RTX 30xx or newer with 12+ GB VRAM for recommended local use,
and cloud guidance below that memory. AMD remains experimental. Capacity is separate from
actual architecture, driver and runtime compatibility. Unknown or ambiguous device information
must stay unverified; separate GPUs' memory is not combined.

No Store package or model wizard is currently shipped. Implementation and acceptance criteria
are tracked under STORE-01/HWPOL-01 in the roadmap.

## Deliverables

Feasibility/gaps report; Individual-account route; architecture/data-location/update/channel design;
hardware decision table; Store policy/license/privacy assessment; prototype/validation plan;
proposed CI and owner approval flow; effort/risks and go/no-go decision. No promise of Store
acceptance, free direct-EXE signing or autoupdate simply from producing an MSIX file.

Primary sources checked2026-11-27 (recheck at implementation):

- [Distribution/signing/update paths](https://learn.microsoft.com/en-us/windows/apps/package-and-deploy/choose-distribution-path)
- [Store accounts and MSIX publishing](https://learn.microsoft.com/en-us/windows/apps/publish/get-started)
- [Individual developer account](https://learn.microsoft.com/en-us/windows/apps/publish/partner-center/partner-center-developer-account?pivots=store-installer-msix)
- [Store policies/privacy/dynamic code](https://learn.microsoft.com/en-us/windows/apps/publish/store-policies-and-code-of-conduct)
- [Direct MSIX/App Installer updates](https://learn.microsoft.com/en-us/windows/msix/app-installer/app-installer-file-overview)
