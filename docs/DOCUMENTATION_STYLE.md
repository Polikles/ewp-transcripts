# Documentation scope and writing rules

## Audience and placement

User instructions describe available behavior, actions and practical limits. Technical reference
specifies APIs, schemas, configuration and security boundaries. Maintainer procedures describe
reproducible build/test/publication operations. Plans, task assignments and pending decisions belong
in TODO/roadmap; dated measurements belong in evidence/checkpoints. Do not paste conversation
summaries, private handoff instructions or statements about the current editing session into
product documentation.

A public document must make sense without reading private discussions. Explain the behavior or
technical tradeoff directly rather than saying a person requested, approved or deferred it.
Repository-owner permissions in a publication procedure and filesystem ownership are technical
concepts and should remain explicit. They are different from conversational approval notes.

## Recommendations and current state

Use [HARDWARE.md](HARDWARE.md) for shared advice: 8+ CPU cores, 32 GB RAM, NVIDIA RTX 30xx or
newer with 12+ GB VRAM and SSD capacity. Distinguish recommendations, actual diagnostic behavior
and tested reference hardware. Avoid copying speculative hardware tiers into installation guides.
Ordinary prose uses Windows 11 and CPU core counts; exact archive names/platform IDs retain their
architecture suffixes. Never edit command filenames or machine keys merely to simplify prose.

Use the released version for current package examples, or mark placeholders/examples explicitly.
Remove stale unpublished-beta statements after publication. Do not hardcode a lock hash as a
permanent runtime authority; link to the committed lock/manifests and dated release evidence.
Keep units and adjacent numbers readable without changing version literals or code identifiers.

## Language and terminology

Polish maintainer statements use singular voice: zalecam, nie gwarantuję. Prefer direct user
instructions or neutral descriptions of the application. Review EN/PL for equivalent meaning;
do not restore a removed paragraph during translation alignment. Keep button names, error codes,
placeholders and filenames consistent with the actual application.

## History and verification

Preserve original licenses, published report/policy versions, attested artifacts and dated evidence.
Label historical material rather than presenting it as current setup guidance. New report/policy
revisions follow their own review/versioning process. Private source inputs and raw diagnostics
remain private.

After documentation changes, check local links/anchors, requirement IDs and example filenames;
compare EN/PL content and synchronize docs/gui with packaged web_assets/guides byte for byte.
Run the relevant existing tests. A documentation check is not a new inference, OS, full-offline
or security qualification. Record the exact verification scope.
