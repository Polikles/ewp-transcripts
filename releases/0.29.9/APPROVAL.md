# Approved0.29.9 publication and website metadata — 2026-12-07

The maintainer explicitly approved: “Zatwierdzam publikację0.29.9 i metadane strony”.
Decision recorded2026-12-07T11:35:57.937623+00:00. This binds the prepared, already qualified candidate below;
no repeated application/model test or further publication approval is requested.

- Version0.29.9, attested application source `59500b3607384145623f7532a543682e780d4a0d`.
- Build[47807316169](https://github.com/Polikles/ewp-transcripts/actions/runs/47807316169), all4jobs SUCCESS, nine verified final-byte subjects.
- Unsigned EXE142497614B, SHA256`e05456abccb31d1f3c3b219a46fa6374083f73bbdbf75774085f74c99c94e9e2`.
- Concise EN RELEASE_BODY.md SHA256`765846b8f9d5c30d82a4b5880ed652cd37e56761a85de1dc86094e2839ef0204`, covering all changes since PUBLIC0.28.2 with full cumulative changelog/manual links.
- Unchanged review ZIP140379929B, SHA256`f242090355285e90d888ad6bd12c6f9d29d51c4724abee2021c308b0e6341cf7`. Its preapproval manifest remains historical and is not rewritten.
- Website authorization: only displayed version, installer/release links and the existing installer SHA256 field. Approved copy/layout/assets unchanged; policyv2/reportv20 unchanged.

Annotated source tag `v0.29.9` was created/pushed without force. Tag object
`9715df35e0c2b9f0a33e9e61475803e183a9d48f` points exactly to `59500b3607384145623f7532a543682e780d4a0d`. Independent GitHub ref/tag-object
reads confirm the target. It is not a binary Release or Pages publication.

Keep `release.json` and `candidate-index.json` status unpublished/publication_approved=false
until actual publication verification. That immutable staged format is required by the publisher;
this separate approval and the owner's manual approve_publication input record the decision.
Do not confuse candidate staging flags with absence of the decision above, or flip them early.

## Required owner execution

As Polikles, open[Publish reviewed release](https://github.com/Polikles/ewp-transcripts/actions/workflows/release.yml),
Run workflow on main, replace the old default with version**0.29.9**, check**approve_publication**
and start. Existing source/tag/files are fixed; the workflow rechecks, uploads a draft, downloads/
verifies and publishes the same bytes. Share the run URL. Do not blindly retry a failed run: inspect
actual Release/draft state first. No available connector starts a new owner-only workflow; SSH
source/tag access is not an API dispatch token. No credential/permission expansion is needed.

After actual success, the agent must independently verify11public assets/9provenance/bootstrap/
receipt, then update versioned index/latest/main README using actual publication times. Only then
the owner starts a NEW Pages main workflow; agent checks live17resources/version/links/hash.
Website metadata authorization is already granted; do not ask for it again. Other editorial changes
still need explicit approval. Current public release/site remain0.28.2 until that sequence finishes.

## Publication outcome — 2026-12-07

Owner publisher run [47812979491](https://github.com/Polikles/ewp-transcripts/actions/runs/47812979491)
completed successfully. Release472217667 was published at2026-12-07T11:45:48Z. Anonymous
downloads of all11assets, nine final-byte attestations, bootstrap URLs/hashes and exact approved
EN body pass independent verification in post-publication-verification.json. No artifact or tag
was replaced. The approved metadata-only Pages deployment remains a separate owner action.
