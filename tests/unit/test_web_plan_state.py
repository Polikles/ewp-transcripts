import hashlib
import json
from email.message import Message
from io import BytesIO
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from pydantic import ValidationError

from ewp_transcripts.domain.enums import WarningCode
from ewp_transcripts.web_plan_state import plan_snapshot, remap_plan
from ewp_transcripts.web_profiles import _without_runtime
from ewp_transcripts.web_server import LocalGuiRequestHandler
from ewp_transcripts.web_workflows import GuiWorkflowController
from ewp_transcripts.web_workspaces import GuiWorkspaceController


def plan_fixture(tmp_path):
    source = tmp_path / "s0e01.wav"
    source.write_bytes(b"synthetic media")
    sha = hashlib.sha256(source.read_bytes()).hexdigest()
    request = {
        "path": str(source),
        "output_directory": str(tmp_path),
        "language": "pl",
        "speaker_count": "auto",
        "speech": {"provider": "local", "local_model": "configured"},
    }
    result = {
        "inspection": {
            "discovery": {
                "input_path": str(source),
                "recursive": False,
                "files": [],
                "skipped": [],
            },
            "episodes": [
                {
                    "job_id": "s0e01",
                    "episode_signature_sha256": "a" * 64,
                    "duration_ms": 1000,
                    "sample_rate_hz": 16000,
                    "sources": [
                        {
                            "fingerprint": {
                                "path": str(source),
                                "filename": source.name,
                                "size_bytes": source.stat().st_size,
                                "sha256": sha,
                            },
                            "stream": {
                                "index": 0,
                                "codec": "pcm_s16le",
                                "sample_rate_hz": 16000,
                                "channels": 1,
                            },
                            "duration_ms": 1000,
                            "channel_mode": "mono",
                            "channel_classification": {
                                "original_channels": 1,
                                "detected_mode": "mono",
                                "processing_mode": "mono",
                            },
                            "speaker_id": "speaker_001",
                        }
                    ],
                }
            ],
        },
        "output_directory": str(tmp_path),
        "language": "pl",
        "jobs": [
            {
                "job_id": "s0e01",
                "episode_signature_sha256": "a" * 64,
                "decision": "process",
                "outputs": {
                    "output_directory": str(tmp_path),
                    "result_version": 1,
                    "results": str(tmp_path / "s0e01_results.json"),
                    "partial_results": str(tmp_path / "s0e01.partial.json"),
                    "failed_results": str(tmp_path / "s0e01.failed.json"),
                },
            }
        ],
    }
    return source, request, result


def test_saved_plan_contains_only_preview_metadata_not_warning_payloads(tmp_path):
    _, request, result = plan_fixture(tmp_path)
    result["jobs"][0]["warnings"] = [
        {
            "code": next(iter(WarningCode)).value,
            "message": "CANARY-MESSAGE",
            "context": {"token": "CANARY-SECRET"},
        }
    ]
    saved = plan_snapshot(request, result)
    assert "CANARY" not in saved.model_dump_json()
    assert saved.sources and saved.jobs[0].warning_codes
    assert "confirmed" not in saved.request
    for extra in ({"api_key": "CANARY"}, {"confirmed": True}):
        with pytest.raises(ValidationError):
            plan_snapshot({**request, **extra}, result)


def test_plan_survives_workspace_restart_and_remaps_preserved_sources(tmp_path):
    source, request, result = plan_fixture(tmp_path)
    saved = plan_snapshot(request, result)
    durable = tmp_path / "durable.wav"
    durable.write_bytes(source.read_bytes())
    mapped = remap_plan(saved, {str(source): str(durable)})
    controller = GuiWorkspaceController(
        state_directory=tmp_path / "state",
        resolve_path=GuiWorkflowController().resolve_allowed_path,
    )
    workspace = controller.save(
        name="Planned",
        current_step="workspace-heading",
        fields={},
        pending_media=[
            {"path": str(durable), "name": source.name, "source_sha256": saved.sources[str(source)]}
        ],
        pending_plans=[mapped.model_dump(mode="json")],
    )
    assert workspace.workspace_version == 4
    restarted = GuiWorkspaceController(
        state_directory=controller.state_directory,
        resolve_path=GuiWorkflowController().resolve_allowed_path,
    )
    assert restarted.load(workspace.workspace_id).pending_plans == (mapped,)
    with pytest.raises(ValueError, match="fingerprints"):
        controller.save(
            name="Invalid",
            current_step="workspace-heading",
            fields={},
            pending_plans=[saved.model_dump(mode="json")],
        )
    assert len(controller.documents()) == 1
    legacy = controller.save(name="No plans", current_step="workspace-heading", fields={})
    assert legacy.workspace_version == 3 and "pending_plans" not in legacy.model_dump(mode="json")


def test_selected_tracks_survive_save_restart_and_profile(tmp_path):
    controller = GuiWorkspaceController(
        state_directory=tmp_path / "state",
        resolve_path=GuiWorkflowController().resolve_allowed_path,
    )
    group = "194af8bb-5eca-41fa-ada1-524fb1105016"
    files = []
    for label in "ABCD":
        source = tmp_path / f"show-{label}.wav"
        source.write_bytes(label.encode())
        files.append(
            {
                "path": str(source),
                "name": source.name,
                "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
                **({"track_group": group} if label != "B" else {}),
            }
        )
    saved = controller.save(name="Tracks", current_step="", fields={}, pending_media=files)
    restored = _without_runtime(controller.load(saved.workspace_id))
    assert restored.workspace_version == 6
    assert [item.track_group for item in restored.pending_media] == [group, None, group, group]
    with pytest.raises(ValidationError, match="two to six"):
        controller.save(name="Incomplete", current_step="", fields={}, pending_media=files[:2])
    with pytest.raises(ValidationError, match="version 6"):
        type(saved).model_validate({**saved.model_dump(), "workspace_version": 5})


