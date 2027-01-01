# Component review for 0.31.5 — 2027-01-01

Compared all 154 registry entries in the inherited lock with OSV and the retained 0.30.0
review. The matched advisory IDs for Pillow 13.0.0, Torch 2.8.0+cu128 and Transformers 4.57.6
were unchanged. The separate upstream cross-check identified an affected locked HTTP dependency.

- Bump transitive urllib3 from 2.8.0 to 2.8.1. Requests brings it in through the installed
  model stack. The maintainer's advisory covers 2.8.0 and identifies 2.8.1 as patched.
  The application provider client uses the standard library. The lock diff changes only
  urllib3. [Upstream advisory](https://github.com/urllib3/urllib3/security/advisories/GHSA-3964-798m-7ccq).
- Keep the coordinated Torch, TorchCodec, WhisperX, Transformers and pinned model set. The
  changed code does not add a model checkpoint loader, Trainer checkpoint restore, serving CLI
  or Pillow ImageMath path. Model and dependency code remain trust boundaries. See the
  [general review](../../docs/security/2026-12-03-security-privacy-review-EN-v20.md)
  and [0.30.0 component record](../0.30.0/COMPONENT_REVIEW.md).
- Retain .NET runtime 10.0.16 and SDK 10.0.405. Microsoft lists 10.0.16 as the supported current
  servicing patch. WebView2 SDK 1.0.4370.26 remains pinned, with Evergreen serviced separately by
  Windows. The available SDK 1.0.4443.33 needs a separate compatibility check before upgrading the
  packaging pin. [Microsoft .NET](https://dotnet.microsoft.com/en-us/download/dotnet/10.0) ·
  [WebView2 SDK](https://www.nuget.org/packages/Microsoft.Web.WebView2/).
- The package uses uv 0.13.10. Retain the tested pin pending review of the cache and certificate
  changes in 0.14.0. Ollama is installed separately by the operator. Its reviewed upstream release
  is 0.40.26, and the API adapter is unchanged. [uv](https://github.com/astral-sh/uv/releases/tag/0.14.0) ·
  [Ollama](https://github.com/ollama/ollama/releases/tag/v0.40.26).
- Retain the current FFmpeg setup for this candidate. Windows uses the pinned 7.1.5 shared build.
  The installer downloads it separately, and Ubuntu may use its distribution's FFmpeg or the
  project repair path. Upstream offers 7.1.6. A replacement needs the corresponding Windows
  shared-build provenance, TorchCodec compatibility and native media checks. Retained playback
  exercises the existing media decoder with operator-selected files. This is not a review of
  every media format or decoder. [FFmpeg releases](https://ffmpeg.org/download.html) ·
  [FFmpeg security](https://ffmpeg.org/security.html).
