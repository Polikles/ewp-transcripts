"""Explicit model/provider binding and consent scope; no live paid requests."""

import io
import json

import pytest

from ewp_transcripts.correction_consent import (
    CorrectionConsentRecord,
    CorrectionConsentScope,
    authorize_correction_api,
)
from ewp_transcripts.domain.errors import CorrectionConsentError
from ewp_transcripts.provider_routing import (
    available_text_routes,
    selected_route,
    text_routing_policy,
)


@pytest.mark.parametrize("selection", ["", "different/model|google-ai-studio", "model|bad\nroute"])
def test_route_missing_or_for_another_model_is_not_reused(selection):
    with pytest.raises(ValueError, match="exact model"):
        selected_route("model", selection)


def test_route_is_exact_and_never_falls_back_to_weaker_policy():
    policy = text_routing_policy("vendor/model", "vendor/model|google-vertex/us-east5")
    assert policy["only"] == policy["order"] == ["google-vertex/us-east5"]
    assert policy["allow_fallbacks"] is False
    assert policy["data_collection"] == "deny"
    assert "zdr" not in policy


def test_public_provider_lookup_has_no_credentials_or_text(monkeypatch):
    requests = []

    def open_url(request, **kwargs):
        requests.append(request)
        return io.BytesIO(
            json.dumps(
                {
                    "data": {
                        "endpoints": [
                            {"tag": "google-ai-studio", "provider_name": "Google AI Studio"},
                            {"tag": "bad<script>"},
                        ]
                    }
                }
            ).encode()
        )

    monkeypatch.setattr("ewp_transcripts.provider_routing.open_provider", open_url)
    report = available_text_routes("google/gemini-2.5-flash")
    assert len(report["routes"]) == 1
    assert requests[0].get_method() == "GET"
    assert not requests[0].has_header("Authorization")
    assert requests[0].data is None
    with pytest.raises(ValueError):
        available_text_routes("../../api/private")
    assert len(requests) == 1


def test_persisted_consent_does_not_cover_a_different_provider_route():
    scope = CorrectionConsentScope(
        provider_id="openrouter",
        endpoint_kind="cloud",
        endpoint_identity="https://openrouter.ai/api/v1",
        provider_route="vendor/model|first",
    )
    changed = scope.model_copy(update={"provider_route": "vendor/model|second"})
    with pytest.raises(CorrectionConsentError):
        authorize_correction_api(
            changed,
            offline=False,
            interactive=False,
            choice=None,
            stored_records=(CorrectionConsentRecord(scope=scope),),
        )
