"""Exercise final-byte/provenance boundaries without real credentials or hosted attestations."""

from __future__ import annotations

import hashlib
import importlib.util
import io
import json
import stat
import sys
import tarfile
import zipfile
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "release_artifacts", ROOT / "tools/release_artifacts.py"
)
assert SPEC and SPEC.loader
release = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = release
SPEC.loader.exec_module(release)
VERSION = "1.2.3"
SOURCE = "a" * 40


def bundle(path: Path, platform: str, *, source: str = SOURCE, unsafe: str | None = None):
    files = {"control/manager.py": b"# synthetic control", "app/code.py": b"# synthetic app"}
    if unsafe:
        files[unsafe] = b"synthetic-private-canary"
    meta = {
        "format": 1,
        "version": VERSION,
        "source_commit": source,
        "source_dirty": False,
        "platform": platform,
        "sha256": {n: hashlib.sha256(v).hexdigest() for n, v in files.items()},
    }
    with zipfile.ZipFile(path, "w") as z:
        for name, data in files.items():
            info = zipfile.ZipInfo(name)
            info.external_attr = (stat.S_IFREG | 0o644) << 16
            z.writestr(info, data)
        z.writestr("bundle.json", json.dumps(meta))
    return files


def tar_bundle(path: Path, zipped: Path, files: dict[str, bytes], *, link=False):
    with tarfile.open(path, "w:gz") as tar:
        for name, data in {
            "control/manager.py": files["control/manager.py"],
            "bundle.zip": zipped.read_bytes(),
        }.items():
            info = tarfile.TarInfo(name)
            info.size = len(data)
            if link:
                info.type = tarfile.SYMTYPE
                info.linkname = "../outside"
            tar.addfile(info, io.BytesIO(data) if not link else None)


def refresh_checksums(directory: Path):
    names = release.payload_names(VERSION) - {"SHA256SUMS.txt", "README.txt"}
    (directory / "SHA256SUMS.txt").write_text(
        "".join(f"{release.digest(directory / n)}  {n}\n" for n in sorted(names))
    )


@pytest.fixture
def candidate(tmp_path):
    directory = tmp_path / "payload"
    directory.mkdir()
    bundle(directory / f"EwP-{VERSION}-windows-x64.zip", "windows-x64")
    ubuntu = directory / f"EwP-{VERSION}-ubuntu-x64.zip"
    files = bundle(ubuntu, "ubuntu-x64")
    tar = directory / f"EwP-{VERSION}-ubuntu-x64.tar.gz"
    tar_bundle(tar, ubuntu, files)
    (directory / f"EwP-Setup-{VERSION}.exe").write_bytes(b"MZ-synthetic-not-a-real-PE")
    windows = directory / f"EwP-{VERSION}-windows-x64.zip"
    for extension in ("ps1", "sh"):
        (directory / f"Install-EwP-{VERSION}.{extension}").write_text(
            (ROOT / f"installer/bootstrap.{extension}.in")
            .read_text()
            .replace("@VERSION@", VERSION)
            .replace("@WINDOWS_SHA@", release.digest(windows))
            .replace("@UBUNTU_SHA@", release.digest(tar))
        )
    (directory / "README.txt").write_text(f"Version {VERSION}; unsigned synthetic candidate\n")
    refresh_checksums(directory)
    return directory


@pytest.fixture(autouse=True)
def synthetic_verifier_version(monkeypatch):
    monkeypatch.setattr(release, "check_cli_version", lambda: "2.106.0")


@pytest.mark.parametrize("value", [b"gh version 2.101.0", b"gh version 2.99.9", b"unknown"])
def test_unpatched_or_unknown_verifier_is_rejected(value):
    with pytest.raises(release.ReleaseError):
        release.parse_cli_version(value)


def test_current_and_minimum_patched_verifiers_are_recognized():
    assert (
        release.parse_cli_version(b"gh version 2.102.0 (2026-09-30)\nhttps://github.com/cli/cli")
        == "2.102.0"
    )
    assert release.parse_cli_version(b"gh version 2.106.0 (2026-11-25)") == "2.106.0"


