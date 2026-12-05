"""Owner approval and draft/readback failure boundaries; no real release or network writes."""

import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
try:
    spec = importlib.util.spec_from_file_location(
        "ewp_publication", ROOT / "tools/publish_release.py"
    )
    assert spec and spec.loader
    publisher = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(publisher)
finally:
    sys.path.pop(0)
release = publisher.release
VERSION, SOURCE = "0.27.0", "a" * 40


def environment():
    return {
        "GITHUB_ACTIONS": "true",
        "GITHUB_REPOSITORY": release.REPOSITORY,
        "GITHUB_SERVER_URL": "https://github.com",
        "GITHUB_EVENT_NAME": "workflow_dispatch",
        "GITHUB_REF": release.SOURCE_REF,
        "RUNNER_ENVIRONMENT": "github-hosted",
        "GITHUB_ACTOR": "Polikles",
        "GITHUB_TRIGGERING_ACTOR": "Polikles",
        "GITHUB_WORKFLOW_REF": f"{release.REPOSITORY}/{publisher.WORKFLOW}@{release.SOURCE_REF}",
        "GITHUB_RUN_ID": "60",
        "GITHUB_SHA": "c" * 40,
    }


@pytest.fixture
def reviewed(tmp_path, monkeypatch):
    checkout, candidate = tmp_path / "checkout", tmp_path / "candidate"
    folder = checkout / "releases" / VERSION
    folder.mkdir(parents=True)
    files = {}
    for name in sorted(release.payload_names(VERSION) | {release.MANIFEST, release.BUNDLE}):
        path = candidate / ("provenance" if name == release.BUNDLE else "payload") / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(("synthetic-" + name).encode())
        files[name] = path
    value = {
        "schema": "ewp-release-index-v1",
        "version": VERSION,
        "tag": f"v{VERSION}",
        "repository": release.REPOSITORY,
        "workflow": release.WORKFLOW,
        "source_ref": release.SOURCE_REF,
        "source_commit": SOURCE,
        "run_id": "50",
        "run_attempt": "1",
        "signing": "unsigned",
        "status": "unpublished-candidate",
        "publication_approved": False,
        "assets": [
            {
                "name": name,
                "sha256": release.digest(path),
                "url": f"https://github.com/{release.REPOSITORY}/releases/download/v{VERSION}/{name}",
            }
            for name, path in files.items()
        ],
    }
    release.write_json(folder / "release.json", value)
    (folder / "RELEASE_BODY.md").write_text(f"EwP {VERSION}; unsigned; reviewed limits")
    staged = candidate / "index" / VERSION
    staged.mkdir(parents=True)
    release.write_json(staged / "release.json", value)
    checksum = staged / publisher.CHECKSUMS
    checksum.write_text(
        "".join(f"{release.digest(path)}  {name}\n" for name, path in files.items())
    )
    files[publisher.CHECKSUMS] = checksum
    monkeypatch.setattr(publisher, "ROOT", checkout)
    monkeypatch.setattr(release, "verify", lambda *a: {"run_id": "50", "run_attempt": "1"})
    monkeypatch.setattr(release, "check_cli_version", lambda: "2.106.0")
    for key, value_env in environment().items():
        monkeypatch.setenv(key, value_env)
    return candidate, value, files, folder


@pytest.mark.parametrize(
    "field,value",
    [
        ("status", "published"),
        ("publication_approved", True),
        ("source_commit", "not-a-sha"),
        ("source_ref", "refs/heads/other"),
        ("run_id", "0"),
        ("repository", "other/repo"),
        ("signing", "signed"),
        ("signing", ""),
    ],
)
def test_unreviewed_or_published_index_fails_before_network(reviewed, field, value):
    _, meta, _, folder = reviewed
    meta[field] = value
    (folder / "release.json").write_text(json.dumps(meta))
    with pytest.raises((release.ReleaseError, TypeError)):
        publisher.index(VERSION)


