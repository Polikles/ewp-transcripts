# Windows security regression scenarios

Use synthetic media and an isolated test installation; back up work before lifecycle tests.
Record source/version, system/runtime versions, exact operations, failures and limitations.

- Verify credential-store save/read/delete without printing or exporting key values.
- Check known telemetry settings and unexpected-reactivation handling before local work.
- Verify exact-origin local API boundaries and literal rendering of untrusted filenames/text.
- Confirm prepared local models/resources work in cache-only diagnostic workers. Distinguish
  Python socket guards, configuration checks and observed traffic from full OS isolation.
- Exercise filter enable/cancel/verify/disable, application restart and unrelated-app controls.
- With the filter enabled, test repair preservation and exact-owned uninstall cleanup while
  retaining selected user data. Never remove another application's rule/policy.
- Check pending media and source/translation drafts survive save/close/restart, including a
  missing output/checkpoint file. Saved work must not start a queue automatically.

These are regression scenarios, not a claim that every OS/GPU/failure path has passed.
See [test strategy](../TESTING_STRATEGY.md), [filter contract](F11_FILTER_INTEGRATION.md) and
[the dated review](2026-12-03-security-privacy-review-EN-v20.md). Earlier packet-specific
instructions are [archived](../../archive/project-status/documentation-history-2026-12-04/security--windows-validation-scenarios.md.txt).