def prepare(candidate, tmp_path):
    release.prepare(
        candidate,
        tmp_path / "subjects.sha256",
        VERSION,
        release.BuildContext(SOURCE, release.SOURCE_REF, "123", "1"),
        release.payload_fingerprint(candidate, VERSION),
    )
    proof = tmp_path / "attestation.sigstore.json"
    proof.write_text('{"synthetic":true}')
    return proof


def fake_verifier(calls):
    def run(command):
        calls.append(command)
        path = Path(command[3])
        return json.dumps(
            [
                {
                    "verificationResult": {
                        "statement": {
                            "predicateType": release.PREDICATE,
                            "subject": [
                                {"name": path.name, "digest": {"sha256": release.digest(path)}}
                            ],
                        }
                    }
                }
            ]
        ).encode()

    return run


def test_prepare_and_verify_bound_final_bytes(candidate, tmp_path, monkeypatch):
    proof = prepare(candidate, tmp_path)
    calls = []
    monkeypatch.setattr(release, "checked_gh", fake_verifier(calls))
    result = release.verify(candidate, proof, VERSION, SOURCE)
    assert result["result"] == "PASS" and len(result["verified"]) == len(calls) == 9
    for command in calls:
        for option, value in [
            ("--repo", release.REPOSITORY),
            ("--signer-digest", SOURCE),
            ("--source-digest", SOURCE),
            ("--source-ref", release.SOURCE_REF),
            ("--signer-workflow", f"{release.REPOSITORY}/{release.WORKFLOW}"),
        ]:
            assert command[command.index(option) + 1] == value
        assert "--deny-self-hosted-runners" in command
        assert "--bundle" in command
    assert len((tmp_path / "subjects.sha256").read_text().splitlines()) == 9
    assert release.read_json(candidate / release.MANIFEST)["source_commit"] == SOURCE


@pytest.mark.parametrize("mutation", ["extra", "missing", "corrupt", "symlink", "bootstrap"])
def test_payload_rejects_unexpected_or_changed_files(candidate, mutation, tmp_path):
    exe = candidate / f"EwP-Setup-{VERSION}.exe"
    if mutation == "extra":
        (candidate / "PRIVATE-session.json").write_text("synthetic-canary")
    elif mutation == "missing":
        exe.unlink()
    elif mutation == "corrupt":
        exe.write_bytes(b"MZ changed")
    elif mutation == "symlink":
        outside = tmp_path / "outside"
        outside.write_bytes(exe.read_bytes())
        exe.unlink()
        exe.symlink_to(outside)
    else:
        (candidate / f"Install-EwP-{VERSION}.sh").write_text(f"# {VERSION} wrong hashes")
        refresh_checksums(candidate)
    with pytest.raises(release.ReleaseError):
        release.validate_payload(candidate, VERSION, SOURCE)


@pytest.mark.parametrize(
    "member", ["../escape", "/absolute", "control/../escape", "control\\bad", "C:/outside"]
)
def test_bundle_paths_cannot_escape_or_introduce_alternate_path_syntax(tmp_path, member):
    path = tmp_path / "bad.zip"
    bundle(path, "windows-x64", unsafe=member)
    with pytest.raises(release.ReleaseError):
        release.validate_zip(path, VERSION, SOURCE, "windows-x64")
    assert not (tmp_path / "escape").exists()


def test_bundle_source_mismatch_fails_even_with_recomputed_outer_hash(candidate):
    bundle(candidate / f"EwP-{VERSION}-windows-x64.zip", "windows-x64", source="b" * 40)
    refresh_checksums(candidate)
    with pytest.raises(release.ReleaseError, match="source/version"):
        release.validate_payload(candidate, VERSION, SOURCE)


