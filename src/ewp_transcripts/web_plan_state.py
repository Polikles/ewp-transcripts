"""Bounded, credential-free plan previews. Snapshots never authorize queue operations."""

from __future__ import annotations

import json
import re
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from ewp_transcripts.config import SpeechConfig
from ewp_transcripts.domain.enums import WarningCode
from ewp_transcripts.domain.models import DryRunResult, ExistingResult, PlannedOutputPaths
from ewp_transcripts.input_options import recording_identity, stream_choices


class PlanRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    path: str = Field(min_length=1, max_length=4096)
    output_directory: str = Field(min_length=1, max_length=4096)
    project_audio: bool | None = Field(default=None, strict=True)
    language: Literal["pl", "en", "auto"] = "pl"
    speaker_count: Literal["auto"] | int = "auto"
    group_paths: list[str] = Field(default_factory=list, max_length=6)
    group_id: str | None = None
    recording_id: str | None = None
    selected_streams: dict[str, int] = Field(default_factory=dict, max_length=6)
    speech: SpeechConfig = SpeechConfig()

    @field_validator("speaker_count", mode="before")
    @classmethod
    def speakers(cls, value: Any) -> Any:
        if value != "auto" and (type(value) is not int or not 1 <= value <= 32):
            raise ValueError("Invalid plan speaker count")
        return value

    @field_validator("group_id", "recording_id")
    @classmethod
    def identity(cls, value: str | None) -> str | None:
        return recording_identity(value)

    @field_validator("group_paths")
    @classmethod
    def paths(cls, value: list[str]) -> list[str]:
        if any(not path or len(path) > 4096 for path in value):
            raise ValueError("Invalid plan source paths")
        return value

    @field_validator("selected_streams", mode="before")
    @classmethod
    def streams(cls, value: Any) -> Any:
        stream_choices(value)
        return value


class PlannedJobPreview(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    job_id: str = Field(min_length=1, max_length=4096)
    episode_signature_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    decision: Literal["process", "skip"]
    outputs: PlannedOutputPaths | None = None
    existing_result: ExistingResult | None = None
    warning_codes: tuple[WarningCode, ...] = Field(default=(), max_length=100)


class GuiPlanSnapshot(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    request: dict[str, Any]
    sources: dict[str, str] = Field(min_length=1, max_length=6)
    jobs: tuple[PlannedJobPreview, ...] = Field(min_length=1, max_length=6)

    @model_validator(mode="after")
    def bounded(self) -> GuiPlanSnapshot:
        if len(self.model_dump_json().encode()) > 256 * 1024:
            raise ValueError("Saved plan preview is too large")
        return self

    @field_validator("request")
    @classmethod
    def request_shape(cls, value: dict[str, Any]) -> dict[str, Any]:
        PlanRequest.model_validate(value)
        if len(json.dumps(value).encode()) > 64 * 1024:
            raise ValueError("Plan request is too large")
        return value  # Preserve sparse request shape for exact GUI signature comparison.

    @field_validator("sources")
    @classmethod
    def fingerprints(cls, value: dict[str, str]) -> dict[str, str]:
        if any(
            not path or len(path) > 4096 or not re.fullmatch(r"[0-9a-f]{64}", sha)
            for path, sha in value.items()
        ):
            raise ValueError("Invalid plan source fingerprint")
        return value


def plan_snapshot(request: dict[str, Any], result: dict[str, Any]) -> GuiPlanSnapshot:
    plan = DryRunResult.model_validate(result)
    return GuiPlanSnapshot(
        request=request,
        sources={
            str(source.fingerprint.path): source.fingerprint.sha256
            for episode in plan.inspection.episodes
            for source in episode.sources
        },
        jobs=tuple(
            PlannedJobPreview(
                job_id=job.job_id,
                episode_signature_sha256=job.episode_signature_sha256,
                decision=job.decision.value,
                outputs=job.outputs,
                existing_result=job.existing_result,
                warning_codes=tuple(w.code for w in job.warnings),
            )
            for job in plan.jobs
        ),
    )


def remap_plan(snapshot: GuiPlanSnapshot, paths: dict[str, str]) -> GuiPlanSnapshot:
    request = dict(snapshot.request)
    request["path"] = paths.get(request["path"], request["path"])
    if "group_paths" in request:
        request["group_paths"] = [paths.get(path, path) for path in request["group_paths"]]
    if "selected_streams" in request:
        request["selected_streams"] = {
            paths.get(path, path): index for path, index in request["selected_streams"].items()
        }
    return snapshot.model_copy(
        update={
            "request": request,
            "sources": {paths.get(path, path): sha for path, sha in snapshot.sources.items()},
        }
    )
