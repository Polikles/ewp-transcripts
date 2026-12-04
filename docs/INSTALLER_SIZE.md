# Installer payload size review — 2026-11-26

The0.26.0 growth comes from adding the self-contained native desktop application, not bundled
models or ML wheels. Source distributions contain app/scripts, reviewed web assets/fonts/help,
lock/configuration, integrity inventory, notices, uv and the Windows desktop host. Dependencies
and selected models are already downloaded explicitly during installation.

| Delivery | EXE bytes | MiB | Windows bundle bytes |
| --- | ---: | ---: | ---: |
|0.24.4, before native desktop |157323320 |150.04 |16975693 |
|0.26.0, native desktop |216719416 |206.68 |76366433 |
|0.26.1 qualified internal delivery |142183758 |135.60 |76733622 |

The0.26.0 bundle's largest compressed members are desktop EXE59371920 bytes, uv15226897 bytes,
mono font733741 bytes and Montserrat216013 bytes. The whole unpacked bundle is177675372 bytes;
the desktop executable accounts for 141220088 bytes. No venv/cache, audio/transcripts, model
snapshots or torch/ROCm wheels are embedded. The outer wizard also carries its own .NET runtime.

EnableCompressionInSingleFile on both self-contained Windows executables reduces the final
installer by34.39% against0.26.0. The desktop EXE alone drops to 65419679 bytes. Outer ZIP compression
already worked well, so its size barely changes; the main saving is the outer wizard's runtime.
No framework update, system .NET prerequisite, unsupported WPF trimming, deleted license or
removed application feature is required. Compression can add startup decompression work; actual
Windows startup/lifecycle qualification passed:47 installer groups,18 filesystem cases and six
desktop cycles in run45899926602. No physical GPU inference is implied.

## Compression tradeoff

The self-contained package avoids requiring a separate .NET installation. A smaller downloader
would add an earlier trusted network/retry/recovery step before dependency preparation without
removing the total runtime payload. Compression reduces download size at the cost of startup
decompression. Models and ML dependencies are downloaded explicitly during setup.

These measurements describe the dated versions in the table, not a byte-size promise for later
releases. Exact inventories are in [the dated evidence](checkpoints/2026-11-26-installer-size-evidence.json);
current release sizes are recorded in their release metadata.

Primary implementation reference:
[.NET single-file compression](https://learn.microsoft.com/en-us/dotnet/core/deploying/single-file/overview#compress-assemblies-in-single-file-apps).
