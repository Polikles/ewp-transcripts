# Guided workflow and bundled help

Each workflow stage provides numbered short instructions linked to the matching control group.
The [English](gui/README.md) and [Polish](gui/pl/README.md) guides use the same action names and
numbers. UI language is independent of recording/translation language.

## Packaging contract

`web_assets/guides/index.json` lists fixed guide identifiers. Source Markdown under docs/gui and
packaged copies under src/ewp_transcripts/web_assets/guides must be byte-identical; each README.md
overview maps to index.md. Help routes
use an explicit allowlist, not arbitrary requested filesystem paths. Help opens without loading
models or contacting a provider.

## Editing boundaries

The interface uses real aligned source anchors, immutable revisions and explicit preview/apply/
verification/export actions. Text correction and translation require separate consent and review.
Splitting or isolating text must preserve anchors and never invent timestamps. A preview is not a
published revision, and editing one recording must not silently apply to another selected row.

## Prototype comparison

Visual prototypes can inform layout and access but do not define backend behavior. Production
must retain source identity, protected saves, queue planning/start, credential boundaries and
provider validation. Simulated demo features must not be presented as shipped application behavior.
The dated prototype-reconciliation record is [archived](../archive/project-status/documentation-history-2026-12-04/29-guided-workflow-and-prototype.md.txt).
