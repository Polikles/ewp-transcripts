# Version and delivery policy

One application version lives in `src/ewp_transcripts/_version.py`. Hatch reads it for package
metadata; CLI, GUI and doctor import the same value. uv watches that source for editable-build
cache invalidation. Schema, API, dictionary and model revision identifiers are separate contracts.

Before 1.0, increment MINOR for a feature set or incompatible change and PATCH for compatible
fixes. Document breaking changes explicitly. After 1.0, incompatible public API changes increment
MAJOR. See [SemVer](https://semver.org/spec/v2.0.0.html).

Every identifiable installation/test build has a distinct version and source SHA. Never overwrite
a published artifact or retag a version. Mark disposable dirty prototypes explicitly; they are
not release candidates. Synthetic version numbers in tests are not historical product releases.

## Prepare a versioned package

1. Set the version and move reviewed Unreleased changes into its dated changelog section.
2. Update README, EN/PL instructions and identical packaged help; preserve dated test evidence.
3. Run relevant checks and record source/toolchain identity, results and limits.
4. Commit reviewed sources and build from that clean commit. `tools/build_setup.py` uses the
   application version for bundles, README substitutions and Windows assembly/file versions.
5. Verify package inventories/checksums/native startup and final-byte attestations.
6. Complete the [release checklist](RELEASE_CHECKLIST.md), obtain publication approval, then
   publish the exact immutable version/tag/assets through the [publisher](PUBLISHING.md).
7. Independently verify published downloads and update the release index/website.

Current Windows packages are unsigned; describe actual signing status for each release.
[Release policy](RELEASE_POLICY.md) defines provenance, privacy, licensing and retention obligations.
Code signing and an attestation are different mechanisms; neither substitutes for testing.
