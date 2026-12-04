# PID-scoped native network tracing

The diagnostic collector scopes native ETW to a verified browser PID and bounded time interval. Administrator access is limited to collection; the app remains a normal-user process. Identity/time revalidation, private raw storage and exact-session cleanup are required. Metadata does not prove complete coverage of helpers, UDP or OS services.

The implemented control and its limitations are specified in
[the filter integration contract](F11_FILTER_INTEGRATION.md). The self-contained dated review
contains the investigated behavior, remediation, test results and residual boundaries:
[EN](2026-12-03-security-privacy-review-EN-v20.md) /
[PL](2026-12-03-security-privacy-review-PL-v20.md).

The dated experiment/collector development record is retained as a
[historical snapshot](../../archive/project-status/documentation-history-2026-12-04/security--F11_NATIVE_TRACE_PLAN.md.txt).
It is not a request to repeat that experiment or an application setup requirement.
