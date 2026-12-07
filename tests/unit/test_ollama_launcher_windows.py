"""Real Windows background process/readiness check with an owned synthetic server."""

import json
import os
import socket
import subprocess

import pytest

from ewp_transcripts import ollama_launcher

pytestmark = pytest.mark.skipif(os.name != "nt", reason="Windows process creation flags")


def test_real_windows_launch_is_background_local_cloud_off_and_idempotent(tmp_path, monkeypatch):
    # Fail before any launch if this disposable runner has an unrelated listener.
    with socket.socket() as check:
        check.bind(("127.0.0.1", 11434))
    executable = tmp_path / "Programs/Ollama/ollama.exe"
    executable.parent.mkdir(parents=True)
    source = tmp_path / "SyntheticServer.cs"
    source.write_text(
        r"""
using System;
using System.IO;
using System.Net;
using System.Net.Sockets;
using System.Text;
class SyntheticServer {
  static void Main(string[] args) {
    if (args.Length != 1 || args[0] != "serve") Environment.Exit(7);
    var listener = new TcpListener(IPAddress.Loopback, 11434);
    listener.Start();
    File.WriteAllText("launch-proof.json", "{\"cloudOff\":" +
      (Environment.GetEnvironmentVariable("OLLAMA_NO_CLOUD") == "1" ? "true" : "false") +
      ",\"loopback\":" +
      (Environment.GetEnvironmentVariable("OLLAMA_HOST") == "127.0.0.1:11434" ? "true" : "false") +
      ",\"noRuntimeToken\":" +
      (Environment.GetEnvironmentVariable("EWP_RUNTIME_TOKEN") == null ? "true" : "false") + "}");
    while(true) {
      using(var client = listener.AcceptTcpClient()) using(var stream = client.GetStream()) {
        client.ReceiveTimeout = 3000;
        var reader = new StreamReader(stream, Encoding.ASCII, false, 1024, true);
        string line; do { line = reader.ReadLine(); } while(line != null && line.Length != 0);
        var bytes = Encoding.ASCII.GetBytes("HTTP/1.1 200 OK\r\n" +
          "Content-Type: application/json\r\nContent-Length: 13\r\n" +
          "Connection: close\r\n\r\n{\"models\":[]}");
        stream.Write(bytes, 0, bytes.Length);
      }
    }
  }
}
""",
        encoding="utf-8",
    )
    compiler = tmp_path / "Compile.ps1"
    compiler.write_text(
        "param([string]$Source,[string]$Destination)\n"
        "$ErrorActionPreference='Stop'\n"
        "Add-Type -Path $Source -OutputAssembly $Destination -OutputType ConsoleApplication\n",
        encoding="utf-8",
    )
    subprocess.run(
        [
            "powershell.exe",
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(compiler),
            "-Source",
            str(source),
            "-Destination",
            str(executable),
        ],
        check=True,
        capture_output=True,
        timeout=60,
    )
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    monkeypatch.delenv("ProgramFiles", raising=False)
    monkeypatch.setenv("EWP_RUNTIME_TOKEN", "SYNTHETIC_CANARY")
    monkeypatch.setattr(ollama_launcher, "_PROCESS", None)
    try:
        assert ollama_launcher.start_local_ollama("http://127.0.0.1:11434") == {"status": "started"}
        process = ollama_launcher._PROCESS
        assert process is not None
        assert json.loads((executable.parent / "launch-proof.json").read_text()) == {
            "cloudOff": True,
            "loopback": True,
            "noRuntimeToken": True,
        }
        assert ollama_launcher.start_local_ollama("http://127.0.0.1:11434") == {
            "status": "already_running"
        }
        assert ollama_launcher._PROCESS is process
    finally:
        process = ollama_launcher._PROCESS
        if process is not None:
            process.terminate()
            process.wait(timeout=10)
