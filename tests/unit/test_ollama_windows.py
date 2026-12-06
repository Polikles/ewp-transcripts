"""Actual Windows PowerShell wrapper; synthetic launcher/server, no model inference."""

import json
import os
import shutil
import subprocess
import threading
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

pytestmark = pytest.mark.skipif(os.name != "nt", reason="Windows PowerShell 5.1 wrapper")
ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.parametrize(
    "mode",
    [
        "workflow",
        "stderr-success",
        "old-version",
        "metadata",
        "unavailable",
        "cloud",
        "cli-error",
        "http-error",
        "correction-only",
        "correction-no-edit",
    ],
)
def test_actual_powershell_wrapper_modes_export_only_metadata(tmp_path, mode):
    calls = []

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def send_document(self, document):
            raw = json.dumps(document).encode()
            self.send_response(200)
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self):
            calls.append(self.path)
            if mode == "http-error":
                self.send_response(403)
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
            self.send_document(
                {"version": "0.40.21"}
                if self.path == "/api/version"
                else {"models": [{"name": "synthetic:local", "size": 500, "digest": "a" * 64}]}
            )

        def do_POST(self):
            calls.append(self.path)
            self.rfile.read(int(self.headers["Content-Length"]))
            self.send_document(
                {"capabilities": ["completion"], "remote_host": "https://example.invalid"}
                if mode == "cloud"
                else {"capabilities": ["completion"]}
            )

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    endpoint = f"http://127.0.0.1:{server.server_port}"
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    if mode == "unavailable":
        server.server_close()
    else:
        thread.start()
    # Spaces and an apostrophe exercise actual PowerShell child argument forwarding.
    install = tmp_path / "synthetic installer's root"
    install.mkdir()
    launcher = install / "transcriber.ps1"
    launcher.write_text(
        (
            "if($args[0] -eq '--version'){Write-Output '0.29.6';exit 0}\n".replace(
                "0.29.6", "0.29.0"
            )
            if mode == "old-version"
            else "if($args[0] -eq '--version'){Write-Output '0.29.6';exit 0}\n"
        )
        + ("Write-Error 'PRIVATE_ERROR';exit 5\n" if mode == "cli-error" else "")
        + (
            '[Console]::Error.WriteLine("SYNTHETIC_NON_FINAL_WARNING")\n'
            if mode == "stderr-success"
            else ""
        )
        + "$out=$args[[Array]::IndexOf($args,'--output-dir')+1]\n"
        "$model=$args[[Array]::IndexOf($args,'--model')+1]\n"
        "[void][IO.Directory]::CreateDirectory($out)\n"
        "@{transcript=@{tokens=@(@{text='"
        + ("transkrypcjaa" if mode == "correction-no-edit" else "transkrypcja")
        + "'})};provenance=@{llm=@{provider='ollama';model=$model;endpoint_kind='local';"
        "parameters=@{model_digest=('a'*64)}}}}|ConvertTo-Json -Depth 6|"
        "Set-Content -LiteralPath (Join-Path $out 'synthetic.json') -Encoding UTF8\n",
        encoding="ascii",
    )
    isolated = tmp_path / "private-localappdata"
    isolated.mkdir()
    environment = {**os.environ, "LOCALAPPDATA": str(isolated)}
    args = [
        "powershell.exe",
        "-NoProfile",
        "-ExecutionPolicy",
        "Bypass",
        "-File",
        str(ROOT / "tests/manual/ollama-v1/Test-EwPOllama.ps1"),
        "-InstallRoot",
        str(install),
        "-Model",
        "synthetic:local",
        "-Endpoint",
        endpoint,
    ]
    if mode == "metadata":
        args.append("-CheckOnly")
    if mode in {"unavailable", "http-error"}:
        args.append("-ExpectUnavailable")
    if mode.startswith("correction-"):
        args.append("-CorrectionOnly")
    try:
        process = subprocess.run(args, env=environment, capture_output=True, timeout=60)
        expected = (
            1
            if mode in {"cloud", "cli-error", "http-error", "old-version", "correction-no-edit"}
            else 0
        )
        archives = list(isolated.rglob("metadata.zip"))
        assert len(archives) == 1
        with zipfile.ZipFile(archives[0]) as archive:
            assert archive.namelist() == ["results.json"]
            raw = archive.read("results.json")
            report = json.loads(raw)
        if process.returncode != expected:
            print(json.dumps(report, indent=2))
            print(process.stdout.decode(errors="replace"))
        assert process.returncode == expected, process.stdout + process.stderr
        assert report["result"] == ("PASS" if expected == 0 else "FAIL")
        assert not any(
            value in raw
            for value in [b"PRIVATE_ERROR", str(install).encode(), b"synthetic:local", b"aaaaaaaa"]
        )
        if mode == "old-version":
            assert report["installed_cli_version"] == "0.29.0"
        if mode in {"workflow", "stderr-success"}:
            assert len(report["checks"]) == 5
        assert b"SYNTHETIC_NON_FINAL_WARNING" not in raw
        assert all(path in {"/api/version", "/api/tags", "/api/show"} for path in calls)
        # Delete only the exact metadata copy created by this synthetic test.
        for line in process.stdout.decode(errors="replace").splitlines():
            if line.startswith("Send ONLY metadata ZIP: "):
                copied = Path(line.removeprefix("Send ONLY metadata ZIP: "))
                if copied.name.startswith("EwP-Ollama-results-0.29.6-"):
                    copied.unlink(missing_ok=True)
    finally:
        if mode != "unavailable":
            server.shutdown()
            server.server_close()
            thread.join(timeout=3)
        shutil.rmtree(isolated, ignore_errors=True)
