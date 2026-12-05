"""Execute the owner diagnostic wrapper with real PowerShell and synthetic inventory."""

import json
import os
import shlex
import shutil
import subprocess
import sys
import venv
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
KIT = ROOT / "tests/manual/ollama-diagnostic-v2"
POWERSHELL = shutil.which("powershell.exe" if os.name == "nt" else "pwsh")
pytestmark = pytest.mark.skipif(POWERSHELL is None, reason="PowerShell runtime not installed")


def run_script(script, arguments, tmp_path):
    environment = {
        **os.environ,
        "LOCALAPPDATA": str(tmp_path / "private-localappdata"),
        "TEMP": str(tmp_path),
        "TMP": str(tmp_path),
    }
    return subprocess.run(
        [POWERSHELL, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script), *arguments],
        env=environment,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
        check=False,
    )


def test_actual_selftest_covers_inventory_without_installation(tmp_path):
    run = run_script(KIT / "Test-EwPOllamaCorrection.ps1", ["-SelfTest"], tmp_path)
    assert run.returncode == 0, run.stdout + run.stderr
    assert "inventory validator accepts Windows/POSIX separators" in run.stdout
    assert not (tmp_path / "private-localappdata").exists()


@pytest.mark.parametrize(
    ("case", "expected"),
    [
        ("backslash", ""),
        ("slash", ""),
        ("root-trailing-separator", ""),
        ("root-case", ""),
        ("kind", "INSTALLATION_KIND_INVALID"),
        ("missing-kind", "INSTALLATION_KIND_INVALID"),
        ("null-active", "INSTALLATION_ACTIVE_INVALID"),
        ("integer-active", "INSTALLATION_ACTIVE_INVALID"),
        ("missing-active", "INSTALLATION_ACTIVE_INVALID"),
        ("traversal", "INSTALLATION_ACTIVE_INVALID"),
        ("extra-segment", "INSTALLATION_ACTIVE_INVALID"),
        ("double-separator", "INSTALLATION_ACTIVE_INVALID"),
        ("absolute", "INSTALLATION_ACTIVE_INVALID"),
        ("newline", "INSTALLATION_ACTIVE_INVALID"),
        ("root", "INSTALLATION_ROOT_MISMATCH"),
        ("missing-root", "INSTALLATION_ROOT_MISMATCH"),
    ],
)
def test_actual_wrapper_checks_windows_inventory_then_executes_isolated_helper(
    tmp_path, case, expected, script_kit=None
):
    active_kit = script_kit or KIT
    install = tmp_path / "synthetic installer's root"
    install.mkdir()
    inventory = {
        "kind": "ewp-transcripts-managed-v1",
        "root": str(install),
        # Match str(Path) serialized by the installer on Windows, even on a Linux test VM.
        "active": r"versions\0.29.2",
    }
    if case == "slash":
        inventory["active"] = "versions/0.29.2"
    elif case == "root-trailing-separator":
        inventory["root"] += "\\"
    elif case == "root-case":
        inventory["root"] = inventory["root"].upper()
    elif case == "kind":
        inventory["kind"] = "unrelated"
    elif case.startswith("missing-"):
        del inventory[case.removeprefix("missing-")]
    elif case == "null-active":
        inventory["active"] = None
    elif case == "integer-active":
        inventory["active"] = 123
    elif case in {"traversal", "extra-segment", "double-separator", "absolute", "newline"}:
        inventory["active"] = {
            "traversal": r"versions\..",
            "extra-segment": r"versions\0.29.2\extra",
            "double-separator": r"versions\\0.29.2",
            "absolute": r"C:\versions\0.29.2",
            "newline": "versions/0.29.2\n",
        }[case]
    elif case == "root":
        inventory["root"] += "-different"
    inventory_path = install / "installation.json"
    inventory_path.write_text(json.dumps(inventory), encoding="utf-8")
    original_inventory = inventory_path.read_bytes()
    isolated_kit = tmp_path / "kit"
    isolated_kit.mkdir()
    script = isolated_kit / "Test-EwPOllamaCorrection.ps1"
    shutil.copyfile(active_kit / script.name, script)
    # The real wrapper launches Python with -I -X utf8 and a stdlib-only synthetic helper.
    # No app, network request, model, key, workspace or media exists in this fixture.
    (isolated_kit / "probe.py").write_text(
        "import argparse,json,sys\n"
        "from pathlib import Path\n"
        "assert sys.flags.isolated==1 and sys.flags.utf8_mode==1\n"
        + f"assert sys.dont_write_bytecode is {active_kit.name.endswith('-v3')}\n"
        + "p=argparse.ArgumentParser();p.add_argument('--arguments');p.add_argument('--output')\n"
        "a=p.parse_args();d=json.loads(Path(a.arguments).read_text(encoding='utf-8-sig'))\n"
        "assert d=={'model':'synthetic:local','endpoint':'http://127.0.0.1:11434'}\n"
        "Path(a.output).write_text(json.dumps({'schema':1,'probe_version':2,"
        "'cases':[{'case':str(i),'result':'SYNTHETIC'} for i in range(6)]}),encoding='utf-8')\n",
        encoding="ascii",
    )
    results = tmp_path / "results"
    results.mkdir()
    if not expected:
        runtime = install / "versions/0.29.2/app/.venv"
        if os.name == "nt":
            venv.EnvBuilder(with_pip=False).create(runtime)
        else:
            # POSIX cannot execute a relocated Windows venv. Keep its extra shim
            # explicit; CI exercises an actual Windows venv and PowerShell 5.1.
            (runtime / "Scripts").mkdir(parents=True)
            executable = runtime / "Scripts/python.exe"
            executable.write_text(f'#!/bin/sh\nexec {shlex.quote(sys.executable)} "$@"\n')
            executable.chmod(0o700)
    run = run_script(
        script,
        [
            "-InstallRoot",
            str(install),
            "-Model",
            "synthetic:local",
            "-ResultsDirectory",
            str(results),
        ],
        tmp_path,
    )
    assert inventory_path.read_bytes() == original_inventory
    if expected:
        assert run.returncode != 0 and expected in run.stderr, run.stdout + run.stderr
        assert not list(results.glob("*.zip"))
        assert not (tmp_path / "private-localappdata").exists()
        return
    assert run.returncode == 0, run.stdout + run.stderr
    archives = list(results.glob("*.zip"))
    assert len(archives) == 1
    with zipfile.ZipFile(archives[0]) as archive:
        assert archive.testzip() is None
        assert archive.namelist() == ["correction-metadata.json"]
        content = archive.read("correction-metadata.json").decode()
        report = json.loads(content)
        assert len(report["cases"]) == 6 and report["probe_version"] == 2
        for private in (str(install), "synthetic:local", "http://", "PRIVATE"):
            assert private not in content
    if case == "backslash":
        # Prove the old delivered script rejects the same valid Windows inventory.
        old = run_script(
            ROOT / "tests/manual/ollama-diagnostic-v1/Test-EwPOllamaCorrection.ps1",
            ["-InstallRoot", str(install)],
            tmp_path,
        )
        assert old.returncode != 0 and "INVALID_INSTALLATION_INVENTORY" in old.stderr


