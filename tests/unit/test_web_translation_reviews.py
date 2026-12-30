from pathlib import Path

import pytest

from ewp_transcripts.application import apply_automated_translation
from ewp_transcripts.automated_translation import DeterministicMockTranslationProvider
from ewp_transcripts.config import ApplicationConfig, RuntimeConfig
from ewp_transcripts.domain.errors import InvalidTranslationError
from ewp_transcripts.web_translation_reviews import (
    GuiTranslationReviewController,
    GuiTranslationReviewError,
)
from ewp_transcripts.web_workflows import GuiWorkflowController

ROOT = Path(__file__).resolve().parents[2]
EXAMPLE = ROOT / "examples/results.example.json"


def test_gui_translation_review_prepare_save_preview_apply_and_export(tmp_path: Path) -> None:
    result = tmp_path / EXAMPLE.name
    result.write_bytes(EXAMPLE.read_bytes())
    config = ApplicationConfig(runtime=RuntimeConfig(work_root=tmp_path / "work"))
    candidate = apply_automated_translation(
        result,
        config=config,
        provider=DeterministicMockTranslationProvider(),
        target_language="pl",
        output_directory=tmp_path / "candidates",
    )
    assert candidate.translation_path is not None
    paths = GuiWorkflowController((tmp_path.resolve(),))
    controller = GuiTranslationReviewController(
        config=config, resolve_path=paths.resolve_allowed_path
    )

    review = controller.prepare(
        result=str(result),
        revision="",
        parent=str(candidate.translation_path),
        output=str(tmp_path / "reviews"),
        target_language="",
    )
    loaded = controller.document(review["review_path"], result, None, candidate.translation_path)
    assert loaded["review_sha256"] == review["review_sha256"]
    assert loaded["units"][0]["speaker_label"] == "jan"
    unrelated = tmp_path / "unrelated.json"
    unrelated.write_bytes(b"{}")
    unmatched = controller.document(
        review["review_path"], unrelated, None, candidate.translation_path
    )
    assert unmatched["units"][0]["speaker_label"] == "speaker_001"
    targets = [
        {"unit_id": unit["unit_id"], "target_text": unit["target_text"]} for unit in review["units"]
    ]
    saved = controller.save(
        review=review["review_path"],
        result=str(result),
        revision="",
        parent=str(candidate.translation_path),
        expected_sha256=review["review_sha256"],
        targets=targets,
    )
    controller.preview(
        review=saved["review_path"],
        result=str(result),
        revision="",
        parent=str(candidate.translation_path),
    )
    applied = controller.apply(
        review=saved["review_path"],
        result=str(result),
        revision="",
        parent=str(candidate.translation_path),
        output=str(tmp_path / "accepted"),
    )
    exported = controller.audit_export(
        translation=applied["translation_path"],
        result=str(result),
        revision="",
        audit_output=str(tmp_path / "audits"),
        export_output=str(tmp_path / "exports"),
        formats=["txt", "srt", "vtt", "html"],
    )

    assert applied["final"] is True
    assert Path(exported["audit_path"]).is_file()
    assert len(exported["written"]) == 5
    from ewp_transcripts.web_downloads import GuiExportDownloads

    downloads = GuiExportDownloads(
        config=config,
        resolve_path=paths.resolve_allowed_path,
        registry=tmp_path / "download-state/exports.json",
    )
    request = dict(
        result=str(result),
        revision="",
        translation=applied["translation_path"],
        directory=str(tmp_path / "exports"),
    )
    existing = downloads.list(**request)["exports"]
    assert len(existing) == 5
    for item in existing:
        name, payload = downloads.open(item["url"].rsplit("/", 1)[1])
        assert payload == (tmp_path / "exports" / name).read_bytes()
    restarted = GuiExportDownloads(
        config=config,
        resolve_path=paths.resolve_allowed_path,
        registry=tmp_path / "download-state/exports.json",
    )
    assert len(restarted.list(**request)["exports"]) == 5


def test_gui_translation_review_prepares_manual_translation_without_provider_candidate(
    tmp_path: Path,
) -> None:
    result = tmp_path / EXAMPLE.name
    result.write_bytes(EXAMPLE.read_bytes())
    config = ApplicationConfig(runtime=RuntimeConfig(work_root=tmp_path / "work"))
    paths = GuiWorkflowController((tmp_path.resolve(),))
    controller = GuiTranslationReviewController(
        config=config, resolve_path=paths.resolve_allowed_path
    )

    review = controller.prepare(
        result=str(result),
        revision="",
        parent="",
        output=str(tmp_path / "reviews"),
        target_language="pl",
    )

    assert review["parent_translation_path"] == ""
    assert review["direction"] == {"source_language": "en", "target_language": "pl"}
    saved = controller.save(
        review=review["review_path"],
        result=str(result),
        revision="",
        parent="",
        expected_sha256=review["review_sha256"],
        targets=[
            {"unit_id": unit["unit_id"], "target_text": f"Translated {index}"}
            for index, unit in enumerate(review["units"], start=1)
        ],
    )
    controller.preview(review=saved["review_path"], result=str(result), revision="", parent="")
    applied = controller.apply(
        review=saved["review_path"],
        result=str(result),
        revision="",
        parent="",
        output=str(tmp_path / "accepted"),
    )

    assert applied["final"] is True


def test_gui_empty_unit_permission_is_fail_closed_and_bound_to_preview(tmp_path: Path) -> None:
    result = tmp_path / EXAMPLE.name
    result.write_bytes(EXAMPLE.read_bytes())
    config = ApplicationConfig(runtime=RuntimeConfig(work_root=tmp_path / "work"))
    paths = GuiWorkflowController((tmp_path.resolve(),))
    controller = GuiTranslationReviewController(
        config=config, resolve_path=paths.resolve_allowed_path
    )
    review = controller.prepare(
        result=str(result),
        revision="",
        parent="",
        output=str(tmp_path / "reviews"),
        target_language="pl",
    )
    saved = controller.save(
        review=review["review_path"],
        result=str(result),
        revision="",
        parent="",
        expected_sha256=review["review_sha256"],
        targets=[
            {
                "unit_id": unit["unit_id"],
                "target_text": "" if index == 0 else f"Translated {index}",
            }
            for index, unit in enumerate(review["units"])
        ],
    )

    with pytest.raises(InvalidTranslationError, match="untranslated unit"):
        controller.preview(review=saved["review_path"], result=str(result), revision="", parent="")
    preview = controller.preview(
        review=saved["review_path"],
        result=str(result),
        revision="",
        parent="",
        allow_empty_units=True,
    )
    assert preview["statistics"]["intentionally_empty_units"] == 1
    with pytest.raises(GuiTranslationReviewError, match="empty-unit setting"):
        controller.apply(
            review=saved["review_path"],
            result=str(result),
            revision="",
            parent="",
            output=str(tmp_path / "accepted"),
        )
    applied = controller.apply(
        review=saved["review_path"],
        result=str(result),
        revision="",
        parent="",
        output=str(tmp_path / "accepted"),
        allow_empty_units=True,
    )
    assert applied["final"] is True
