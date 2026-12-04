# EwP Transcripts 0.27.1

Profile import/export now preserves saved-work identity across ordinary saves, restarts and
reimports. Locally edited work wins a merge. Independent same-name records get distinct names;
existing duplicates are preserved for comparison. Palette HEX case no longer creates extra copies.

Autosave and native save-on-close use the active workspace, even while another record, Save as
new, or another destination is selected. Explicit Save or Load deliberately changes that target.
IO failure during import rolls back published changes; an OS/power failure between file replaces
is outside that guarantee. Profiles still contain no media, transcript files, credentials or consent.

README has complete English then Polish blocks. User documentation/offline help and hardware
recommendations are aligned; actual supported hardware/model/runtime pins are unchanged.

[Instructions](../../docs/gui/README.md) · [Changelog](../../CHANGELOG.md) · [Release checks](CHECKLIST.md).
The installer is unsigned. Final-byte attestations establish provenance, not Authenticode signing
or a safety verdict. This candidate requires the focused Windows profile trial before publication.
