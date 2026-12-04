# Managed distribution contract

Windows uses a self-contained EXE wizard and dedicated application window. Windows and Ubuntu
also provide terminal bundles and versioned online entry scripts. Published files are hosted
in GitHub Releases; releases/ contains versioned metadata, checksums and links.

See [installation](gui/installation.md), [release policy](RELEASE_POLICY.md) and
[versioning](VERSIONING.md). Other proposed distribution channels are tracked in the roadmap.

## Delivered behavior to preserve

1. **Versioning:** one dynamic application version, unique immutable build per version, compatible
   schema/model identities kept separate, clean-source manifests/checksums and recorded provenance.
   [Version policy](VERSIONING.md) remains authoritative; never overwrite a published version/tag.
2. **Managed lifecycle:** verified fixed bundles, safe roots/ownership, prepare/verify before atomic
   activation, retained usable previous release/rollback, explicit update/repair and no silent work.
3. **Preservation:** source recordings, publications, drafts/workspaces/dictionaries/profiles,
   OS keys and unchanged model snapshots survive ordinary updates/removal defaults. Unknown added
   files/shared caches are protected; optional model/key removal targets exact recorded assets.
4. **Preflight:** supported OS, CPU/disk/runtime/permissions plus [GPU/driver/VRAM policy](HARDWARE.md).
   Existing-install detection happens before download/mutation. Required checks are automatic;
   folder changes refresh disk while preserving other results. Unsupported local hardware gets
   cloud guidance; unqualified smaller compatible GPUs get a warning, not a silent readiness claim.
5. **Explicit downloads:** pinned app/native dependencies and deliberately selected model versions,
   visible progress/cancellation/recovery, gated HF terms/transient token only where needed. Optional
   OR key uses the same deliberate OS store; this never grants audio/text upload consent.
6. **Windows wizard:** operation-specific pages, EN/PL interface, native accessibility, staged
   and measured download progress, persistent technical log, dated reports, icon/shortcut/registry
   size, restricted installed maintenance, selective model repair/addition and actual older rollback.
7. **Windows desktop:** owned WPF/WebView2 window without console, repeat launch focuses it,
   durable save/close and busy choices, safe-save refusal, process-job cleanup, theme/placement.
   Update/removal requests safe close; only the running uninstaller cleans itself after closure.
8. **Terminal packages:** Windows and Ubuntu 24.04/26.04 no-checkout install/update/repair/removal;
   private Python/uv/native tools as needed. Online entry scripts have fixed hashes but require a
   matching PUBLIC release. Use the exact published version; do not guess download URLs.

## Validation boundary

Package inventory/native startup, managed lifecycle and GPU inference are different checks.
Record each tested platform/version and limitations in its dated release evidence. Synthetic
filesystem/UI checks do not establish recognition quality or compatibility with every GPU.
Original recordings, work and unrelated files remain protected by lifecycle operations.
