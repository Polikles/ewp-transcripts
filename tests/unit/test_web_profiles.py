"""Portable profiles retain dictionary bytes and inactive workspace references, never keys."""

import json
from pathlib import Path
from uuid import uuid4

import pytest

from ewp_transcripts.config import SubtitlesConfig
from ewp_transcripts.gui_library import GuiLibrary
from ewp_transcripts.web_profiles import GuiProfileController
from ewp_transcripts.web_projects import GuiProjects, ProjectCatalog
from ewp_transcripts.web_workflows import GuiWorkflowController
from ewp_transcripts.web_workspaces import GuiWorkspaceController, GuiWorkspaceDocument

ROOT = Path(__file__).resolve().parents[2]


def controller(root: Path) -> GuiProfileController:
    resolve = GuiWorkflowController().resolve_allowed_path
    library = GuiLibrary(
        state_directory=root / "workspaces", resolve_path=resolve, subtitles=SubtitlesConfig()
    )
    workspaces = GuiWorkspaceController(state_directory=root / "workspaces", resolve_path=resolve)
    return GuiProfileController(state_directory=root, workspaces=workspaces, library=library)


def capture(service: GuiProfileController, **kwargs):
    return service.capture(
        name="Portable",
        preferences={"locale": "pl", "showEta": True, "playbackSpeed": 1.5},
        fields={"workflow-language": "en"},
        workspaces=(),
        dictionary_paths=[],
        **kwargs,
    )


def test_profile_can_transfer_locations_without_embedded_dictionary_bytes(tmp_path):
    first, second = controller(tmp_path / "first"), controller(tmp_path / "second")
    for service in (first, second):
        service.projects = GuiProjects(
            service.directory / "projects.json", GuiWorkflowController().resolve_allowed_path
        )
    first.projects.merge(
        ProjectCatalog.model_validate(
            {
                "locations": [
                    {"name": "Windows input", "kind": "input", "path": "C:\\Podcasts\\Audio"}
                ]
            }
        )
    )
    profile = first.capture(
        name="References only",
        preferences={},
        fields={"correction-dictionary": "C:\\Podcasts\\dictionary.json"},
        workspaces=(),
        dictionary_paths=[],
    )
    payload = profile.model_dump(mode="json")
    assert not payload["dictionaries"]
    assert payload["fields"]["correction-dictionary"] == "C:\\Podcasts\\dictionary.json"
    second.restore(payload)
    assert not second.projects.listing()["locations"][0]["available"]
    assert not (second.directory / "profile-dictionaries").exists()


def test_profile_transfer_preserves_immutable_dictionaries_and_missing_workspace_paths(
    tmp_path: Path,
) -> None:
    first, second = controller(tmp_path / "first"), controller(tmp_path / "second")
    original = ROOT / "dictionaries/ethics-in-the-loop/correction/pl/ethics-in-the-loop-pl-v1.json"
    dictionary = tmp_path / original.name
    dictionary.write_bytes(original.read_bytes().replace(b"\n", b"\r\n"))
    before = dictionary.read_bytes()
    first.library.save_profile(name="Custom", colors=["#123456"])
    first.library.visibility(
        path=str(dictionary), digest=first.library.view(str(dictionary))["sha256"], visible=False
    )
    workspace = GuiWorkspaceDocument(
        workspace_id=str(uuid4()),
        name="Away",
        saved_at="2026-11-20T00:00:00Z",
        current_step="workspace-heading",
        fields={
            "input-path": str(tmp_path / "missing.wav"),
            "correction-dictionary": str(dictionary),
        },
    )
    saved = first.capture(
        name="Portable",
        preferences={"locale": "pl", "showEta": True, "playbackSpeed": 2},
        fields={"workflow-language": "en", "correction-dictionary": str(dictionary)},
        workspaces=(workspace,),
        dictionary_paths=[str(dictionary)],
    )
    result = second.restore(saved.model_dump(mode="json"))
    assert result["profile"]["preferences"]["showEta"] is True
    assert len(second.workspaces.documents()) == 2
    away = next(item for item in second.workspaces.documents() if item.name == "Away")
    transferred = Path(away.fields["correction-dictionary"])
    assert transferred.read_bytes() == before == dictionary.read_bytes()
    assert second.library.hidden(str(transferred), second.library.view(str(transferred))["sha256"])
    assert not next(item for item in second.workspaces.list() if item.name == "Away").available
    assert any(item["id"] == "Custom" for item in second.library.profiles()["profiles"])
    # Importing again is idempotent and does not start jobs or require original media.
    second.restore(saved.model_dump(mode="json"))
    assert len(second.workspaces.documents()) == 2
    second.load()
    assert len(second.workspaces.documents()) == 2
    assert not (tmp_path / "missing.wav").exists()
    assert not (second.directory / "runtime-timings.json").exists()