@pytest.mark.parametrize("change", ["duplicate", "missing", "external-url", "digest"])
def test_exact_asset_identity_required(reviewed, change):
    _, meta, _, folder = reviewed
    if change == "duplicate":
        meta["assets"][-1] = meta["assets"][0]
    elif change == "missing":
        meta["assets"].pop()
    elif change == "external-url":
        meta["assets"][0]["url"] = "https://example.invalid/elsewhere"
    else:
        meta["assets"][0]["sha256"] = "z" * 64
    (folder / "release.json").write_text(json.dumps(meta))
    with pytest.raises(release.ReleaseError):
        publisher.index(VERSION)


@pytest.mark.parametrize(
    "field,value",
    [
        ("GITHUB_ACTOR", "another-user"),
        ("GITHUB_TRIGGERING_ACTOR", "another-user"),
        ("GITHUB_EVENT_NAME", "push"),
        ("GITHUB_REF", "refs/tags/v0.27.0"),
        ("RUNNER_ENVIRONMENT", "self-hosted"),
        ("GITHUB_SERVER_URL", "https://other.invalid"),
    ],
)
def test_only_explicit_owner_main_dispatch_is_eligible(field, value):
    env = environment()
    publisher.owner_context(env)
    env[field] = value
    with pytest.raises(release.ReleaseError):
        publisher.owner_context(env)


@pytest.mark.parametrize("change", ["payload", "observed-index", "checksum"])
def test_downloaded_candidate_cannot_replace_the_reviewed_identity(reviewed, change):
    directory, meta, files, _ = reviewed
    if change == "payload":
        files["README.txt"].write_text("replacement")
    elif change == "observed-index":
        value = {**meta, "source_commit": "b" * 40}
        (directory / "index" / VERSION / "release.json").write_text(json.dumps(value))
    else:
        files[publisher.CHECKSUMS].write_text("0" * 64 + "  README.txt\n")
    with pytest.raises(release.ReleaseError):
        publisher.candidate(directory, meta)


def simulation(reviewed, monkeypatch, failure=None, create_tag=False):
    directory, meta, files, _ = reviewed
    operations = []
    monkeypatch.setattr(publisher, "candidate", lambda *a: files)
    tag_state = [None if create_tag else SOURCE]
    monkeypatch.setattr(
        publisher, "tag_source", lambda tag: "b" * 40 if failure == "tag" else tag_state[0]
    )

    def api(endpoint, *, data=None, patch=False):
        operations.append((endpoint, data, patch))
        if endpoint.startswith("actions/runs/"):
            return {
                "head_sha": SOURCE,
                "head_branch": "main",
                "status": "completed",
                "conclusion": "failure" if failure == "run" else "success",
                "event": "push",
                "run_attempt": 1,
                "head_repository": {"full_name": release.REPOSITORY},
            }
        if endpoint.startswith("releases?"):
            return [{"tag_name": meta["tag"]}] if failure == "exists" else []
        if endpoint == "git/refs":
            assert data == {"ref": f"refs/tags/v{VERSION}", "sha": SOURCE}
            tag_state[0] = SOURCE
            return {"ref": data["ref"]}
        if endpoint == "releases":
            assert data["draft"] is True and "target_commitish" not in data
            return {"id": 42, "draft": True}
        assert endpoint == "releases/42"
        if patch:
            assert any(op[0] == "cryptographic-readback" for op in operations)
            assert data == {"draft": False}
            return {
                "draft": False,
                "tag_name": meta["tag"],
                "published_at": "2026-12-03T00:00:00Z",
                "html_url": "https://github.com/release",
            }
        return {
            "draft": True,
            "tag_name": meta["tag"],
            "assets": [
                {
                    "name": name,
                    "state": "uploaded",
                    "size": path.stat().st_size + (failure == "size"),
                }
                for name, path in files.items()
            ],
        }

    def gh(command):
        operations.append(("gh", command, False))
        assert "--clobber" not in command and "delete" not in command
        if command[2] == "download":
            name, target = command[command.index("--pattern") + 1], Path(command[-1])
            shutil.copyfile(files[name], target)
            if failure == "download":
                target.write_bytes(b"corrupt-server-bytes")
        return b""

    def verify(*args):
        operations.append(("cryptographic-readback", None, False))
        if failure == "crypto":
            raise release.ReleaseError("Synthetic signature verification rejection")
        return {}

    monkeypatch.setattr(publisher, "api", api)
    monkeypatch.setattr(publisher, "run_gh", gh)
    monkeypatch.setattr(release, "verify", verify)
    return directory, meta, operations