def test_tar_links_never_extracted(candidate):
    ubuntu = candidate / f"EwP-{VERSION}-ubuntu-x64.zip"
    tar = candidate / f"EwP-{VERSION}-ubuntu-x64.tar.gz"
    tar_bundle(tar, ubuntu, {"control/manager.py": b"# synthetic control"}, link=True)
    with pytest.raises(release.ReleaseError):
        release.validate_tar(tar, ubuntu, {"control/manager.py": "b" * 64})


def test_checksum_duplicate_and_json_duplicate_fail_closed(candidate):
    path = candidate / "SHA256SUMS.txt"
    path.write_text(path.read_text() + path.read_text().splitlines()[0] + "\n")
    with pytest.raises(release.ReleaseError, match="Duplicate checksum"):
        release.read_checksums(
            path, release.payload_names(VERSION) - {"README.txt", "SHA256SUMS.txt"}
        )
    with pytest.raises(release.ReleaseError, match="Duplicate JSON"):
        release.json_bytes(b'{"source_dirty":false,"source_dirty":true}')


def test_expected_source_is_not_taken_on_trust_from_manifest(candidate, tmp_path, monkeypatch):
    proof = prepare(candidate, tmp_path)
    monkeypatch.setattr(release, "checked_gh", lambda c: pytest.fail("must reject before verifier"))
    with pytest.raises(release.ReleaseError):
        release.verify(candidate, proof, VERSION, "b" * 40)


@pytest.mark.parametrize(
    "response",
    [
        [],
        [{"verificationResult": {}}],
        [
            {
                "verificationResult": {
                    "statement": {
                        "predicateType": release.PREDICATE,
                        "subject": [{"digest": {"sha256": "b" * 64}}],
                    }
                }
            }
        ],
    ],
)
def test_success_exit_alone_is_not_a_verified_subject(candidate, tmp_path, monkeypatch, response):
    proof = prepare(candidate, tmp_path)
    monkeypatch.setattr(release, "checked_gh", lambda c: json.dumps(response).encode())
    with pytest.raises(release.ReleaseError):
        release.verify(candidate, proof, VERSION, SOURCE)


@pytest.mark.parametrize("target", ["file", "bundle"])
def test_changed_already_verified_file_or_bundle_prevents_final_pass(
    candidate, tmp_path, monkeypatch, target
):
    proof = prepare(candidate, tmp_path)
    calls = []
    ordinary = fake_verifier(calls)
    first = None

    def mutate(command):
        nonlocal first
        result = ordinary(command)
        if first is None:
            first = Path(command[3])
        elif len(calls) == 9:
            path = first if target == "file" else proof
            path.write_bytes(path.read_bytes() + b"changed-after-its-own-check")
        return result

    monkeypatch.setattr(release, "checked_gh", mutate)
    with pytest.raises(release.ReleaseError, match="changed during"):
        release.verify(candidate, proof, VERSION, SOURCE)


def test_index_reverifies_instead_of_trusting_a_saved_pass(candidate, tmp_path, monkeypatch):
    proof = prepare(candidate, tmp_path)
    (tmp_path / "old-pass.json").write_text('{"result":"PASS"}')
    calls = []
    monkeypatch.setattr(release, "checked_gh", fake_verifier(calls))
    out = tmp_path / "releases" / VERSION
    release.stage_index(candidate, proof, out, VERSION, SOURCE)
    result = release.read_json(out / "release.json")
    assert len(calls) == 9
    assert result["status"] == "unpublished-candidate" and not result["publication_approved"]
    assert len(result["assets"]) == 10
    with pytest.raises(release.ReleaseError, match="already exists"):
        release.stage_index(candidate, proof, out, VERSION, SOURCE)