@pytest.mark.parametrize(
    "mutation",
    [
        lambda doc: doc.update(api_key="DO-NOT-PERSIST"),
        lambda doc: doc["preferences"].update(api_key="DO-NOT-PERSIST"),
        lambda doc: doc["fields"].update(confirmed=True),
        lambda doc: doc["preferences"].update(playbackSpeed=9),
        lambda doc: doc["preferences"].update(showEta="true"),
    ],
)
def test_invalid_profile_is_rejected_before_any_writes(tmp_path: Path, mutation) -> None:
    first = controller(tmp_path / "first")
    document = capture(first).model_dump(mode="json")
    mutation(document)
    target = controller(tmp_path / "target")
    with pytest.raises(ValueError):
        target.restore(document)
    assert not target.directory.exists()


def test_dictionary_transfer_rejects_hash_change_without_overwrite(tmp_path: Path) -> None:
    first = controller(tmp_path / "first")
    source = ROOT / "dictionaries/ethics-in-the-loop/correction/pl/ethics-in-the-loop-pl-v1.json"
    saved = first.capture(
        name="Test", preferences={}, fields={}, workspaces=(), dictionary_paths=[str(source)]
    )
    document = saved.model_dump(mode="json")
    document["dictionaries"][0]["sha256"] = "0" * 64
    target = controller(tmp_path / "target")
    with pytest.raises(ValueError, match="hash"):
        target.restore(document)
    assert not target.directory.exists()


def test_independent_dictionary_import_export_never_rewrites_editions(tmp_path: Path) -> None:
    library = controller(tmp_path / "state").library
    source = ROOT / "dictionaries/ethics-in-the-loop/correction/pl/ethics-in-the-loop-pl-v1.json"
    exported = library.export_dictionary(str(source))
    imported = library.import_dictionary(
        payload=exported["payload"], directory=str(tmp_path / "dicts")
    )
    assert Path(imported["path"]).read_bytes() == source.read_bytes()
    assert library.export_dictionary(imported["path"]) == exported
    assert (
        library.import_dictionary(payload=exported["payload"], directory=str(tmp_path / "dicts"))
        == imported
    )
    changed = json.loads(exported["payload"])
    changed["entries"][0]["target"] = "Changed"
    with pytest.raises(ValueError, match="different content"):
        library.import_dictionary(payload=json.dumps(changed), directory=str(tmp_path / "dicts"))
    assert Path(imported["path"]).read_bytes() == source.read_bytes()


def test_profile_discards_consent_and_rejects_credentials_in_endpoints(tmp_path: Path) -> None:
    service = controller(tmp_path / "state")
    profile = service.capture(
        name="Safe",
        preferences={},
        fields={"correction-allow-remote": True},
        workspaces=(),
        dictionary_paths=[],
    )
    assert profile.fields["correction-allow-remote"] is False
    document = profile.model_dump(mode="json")
    document["fields"]["correction-endpoint"] = "https://user:DO-NOT-PERSIST@example.invalid/api"
    with pytest.raises(ValueError, match="credentials") as failure:
        service.restore(document)
    assert "DO-NOT-PERSIST" not in str(failure.value)
    assert "DO-NOT-PERSIST" not in service.path.read_text()


def test_imported_palette_does_not_overwrite_existing_custom_palette(tmp_path: Path) -> None:
    source, target = controller(tmp_path / "source"), controller(tmp_path / "target")
    source.library.save_profile(name="Personal", colors=["#123456"])
    target.library.save_profile(name="Personal", colors=["#654321"])
    source.library.save_profile(name="pl", colors=["#abcdef"])
    target.library.save_profile(name="pl", colors=["#fedcba"])
    profile = source.capture(
        name="Colors",
        preferences={},
        fields={"workflow-language": "pl", "gui-palette-profile": "pl"},
        workspaces=(),
        dictionary_paths=[],
    )
    target.restore(profile.model_dump(mode="json"))
    imported_fields = target.workspaces.documents()[0].fields
    assert imported_fields["workflow-language"] == "pl"
    assert imported_fields["gui-palette-profile"] != "pl"
    palettes = {item["id"]: item["colors"] for item in target.library.profiles()["profiles"]}
    assert palettes["Personal"] == ["#654321"]
    assert ["#123456"] in palettes.values()
    assert len(palettes) == len(target.library.profiles()["profiles"])