@pytest.mark.parametrize("failure", ["run", "exists", "tag", "size", "download", "crypto"])
def test_failure_never_publishes_or_overwrites_a_release(reviewed, tmp_path, monkeypatch, failure):
    directory, meta, operations = simulation(reviewed, monkeypatch, failure)
    receipt = tmp_path / "publication.json"
    with pytest.raises(release.ReleaseError):
        publisher.publish(directory, meta, receipt)
    assert not any(patch for _, _, patch in operations)
    assert not receipt.exists()
    if failure in {"run", "exists", "tag"}:
        assert not any(endpoint == "releases" for endpoint, _, _ in operations)


def test_publish_requires_exact_server_bytes_and_crypto_before_releasing(
    reviewed, tmp_path, monkeypatch
):
    directory, meta, operations = simulation(reviewed, monkeypatch)
    receipt = tmp_path / "publication.json"
    publisher.publish(directory, meta, receipt)
    result = json.loads(receipt.read_text())
    assert result["source_commit"] == SOURCE and result["draft_readback_verified"] is True
    assert result["approved_by"] == "Polikles" and len(result["assets"]) == 11
    assert sum(patch for _, _, patch in operations) == 1


def test_approved_concise_0282_body_publishes_without_a_signing_keyword(
    reviewed, tmp_path, monkeypatch
):
    body = (ROOT / "releases/0.28.2/RELEASE_BODY.md").read_text()
    assert "unsigned" not in body.lower()
    # Exercise the actual approved copy through the synthetic draft/readback sequence.
    # The fixture has its own version and never performs a real GitHub operation.
    (reviewed[3] / "RELEASE_BODY.md").write_text(body.replace("0.28.2", VERSION))
    directory, meta, operations = simulation(reviewed, monkeypatch)
    receipt = tmp_path / "publication.json"
    publisher.publish(directory, meta, receipt)
    draft = next(data for endpoint, data, _ in operations if endpoint == "releases")
    assert draft["body"] == body.replace("0.28.2", VERSION)
    assert json.loads(receipt.read_text())["signing"] == "unsigned"
    assert sum(patch for _, _, patch in operations) == 1


@pytest.mark.parametrize("body", ["", "  \n", "EwP 9.99.99; unsigned; different version"])
def test_missing_or_wrong_version_body_stops_before_draft_creation(
    reviewed, tmp_path, monkeypatch, body
):
    (reviewed[3] / "RELEASE_BODY.md").write_text(body)
    directory, meta, operations = simulation(reviewed, monkeypatch)
    receipt = tmp_path / "publication.json"
    with pytest.raises(release.ReleaseError, match="Reviewed release body required"):
        publisher.publish(directory, meta, receipt)
    assert not any(endpoint == "releases" or patch for endpoint, _, patch in operations)
    assert not receipt.exists()


def test_missing_tag_stops_before_creating_any_public_ref_or_draft(reviewed, tmp_path, monkeypatch):
    directory, meta, operations = simulation(reviewed, monkeypatch, create_tag=True)
    with pytest.raises(release.ReleaseError, match="Owner-approved tag"):
        publisher.publish(directory, meta, tmp_path / "publication.json")
    endpoints = [operation[0] for operation in operations]
    assert "git/refs" not in endpoints and "releases" not in endpoints


