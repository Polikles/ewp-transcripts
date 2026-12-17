# 0.29.13 release checklist

Public baseline `v0.29.9` resolves to `59500b3607384145623f7532a543682e780d4a0d`.
Candidate source `9595b41a7adc6060477e168f07b309b2d6e02667` is on main.
[Candidate workflow 50029866937](https://github.com/Polikles/ewp-transcripts/actions/runs/50029866937).

- [x] Reviewed the complete baseline range. The [changelog](../../CHANGELOG.md) and
  [release body](RELEASE_BODY.md) cover the Windows picker and control layout, OpenRouter
  translation and credential handling, English and Polish workflow help, and .NET 10.0.16.
- [x] Reviewed recording selection, recovery, credential handling and OpenRouter metadata and
  translation requests against the published privacy policy v2. [Data handling](DATA_HANDLING_REVIEW.md).
- [x] Compared release dependencies with the 0.29.11 verification from 2026-12-17. The Python
  lock, installer tools and model pins, Windows NuGet pins, and AMD runtime manifest match.
  The .NET 10.0.16 runtime and SDK 10.0.405 carry forward from that check. The new OpenRouter
  functionality uses the public models catalog, account model list and routing metadata.
  [Component review](../0.29.11/CHECKLIST.md) ·
  [OpenRouter model catalog](https://openrouter.ai/docs/api/api-reference/models/list-all-models-and-their-properties).
- [x] Ruff, formatting and mypy passed. Pytest reported 1,641 passed, 52 skipped and two known
  multiprocessing warnings. The maintainer verified large WAV selection through source export
  on 0.29.11. Three short synthetic translations passed on GPT-4.1 Mini through OpenAI and Azure,
  and Gemini 3.1 Flash Lite through Google Vertex. The live trial used one short unit per route.
- [x] Recorded 0.29.12 as a test build. The Windows test tried to read its notice download while
  WebView2 held the file. The 0.29.13 test waits for the completion state and verifies the contents.
  [Test build](https://github.com/Polikles/ewp-transcripts/actions/runs/50026095927) ·
  [WebView2 download state](https://learn.microsoft.com/en-us/dotnet/api/microsoft.web.webview2.core.corewebview2downloadstate).
- [x] All four CI jobs, eight native reports, and independent package and attestation checks passed.
  The read-only publisher verified all nine final-byte attestations with GitHub CLI 2.108.0.
- [x] Chromium verification ran against the renderer bundled in the Windows package. EN/PL
  controls aligned on desktop and wrapped at narrow widths and 200% zoom. Catalog, route binding,
  single submission, key checking, session use, and save passed against controlled endpoints.
  [Release checkpoint](../../docs/checkpoints/2026-12-17-release-02913-ready.md).
- [x] Maintainer confirmed recording selection and LLM translation in the Windows candidate and
  approved publication. [Approval record](APPROVAL.md).
- [x] Annotated `v0.29.13` source tag prepared for the exact attested commit.
- [x] Owner workflow published Release 486246278 at 11:14:50 UTC on 2026-12-17.
  [Workflow](https://github.com/Polikles/ewp-transcripts/actions/runs/50039568620).
- [x] All eleven anonymous downloads and nine attestations matched the reviewed candidate.
  Both bootstrap URLs and hashes, the exact EN description and the release metadata passed.
  [Verification record](post-publication-verification.json).
- [x] Pages deployment passed, and all 17 live resources match the preview. Both languages
  display 0.29.13 and the verified installer link and SHA-256.
  [Pages workflow](https://github.com/Polikles/ewp-transcripts/actions/runs/50041171707) ·
  [Live verification](../../docs/checkpoints/2026-12-17-release-02913-pages-live.evidence.json).