@pytest.mark.parametrize("speed", [0.25, 0.5, 1.5, 2, 4])
def test_native_playback_rates_can_be_saved_in_profiles(speed):
    from ewp_transcripts.web_profiles import GuiPreferences

    assert GuiPreferences(playbackSpeed=speed).playbackSpeed == speed


def test_legacy_profile_gains_safe_personalization_defaults(tmp_path):
    profile = capture(controller(tmp_path / "source")).model_dump(mode="json")
    for key in ("defaultPalette", "titleBarMode", "titleBarColor"):
        profile["preferences"].pop(key)
    restored = controller(tmp_path / "target").restore(profile)["profile"]["preferences"]
    assert restored["defaultPalette"] == "configured"
    assert restored["titleBarMode"] == "system"
    assert restored["titleBarColor"] == "#24485c"


def test_personalization_transfer_remaps_conflicting_default_palette(tmp_path):
    source, target = controller(tmp_path / "source"), controller(tmp_path / "target")
    source.library.save_profile(name="Personal", colors=["#123456"])
    target.library.save_profile(name="Personal", colors=["#654321"])
    profile = source.capture(
        name="Appearance",
        preferences={
            "defaultPalette": "Personal",
            "titleBarMode": "custom",
            "titleBarColor": "#5b193f",
        },
        fields={},
        workspaces=(),
        dictionary_paths=[],
    )
    prefs = target.restore(profile.model_dump(mode="json"))["profile"]["preferences"]
    palettes = {item["id"]: item["colors"] for item in target.library.profiles()["profiles"]}
    assert palettes[prefs["defaultPalette"]] == ["#123456"]
    assert palettes["Personal"] == ["#654321"]
    assert prefs["titleBarMode"] == "custom" and prefs["titleBarColor"] == "#5b193f"


@pytest.mark.parametrize("prefs", [{"titleBarMode": "invalid"}, {"titleBarColor": "red"}])
def test_invalid_native_personalization_is_rejected_before_writes(tmp_path, prefs):
    document = capture(controller(tmp_path / "source")).model_dump(mode="json")
    document["preferences"].update(prefs)
    target = controller(tmp_path / "target")
    with pytest.raises(ValueError):
        target.restore(document)
    assert not target.directory.exists()


def test_portable_profile_keeps_pending_media_references_without_media_or_approval(tmp_path):
    from datetime import UTC, datetime

    service = controller(tmp_path / "first")
    workspace = GuiWorkspaceDocument(
        workspace_id=str(uuid4()),
        name="Pending",
        saved_at=datetime.now(UTC),
        current_step="workspace-heading",
        fields={},
        pending_media=[
            {
                "path": "C:\\Podcast\\pending.wav",
                "name": "pending.wav",
                "source_sha256": "a" * 64,
                "language": "pl",
                "speaker_count": 2,
            }
        ],
    )
    profile = service.capture(
        name="Pending references",
        preferences={},
        fields={},
        workspaces=(workspace,),
        dictionary_paths=[],
    )
    target = controller(tmp_path / "second")
    target.restore(profile.model_dump(mode="json"))
    restored = target.workspaces.documents()[0]
    assert restored.pending_media[0].path == "C:\\Podcast\\pending.wav"
    assert restored.workspace_version == 3 and not restored.staged_jobs
    assert target.workspaces.list()[0].available is False
    assert not list((tmp_path / "second").rglob("*.wav"))


def owner_profile():
    return json.loads(
        (ROOT / "tests/manual/profile-transfer-v1/ewp-profile-test-v1.json").read_text()
    )


def test_lowercase_palette_repeat_import_uses_one_identity(tmp_path):
    service = controller(tmp_path)
    document = owner_profile()
    document["palettes"] = {
        name: [color.lower() for color in colors] for name, colors in document["palettes"].items()
    }
    service.restore(document)
    before = service.workspaces.documents()
    service.restore(document)
    assert service.workspaces.documents() == before
    custom = [item for item in service.library.profiles()["profiles"] if item["custom"]]
    assert len(custom) == 1
    assert custom[0]["colors"] == ["#006699", "#CC5500"]


def test_import_save_restart_export_reimport_preserves_edited_work(tmp_path):
    service = controller(tmp_path)
    document = owner_profile()
    service.restore(document)
    original = service.workspaces.documents()[0]
    edited = service.workspaces.save(
        workspace_id=original.workspace_id,
        name=original.name,
        current_step="workspace-heading",
        fields={"workflow-language": "en"},
    )
    saved_bytes = service.workspaces.document_path(edited.workspace_id).read_bytes()
    service = controller(tmp_path)
    result = service.restore(document)
    assert result["preserved_workspaces"] == 1
    assert service.workspaces.document_path(edited.workspace_id).read_bytes() == saved_bytes
    exported = service.capture(
        name="Backup",
        preferences={},
        fields={},
        workspaces=service.workspaces.documents(),
        dictionary_paths=[],
    )
    service.restore(exported.model_dump(mode="json"))
    service.load()
    assert service.workspaces.documents() == (edited,)


