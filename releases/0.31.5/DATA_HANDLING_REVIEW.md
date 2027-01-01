# Data handling review for 0.31.5

The public [English privacy policy v2](../../docs/security/privacy-policy-EN-v2.txt)
and [Polish privacy policy v2](../../docs/security/privacy-policy-PL-v2.txt) took effect
on 2026-12-03. Compared the changes since public 0.29.13 with both policies and the published
[security and privacy review](../../docs/security/2026-12-03-security-privacy-review-EN-v20.md).

| Area | Verified source behavior and implications |
| --- | --- |
| Windows local sources | The desktop picker and Explorer drop send the original local paths to the loopback service. The queue checks source identity and holds a Windows read lock during processing. Browser uploads and older managed saves may still have local media copies. A save is a set of references and work state. A backup can require the original audio, managed copies and result folders as well. |
| Project storage | New project saves use the managed `workstate/` catalog and intermediate files use the application state directory. Custom and older save catalogs remain readable. Results can live outside the installation. Automatic ASR JSON/TXT and explicit exports have separate folders. Video audio can be retained as a local WAV by default for review, with a per-project opt-out. |
| Retention and deletion | Explicit removal of saved work can delete verified files associated only with that save, including extracted audio, certain managed copies and intermediate artifacts. The cleanup protects original media, canonical ASR results, explicit exports and referenced shared files. Unavailable catalogs can cause working files to be retained. No retention period is promised for local retained material or copies the user makes. |
| Review and export | External TXT comparison reads the selected text through the local interface. Accepting edits updates the local review draft, with the original ASR, speaker blocks and timestamps preserved. Batch exports and associated reports are local. Raw and LLM output can be exported before human verification with the applicable labels. |
| Cloud and credentials | OpenRouter can use an intentionally stored OS-account key for explicit checks and authorized operations. Saved work and profiles exclude keys and cloud consents. Cloud ASR/correction/translation still have the applicable consent flow, with fresh authorization after restoring queued cloud work. Versioned dependency setup and provider requests retain their existing trust boundaries. |
| Profiles and backups | Profiles and dictionaries remain durable local files. Workspace format 6 can preserve track grouping and unfinished recording IDs. Older applications without this format cannot restore such saves. The EN/PL backups and packaged README ask for a separate pre-update copy and identify files a profile export leaves out. |

These are material documentation changes for the v3 draft, particularly local project layout,
video-audio retention, selective cleanup and saved-key reuse. They remain within v2's local
processing/storage and consent model. Release 0.31.5 does not change the published policy or its
effective date. PRIV-LOC-01 updates the separate draft for maintainer review.
