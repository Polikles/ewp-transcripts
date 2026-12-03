"""Validate release bytes, verify GitHub provenance, and prepare an unpublished index.

No installation, credentials, signing keys, Git/API mutation or release publication.
Only GitHub's verifier performs cryptographic verification; JSON inspection alone is not proof.
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import re
import stat
import subprocess
import tarfile
import tempfile
import zipfile
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

REPOSITORY = "Polikles/ewp-transcripts"
WORKFLOW = ".github/workflows/distribution.yml"
SOURCE_REF = "refs/heads/main"
MANIFEST = "release-manifest.json"
BUNDLE = "attestation.sigstore.json"
PREDICATE = "https://slsa.dev/provenance/v1"
MAX_JSON = 16 * 1024 * 1024
MAX_FILE = 2 * 1024**3
MAX_UNPACKED = 4 * 1024**3


class ReleaseError(ValueError):
    """A fixed release-validation error safe to show in build logs."""


def require(value: object, message: str) -> None:
    if not value:
        raise ReleaseError(message)


def valid_version(value: str) -> str:
    require(
        re.fullmatch(r"(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)", value), "Invalid version"
    )
    return value


def valid_source(value: str) -> str:
    require(re.fullmatch(r"[a-f0-9]{40}", value), "Invalid source commit")
    return value


def plain(path: Path) -> Path:
    for parent in (path, *path.parents):
        require(not parent.is_symlink(), "Linked path is not a release input")
    return path


def regular(path: Path, limit: int = MAX_FILE) -> Path:
    plain(path)
    info = path.stat()
    require(stat.S_ISREG(info.st_mode) and info.st_size <= limit, "Invalid release file")
    return path


def digest(path: Path) -> str:
    with regular(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def unique_object(items: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in items:
        require(key not in result, "Duplicate JSON property")
        result[key] = value
    return result


def json_bytes(data: bytes) -> dict[str, Any]:
    require(len(data) <= MAX_JSON, "JSON size limit")
    value = json.loads(data, object_pairs_hook=unique_object)
    require(isinstance(value, dict), "JSON object required")
    return value


def read_json(path: Path) -> dict[str, Any]:
    return json_bytes(regular(path, MAX_JSON).read_bytes())


def write_json(path: Path, value: object) -> None:
    plain(path)
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(value, stream, indent=2, sort_keys=True)
        stream.write("\n")


def payload_names(version: str) -> set[str]:
    valid_version(version)
    return {
        f"EwP-{version}-windows-x64.zip",
        f"EwP-{version}-ubuntu-x64.zip",
        f"EwP-{version}-ubuntu-x64.tar.gz",
        f"EwP-Setup-{version}.exe",
        f"Install-EwP-{version}.ps1",
        f"Install-EwP-{version}.sh",
        "SHA256SUMS.txt",
        "README.txt",
    }


def checked_entries(directory: Path, names: set[str]) -> None:
    plain(directory)
    require(directory.is_dir(), "Release directory required")
    require({p.name for p in directory.iterdir()} == names, "Unexpected or missing release member")
    for name in names:
        regular(directory / name)


def read_checksums(path: Path, expected: set[str]) -> dict[str, str]:
    result: dict[str, str] = {}
    for line in regular(path, 65536).read_text(encoding="ascii").splitlines():
        match = re.fullmatch(r"([a-f0-9]{64})  ([A-Za-z0-9][A-Za-z0-9.\-]*)", line)
        require(match, "Malformed checksum line")
        assert match
        sha, name = match.groups()
        require(name not in result, "Duplicate checksum member")
        result[name] = sha
    require(set(result) == expected, "Checksum coverage mismatch")
    return result


def safe_archive_name(name: str) -> bool:
    return (
        bool(name)
        and not any(p in {"", ".", ".."} for p in name.split("/"))
        and not any(c in name for c in "\\:\x00\r\n")
    )


def validate_zip(path: Path, version: str, source: str, platform: str) -> dict[str, str]:
    with zipfile.ZipFile(regular(path)) as archive:
        entries = archive.infolist()
        require(0 < len(entries) <= 5000, "Bundle entry count limit")
        names = [entry.filename for entry in entries]
        require(len(set(n.casefold() for n in names)) == len(names), "Duplicate bundle path")
        require("bundle.json" in names, "Bundle manifest missing")
        require(archive.getinfo("bundle.json").file_size <= MAX_JSON, "Bundle manifest size limit")
        meta = json_bytes(archive.read("bundle.json"))
        require(
            type(meta.get("format")) is int
            and meta.get("format") == 1
            and meta.get("version") == version
            and meta.get("source_commit") == source
            and meta.get("source_dirty") is False
            and meta.get("platform") == platform,
            "Bundle source/version/clean-state mismatch",
        )
        hashes = meta.get("sha256")
        require(isinstance(hashes, dict), "Bundle hashes required")
        require(set(hashes) == set(names) - {"bundle.json"}, "Bundle hash coverage mismatch")
        total = 0
        for entry in entries:
            total += entry.file_size
            require(
                safe_archive_name(entry.filename)
                and not entry.is_dir()
                and stat.S_IFMT(entry.external_attr >> 16) in {0, stat.S_IFREG}
                and not entry.flag_bits & 1
                and entry.file_size <= MAX_FILE
                and total <= MAX_UNPACKED,
                "Unsafe or oversized bundle member",
            )
            if entry.filename != "bundle.json":
                sha = hashes[entry.filename]
                require(isinstance(sha, str) and re.fullmatch(r"[a-f0-9]{64}", sha), "Invalid hash")
                with archive.open(entry) as stream:
                    require(
                        hashlib.file_digest(stream, "sha256").hexdigest() == sha,
                        "Bundle content digest mismatch",
                    )
        return hashes


def validate_tar(path: Path, ubuntu_zip: Path, hashes: dict[str, str]) -> None:
    expected = {n for n in hashes if n.startswith(("control/", "tools/", "licenses/"))}
    expected.add("bundle.zip")
    observed: set[str] = set()
    total = 0
    with tarfile.open(regular(path), "r:gz") as archive:
        for entry in archive:
            total += entry.size
            require(
                entry.name in expected
                and entry.name not in observed
                and entry.isfile()
                and safe_archive_name(entry.name)
                and entry.size <= MAX_FILE
                and total <= MAX_UNPACKED,
                "Unsafe or unexpected tar member",
            )
            stream = archive.extractfile(entry)
            require(stream is not None, "Missing tar data")
            assert stream
            with stream:
                sha = hashlib.file_digest(stream, "sha256").hexdigest()
            want = digest(ubuntu_zip) if entry.name == "bundle.zip" else hashes[entry.name]
            require(sha == want, "Tar/bootstrap payload mismatch")
            observed.add(entry.name)
    require(observed == expected, "Tar member coverage mismatch")


def validate_payload(directory: Path, version: str, source: str, *, manifest: bool = False) -> None:
    valid_version(version)
    valid_source(source)
    names = payload_names(version)
    checked_entries(directory, names | ({MANIFEST} if manifest else set()))
    checksums = read_checksums(
        directory / "SHA256SUMS.txt", names - {"SHA256SUMS.txt", "README.txt"}
    )
    for name, sha in checksums.items():
        require(digest(directory / name) == sha, "Release checksum mismatch")
    windows = directory / f"EwP-{version}-windows-x64.zip"
    ubuntu = directory / f"EwP-{version}-ubuntu-x64.zip"
    validate_zip(windows, version, source, "windows-x64")
    ubuntu_hashes = validate_zip(ubuntu, version, source, "ubuntu-x64")
    tar = directory / f"EwP-{version}-ubuntu-x64.tar.gz"
    validate_tar(tar, ubuntu, ubuntu_hashes)
    for extension in ("ps1", "sh"):
        text = regular(directory / f"Install-EwP-{version}.{extension}", 65536).read_text()
        target = windows if extension == "ps1" else tar
        url = f"https://github.com/{REPOSITORY}/releases/download/v{version}/{target.name}"
        require(
            url in text
            and digest(target) in text
            and not re.search(r"@(VERSION|WINDOWS_SHA|UBUNTU_SHA)@", text),
            "Bootstrap version/digest mismatch",
        )
    text = regular(directory / "README.txt", 65536).read_text()
    require(version in text and "unsigned" in text.lower(), "Missing version/signing disclosure")
    # Windows execution and FileVersion are checked by the separate native startup job.
    with (directory / f"EwP-Setup-{version}.exe").open("rb") as stream:
        require(stream.read(2) == b"MZ", "Windows executable header missing")


def payload_fingerprint(directory: Path, version: str) -> str:
    hashes = {name: digest(directory / name) for name in sorted(payload_names(version))}
    return hashlib.sha256(
        json.dumps(hashes, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def require_fingerprint(directory: Path, version: str, expected: str) -> str:
    require(re.fullmatch(r"[a-f0-9]{64}", expected), "Expected build fingerprint required")
    actual = payload_fingerprint(directory, version)
    require(actual == expected, "Payload differs from the original build-job bytes")
    return actual


@dataclass(frozen=True)
class BuildContext:
    source_commit: str
    source_ref: str
    run_id: str
    run_attempt: str

    def validate(self) -> None:
        valid_source(self.source_commit)
        require(self.source_ref == SOURCE_REF, "Only main-branch provenance is eligible")
        require(re.fullmatch(r"[1-9]\d{0,19}", self.run_id), "Invalid run ID")
        require(re.fullmatch(r"[1-9]\d{0,5}", self.run_attempt), "Invalid run attempt")


def github_context(environment: dict[str, str]) -> BuildContext:
    require(
        environment.get("GITHUB_ACTIONS") == "true"
        and environment.get("GITHUB_REPOSITORY") == REPOSITORY
        and environment.get("GITHUB_EVENT_NAME") in {"push", "workflow_dispatch"}
        and environment.get("RUNNER_ENVIRONMENT") == "github-hosted"
        and environment.get("GITHUB_WORKFLOW_REF") == f"{REPOSITORY}/{WORKFLOW}@{SOURCE_REF}",
        "Trusted public GitHub workflow context required",
    )
    result = BuildContext(
        environment.get("GITHUB_SHA", ""),
        environment.get("GITHUB_REF", ""),
        environment.get("GITHUB_RUN_ID", ""),
        environment.get("GITHUB_RUN_ATTEMPT", ""),
    )
    result.validate()
    return result


def prepare(
    directory: Path, subjects: Path, version: str, context: BuildContext, expected_digest: str
) -> None:
    context.validate()
    validate_payload(directory, version, context.source_commit)
    fingerprint = require_fingerprint(directory, version, expected_digest)
    require(not subjects.exists(), "Use a fresh subject list")
    manifest = {
        "schema": "ewp-release-manifest-v1",
        "payload_sha256": fingerprint,
        "version": version,
        "repository": REPOSITORY,
        "workflow": WORKFLOW,
        "signing": "unsigned",
        **asdict(context),
        "files": {name: digest(directory / name) for name in sorted(payload_names(version))},
    }
    write_json(directory / MANIFEST, manifest)
    with plain(subjects).open("x", encoding="utf-8", newline="\n") as stream:
        for name in sorted(payload_names(version) | {MANIFEST}):
            # Action resolves explicit checksum paths; never use automatic artifact discovery.
            stream.write(f"{digest(directory / name)}  {(directory / name).absolute()}\n")


def validate_manifest(directory: Path, version: str, source: str) -> dict[str, Any]:
    validate_payload(directory, version, source, manifest=True)
    meta = read_json(directory / MANIFEST)
    require(
        set(meta)
        == {
            "schema",
            "payload_sha256",
            "version",
            "repository",
            "workflow",
            "signing",
            "source_commit",
            "source_ref",
            "run_id",
            "run_attempt",
            "files",
        },
        "Unknown release manifest fields",
    )
    require(
        meta["schema"] == "ewp-release-manifest-v1"
        and meta["version"] == version
        and meta["source_commit"] == source
        and meta["repository"] == REPOSITORY
        and meta["workflow"] == WORKFLOW
        and meta["signing"] == "unsigned",
        "Release identity mismatch",
    )
    BuildContext(source, meta["source_ref"], meta["run_id"], meta["run_attempt"]).validate()
    require_fingerprint(directory, version, meta["payload_sha256"])
    require(isinstance(meta["files"], dict), "Release files required")
    require(set(meta["files"]) == payload_names(version), "Release manifest coverage mismatch")
    for name, sha in meta["files"].items():
        require(digest(directory / name) == sha, "Release manifest digest mismatch")
    return meta


def checked_gh(command: list[str]) -> bytes:
    # Only public build provenance is passed to the trusted GitHub CLI. Never execute payloads.
    with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
        result = subprocess.run(command, stdout=out, stderr=err, timeout=120, check=False)
        require(result.returncode == 0, "GitHub cryptographic verification failed")
        require(out.tell() <= MAX_JSON and err.tell() <= MAX_JSON, "Verifier output size limit")
        out.seek(0)
        return out.read()


def parse_cli_version(data: bytes) -> str:
    match = re.match(rb"gh version (\d+)\.(\d+)\.(\d+)(?:\s|$)", data)
    require(match is not None, "Unrecognized GitHub CLI version")
    assert match
    numbers = tuple(int(part) for part in match.groups())
    # GHSA-4mq3-hpgx-9cx8 and GHSA-wjmr-j3rp-mh2g: exact ref/workflow policy checks.
    require(numbers >= (2, 102, 0), "GitHub CLI 2.102.0 or newer required")
    return ".".join(str(number) for number in numbers)


def check_cli_version() -> str:
    return parse_cli_version(checked_gh(["gh", "--version"]))


def verify(directory: Path, bundle: Path, version: str, source: str) -> dict[str, Any]:
    meta = validate_manifest(directory, version, source)
    cli_version = check_cli_version()
    read_json(bundle)  # Bound input; this does NOT verify its signature.
    original_bundle = digest(bundle)
    originals = {name: digest(directory / name) for name in payload_names(version) | {MANIFEST}}
    verified = []
    for name in sorted(payload_names(version) | {MANIFEST}):
        path = directory / name
        before = digest(path)
        require(before == originals[name], "Release bytes changed during verification")
        command = [
            "gh",
            "attestation",
            "verify",
            str(path.absolute()),
            "--repo",
            REPOSITORY,
            "--signer-workflow",
            f"{REPOSITORY}/{WORKFLOW}",
            "--signer-digest",
            source,
            "--source-digest",
            source,
            "--source-ref",
            SOURCE_REF,
            "--deny-self-hosted-runners",
            "--predicate-type",
            PREDICATE,
            "--bundle",
            str(bundle.absolute()),
            "--format",
            "json",
        ]
        data = json.loads(checked_gh(command), object_pairs_hook=unique_object)
        require(isinstance(data, list) and data, "Verifier returned no verified attestations")
        matching = False
        for item in data:
            result = item.get("verificationResult", {}) if isinstance(item, dict) else {}
            statement = result.get("statement", {}) if isinstance(result, dict) else {}
            if isinstance(statement, dict) and statement.get("predicateType") == PREDICATE:
                subjects = statement.get("subject", [])
                require(isinstance(subjects, list), "Unknown verified subject format")
                matching |= any(
                    isinstance(subject.get("digest"), dict)
                    and subject["digest"].get("sha256") == before
                    for subject in subjects
                    if isinstance(subject, dict)
                )
        require(matching and digest(path) == before, "Verified subject does not match final file")
        verified.append({"name": name, "sha256": before})
    require(
        digest(bundle) == original_bundle
        and all(digest(directory / name) == sha for name, sha in originals.items()),
        "Release bytes changed during verification",
    )
    return {
        "schema": "ewp-provenance-verification-v1",
        "result": "PASS",
        "repository": REPOSITORY,
        "workflow": WORKFLOW,
        "source_commit": source,
        "source_ref": SOURCE_REF,
        "version": version,
        "run_id": meta["run_id"],
        "run_attempt": meta["run_attempt"],
        "payload_sha256": meta["payload_sha256"],
        "bundle_sha256": digest(bundle),
        "verified": verified,
        "method": "gh attestation verify; signer/source/ref/hosted-runner policy enforced",
        "verifier_version": cli_version,
        "publication": False,
    }


def stage_index(directory: Path, bundle: Path, output: Path, version: str, source: str) -> None:
    # Reverify cryptographically now; never promote a stored PASS JSON as authority.
    plain(output)
    require(not output.exists(), "Version index already exists")
    report = verify(directory, bundle, version, source)
    output.mkdir(parents=True)
    assets = [*report["verified"], {"name": BUNDLE, "sha256": digest(bundle)}]
    value = {
        "schema": "ewp-release-index-v1",
        "status": "unpublished-candidate",
        "version": version,
        "tag": f"v{version}",
        "source_commit": source,
        "repository": REPOSITORY,
        "workflow": WORKFLOW,
        "source_ref": SOURCE_REF,
        "run_id": report["run_id"],
        "run_attempt": report["run_attempt"],
        "signing": "unsigned",
        "publication_approved": False,
        "assets": [
            {
                **asset,
                "url": f"https://github.com/{REPOSITORY}/releases/download/v{version}/{asset['name']}",
            }
            for asset in assets
        ],
    }
    write_json(output / "release.json", value)
    (output / "RELEASE_SHA256SUMS.txt").write_text(
        "".join(f"{a['sha256']}  {a['name']}\n" for a in assets), encoding="ascii"
    )
    write_json(output / "verification.json", report)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("validate", "prepare", "verify", "index"))
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--version", required=True)
    parser.add_argument("--source", help="Expected SHA obtained independently of the payload")
    parser.add_argument("--subjects", type=Path)
    parser.add_argument("--expected-digest", help="Payload fingerprint from the build job output")
    parser.add_argument("--bundle", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "prepare":
            context = github_context(dict(os.environ))
            require(args.subjects is not None, "Subject-list destination required")
            checkout = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
            require(checkout == context.source_commit, "Checkout differs from workflow source")
            root = Path(__file__).resolve().parents[1]
            tree = ast.parse((root / "src/ewp_transcripts/_version.py").read_text())
            version = next(
                ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
            )
            require(args.version == version, "Checkout version differs from candidate")
            require(args.expected_digest is not None, "Expected build fingerprint required")
            prepare(args.directory, args.subjects, args.version, context, args.expected_digest)
        else:
            require(args.source is not None, "Independently expected source commit required")
            if args.command == "validate":
                validate_payload(args.directory, args.version, args.source)
                if args.expected_digest is not None:
                    require_fingerprint(args.directory, args.version, args.expected_digest)
                if args.output is not None:
                    write_json(
                        args.output,
                        {"payload_sha256": payload_fingerprint(args.directory, args.version)},
                    )
            else:
                require(args.bundle is not None, "Attestation bundle required")
                if args.command == "index":
                    require(args.output is not None, "Fresh index directory required")
                    stage_index(args.directory, args.bundle, args.output, args.version, args.source)
                else:
                    report = verify(args.directory, args.bundle, args.version, args.source)
                    require(args.output is not None, "Fresh verification report path required")
                    write_json(args.output, report)
        print("PASS: release byte/provenance checks completed; nothing published.")
        return 0
    except ReleaseError as error:
        print(f"FAIL: {error}; nothing published.")
        return 2
    except (
        ValueError,
        OSError,
        StopIteration,
        KeyError,
        TypeError,
        subprocess.SubprocessError,
        zipfile.BadZipFile,
        tarfile.TarError,
    ):
        print("FAIL: release validation stopped; no publication is permitted.")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
