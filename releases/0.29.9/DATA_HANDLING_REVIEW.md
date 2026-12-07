# Data-handling delta review — 0.29.9

This per-release review compares changed behavior to approved privacy policyv2 and security
reportv20. The report remains a dated review of0.26.9, not a claim of a repeated full audit of
this release. Original report/policy files are unchanged. No new formal report is published here.

| Change since public0.28.2 | Existing boundary and release assessment |
| --- | --- |
| Optional Ollama correction/translation | Policy sections4–5 already cover approved text/context/dictionary transfer to a separate local or explicitly permitted remote model API and possible full server logs. Same operation/endpoint consent boundary, no upload-to-developer or silent cloud fallback. Local cloud aliases are rejected; external Ollama maintenance/settings remain the operator's responsibility. |
| Windows explicit server start | New process executes only a standard-location installed CLI, no supplied command/PATH/download/elevation. Child environment sets loopback/cloud-off and excludes known EwP/HF/OpenRouter/OpenAI/GitHub credentials. Metadata probes do not authorize text transfer or model download. Already running servers are not reconfigured. Native owned-process cleanup applies only to its own process tree. |
| Profiles/dictionaries outside outputs | Same plaintext data categories, OS-account boundary, no automatic expiry and preserved user data on maintenance; their paths change, not purposes or external recipients. Policy sections2–3/8 cover local profiles, dictionaries, selectable locations, extra copies, backups and deliberate deletion. Current exact paths, migration and complete backup/transfer steps are in EN/PL backups help. |
| Named exports and profile snapshot reconciliation | Export still excludes API keys, recordings/results and active processing consent; it can include dictionary text and path/work metadata. Local edits and source files survive merge; no implicit processing/upload begins on import. Policy sections2–3/7–9 apply. |
| Provider resume, numeric/context retries and diagnostics | Approved transcript text may be present in local resume/candidate files and sent again to the explicitly selected server. Existing retention and provider-log boundaries remain; retry is bounded. New failure counts omit transcript values/paths. No new telemetry or automatic support upload. |

Decision: these changes remain within existing disclosed local-file/optional-compatible-API
categories and purposes; no new recipient or purpose is silently added. Privacy policyv2 remains
in force with its original2026-12-03 publication date. Do not rewrite an approved version/date or
claim that this delta review replaces the historical security report. At the next policy revision,
PRIV-LOC-01 will name the durable profiles/dictionaries locations explicitly; this is a wording
clarification, not a waiver of a newly discovered data flow. New exact locations and local-server
controls are already disclosed in the release's user help. Relevant release notes link that help.

Retained limitations: external server/vendor/model code may log or communicate beyond app controls;
no full offline/zero-egress/semantic-quality guarantee, no newly qualified physical AMD hardware.
Owners reported actual Ollama workflow success; this is not packet-capture or new full security
qualification. No paid provider probe or user data is sent during release preparation.
