"""Publish an already attested candidate only after an explicit owner workflow dispatch.

No build, signing key, PAT, model installation, overwrite, deletion or automatic retry.
Read-only resolve/check modes are available for qualification without publication.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import tempfile
from pathlib import Path
from typing import Any

import release_artifacts as release

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ".github/workflows/release.yml"
CHECKSUMS = "RELEASE_SHA256SUMS.txt"


def index(version: str) -> dict[str, Any]:
    release.valid_version(version)
    value = release.read_json(ROOT / "releases" / version / "release.json")
    release.require(
        value.get("schema") == "ewp-release-index-v1"
        and value.get("status") == "unpublished-candidate"
        and value.get("publication_approved") is False
        and value.get("version") == version
        and value.get("tag") == f"v{version}"
        and value.get("repository") == release.REPOSITORY
        and value.get("workflow") == release.WORKFLOW
        and value.get("source_ref") == release.SOURCE_REF
        and value.get("signing") == "unsigned",
        "Reviewed unpublished candidate index required",
    )
    release.BuildContext(
        value["source_commit"], value["source_ref"], value["run_id"], value["run_attempt"]
    ).validate()
    names = release.payload_names(version) | {release.MANIFEST, release.BUNDLE}
    assets = value.get("assets")
    release.require(isinstance(assets, list) and len(assets) == len(names), "Invalid asset list")
    release.require(
        all(isinstance(asset, dict) for asset in assets)
        and {asset.get("name") for asset in assets} == names,
        "Exact release asset coverage required",
    )
    for asset in assets:
        release.require(
            asset.get("url")
            == f"https://github.com/{release.REPOSITORY}/releases/download/v{version}/{asset['name']}"
            and isinstance(asset.get("sha256"), str)
            and len(asset["sha256"]) == 64
            and all(c in "0123456789abcdef" for c in asset["sha256"]),
            "Invalid reviewed asset identity",
        )
    return value


def owner_context(environment: dict[str, str]) -> None:
    owner = release.REPOSITORY.split("/", 1)[0]
    release.require(
        environment.get("GITHUB_ACTIONS") == "true"
        and environment.get("GITHUB_REPOSITORY") == release.REPOSITORY
        and environment.get("GITHUB_SERVER_URL") == "https://github.com"
        and environment.get("GITHUB_EVENT_NAME") == "workflow_dispatch"
        and environment.get("GITHUB_REF") == release.SOURCE_REF
        and environment.get("RUNNER_ENVIRONMENT") == "github-hosted"
        and environment.get("GITHUB_ACTOR") == owner
        and environment.get("GITHUB_TRIGGERING_ACTOR") == owner
        and environment.get("GITHUB_WORKFLOW_REF")
        == f"{release.REPOSITORY}/{WORKFLOW}@{release.SOURCE_REF}",
        "Only the owner manual main-branch workflow may publish",
    )
    release.valid_source(environment.get("GITHUB_SHA", ""))


def candidate(directory: Path, expected: dict[str, Any]) -> dict[str, Path]:
    version = expected["version"]
    payload, bundle = directory / "payload", directory / "provenance" / release.BUNDLE
    observed = release.read_json(directory / "index" / version / "release.json")
    release.require(observed == expected, "Downloaded candidate differs from the reviewed index")
    report = release.verify(payload, bundle, version, expected["source_commit"])
    release.require(
        report["run_id"] == expected["run_id"] and report["run_attempt"] == expected["run_attempt"],
        "Candidate run identity mismatch",
    )
    files = {
        asset["name"]: bundle if asset["name"] == release.BUNDLE else payload / asset["name"]
        for asset in expected["assets"]
    }
    for asset in expected["assets"]:
        release.require(
            release.digest(files[asset["name"]]) == asset["sha256"],
            "Candidate differs from the maintainer-reviewed digest",
        )
    checksum = directory / "index" / version / CHECKSUMS
    hashes = release.read_checksums(checksum, set(files))
    release.require(
        all(release.digest(files[name]) == sha for name, sha in hashes.items()),
        "Release checksum metadata mismatch",
    )
    files[CHECKSUMS] = checksum
    return files


def run_gh(command: list[str]) -> bytes:
    transfer = command[1:3] in [["release", "upload"], ["release", "download"]]
    with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as error:
        result = subprocess.run(
            command, stdout=out, stderr=error, timeout=600 if transfer else 120, check=False
        )
        release.require(
            result.returncode == 0, "GitHub release command failed; inspect draft state"
        )
        release.require(
            out.tell() <= release.MAX_JSON and error.tell() <= release.MAX_JSON,
            "Release command output size limit",
        )
        out.seek(0)
        return out.read()


def api(endpoint: str, *, data: dict[str, Any] | None = None, patch: bool = False) -> Any:
    command = ["gh", "api", "--hostname", "github.com", f"repos/{release.REPOSITORY}/{endpoint}"]
    with tempfile.TemporaryDirectory(prefix="ewp-publication-api-") as temporary:
        if data is not None:
            path = Path(temporary) / "request.json"
            release.write_json(path, data)
            command += ["--method", "PATCH" if patch else "POST", "--input", str(path)]
        return json.loads(run_gh(command), object_pairs_hook=release.unique_object)


def tag_source(tag: str) -> str | None:
    refs = api(f"git/matching-refs/tags/{tag}")
    release.require(isinstance(refs, list), "Unknown tag response")
    exact = [item for item in refs if item.get("ref") == f"refs/tags/{tag}"]
    release.require(len(exact) <= 1, "Ambiguous tag")
    if not exact:
        return None
    obj = exact[0]["object"]
    for _ in range(5):
        release.valid_source(obj["sha"])
        if obj["type"] == "commit":
            return obj["sha"]
        release.require(obj["type"] == "tag", "Unsupported tag target")
        obj = api(f"git/tags/{obj['sha']}")["object"]
    raise release.ReleaseError("Tag nesting limit")


def publish(directory: Path, expected: dict[str, Any], receipt: Path) -> None:
    owner_context(dict(os.environ))
    print("Stage: verify-candidate")
    release.require(not receipt.exists(), "Use a fresh publication receipt")
    version = expected["version"]
    release.require(
        tuple(map(int, release.check_cli_version().split("."))) >= (2, 106, 0),
        "Publisher requires GitHub CLI 2.106.0 or newer",
    )
    files = candidate(directory, expected)
    # All checks above are read-only. Validate the original successful run independently.
    run = api(f"actions/runs/{expected['run_id']}")
    release.require(
        run.get("head_sha") == expected["source_commit"]
        and run.get("head_branch") == "main"
        and run.get("status") == "completed"
        and run.get("conclusion") == "success"
        and run.get("event") in {"push", "workflow_dispatch"}
        and run.get("run_attempt") == int(expected["run_attempt"])
        and run.get("head_repository", {}).get("full_name") == release.REPOSITORY,
        "Original successful main-branch run required",
    )
    tag = expected["tag"]
    existing = api("releases?per_page=100")
    release.require(isinstance(existing, list), "Unknown release inventory")
    release.require(
        not any(item.get("tag_name") == tag for item in existing),
        "Release or draft already exists; inspect it manually, never overwrite",
    )
    source = tag_source(tag)
    release.require(
        source == expected["source_commit"],
        "Owner-approved tag at the attested source is required before publication",
    )
    body = release.regular(ROOT / "releases" / version / "RELEASE_BODY.md", 65536).read_text()
    # Signing status is checked in the candidate index, verified manifest and package README.
    # The reviewed changelog need not repeat a signing keyword in its free-form prose.
    release.require(version in body, "Reviewed release body required")
    hashes = {name: release.digest(path) for name, path in files.items()}
    release.require(tag_source(tag) == expected["source_commit"], "Verified tag changed")
    print("Stage: create-draft")
    draft = api(
        "releases",
        data={
            "tag_name": tag,
            # Existing verified tag determines source. Leave unused target_commitish at its
            # default: older workflow contents must not require a wider API workflow permission.
            "name": f"EwP Transcripts {version}",
            "body": body,
            "draft": True,
            "prerelease": False,
        },
    )
    identifier = draft.get("id")
    release.require(
        type(identifier) is int and identifier > 0 and draft.get("draft") is True,
        "Draft creation could not be confirmed",
    )
    print("Stage: upload-draft-assets")
    run_gh(
        ["gh", "release", "upload", tag, "--repo", release.REPOSITORY]
        + [str(files[name].absolute()) for name in sorted(files)]
    )
    uploaded = api(f"releases/{identifier}")
    release.require(
        uploaded.get("draft") is True
        and uploaded.get("tag_name") == tag
        and {a.get("name") for a in uploaded.get("assets", [])} == set(files)
        and len(uploaded.get("assets", [])) == len(files),
        "Uploaded draft asset coverage mismatch; draft left unpublished",
    )
    release.require(
        all(
            asset.get("state") == "uploaded"
            and asset.get("size") == files[asset["name"]].stat().st_size
            for asset in uploaded["assets"]
        ),
        "Uploaded asset size/state mismatch; draft left unpublished",
    )
    # Read back actual server bytes before publication; never trust an upload-success message.
    print("Stage: verify-server-bytes")
    with tempfile.TemporaryDirectory(prefix="ewp-publication-readback-") as temporary:
        readback = Path(temporary)
        for name in sorted(files):
            target = readback / name
            run_gh(
                [
                    "gh",
                    "release",
                    "download",
                    tag,
                    "--repo",
                    release.REPOSITORY,
                    "--pattern",
                    name,
                    "--output",
                    str(target),
                ]
            )
            release.require(
                release.digest(target) == hashes[name], "Uploaded asset digest mismatch"
            )
        payload = readback / "payload"
        payload.mkdir()
        for name in release.payload_names(version) | {release.MANIFEST}:
            (readback / name).rename(payload / name)
        release.verify(payload, readback / release.BUNDLE, version, expected["source_commit"])
    release.require(
        tag_source(tag) == expected["source_commit"]
        and all(release.digest(path) == hashes[name] for name, path in files.items()),
        "Final tag/local bytes changed; draft left unpublished",
    )
    print("Stage: publish-verified-draft")
    published = api(f"releases/{identifier}", data={"draft": False}, patch=True)
    release.require(
        published.get("draft") is False
        and published.get("tag_name") == tag
        and isinstance(published.get("published_at"), str)
        and tag_source(tag) == expected["source_commit"],
        "Publication state unknown; inspect manually",
    )
    release.write_json(
        receipt,
        {
            "schema": "ewp-release-publication-v1",
            "version": version,
            "source_commit": expected["source_commit"],
            "candidate_run_id": expected["run_id"],
            "publication_run_id": os.environ["GITHUB_RUN_ID"],
            "publication_source_commit": os.environ["GITHUB_SHA"],
            "publication_workflow": WORKFLOW,
            "approved_by": os.environ["GITHUB_ACTOR"],
            "release_id": identifier,
            "published_at": published.get("published_at"),
            "url": published.get("html_url"),
            "assets": hashes,
            "signing": "unsigned",
            "draft_readback_verified": True,
            "anonymous_public_downloads": "pending separate post-publication check",
        },
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("resolve", "check", "publish"))
    parser.add_argument("--version", required=True)
    parser.add_argument("--directory", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--approve", action="store_true")
    args = parser.parse_args()
    try:
        expected = index(args.version)
        if args.command == "resolve":
            release.write_json(args.output, expected)
            if output := os.environ.get("GITHUB_OUTPUT"):
                with Path(output).open("a") as stream:
                    stream.write(f"run_id={expected['run_id']}\n")
        else:
            release.require(args.directory is not None, "Candidate directory required")
            if args.command == "publish":
                release.require(args.approve, "Explicit publication approval required")
                publish(args.directory, expected, args.output)
            else:
                files = candidate(args.directory, expected)
                release.write_json(
                    args.output,
                    {
                        "result": "PASS_CANDIDATE_ONLY",
                        "assets": {name: release.digest(path) for name, path in files.items()},
                        "publication": False,
                    },
                )
        print("PASS: requested release operation completed.")
        return 0
    except release.ReleaseError as error:
        print(f"FAIL: {error}. No overwrite or automatic retry is permitted.")
        return 2
    except (ValueError, OSError, KeyError, TypeError, AttributeError, subprocess.SubprocessError):
        print("FAIL: publication stopped; inspect workflow/draft state before retrying.")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
