# 0.28.2 Release and live website complete — 2026-12-05

## Deployment

Owner [Pages run 47507104219](https://github.com/Polikles/ewp-transcripts/actions/runs/47507104219)
completed SUCCESS on source `ba2b3fb6cea13810b5893491e06597f995b2d406`.
Both build job 145633801984 and deploy job 145633857216 succeeded. The manual owner run
started at 10:00:21 UTC and was last updated at 10:00:51 UTC.

## Independent live checks

All **17 public resources** returned HTTP 200 and match the rendered source byte-for-byte
and by SHA256: both language routes, release metadata, styles/script, fonts/notices and artwork.
Their hashes also match the pre-deployment record. Approved source HTML/CSS/JS and assets
remain unchanged.

- [English website](https://polikles.github.io/ewp-transcripts/) and
  [Polish website](https://polikles.github.io/ewp-transcripts/pl/) both show **0.28.2**.
- Release and download links point to **v0.28.2** and **EwP-Setup-0.28.2.exe**.
- The displayed installer SHA256 is
  `ca4fedcc3e9ff8c75defec68a08e71b6c55d52ef150d5e8bc6e8a91e533aee61`.
- Approved copy/layout and historical advice about rollback before **0.27.2** are preserved.
- Anonymous installer HEAD returns HTTP 200 and **142448462 bytes**.

Read-only HTTPS checks used no authorization, cookies or proxy credentials. Signed installer
redirect URLs were not retained. [Paired live evidence](2026-12-05-release-0282-pages-live.evidence.json)
records actual resource hashes and workflow identity. This is HTTP/content/link verification;
it does not add a visual browser, Windows/GPU/offline or system-egress test. All eleven complete
public downloads and nine attestations already passed
[post-publication verification](../../releases/0.28.2/post-publication-verification.json) and
were not repeated here.

## Closure

Public Release 0.28.2, README, repository release/latest metadata and live EN/PL website agree.
Publication and the website update are **COMPLETE**. No further owner workflow action,
approval, installer download or manual regression is required for this publication. The closing
documentation commit does not change rendered site content and requires no new deployment.

The accepted application bytes/source tag, earlier releases, security report, privacy policy,
dependency/model pins and original dated receipts remain unchanged. Small live evidence is
retained outside Git with the public verification records. Ollama and other retained backlog
topics remain available for the next scoped task; no new feature batch starts in this check.

Closing metadata/documentation checks: **86 PASS**; diff checks clean. Temporary rendered
files and the read-only helper were removed after durable evidence persistence.
