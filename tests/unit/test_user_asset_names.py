"""Portable readable names, separate profiles and compatible immutable dictionaries."""

import json
from pathlib import Path

import pytest
from test_gui_user_storage import services

from ewp_transcripts.user_asset_names import dictionary_destination, profile_filename


@pytest.mark.parametrize("name", ["Profil_DS", "Mój profil roboczy", "Podcast 2026"])
def test_custom_profile_name_is_the_filename(name):
    assert profile_filename(name) == name + ".json"


@pytest.mark.parametrize(
    "name", ["../escape", "a/b", "a?b", "CON", "LPT1.txt", "x" * 400, "ą" * 200]
)
def test_unsafe_or_long_name_is_bounded_and_stays_a_basename(name):
    result = profile_filename(name)
    assert Path(result).name == result and not any(c in result for c in "/\\:<>?*|")
    assert len(result.encode()) < 220
    assert result not in {"CON.json", "LPT1.txt.json"}
    assert profile_filename(name) == result


def test_format_controls_cannot_disguise_a_profile_extension():
    assert "\u202e" not in profile_filename("profile\u202eexe")
    assert "\x85" not in profile_filename("profile\x85")


def test_sanitized_names_do_not_collide():
    assert profile_filename("a/b") != profile_filename("a?b")
    assert profile_filename("Mój") == profile_filename("Mo\u0301j")


def test_named_profiles_are_independent_and_last_selection_survives_restart(tmp_path, monkeypatch):
    storage, library, profiles, dictionaries = services(tmp_path, monkeypatch)
    for name in ["Profil_DS", "Other"]:
        profiles.capture(name=name, preferences={}, fields={}, workspaces=(), dictionary_paths=[])
        assert profiles.path.name == name + ".json"
    assert (storage.profiles / "Profil_DS.json").is_file()
    assert not (storage.profiles / "user-profile.json").exists()
    _, _, restarted, _ = services(tmp_path, monkeypatch)
    assert restarted.load()["profile"]["name"] == "Other"
    original = json.loads((storage.profiles / "Profil_DS.json").read_bytes())
    restored = restarted.restore(original)
    assert restored["filename"] == "Profil_DS.json" and restarted.path.name == "Profil_DS.json"
    assert (storage.profiles / "Other.json").is_file()


def test_legacy_generic_snapshot_is_copied_to_its_custom_name_without_work_import(
    tmp_path, monkeypatch
):
    storage, library, profiles, dictionaries = services(tmp_path, monkeypatch)
    original = profiles.capture(
        name="Profil_DS", preferences={}, fields={}, workspaces=(), dictionary_paths=[]
    )
    raw = original.model_dump_json(indent=2).encode()
    profiles.path.unlink()
    profiles.selection_path.unlink()
    profiles.legacy_path.write_bytes(raw)
    storage.migrate(profiles, library)
    assert profiles.path.name == "Profil_DS.json" and profiles.path.read_bytes() == raw
    assert profiles.legacy_path.read_bytes() == raw
    assert not profiles.workspaces.documents()


@pytest.mark.parametrize(
    "filename", ["../elsewhere.json", "C:\\bad.json", "CON.json", "x.json/child", "bad?.json"]
)
def test_active_profile_pointer_cannot_escape_or_use_unsafe_names(tmp_path, monkeypatch, filename):
    _, _, profiles, _ = services(tmp_path, monkeypatch)
    profiles.selection_path.parent.mkdir(exist_ok=True)
    profiles.selection_path.write_text(json.dumps({"filename": filename}))
    with pytest.raises(ValueError):
        _ = profiles.path


def test_readable_dictionary_path_conflicts_and_links_preserve_originals(tmp_path):
    payload = json.dumps({"dictionary_id": "dict-v1", "project_id": "Podcast", "language": "pl"})
    path = dictionary_destination(tmp_path, payload)
    assert path == tmp_path / "Podcast/correction-pl/dict-v1.json"
    path.parent.mkdir(parents=True)
    path.write_text("different edition")
    collision = dictionary_destination(tmp_path, payload, preserve_conflict=True)
    assert collision.parent == path.parent and collision.name.startswith("dict-v1--")
    assert path.read_text() == "different edition"
    path.unlink()
    target = tmp_path / "outside"
    target.write_text("do not read")
    path.symlink_to(target)
    with pytest.raises(ValueError, match="linked"):
        dictionary_destination(tmp_path, payload)
