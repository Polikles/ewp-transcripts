# Release 0.29.9 and live website complete — 2026-12-07

## Deployment

Owner [Pages run 47815464486](https://github.com/Polikles/ewp-transcripts/actions/runs/47815464486)
completed successfully on metadata source `87e9003eec5c56d1308df649101869973a40e814`.
Build job 146616432739 and deploy job 146616499686 both succeeded. The owner started the
manual run at 11:59:25 UTC; deployment completed at 11:59:46 UTC.

## Independent live checks

All **17 public resources** returned HTTP 200 and match the rendered source byte-for-byte
and by SHA256, including the pre-deployment record: both language routes, release metadata,
stylesheet/script, fonts/notices and artwork. Site source text, layout and assets are unchanged.

- [English website](https://polikles.github.io/ewp-transcripts/) and
  [Polish website](https://polikles.github.io/ewp-transcripts/pl/) both show **0.29.9**.
- Release and download links point to **v0.29.9** and **EwP-Setup-0.29.9.exe**.
- The displayed installer SHA256 is
  `e05456abccb31d1f3c3b219a46fa6374083f73bbdbf75774085f74c99c94e9e2`.
- Approved copy/layout and historical advice about rollback before **0.27.2** remain intact.
- Anonymous installer HEAD returns HTTP 200 and **142497614 bytes**.

Read-only HTTPS checks used no authorization, cookies or proxy credentials. Signed installer
redirect URLs were not retained. [Paired live evidence](2026-12-07-release-0299-pages-live.evidence.json)
records actual resource hashes and workflow identity. The sandboxed attempt could not resolve
public hosts; the same bounded checks then passed with approved network access.
This verifies HTTP/content/links, without adding a browser visual, Windows/GPU/offline or
whole-network verdict. The [11 full public downloads and nine attestations](../../releases/0.29.9/post-publication-verification.json)
already passed separately and were not repeated.

## Closure

Public Release 0.29.9, repository release/latest metadata, README and the live EN/PL website agree.
Publication and the website update are **COMPLETE**. No further owner workflow action, approval,
installer download or manual regression is required for this publication. The closing documentation
commit changes no generated-site inputs and requires no new deployment. Closing Pages tests:
**7 PASS**; diff checks clean.

Application source/tag/released bytes, original receipts, earlier versions, approved security report
v20 and privacy policy v2/effective date remain unchanged. Live proof and methods also remain
outside Git in `deliveries/ewp-0.29.9-public-release-verified`. Temporary files were removed after
evidence retention. The original review ZIP remains unchanged.

Ollama E05 is delivered. Advanced prompt settings, the described EN/PL workflow diagram and the
remaining roadmap stay planned; this verification does not start a new feature batch.
