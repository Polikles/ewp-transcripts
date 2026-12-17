# Data handling review for 0.29.11

Public 0.29.9 is the baseline. The Windows transcription picker passes the file path to the
local backend. The backend validates the path, copies the selected file to its established
temporary selection directory, and returns its identity to the interface. Durable saved work can
still retain a separate source copy. Browser-only selection keeps the existing loopback upload.
The new path applies to explicit Windows picker selections and uses the existing desktop, local
origin, session-token and filesystem restrictions.

This changes the route used to create the local copy. The data categories, copy locations,
retention, queue-start confirmation and optional external-provider consent remain covered by
sections 2, 3 and 8 of the public policy v2, effective 2026-12-03. The Windows file picker and
the bundled .NET servicing update introduce no new recording recipients or telemetry. The workflow
guides explain selection, verification and recovery. The dated security review v20 and the
0.29.9 security mapping retain their original scope.

[English policy](../../docs/security/privacy-policy-EN-v2.txt) ·
[Polish policy](../../docs/security/privacy-policy-PL-v2.txt) ·
[Selection fix and verification](../../docs/checkpoints/2026-12-17-release-02911-ready.md)
