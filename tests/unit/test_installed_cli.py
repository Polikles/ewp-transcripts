"""Installed pipeline adapter preserves exact arguments, cwd, exit status and clean stdout."""

from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace

import pytest
from test_distribution import manager


@pytest.mark.parametrize("recovery_notice", [False, True])
def test_installed_cli_forwards_arguments_without_parsing_child_flags(
    tmp_path, monkeypatch, capsys, recovery_notice
):
    root = tmp_path / "managed"
    root.mkdir()

    @contextmanager
    def exclusive(_):
        if recovery_notice:
            print("Synthetic lifecycle recovery notice")
        yield

    monkeypatch.setattr(manager, "exclusive", exclusive)
    monkeypatch.setattr(manager, "load_state", lambda _: {"active": "versions/test"})
    monkeypatch.setattr(manager, "active_path", lambda *_: root / "versions/test")
    monkeypatch.setattr(manager, "app_env", lambda _: {"DO_NOT_TRACK": "1"})
    commands = []

    def child(command, **kwargs):
        commands.append((command, kwargs))
        return SimpleNamespace(wait=lambda: 7)

    monkeypatch.setattr(manager.subprocess, "Popen", child)
    args = ["inspect", "recordings with spaces/odcinek.data", "--json-output", "--recursive"]
    assert manager.main(["cli", "--root", str(root), "--", *args]) == 7
    command, kwargs = commands[0]
    assert command[1:6] == ["-I", "-X", "utf8", "-m", "ewp_transcripts"]
    assert command[6:] == args
    assert kwargs["cwd"] == Path.cwd() and kwargs["env"] == {"DO_NOT_TRACK": "1"}
    assert "shell" not in kwargs and "stdout" not in kwargs and "stderr" not in kwargs
    assert capsys.readouterr().out == ""


def test_posix_cli_entry_is_offline_and_forwards_quoted_argv(tmp_path):
    import os

    import pytest

    if os.name == "nt":
        pytest.skip("POSIX launcher; actual Windows entry checked separately")
    root = tmp_path / "EwP with spaces"
    root.mkdir()
    manager.write_launchers(root)
    script = (root / "transcriber").read_text()
    assert "--offline" in script and " cli --root " in script and ' -- "$@"' in script
    assert " python -I -X utf8 " in script
    assert (root / "transcriber").stat().st_mode & 0o100


def test_personal_cli_name_is_not_overwritten_or_selected_for_removal(tmp_path):
    import os

    path = tmp_path / ("transcriber.ps1" if os.name == "nt" else "transcriber")
    path.write_text("personal pipeline script")
    with pytest.raises(manager.InstallError, match="personal transcriber"):
        manager.write_launchers(tmp_path)
    assert path.read_text() == "personal pipeline script"
    manager.atomic_json(
        tmp_path / "owner.json",
        {"kind": manager.MAGIC, "root": str(tmp_path), "models": [], "releases": []},
    )
    preview = manager.removal_preview(tmp_path)
    assert str(path) not in preview["paths"]