def call_revalidate(snapshot, result, *, token="expected", confirmed=True):
    body = json.dumps(
        {"snapshot": snapshot.model_dump(mode="json"), "confirmed": confirmed}
    ).encode()
    handler = LocalGuiRequestHandler.__new__(LocalGuiRequestHandler)
    workflows = Mock()
    workflows.run.return_value = SimpleNamespace(status="completed", result=result)
    queue = Mock()
    handler.server = SimpleNamespace(
        server_port=8765,
        gui_csrf_token="expected",
        gui_workflows=workflows,
        gui_transcriptions=queue,
    )
    handler.path = "/api/v1/plans/revalidate"
    handler.headers = Message()
    for key, value in {
        "Host": "127.0.0.1:8765",
        "Origin": "http://127.0.0.1:8765",
        "Content-Length": str(len(body)),
        "X-EWP-CSRF": token,
    }.items():
        handler.headers[key] = value
    handler.rfile = BytesIO(body)
    handler._write_response = Mock()
    handler.do_POST()
    assert not queue.mock_calls
    return handler._write_response.call_args.args[0], workflows


@pytest.mark.parametrize(
    "token,confirmed,status",
    [("wrong", True, 403), ("expected", False, 400), ("expected", True, 200)],
)
def test_revalidate_requires_session_and_new_confirmation(tmp_path, token, confirmed, status):
    _, request, result = plan_fixture(tmp_path)
    snapshot = plan_snapshot(request, result)
    response, workflows = call_revalidate(snapshot, result, token=token, confirmed=confirmed)
    assert response.status == status
    assert workflows.run.call_count == int(status == 200)


@pytest.mark.parametrize("change", ["source", "outputs", "decision"])
def test_revalidate_refuses_changed_saved_plan(tmp_path, change):
    _, request, result = plan_fixture(tmp_path)
    snapshot = plan_snapshot(request, result)
    if change == "source":
        result["inspection"]["episodes"][0]["sources"][0]["fingerprint"]["sha256"] = "b" * 64
    elif change == "outputs":
        result["jobs"][0]["outputs"]["results"] = str(tmp_path / "new_results.json")
    else:
        result["jobs"][0].update(
            decision="skip",
            existing_result={
                "path": str(tmp_path / "s0e01_results.json"),
                "job_id": "s0e01",
                "episode_signature_sha256": "a" * 64,
                "result_version": 1,
            },
        )
    response, _ = call_revalidate(snapshot, result)
    assert response.status == 400
    assert json.loads(response.body)["error"]["code"] == "GUI_PLAN_CHANGED_REVIEW_REQUIRED"


def test_profile_transfer_and_background_checkpoint_keep_previews(tmp_path):
    from ewp_transcripts.config import SubtitlesConfig
    from ewp_transcripts.gui_library import GuiLibrary
    from ewp_transcripts.web_profiles import GuiProfileController
    from ewp_transcripts.web_recovery import GuiStartupRecovery

    source, request, result = plan_fixture(tmp_path)
    preview = plan_snapshot(request, result)
    resolve = GuiWorkflowController().resolve_allowed_path
    workspaces = GuiWorkspaceController(
        state_directory=tmp_path / "workspaces", resolve_path=resolve
    )
    saved = workspaces.save(
        name="Before queue",
        current_step="workspace-heading",
        fields={},
        pending_media=[
            {
                "path": str(source),
                "name": source.name,
                "source_sha256": preview.sources[str(source)],
            }
        ],
        pending_plans=[preview.model_dump(mode="json")],
    )
    recovery = GuiStartupRecovery(tmp_path / "recovery.json")
    recovery.remember(saved.workspace_id, "")
    recovery.checkpoint((), lambda _: workspaces)
    assert workspaces.load(saved.workspace_id).pending_plans == (preview,)

    def profiles(state):
        catalog = GuiWorkspaceController(state_directory=state / "workspaces", resolve_path=resolve)
        library = GuiLibrary(
            state_directory=catalog.state_directory,
            resolve_path=resolve,
            subtitles=SubtitlesConfig(),
        )
        return GuiProfileController(state_directory=state, workspaces=catalog, library=library)

    profile = profiles(tmp_path / "first").capture(
        name="Plans", preferences={}, fields={}, workspaces=(saved,), dictionary_paths=[]
    )
    target = profiles(tmp_path / "second")
    target.restore(profile.model_dump(mode="json"))
    imported = target.workspaces.documents()[0]
    assert imported.pending_plans == (preview,) and imported.workspace_version == 4


def test_invalid_saved_request_is_rejected_without_logging_credentials(tmp_path):
    _, request, result = plan_fixture(tmp_path)
    preview = plan_snapshot(request, result).model_copy(
        update={"request": {**request, "api_key": "CANARY-PRIVATE"}}
    )
    response, workflows = call_revalidate(preview, result)
    assert response.status == 400 and not workflows.run.called
    assert b"CANARY-PRIVATE" not in response.body
