"""Durable user assets survive result deletion, release changes and profile transfer."""

import json
import shutil
from pathlib import Path

import pytest

from ewp_transcripts.config import SubtitlesConfig
from ewp_transcripts.gui_library import GuiLibrary
from ewp_transcripts.gui_user_storage import GuiUserStorage
from ewp_transcripts.web_dictionaries import GuiDictionaryController
from ewp_transcripts.web_profiles import GuiProfileController
from ewp_transcripts.web_workflows import GuiWorkflowController
from ewp_transcripts.web_workspaces import GuiWorkspaceController

ROOT = Path(__file__).resolve().parents[2]


def services(root, monkeypatch):
    state = root / "work-state"
    monkeypatch.setenv("EWP_GUI_STATE_DIR", str(state))
    storage = GuiUserStorage(state)
    resolve = GuiWorkflowController().resolve_allowed_path
    library = GuiLibrary(
        state_directory=state,
        resolve_path=resolve,
        subtitles=SubtitlesConfig(),
        default_directory=storage.dictionaries,
    )
    profiles = GuiProfileController(
        state_directory=state,
        profile_directory=storage.profiles,
        dictionary_directory=storage.dictionaries,
        workspaces=GuiWorkspaceController(
            state_directory=state / "gui-workspaces", resolve_path=resolve
        ),
        library=library,
    )
    dictionaries = GuiDictionaryController(
        resolve_path=resolve, library=library, default_directory=storage.dictionaries
    )
    return storage, library, profiles, dictionaries


def capture(profiles, paths=()):
    return profiles.capture(
        name="Local", preferences={}, fields={}, workspaces=(), dictionary_paths=list(paths)
    )


def test_builtin_editions_are_exact_and_survive_outputs_deletion_and_release_change(
    tmp_path, monkeypatch
):
    storage, library, profiles, dictionaries = services(tmp_path, monkeypatch)
    storage.migrate(profiles, library)
    catalog = dictionaries.catalog("dictionaries")
    assert catalog["count"] == 4
    assert {item["kind"] for item in catalog["items"]} == {"correction", "translation"}
    for item in catalog["items"]:
        originals = list((ROOT / "dictionaries").rglob(Path(item["path"]).name))
        assert len(originals) == 1 and Path(item["path"]).read_bytes() == originals[0].read_bytes()
    payload = capture(profiles, [item["path"] for item in catalog["items"]])
    assert profiles.path == tmp_path / "profiles/Local.json"
    assert profiles.path.is_file()
    output = tmp_path / "outputs"
    output.mkdir()
    (output / "old-result.json").write_text("{}")
    shutil.rmtree(output)
    version = tmp_path / "versions/new/app"
    version.mkdir(parents=True)
    monkeypatch.chdir(version)
    new_storage, new_library, new_profiles, new_dictionaries = services(tmp_path, monkeypatch)
    new_storage.migrate(new_profiles, new_library)
    assert new_dictionaries.catalog("dictionaries") == catalog
    assert new_profiles.load()["profile"]["name"] == payload.name
    assert not output.exists() and not (version / "dictionaries").exists()


def test_legacy_copy_preserves_editions_hidden_state_profile_and_original_bytes(
    tmp_path, monkeypatch
):
    storage, library, profiles, dictionaries = services(tmp_path, monkeypatch)
    payload = capture(profiles).model_dump(mode="json")
    profiles.path.unlink()
    profiles.selection_path.unlink()
    storage.state.mkdir(exist_ok=True)
    original_profile = (json.dumps(payload) + "\n").encode()
    (storage.state / "user-profile.json").write_bytes(original_profile)
    source = ROOT / "dictionaries/ethics-in-the-loop/correction/pl/ethics-in-the-loop-pl-v2.json"
    document = json.loads(source.read_bytes())
    document.update(dictionary_id="user-v1", project_id="custom")
    old = tmp_path / "outputs/dictionaries/user-v1.json"
    old.parent.mkdir(parents=True)
    old.write_text(json.dumps(document))
    before = old.read_bytes()
    library.visibility(path=str(old), digest=library.view(str(old))["sha256"], visible=False)
    other = tmp_path / "versions/old/app/dictionaries/user-v1.json"
    other.parent.mkdir(parents=True)
    document["project_id"] = "other"
    other.write_text(json.dumps(document))
    storage.migrate(profiles, library)
    assert profiles.path.read_bytes() == original_profile
    assert old.read_bytes() == before
    all_items = dictionaries.catalog("", include_hidden=True)["items"]
    copies = [item for item in all_items if item["dictionary_id"] == "user-v1"]
    assert len(copies) == 2 and sum(item["hidden"] for item in copies) == 1
    assert dictionaries.catalog("")["count"] == 5
    hidden_before = library._read()["hidden"]
    storage.migrate(profiles, library)
    assert library._read()["hidden"] == hidden_before
    assert dictionaries.catalog("", include_hidden=True)["items"] == all_items
    hidden = next(item for item in copies if item["hidden"])
    library.visibility(path=hidden["path"], digest=hidden["sha256"], visible=True)
    storage.migrate(profiles, library)
    assert dictionaries.catalog("")["count"] == 6


def test_profile_dictionary_import_uses_durable_root_and_is_idempotent(tmp_path, monkeypatch):
    storage, library, profiles, dictionaries = services(tmp_path, monkeypatch)
    storage.migrate(profiles, library)
    items = dictionaries.catalog("")["items"]
    saved = capture(profiles, [items[0]["path"]])
    before = Path(items[0]["path"]).read_bytes()
    first = profiles.restore(saved.model_dump(mode="json"))
    second = profiles.restore(saved.model_dump(mode="json"))
    assert first["profile"] == second["profile"]
    assert first["profile"]["preferences"]["dictionaryDirectory"] == str(storage.dictionaries)
    assert not list(storage.state.glob("profile-dictionaries"))
    assert Path(items[0]["path"]).read_bytes() == before
    assert dictionaries.catalog("")["count"] == 4


def test_alias_import_and_custom_library_do_not_depend_on_working_directory(tmp_path, monkeypatch):
    storage, library, profiles, dictionaries = services(tmp_path, monkeypatch)
    payload = (
        ROOT / "dictionaries/ethics-in-the-loop/correction/pl/ethics-in-the-loop-pl-v1.json"
    ).read_text()
    item = library.import_dictionary(payload=payload, directory="dictionaries")
    assert Path(item["path"]).parent == storage.dictionaries / "ethics-in-the-loop/correction-pl"
    assert dictionaries.catalog("dictionaries")["count"] == 1
    custom = tmp_path / "another-library"
    library.import_dictionary(payload=payload, directory=str(custom))
    assert dictionaries.catalog(str(custom))["count"] == 1


def test_linked_storage_is_rejected_and_linked_legacy_is_not_followed(tmp_path, monkeypatch):
    outside = tmp_path / "outside"
    outside.mkdir()
    program = tmp_path / "program"
    program.mkdir()
    (program / "dictionaries").symlink_to(outside, target_is_directory=True)
    with pytest.raises(ValueError, match="linked"):
        services(program, monkeypatch)
    assert not list(outside.iterdir())
    (program / "dictionaries").unlink()
    storage, library, profiles, dictionaries = services(program, monkeypatch)
    (program / "outputs").symlink_to(outside, target_is_directory=True)
    storage.migrate(profiles, library)
    assert dictionaries.catalog("")["count"] == 4
    assert not list(outside.iterdir())