def test_probe_inference_and_export_are_unchanged_except_version():
    old = (ROOT / "tests/manual/ollama-diagnostic-v1/probe.py").read_bytes()
    assert (KIT / "probe.py").read_bytes() == old.replace(
        b'"probe_version": 1', b'"probe_version": 2'
    )


def test_v3_preserves_inventory_wrapper_with_progress_and_bytecode_guard(tmp_path):
    old = (KIT / "Test-EwPOllamaCorrection.ps1").read_text()
    script = ROOT / "tests/manual/ollama-diagnostic-v3/Test-EwPOllamaCorrection.ps1"
    expected = (
        old.replace("Probe v2 self-test", "Probe v3 self-test")
        .replace("Six synthetic requests", "Four synthetic cases")
        .replace("12 minutes", "8 minutes")
        .replace("$ewpPython -I -X", "$ewpPython -I -B -X")
        .replace(
            "Diagnostic completed. VALID_RESPONSE confirms format, not correction quality. "
            "Individual failures are part of the evidence.",
            "Diagnostic completed. Inspect Mapping probe result and individual cases; "
            "no real-transcript or egress verdict.",
        )
    )
    assert script.read_text() == expected
    run = run_script(script, ["-SelfTest"], tmp_path)
    assert run.returncode == 0, run.stdout + run.stderr
    assert "Probe v3 self-test: PASS" in run.stdout


def test_v3_actual_wrapper_executes_with_bytecode_writes_disabled(tmp_path):
    test_actual_wrapper_checks_windows_inventory_then_executes_isolated_helper(
        tmp_path, "backslash", "", ROOT / "tests/manual/ollama-diagnostic-v3"
    )
