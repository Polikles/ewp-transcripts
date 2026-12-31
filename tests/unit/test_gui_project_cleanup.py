from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import pytest

from ewp_transcripts.domain.revision import sha256_file
from ewp_transcripts.project_audio import playback_index
from ewp_transcripts.project_ownership import note_artifact
from ewp_transcripts.web_project_cleanup import delete_project_save
from ewp_transcripts.web_workspaces import (
    GuiWorkspaceController,
    GuiWorkspaceDocument,
    _write_private_json,
)


@pytest.fixture
def project(tmp_path, monkeypatch):
    state = tmp_path / "state"
    monkeypatch.setenv("EWP_GUI_STATE_DIR", str(state))
    root = tmp_path / "episode"
    result = root / "asr" / "episode_results.json"
    result.parent.mkdir(parents=True)
    result.write_text("{}")
    audio = root / "audio" / "ewp-episode-1-deadbeef.wav"
    audio.parent.mkdir()
    audio.write_bytes(b"synthetic")
    index = playback_index(result)
    _write_private_json(
        index,
        {
            "result": sha256_file(result),
            "tracks": {"one": {"name": audio.name, "sha256": sha256_file(audio)}},
        },
    )
    note_artifact(index)
    review = index.parent / "reviews" / "abc.json"
    review.parent.mkdir()
    review.write_text("draft")
    note_artifact(review)
    controllers = tuple(
        GuiWorkspaceController(state_directory=tmp_path / name, resolve_path=Path)
        for name in ("default", "custom")
    )

    def save(name, catalog=0, fields=None, pending=()):
        entry = GuiWorkspaceDocument(
            workspace_id=str(uuid4()),
            name=name,
            current_step="review",
            pending_media=pending,
            saved_at=datetime.now(UTC),
            fields=fields or {"review-result-path": str(result), "review-project-path": str(root)},
        )
        _write_private_json(
            controllers[catalog].document_path(entry.workspace_id), entry.model_dump(mode="json")
        )
        return entry.workspace_id

    def delete(identifier, name, catalog=0, complete=True, media=False):
        return delete_project_save(
            controllers[catalog],
            identifier,
            name,
            controllers,
            complete=complete,
            remove_media_copies=media,
        )

    return save, delete, result, audio, index, review


def test_keep_shared_files_and_report_every_save_then_remove_only_exact_generated_bytes(project):
    save, delete, result, audio, index, review = project
    first = save("one")
    second = save("two", 1)
    third = save("three")
    report = delete(first, "one")
    assert not report["removed"]
    assert {item["name"] for item in report["retained"]} == {audio.name, index.name, review.name}
    assert all(item["workspaces"] == ["three", "two"] for item in report["retained"])
    assert not delete(third, "three")["removed"]
    assert all(item.exists() for item in [audio, index, review])
    unrelated = review.with_name("mine.json")
    unrelated.write_text("not managed")
    exported = audio.parent.parent / "exports" / "transcript.txt"
    exported.parent.mkdir()
    exported.write_text("export")
    note_artifact(exported)
    report = delete(second, "two", 1)
    assert set(report["removed"]) == {audio.name, index.name, review.name}
    assert not any(item.exists() for item in [audio, index, review])
    assert all(item.exists() for item in [unrelated, result, exported])


def test_edited_files_unverified_audio_and_links_are_never_deleted(project):
    save, delete, result, audio, index, review = project
    original = review.with_name("linked.json")
    original.write_text("draft")
    note_artifact(original)
    original.unlink()
    original.symlink_to(result)
    audio.write_bytes(b"changed")
    review.write_text("manual edit")
    first = save("one")
    with pytest.raises(ValueError, match="changed"):
        delete(first, "wrong name")
    report = delete(first, "one")
    assert not report["removed"]
    assert set(report["failed"]) == {audio.name, index.name, review.name, original.name}
    assert all(item.exists() for item in [audio, index, review, original, result])


def test_keep_direct_references_across_catalogs_and_skip_incomplete_checks(project):
    save, delete, result, audio, index, review = project
    first = save("one")
    save("other", 1, {"input-path": str(audio), "review-path": str(review)})
    assert not delete(first, "one")["removed"]
    missing = save("offline")
    assert delete(missing, "offline", complete=False)["incomplete"]
    invalid = save("invalid")
    (result.parents[2] / "custom" / "broken.workspace.json").write_text("!")
    assert delete(invalid, "invalid")["incomplete"]
    assert all(item.exists() for item in [audio, index, review, result])


def test_project_removal_handles_missing_and_shared_media_without_deleting_originals(project):
    from ewp_transcripts.storage import preserve_gui_selected_source
    from ewp_transcripts.web_workspaces import GuiWorkspaceMedia

    save, delete, result, *_ = project
    root = result.parents[1]
    fields = {"output-path": str(root)}
    original = root / "lecture.wav"
    original.write_bytes(b"synthetic audio")
    copy, digest = preserve_gui_selected_source(original, output_directory=root, category="media")

    def selection(path):
        return GuiWorkspaceMedia(path=str(path), source_sha256=digest, name=path.name)

    first = save("one", fields=fields, pending=(selection(copy),))
    second = save("two", 1, fields, (selection(copy), selection(original)))
    kept = delete(first, "one", media=True)
    assert kept["retained"] == [{"name": original.name, "workspaces": ["two"]}]
    assert copy.exists() and original.exists()
    assert delete(second, "two", 1, media=True)["removed"] == [original.name]
    assert original.exists() and not copy.exists()
    missing = save("offline", fields=fields, pending=(selection(copy),))
    assert delete(missing, "offline", media=True)["deleted"]
    copy.write_bytes(b"manually replaced")
    changed = save("changed", fields=fields, pending=(selection(copy),))
    assert delete(changed, "changed", media=True)["failed"] == [original.name]
    assert copy.read_bytes() == b"manually replaced"
