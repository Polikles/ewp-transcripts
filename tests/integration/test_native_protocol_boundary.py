"""Local media parsing cannot open nested HTTP resources; use only synthetic fixtures."""

import importlib.util
import shutil
from pathlib import Path

import pytest

pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(
        shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None,
        reason="FFmpeg and ffprobe are required",
    ),
]


def test_real_media_decode_and_nested_protocol_denial() -> None:
    path = Path(__file__).resolve().parents[2] / "tools/security/windows_probe.py"
    spec = importlib.util.spec_from_file_location("ewp_windows_probe", path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert module.synthetic_media_checks() == {
        "synthetic_wav_decode": True,
        "nested_http_protocol_denied": True,
        "private_media_used": False,
    }
