"""Explicit offline speech-model smoke checks, isolated from the GUI and user media."""

from __future__ import annotations

import contextlib
import json
import os
import subprocess
import sys
import tempfile
import wave
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from uuid import uuid4

from ewp_transcripts.config import ApplicationConfig
from ewp_transcripts.domain import DiagnosticCheck, DiagnosticStatus
from ewp_transcripts.engines.protocols import TranscriptionDraft, TranscriptionSegment
from ewp_transcripts.local_asr import resolve_local_asr
from ewp_transcripts.platform_runtime import background_creation_flags
from ewp_transcripts.workdirs import allocate_work_directory, cleanup_work_directory


@dataclass(frozen=True)
class WorkflowStage:
    code: str
    role: str
    config: ApplicationConfig
    available: bool


def _stages(config: ApplicationConfig) -> tuple[WorkflowStage, ...]:
    stages = []
    for name in ("configured", "large-v3", "large-v3-turbo"):
        candidate = resolve_local_asr(
            config.model_copy(
                update={
                    "speech": config.speech.model_copy(
                        update={"provider": "local", "local_model": name}
                    )
                }
            )
        )
        available = candidate.models.asr_snapshot_path.is_dir()
        if name == "configured" or available:
            stages.append(WorkflowStage(f"asr_{name}", "asr", candidate, available))
    for language, path in (
        ("pl", config.models.alignment_snapshot_path),
        ("en", config.models.english_alignment_snapshot_path),
    ):
        stages.append(WorkflowStage(f"alignment_{language}", language, config, path.is_dir()))
    stages.append(
        WorkflowStage(
            "diarization", "diarization", config, config.diarization.local_model_path.is_dir()
        )
    )
    return tuple(stages)


def _run_stage(stage: WorkflowStage) -> bool:
    # Send only model configuration, never credentials, transcript or source paths.
    payload = json.dumps(
        {
            "role": stage.role,
            "config": {
                "models": stage.config.models.model_dump(mode="json"),
                "diarization": stage.config.diarization.model_dump(mode="json"),
            },
        }
    )
    environment = {
        key: value
        for key, value in os.environ.items()
        if not any(secret in key.upper() for secret in ("TOKEN", "KEY", "SECRET", "PASSWORD"))
    }
    environment.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", EWP_OFFLINE_DIAGNOSTIC="1")
    # Neutral CWD also preserves NLTK's safe-import guard in source checkouts.
    # Do not propagate unbounded third-party output/paths to setup reports.
    with tempfile.TemporaryDirectory(prefix="ewp-local-check-") as directory:
        environment["EWP_OFFLINE_DIAGNOSTIC_WORK_ROOT"] = directory
        result = subprocess.run(
            [sys.executable, "-m", "ewp_transcripts.local_workflow"],
            input=payload,
            text=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            cwd=directory,
            env=environment,
            timeout=600,
            check=False,
            creationflags=background_creation_flags(),
        )
    return result.returncode == 0


def test_local_workflow(
    config: ApplicationConfig, *, runner: Callable[[WorkflowStage], bool] = _run_stage
) -> tuple[DiagnosticCheck, ...]:
    """Test each installed model sequentially; never download or process user audio."""
    checks = []
    stages = _stages(config)
    for index, stage in enumerate(stages, 1):
        if os.environ.get("EWP_WORKFLOW_PROGRESS_JSON") == "1":
            print(
                json.dumps(
                    {
                        "stage": "local-workflow",
                        "message": stage.code,
                        "item": index,
                        "total_items": len(stages),
                    }
                ),
                file=sys.stderr,
                flush=True,
            )
        if not stage.available:
            checks.append(
                DiagnosticCheck(
                    code=f"local_workflow_{stage.code}",
                    status=DiagnosticStatus.WARNING,
                    message="Model is not installed; offline workflow test was not performed.",
                    context={"tested": False},
                )
            )
            continue
        try:
            passed = runner(stage)
        except (OSError, subprocess.SubprocessError):
            passed = False
        checks.append(
            DiagnosticCheck(
                code=f"local_workflow_{stage.code}",
                status=DiagnosticStatus.PASS if passed else DiagnosticStatus.FAIL,
                message=(
                    "Offline model smoke test completed on synthetic audio; no user media used."
                    if passed
                    else "Offline model smoke test failed or timed out. Repair models/runtime "
                    "while online, then repeat doctor --test-local-workflow before processing."
                ),
                context={"tested": True, "synthetic_audio": True, "python_network_blocked": True},
            )
        )
    return tuple(checks)


def _exercise(role: str, config: ApplicationConfig, audio: Path) -> None:
    # Reuse the production engine factories, including AMD process isolation.
    from ewp_transcripts.application import (
        _pyannote_diarization,
        _whisperx_alignment,
        _whisperx_asr,
    )

    if role == "asr":
        asr = _whisperx_asr(config)
        if config.models.accelerator == "amd":
            from ewp_transcripts.engines.amd import _HipAsrEngine

            # This stage is already isolated from torch stages; exercise the same
            # production HIP worker implementation without an orphanable grandchild.
            asr = _HipAsrEngine(
                config.models.asr_snapshot_path,
                revision=config.models.asr_revision,
                name=config.models.asr_model,
            )
        try:
            asr.transcribe(audio, language="pl", batch_size=1)
        finally:
            asr.close()
    elif role in {"pl", "en"}:
        alignment = _whisperx_alignment(config)
        try:
            alignment.align(
                audio,
                TranscriptionDraft(
                    language=role,
                    segments=(TranscriptionSegment(text="Test.", start_ms=0, end_ms=5000),),
                ),
                language=role,
            )
        finally:
            alignment.close()
    elif role == "diarization":
        diarization = _pyannote_diarization(config)
        try:
            diarization.diarize(audio, speaker_count=1)
        finally:
            diarization.close()
    else:
        raise ValueError("Unsupported local workflow stage")


def _worker() -> int:
    from ewp_transcripts.engines.offline import deny_worker_network

    deny_worker_network()
    try:
        payload = json.load(sys.stdin)
        config = ApplicationConfig.model_validate(payload["config"])
        # Synthetic silence tests loading/VAD/alignment/diarization initialization.
        # It cannot qualify speech accuracy or every speech-dependent execution path.
        with tempfile.TemporaryDirectory(
            prefix="ewp-model-smoke-", dir=os.environ.get("EWP_OFFLINE_DIAGNOSTIC_WORK_ROOT")
        ) as directory:
            workspace = allocate_work_directory(Path(directory), run_id=uuid4(), job_id="smoke")
            try:
                audio = workspace.path / "synthetic.wav"
                with wave.open(str(audio), "wb") as output:
                    output.setnchannels(1)
                    output.setsampwidth(2)
                    output.setframerate(16000)
                    output.writeframes(b"\0\0" * 16000 * 5)
                with contextlib.redirect_stdout(sys.stderr):
                    _exercise(payload["role"], config, audio)
            finally:
                cleanup_work_directory(workspace)
    except Exception:
        return 3
    return 0


if __name__ == "__main__":
    raise SystemExit(_worker())
