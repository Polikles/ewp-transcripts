"""Content-free Windows candidate inventory and explicit synthetic/offline checks.

Run with the active managed interpreter through Invoke-EwPWindowsChecks.ps1.
Never collect recordings, saved work, credential payloads, browser profiles or crash dumps.
"""

from __future__ import annotations

import argparse
import contextlib
import importlib.metadata
import json
import os
import re
import ssl
import subprocess
import tempfile
import wave
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath
from uuid import uuid4


def active_app(root: Path) -> tuple[Path, dict]:
    state = json.loads((root / "installation.json").read_text(encoding="utf-8-sig"))
    owner = json.loads((root / "owner.json").read_text(encoding="utf-8-sig"))
    for item in (state, owner):
        if item.get("kind") != "ewp-transcripts-managed-v1" or Path(item["root"]).resolve() != root:
            raise ValueError("Invalid managed installation identity")
    parts = PurePosixPath(state["active"].replace("\\", "/")).parts
    if len(parts) != 2 or parts[0] != "versions" or not re.fullmatch(r"[a-zA-Z0-9.\-]+", parts[1]):
        raise ValueError("Invalid active release identity")
    current = root
    for part in (*parts, "app"):
        current /= part
        if current.is_symlink() or (hasattr(current, "is_junction") and current.is_junction()):
            raise ValueError("Linked active release is not allowed")
    return current, state


def native_files(root: Path, app: Path) -> dict:
    import hashlib

    pins = json.loads(
        (app / "src/ewp_transcripts/resources/windows-media-runtime.json").read_text()
    )
    checks = []
    for name, expected in pins["files"].items():
        target = root / "runtime/ffmpeg-7" / name
        valid = False
        if target.is_file() and not target.is_symlink():
            with target.open("rb") as stream:
                valid = hashlib.file_digest(stream, "sha256").hexdigest() == expected
        checks.append({"file": Path(name).name, "pinned_sha256_matches": valid})
    return {
        "ffmpeg_version": pins["version"],
        "files": checks,
        "all_pinned_files_match": all(c["pinned_sha256_matches"] for c in checks),
    }


def synthetic_media_checks() -> dict:
    from ewp_transcripts.domain.errors import MediaProbeError
    from ewp_transcripts.media.ffmpeg import prepare_working_audio
    from ewp_transcripts.media.probe import probe_media
    from ewp_transcripts.workdirs import allocate_work_directory, cleanup_work_directory

    with tempfile.TemporaryDirectory(prefix="ewp-native-probe-") as directory:
        workspace = allocate_work_directory(Path(directory), run_id=uuid4(), job_id="synthetic")
        try:
            source = workspace.path / "synthetic.wav"
            with wave.open(str(source), "wb") as audio:
                audio.setparams((1, 2, 16000, 0, "NONE", "not compressed"))
                audio.writeframes(b"\0\0" * 16000)
            probe_media(source)
            output = prepare_working_audio(source, workspace.path / "working.wav", stream_index=0)
            with wave.open(str(output), "rb") as audio:
                decoded = audio.getframerate() == 16000 and audio.getnchannels() == 1
            playlist = workspace.path / "synthetic.m3u8"
            playlist.write_text(
                "#EXTM3U\n#EXT-X-VERSION:3\n#EXT-X-TARGETDURATION:1\n"
                "#EXT-X-MEDIA-SEQUENCE:0\n#EXTINF:1,\n"
                "http://127.0.0.1:9/ewp-synthetic.ts\n#EXT-X-ENDLIST\n"
            )
            denied = []

            def run(arguments):
                result = subprocess.run(
                    arguments, capture_output=True, text=True, timeout=20, check=False
                )
                denied.append(result.returncode != 0 and "not on whitelist" in result.stderr)
                return result

            with contextlib.suppress(MediaProbeError):
                probe_media(playlist, runner=run)
            return {
                "synthetic_wav_decode": decoded,
                "nested_http_protocol_denied": bool(denied) and all(denied),
                "private_media_used": False,
            }
        finally:
            cleanup_work_directory(workspace)


def workflow_result(app: Path) -> dict:
    result = subprocess.run(
        [
            os.sys.executable,
            "-m",
            "ewp_transcripts",
            "doctor",
            "--test-local-workflow",
            "--json-output",
        ],
        cwd=app,
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
        timeout=4000,
        check=False,
    )
    document = json.loads(result.stdout)
    # Drop all context/details/path fields. Fixed check labels/status/messages only.
    return {
        "exit_code": result.returncode,
        "ready": document.get("ready"),
        "checks": [
            {key: check.get(key) for key in ("code", "status", "message")}
            for check in document.get("checks", [])
        ],
    }