def test_old_publisher_cli_stops_before_any_api_write(reviewed, tmp_path, monkeypatch):
    monkeypatch.setattr(release, "check_cli_version", lambda: "2.105.0")
    monkeypatch.setattr(publisher, "api", lambda *a, **k: pytest.fail("No API call was authorized"))
    with pytest.raises(release.ReleaseError, match="2.106.0"):
        publisher.publish(reviewed[0], reviewed[1], tmp_path / "publication.json")


@pytest.mark.parametrize("loop", [False, True])
def test_tag_peeling_uses_exact_ref_and_has_a_nesting_limit(monkeypatch, loop):
    def api(endpoint):
        if endpoint.startswith("git/matching-refs/"):
            return [
                {"ref": f"refs/tags/v{VERSION}1", "object": {"type": "commit", "sha": "c" * 40}},
                {"ref": f"refs/tags/v{VERSION}", "object": {"type": "tag", "sha": "b" * 40}},
            ]
        return {"object": {"type": "tag" if loop else "commit", "sha": SOURCE}}

    monkeypatch.setattr(publisher, "api", api)
    if loop:
        with pytest.raises(release.ReleaseError, match="nesting"):
            publisher.tag_source(f"v{VERSION}")
    else:
        assert publisher.tag_source(f"v{VERSION}") == SOURCE


def test_publication_requires_approval_flag_even_in_owner_context(reviewed, tmp_path, monkeypatch):
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "publisher",
            "publish",
            "--version",
            VERSION,
            "--directory",
            str(reviewed[0]),
            "--output",
            str(tmp_path / "receipt"),
        ],
    )
    monkeypatch.setattr(publisher, "publish", lambda *a: pytest.fail("No approval was supplied"))
    assert publisher.main() == 2
    assert not (tmp_path / "receipt").exists()


def test_manual_workflow_never_publishes_on_push_or_with_default_approval():
    workflow = yaml.load((ROOT / publisher.WORKFLOW).read_text(), Loader=yaml.BaseLoader)
    assert set(workflow["on"]) == {"workflow_dispatch"}
    approval = workflow["on"]["workflow_dispatch"]["inputs"]["approve_publication"]
    assert approval["type"] == "boolean" and approval["default"] == "false"
    assert workflow["permissions"] == {"contents": "read"}
    assert workflow["concurrency"]["cancel-in-progress"] == "false"
    job = workflow["jobs"]["publish"]
    assert job["permissions"] == {"contents": "write", "actions": "read"}
    assert job["runs-on"] == "ubuntu-latest"
    for marker in [
        "inputs.approve_publication",
        "repository.private == false",
        "refs/heads/main",
        "github.actor == github.repository_owner",
        "github.triggering_actor == github.repository_owner",
    ]:
        assert marker in job["if"]
    for step in job["steps"]:
        if "uses" in step:
            assert len(step["uses"].split("@", 1)[1]) == 40
        if "run" in step:
            assert "${{ inputs." not in step["run"]


@pytest.mark.parametrize(
    "command,timeout",
    [(["gh", "api", "example"], 120), (["gh", "release", "upload", "v0.27.0"], 600)],
)
def test_release_commands_have_bounded_transfer_deadlines(command, timeout, monkeypatch):
    def run(actual, **kwargs):
        assert actual == command and kwargs["timeout"] == timeout
        kwargs["stdout"].write(b"{}")
        return subprocess.CompletedProcess(actual, 0)

    monkeypatch.setattr(publisher.subprocess, "run", run)
    assert publisher.run_gh(command) == b"{}"


def test_release_command_failure_never_discloses_untrusted_error_text(monkeypatch, capsys):
    def run(command, **kwargs):
        kwargs["stderr"].write(b"synthetic-PAT-must-not-be-printed")
        return subprocess.CompletedProcess(command, 1)

    monkeypatch.setattr(publisher.subprocess, "run", run)
    with pytest.raises(release.ReleaseError, match="release command failed") as failure:
        publisher.run_gh(["gh", "release", "upload", "v0.27.0"])
    assert "synthetic-PAT" not in str(failure.value) + capsys.readouterr().out