@pytest.mark.parametrize(
    "field,value",
    [
        ("GITHUB_REPOSITORY", "other/fork"),
        ("GITHUB_EVENT_NAME", "pull_request"),
        ("GITHUB_REF", "refs/heads/untrusted"),
        ("RUNNER_ENVIRONMENT", "self-hosted"),
        ("GITHUB_RUN_ID", "0"),
        ("GITHUB_WORKFLOW_REF", "other/workflow"),
    ],
)
def test_only_trusted_main_hosted_context_is_eligible(field, value):
    env = {
        "GITHUB_ACTIONS": "true",
        "GITHUB_REPOSITORY": release.REPOSITORY,
        "GITHUB_EVENT_NAME": "push",
        "GITHUB_REF": release.SOURCE_REF,
        "GITHUB_SHA": SOURCE,
        "GITHUB_RUN_ID": "123",
        "GITHUB_RUN_ATTEMPT": "1",
        "RUNNER_ENVIRONMENT": "github-hosted",
        "GITHUB_WORKFLOW_REF": f"{release.REPOSITORY}/{release.WORKFLOW}@{release.SOURCE_REF}",
    }
    assert release.github_context(env).source_commit == SOURCE
    env[field] = value
    with pytest.raises(release.ReleaseError):
        release.github_context(env)


def test_workflow_gates_provenance_after_native_tests_with_least_permissions():
    workflow = yaml.load((ROOT / release.WORKFLOW).read_text(), Loader=yaml.BaseLoader)
    assert workflow["permissions"] == {"contents": "read"}
    assert "PYTHONPATH" not in workflow.get("env", {})
    jobs = workflow["jobs"]
    source_tests = next(s for s in jobs["build"]["steps"] if "without ML" in s.get("name", ""))
    assert source_tests["env"]["PYTHONPATH"] == "${{ github.workspace }}/src"
    assert "PYTHONPATH" not in jobs["windows-startup"].get("env", {})
    assert "id-token" not in jobs["build"].get("permissions", {})
    assert "id-token" not in jobs["windows-startup"].get("permissions", {})
    attest = jobs["attest"]
    assert set(attest["needs"]) == {"build", "windows-startup"}
    assert attest["permissions"] == {
        "contents": "read",
        "id-token": "write",
        "attestations": "write",
    }
    assert "Polikles/ewp-transcripts" in attest["if"] and "refs/heads/main" in attest["if"]
    for job in jobs.values():
        assert job["runs-on"] in {"ubuntu-latest", "windows-latest"}
        assert "contents: write" not in str(job)
        for step in job["steps"]:
            if "uses" in step:
                assert re_full_action_pin(step["uses"])
    steps = attest["steps"]
    action = next(s for s in steps if s.get("uses", "").startswith("actions/attest@"))
    assert "subject-checksums" in action["with"]
    assert "subject-path" not in action["with"]
    assert any("release_artifacts.py index" in s.get("run", "") for s in steps)
    assert not any("gh release" in s.get("run", "") for s in steps)


def re_full_action_pin(value):
    import re

    return re.fullmatch(r"[A-Za-z0-9._/-]+@[a-f0-9]{40}", value) is not None


def test_changed_and_rehashed_download_cannot_cross_build_job_fingerprint(candidate, tmp_path):
    original = release.payload_fingerprint(candidate, VERSION)
    (candidate / f"EwP-Setup-{VERSION}.exe").write_bytes(b"MZ-replaced-whole-download")
    refresh_checksums(candidate)
    # Internal checksums alone could now pass; the independent producer output must not.
    release.validate_payload(candidate, VERSION, SOURCE)
    with pytest.raises(release.ReleaseError, match="original build-job"):
        release.prepare(
            candidate,
            tmp_path / "subjects.sha256",
            VERSION,
            release.BuildContext(SOURCE, release.SOURCE_REF, "123", "1"),
            original,
        )
    assert not (candidate / release.MANIFEST).exists()


def test_verifier_failure_never_creates_a_version_index(candidate, tmp_path, monkeypatch):
    proof = prepare(candidate, tmp_path)

    def failed(command):
        raise release.ReleaseError("GitHub cryptographic verification failed")

    monkeypatch.setattr(release, "checked_gh", failed)
    output = tmp_path / "index" / VERSION
    with pytest.raises(release.ReleaseError, match="cryptographic verification failed"):
        release.stage_index(candidate, proof, output, VERSION, SOURCE)
    assert not output.exists()