def collect(root: Path, *, test_workflow: bool, expected: str) -> dict:
    import ewp_transcripts

    app, state = active_app(root)
    if not Path(ewp_transcripts.__file__).resolve().is_relative_to(app.resolve()):
        raise ValueError("The probe must use the active managed application interpreter")
    if state["version"] != expected or ewp_transcripts.__version__ != expected:
        raise ValueError("The installed application is not the expected test candidate")
    bundle = json.loads((app.parent / "bundle.json").read_text())
    commit = str(bundle.get("source_commit", ""))
    document = {
        "schema_version": 1,
        "recorded_utc": datetime.now(UTC).isoformat(),
        "application_version": ewp_transcripts.__version__,
        "source_commit": commit if re.fullmatch("[0-9a-f]{40}", commit) else None,
        "python_version": os.sys.version.split()[0],
        "openssl_version": ssl.OPENSSL_VERSION,
        "private_media_used": False,
        "credential_payloads_collected": False,
        "packages": {},
    }
    for name in (
        "torch",
        "torchaudio",
        "torchvision",
        "torchcodec",
        "whisperx",
        "pyannote-audio",
        "transformers",
        "ctranslate2",
        "av",
        "nltk",
        "lightning",
        "huggingface-hub",
    ):
        try:
            document["packages"][name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            document["packages"][name] = None
    document["native_files"] = native_files(root, app)
    # PyAV carries a different FFmpeg library family from the external TorchCodec runtime.
    # Read version constants only; no models, GPU context or user media are initialized here.
    import av

    document["pyav_library_versions"] = av.library_versions
    python_policy = json.loads(
        (app / "src/ewp_transcripts/resources/python-runtime.json").read_text()
    )
    required_python = tuple(int(value) for value in python_policy["version"].split("."))
    document["python_runtime"] = {
        "expected": python_policy["version"],
        "meets_candidate_policy": required_python <= os.sys.version_info[:3] < (3, 13, 0),
    }
    state_path = os.environ.get("EWP_TEST_DESKTOP_STATE")
    if state_path and (Path(state_path) / "native-privacy.json").is_file():
        native = json.loads((Path(state_path) / "native-privacy.json").read_text())
        fields = (
            "recorded_utc",
            "application_version",
            "runtime_version",
            "host_process_id",
            "browser_process_id",
            "crash_upload_disabled",
            "reputation_requests_disabled",
            "settings_repaired",
            "windows_diagnostics",
            "network_verified",
        )
        document["native_shell_host_report"] = {key: native.get(key) for key in fields}
    else:
        document["native_shell_host_report"] = {"available": False}
    # Never execute media binaries which failed the expected candidate's file verification.
    if document["native_files"]["all_pinned_files_match"]:
        document["media_checks"] = synthetic_media_checks()
    else:
        document["media_checks"] = {"tested": False, "reason": "Pinned native files differ"}
    if test_workflow:
        print("Testing local models on synthetic audio; this may take several minutes.", flush=True)
        document["local_workflow"] = workflow_result(app)
    else:
        document["local_workflow"] = {"tested": False, "reason": "Explicit flag not selected"}
    return document


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--expected-version", required=True)
    parser.add_argument("--test-local-workflow", action="store_true")
    args = parser.parse_args()
    try:
        report = collect(
            args.root.resolve(),
            test_workflow=args.test_local_workflow,
            expected=args.expected_version,
        )
        failed = not report["native_files"]["all_pinned_files_match"]
        failed |= not report["python_runtime"]["meets_candidate_policy"]
        failed |= report["media_checks"].get("synthetic_wav_decode") is not True
        failed |= report["media_checks"].get("nested_http_protocol_denied") is not True
        if args.test_local_workflow:
            failed |= report["local_workflow"].get("ready") is not True
        report["result"] = "FAIL" if failed else "PASS"
    except Exception as error:
        report = {
            "result": "FAIL",
            "error_type": type(error).__name__,
            "message": "Candidate checks could not finish; verify the active version and retry.",
        }
        failed = True
    args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("Candidate checks: " + report["result"])
    return 3 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
