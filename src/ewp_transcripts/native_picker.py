"""Optional desktop file picker, with direct-entry fallback and no CLI shell interpolation."""

from __future__ import annotations

import base64
import json
import platform
import shutil
import subprocess
import sys

from ewp_transcripts.platform_runtime import background_creation_flags


def _windows_picker(*, multiple: bool) -> list[str] | None:
    powershell = shutil.which("powershell.exe")
    if not powershell:
        raise ValueError("Native file picker is unavailable. Enter the path directly.")
    selection = (
        "[Console]::Out.Write((ConvertTo-Json -InputObject @($d.FileNames) -Compress))"
        if multiple
        else "[Console]::Out.Write($d.FileName)"
    )
    multiselect = "$true" if multiple else "$false"
    script = (
        "[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding($false); "
        "Add-Type -AssemblyName System.Windows.Forms; "
        "[System.Windows.Forms.Application]::EnableVisualStyles(); "
        "$d = New-Object System.Windows.Forms.OpenFileDialog; "
        f"$d.Multiselect = {multiselect}; $d.CheckFileExists = $true; "
        "if ($d.ShowDialog() -eq [System.Windows.Forms.DialogResult]::OK) "
        f"{{ {selection} }} else {{ exit 3 }}"
    )
    encoded = base64.b64encode(script.encode("utf-16le")).decode("ascii")
    try:
        result = subprocess.run(
            [powershell, "-NoProfile", "-STA", "-EncodedCommand", encoded],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
            timeout=600,
            creationflags=background_creation_flags(),
        )
        if result.returncode == 3 or (result.returncode == 1 and not multiple):
            return None
        if result.returncode == 0:
            if not multiple:
                path = result.stdout.strip()
                return [path] if path else None
            names = json.loads(result.stdout)
            if isinstance(names, list) and all(isinstance(name, str) and name for name in names):
                return names
    except (OSError, subprocess.SubprocessError, ValueError):
        pass
    raise ValueError("Native file picker is unavailable. Enter the path directly.")


def select_windows_media_files() -> list[str]:
    """Return the paths from the desktop multi-file chooser without reading the media."""
    return _windows_picker(multiple=True) or []


def select_native_file() -> str | None:
    commands: list[list[str]] = []
    if sys.platform == "win32" or "microsoft" in platform.release().lower():
        try:
            names = _windows_picker(multiple=False)
        except ValueError:
            pass
        else:
            return names[0] if names else None
    for tool, args in [
        ("zenity", ["--file-selection"]),
        ("kdialog", ["--getopenfilename", "."]),
        ("yad", ["--file-selection"]),
    ]:
        executable = shutil.which(tool)
        if executable:
            commands.append([executable, *args])
    for command in commands:
        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=False,
                timeout=600,
                creationflags=background_creation_flags(),
            )
        except (OSError, subprocess.SubprocessError):
            continue
        if result.returncode in {1, 3}:
            return None
        if result.returncode == 0:
            return result.stdout.strip() or None
    raise ValueError("Native file picker is unavailable. Enter the path directly.")
