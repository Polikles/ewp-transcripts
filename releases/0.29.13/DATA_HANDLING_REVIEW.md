# Data handling review for 0.29.13

The public baseline is 0.29.9. The Windows recording picker copies selected media locally via
the backend. It uses the previously established temporary selection storage and durable recovery
paths. It validates the original path and the local session before copying.

The translation picker reads the public OpenRouter model and hosting catalog without a key or
transcript. The connection check and generation preflight send the existing account key to the
configured OpenRouter endpoint to check the key and available model metadata. Generation still
requires explicit disclosure confirmation. It requests the chosen hosting provider with
`data_collection=deny` and provider fallback disabled. Public and account metadata can rule out
some combinations, while actual availability also depends on the provider and request. The
interface maps routing failures to fixed messages and leaves raw upstream error text out of
diagnostics.

Checking a newly entered key leaves it in the masked field until the user applies it, saves it
or closes the dialog. Session and OS credential storage use the existing paths. Workspace and
profile exports exclude the key and active consent. Public policy v2, effective 2026-12-03,
covers the local copies and existing OpenRouter transfers.

[English policy](../../docs/security/privacy-policy-EN-v2.txt) ·
[Polish policy](../../docs/security/privacy-policy-PL-v2.txt)
