# Component review for 0.30.0 — 2026-12-27

Compared the 154 locked registry entries with the OSV results recorded for the 0.29.11 review
on 2026-12-17. The Python lock, native toolchain, WebView2 SDK, model pins and AMD runtime manifest
match public 0.29.13. Two advisory matches are new in the query results.

- Pillow 13.0.0 matches GHSA-rr9w-vmjp-9cg9. The affected ImageMath operation is outside the EwP
  application and installer paths. The advisory lists no patched version. Recheck before publication
  if package inputs or the image processing path change. [Pillow advisory](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9).
- Transformers 4.57.6 matches GHSA-p9cj-vqc4-6qf6, which applies to the Transformers serving CLI.
  EwP does not start that CLI. Keep the compatible WhisperX and alignment stack for this candidate.
  [Transformers advisory](https://github.com/advisories/GHSA-p9cj-vqc4-6qf6).
- .NET 10.0.16 and SDK 10.0.405 are the current .NET 10 servicing versions in Microsoft's
  release metadata. Keep the qualified WebView2 SDK 1.0.4370.26 for the candidate. The current
  release SDK listed in NuGet is 1.0.4443.33. Windows uses the separately serviced Evergreen
  runtime. [Microsoft .NET](https://dotnet.microsoft.com/en-us/download/dotnet/10.0) ·
  [WebView2 compatibility](https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/versioning).
- The installer retains uv 0.13.10. The upstream 0.14.0 release changes cache and certificate-store
  defaults. Reviewing that upgrade with Windows and Ubuntu installer compatibility is separate work.
  [uv release notes](https://github.com/astral-sh/uv/releases/tag/0.14.0).
- Ollama is installed separately by the operator. The OSV result for the baseline 0.40.21 has the
  same advisory IDs as the earlier review. Upstream now lists 0.40.26. This candidate uses the
  existing adapter and provider controls. [Ollama release](https://github.com/ollama/ollama/releases/tag/v0.40.26).
- FFmpeg is an installation or environment dependency. This candidate does not change setup or
  distribute a new FFmpeg binary. The pinned Windows and Ubuntu package inputs match 0.29.13.

The review records inventory and applicability for this test candidate. The raw comparison is
retained with the candidate on the build VM.
