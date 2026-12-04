# EwP Transcripts 0.27.2

Fixes profile import/export, save-on-close and persistence of pre-queue processing plans for
selected recordings. Independent new episodes keep
previous plans; changed grouping/options invalidate matching previews. Startup displays plans
without automatically running planning/staging/transcription or restoring consent.

Explicit Add to queue locally revalidates restored metadata against current sources/output
decisions before the existing staging checks. This adds local inspection cost after restart;
a changed plan requires fresh planning and review. Previews contain no media/transcript bytes,
credentials or confirmations. Workspace format 4 carries them; legacy 1–3 remain readable.
Keep separate backups before rollback to older apps that cannot read format 4.

Package README is complete EN then PL; user/offline documentation and hardware advice are
aligned. Runtime/model/library pins and actual hardware support remain unchanged.

[Instructions](../../docs/gui/README.md) · [Changelog](../../CHANGELOG.md) · [Release checks](CHECKLIST.md).
The installer is unsigned. Attestations establish provenance, not Authenticode or a safety verdict.
