# Data handling review for 0.30.0

The current public policy is v2. Batch ASR exports and LLM-corrected drafts are separate local
output folders. Batch status stores selected result paths, their identities, provider settings,
and outcomes locally. Credentials and confirmations for future cloud work stay out of the saved
batch. Explicit resumption requires current permission and credentials, and interrupted requests
are reported separately. The existing per-recording processing and cloud disclosure still apply.

The external TXT option reads the selected file through the local browser and local service for
comparison. It saves the chosen text in the existing local review draft when the user confirms.
The immutable ASR result and its timestamps remain the base. This path does not request ASR or LLM
processing. Drafts and the other local text artifacts remain subject to the existing backup and
computer account boundaries. [English policy](../../docs/security/privacy-policy-EN-v2.txt) ·
[Polish policy](../../docs/security/privacy-policy-PL-v2.txt).