def test_distinct_workspaces_with_same_name_get_stable_distinct_names(tmp_path):
    service = controller(tmp_path)
    document = owner_profile()
    service.restore(document)
    document["workspaces"][0]["workspace_id"] = str(uuid4())
    document["workspaces"][0]["fields"]["workflow-language"] = "en"
    service.restore(document)
    before = service.workspaces.documents()
    service.restore(document)
    assert service.workspaces.documents() == before
    assert len(before) == 2 and len({item.name.casefold() for item in before}) == 2


def test_legacy_content_identity_is_reused_after_local_save(tmp_path):
    from uuid import NAMESPACE_URL, uuid5

    service = controller(tmp_path)
    document = owner_profile()
    workspace = service.validate(document).workspaces[0]
    legacy_id = str(
        uuid5(
            NAMESPACE_URL,
            json.dumps(workspace.model_dump(mode="json"), sort_keys=True, ensure_ascii=False),
        )
    )
    edited = service.workspaces.save(
        workspace_id=legacy_id,
        name=workspace.name,
        current_step="workspace-heading",
        fields={"workflow-language": "en"},
    )
    service.restore(document)
    document["workspaces"][0]["saved_at"] = "2026-12-04T00:00:00Z"
    service = controller(tmp_path)
    service.restore(document)
    assert service.workspaces.documents() == (edited,)


@pytest.mark.parametrize("existing", [False, True])
def test_import_failure_does_not_publish_partial_work_or_preferences(
    tmp_path, monkeypatch, existing
):
    import ewp_transcripts.web_profiles as profiles

    service = controller(tmp_path)
    document = owner_profile()
    if existing:
        service.restore(document)
    before = {p.relative_to(tmp_path): p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()}
    document["workspaces"][0]["workspace_id"] = str(uuid4())
    document["palettes"]["Other"] = ["#ABCDEF"]
    document["preferences"]["theme"] = "light"
    replace = profiles.os.replace
    failed = False

    def fail_profile_commit(source, destination):
        nonlocal failed
        if Path(destination) == service.profile_path(document["name"]) and not failed:
            failed = True
            raise OSError("synthetic publication failure")
        return replace(source, destination)

    monkeypatch.setattr(profiles.os, "replace", fail_profile_commit)
    with pytest.raises(OSError, match="synthetic publication"):
        service.restore(document)
    after = {p.relative_to(tmp_path): p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()}
    assert failed and after == before


def test_equal_time_conflicting_snapshots_are_preserved_with_stable_identity(tmp_path):
    service = controller(tmp_path)
    document = owner_profile()
    document["workspaces"].append({**document["workspaces"][0], "name": "Different snapshot"})
    result = service.restore(document)
    before = service.workspaces.documents()
    assert result["recovered_snapshots"] == 1 and len(before) == 2
    assert len({item.workspace_id for item in before}) == 2
    assert len({item.name for item in before}) == 2
    service.restore(document)
    assert service.workspaces.documents() == before
    document["workspaces"].reverse()
    service.restore(document)
    assert service.workspaces.documents() == before


def test_snapshot_identity_ignores_field_order_and_equivalent_timezones(tmp_path):
    from datetime import timedelta, timezone

    service = controller(tmp_path)
    original = service.validate(owner_profile()).workspaces[0]
    original = original.model_copy(
        update={"fields": {"workflow-language": "pl", "output-path": ""}}
    )
    equivalent = original.model_copy(
        update={
            "saved_at": original.saved_at.astimezone(timezone(timedelta(hours=1))),
            "fields": dict(reversed(list(original.fields.items()))),
        }
    )
    saved = service.capture(
        name="Profil_DS",
        preferences={},
        fields={},
        workspaces=(original, equivalent),
        dictionary_paths=[],
    )
    assert len(saved.workspaces) == 1
    service.restore(saved.model_dump(mode="json"))
    assert len(service.workspaces.documents()) == 1


