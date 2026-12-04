# Frontend previews and application boundaries

A frontend-only preview simulates interface actions; it is not an installation or inference test.
Use [the review-package builder](31-artist-review-package.md) for a synthetic, offline visual demo.
Never enter real API keys, recordings or transcript data into a shared demo.

The production interface uses the same [local application contract](26-local-web-gui-contract.md)
across Windows and browser modes. Real actions require validated sources, explicit planning and
queue start, exact-lineage review, appropriate consent and durable server-side publication.
Preview placeholders, simulated timing/progress and in-memory demo saves do not qualify those
boundaries. Human verification remains separate from previewing automatic text.

For functional testing, use a disposable real backend with synthetic input and the
[responsive verification guide](27-gui-34a-verification.md). Record exact source/version and scope.
The earlier integrated-preview development record is [archived](../archive/project-status/documentation-history-2026-12-04/28-integrated-gui-preview.md.txt).
