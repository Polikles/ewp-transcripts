# AppId tagging research

AppId tagging identified the EwP main browser process but did not cover its five measured helper processes. The adopted optional filter therefore has a main-process boundary, not a whole-WebView2 isolation guarantee.

The implemented control and its limitations are specified in
[the filter integration contract](F11_FILTER_INTEGRATION.md). The self-contained dated review
contains the investigated behavior, remediation, test results and residual boundaries:
[EN](2026-12-03-security-privacy-review-EN-v20.md) /
[PL](2026-12-03-security-privacy-review-PL-v20.md).

The dated experiment/collector development record is retained as a
[historical snapshot](../../archive/project-status/documentation-history-2026-12-04/security--F11_APPID_PLAN.md.txt).
It is not a request to repeat that experiment or an application setup requirement.