@pytest.mark.parametrize("legacy_import", [False, True])
def test_catalog_snapshots_export_latest_and_repeat_import_without_conflict(
    tmp_path, legacy_import
):
    service = controller(tmp_path)
    document = owner_profile()
    original = service.validate(document).workspaces[0]
    latest = original.model_copy(
        update={
            "saved_at": original.saved_at.replace(year=original.saved_at.year + 1),
            "fields": {"workflow-language": "en"},
        }
    )
    copies = (original, latest, latest, original)
    if legacy_import:
        document["workspaces"] = [item.model_dump(mode="json") for item in copies]
    else:
        document = service.capture(
            name="Profil_DS", preferences={}, fields={}, workspaces=copies, dictionary_paths=[]
        ).model_dump(mode="json")
        assert len(document["workspaces"]) == 1
    service.restore(document)
    saved = service.workspaces.documents()
    assert len(saved) == 1 and saved[0].fields == latest.fields
    restarted = controller(tmp_path)
    restarted.restore(document)
    assert restarted.workspaces.documents() == saved
    exported = restarted.capture(
        name="Profil_DS",
        preferences={},
        fields={},
        workspaces=(*saved, original),
        dictionary_paths=[],
    )
    restarted.restore(exported.model_dump(mode="json"))
    assert restarted.workspaces.documents() == saved


def test_http_profile_save_reconciles_real_default_and_custom_catalogs(tmp_path):
    from email.message import Message
    from io import BytesIO
    from types import SimpleNamespace
    from unittest.mock import Mock

    from ewp_transcripts.web_server import LocalGuiRequestHandler

    service = controller(tmp_path)
    original = service.workspaces.save(name="Current", current_step="workspace-heading", fields={})
    custom = GuiWorkspaceController(
        state_directory=tmp_path / "other-catalog",
        resolve_path=GuiWorkflowController().resolve_allowed_path,
    )
    custom.save(
        workspace_id=original.workspace_id,
        name="Current",
        current_step="workspace-heading",
        fields={"workflow-language": "en"},
    )
    before = {p: p.read_bytes() for p in tmp_path.rglob("*.workspace.json")}
    body = json.dumps(
        {"name": "Profil_DS", "fields": {}, "preferences": {}, "include_dictionaries": False}
    ).encode()
    handler = LocalGuiRequestHandler.__new__(LocalGuiRequestHandler)
    handler.server = SimpleNamespace(
        server_port=8765,
        gui_csrf_token="expected",
        gui_profiles=service,
        workspace_catalogs=lambda _: (
            ("", "Default", service.workspaces),
            (str(custom.state_directory), "Custom", custom),
        ),
    )
    handler.path = "/api/v1/profile/save"
    handler.headers = Message()
    for key, value in {
        "Host": "127.0.0.1:8765",
        "Origin": "http://127.0.0.1:8765",
        "Content-Length": str(len(body)),
        "X-EWP-CSRF": "expected",
    }.items():
        handler.headers[key] = value
    handler.rfile = BytesIO(body)
    handler._write_response = Mock()
    handler.do_POST()
    response = handler._write_response.call_args.args[0]
    assert response.status == 200
    profile = json.loads(response.body)["profile"]
    assert len(profile["workspaces"]) == 1 and profile["workspaces"][0]["fields"] == {
        "workflow-language": "en"
    }
    for _ in range(2):
        service.restore(profile)
    assert all(path.read_bytes() == contents for path, contents in before.items())


def test_symlinked_destination_is_rejected_before_publication(tmp_path):
    service = controller(tmp_path / "state")
    elsewhere = tmp_path / "outside"
    elsewhere.mkdir()
    service.directory.mkdir()
    (service.directory / "profile-dictionaries").symlink_to(elsewhere, target_is_directory=True)
    with pytest.raises(ValueError):
        service.restore(owner_profile())
    assert not list(elsewhere.iterdir())
    assert not list(service.directory.glob("*.json"))


def test_concurrent_repeat_imports_publish_one_complete_workspace(tmp_path):
    from concurrent.futures import ThreadPoolExecutor

    document = owner_profile()
    # Distinct controllers represent concurrent local HTTP clients sharing a catalog.
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda _: controller(tmp_path).restore(document), range(8)))
    service = controller(tmp_path)
    assert len(service.workspaces.documents()) == 1
    assert all(result["imported_workspaces"] == 1 for result in results)
    assert not list(tmp_path.rglob(".profile-*"))


def test_exported_profile_with_current_fields_can_be_reimported_repeatedly(tmp_path):
    service = controller(tmp_path)
    document = owner_profile()
    document["fields"] = {"workflow-language": "pl"}
    service.restore(document)
    first = service.workspaces.documents()
    for _ in range(3):
        exported = service.capture(
            name=document["name"],
            preferences={},
            fields={"workflow-language": "en"},
            workspaces=service.workspaces.documents(),
            dictionary_paths=[],
        )
        service.restore(exported.model_dump(mode="json"))
    assert service.workspaces.documents() == first
