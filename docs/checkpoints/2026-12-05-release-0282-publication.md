# Approved 0.28.2 publication — 2026-12-05

## Decision and completed preparation

The maintainer approved publication of the tested 0.28.2 candidate and the website update.
[Approval](../../releases/0.28.2/APPROVAL.md) binds that decision to the exact attested
source, existing concise English Release body and installer digest. The owner trial is
complete; no new application testing or approval in conversation is required.

All ten local candidate asset hashes match the staged index; that index, verification
record and release checksums remain identical to the preserved CI candidate. Existing
nine-subject cryptographic qualification is retained, not claimed as a new audit.
GitHub confirms build 47403886771 succeeded at source
`5575e7a43a9be662205bdb28ab05856655875673`. The verified candidate artifact 15878243015
is unexpired until **2026-12-11T19:07:15Z**; a durable exact copy remains on the VM.

Annotated tag `v0.28.2` was created and pushed without force:
`827ab36614bdd916b24f1e32863497b6f3214ed8` →
`5575e7a43a9be662205bdb28ab05856655875673`. Independent GitHub tag-object reads
confirm the target. Current public release inventory contains 0.27.2 and 0.27.0, with
no 0.28.2 Release. A source tag is not binary publication.

The restricted SSH attempt initially failed DNS resolution; the same read/push used
approved execution outside the sandbox. SSH configuration and credentials were unchanged.
[Machine-readable evidence](2026-12-05-release-0282-publication.evidence.json).

## Required owner execution

The existing [publication workflow](../PUBLISHING.md) requires a manual dispatch from the
repository owner. Available connected tools cannot dispatch it or upload these assets;
existing SSH source/tag access is not an API token. No credential expansion is needed.

1. Open [Publish reviewed release](https://github.com/Polikles/ewp-transcripts/actions/workflows/release.yml)
   as **Polikles**, select **Run workflow**, branch **main**.
2. Enter **0.28.2** in **version**. The workflow's old default is 0.27.0; replace it.
3. Check **approve_publication** and start the run.
4. Send the run URL. Keep the **publication-receipt** artifact; no media/profile is needed.

Do not blindly rerun a failed publisher: inspect the Release/draft state first. It verifies
the source tag and signatures, uploads the existing bytes to a draft, downloads/checks
all files and publishes only after those checks pass. No installer rebuild is needed.

Polish instructions are saved outside Git in the parent workspace:
`RELEASE-0.28.2-DLA-WLASCICIELA.txt`.

## Resume after the owner run

Inspect actual run, receipt and Release state. Independently download all public assets;
compare hashes, verify nine provenance subjects and check bootstrap targets. Preserve the
original staged candidate index before recording actual publication in the versioned index.
Update latest metadata and the release catalog only after those public checks pass.

Then build EN/PL Pages from the verified 0.28.2 metadata without editing `site/` copy or
layout. The existing installer-checksum field must match the new package. Push metadata
and request a **new owner Pages run on main**; the older run would deploy older metadata.
Verify live routes/resources, version, tag, installer URL and hash. Website approval is
already given; only owner execution remains. Public 0.27.2 and the current website remain
unchanged until these operations complete. Ollama and other backlog items stay later.

Preparation verification: 80 documentation/packaging/release/Pages tests PASS; diff checks clean.
The static site builds successfully against current public 0.27.2 metadata (18 files including `.nojekyll`), without
deployment. Approved website source hashes are retained for the post-release comparison.
No site source, shipped component pin, privacy policy or security report was edited.

## First attempt and corrected publisher

Owner run 47505449558 failed before creating a draft due to the obsolete signing-keyword
check in free-form release notes. The [publisher correction](2026-12-05-release-0282-publisher-fix.md)
records the exact failure, regression and next execution. No new approval, candidate rebuild
or changed Release text; start a new workflow on updated main.

## Execution completed

Owner run 47506043220 succeeded; public 0.28.2 and all public bytes/provenance are independently
verified. Do not rerun the publisher. [Publication outcome and remaining Pages action](2026-12-05-release-0282-published.md).
