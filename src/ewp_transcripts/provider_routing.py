"""Exact user-selected text-model/provider bindings; no provider auto-selection."""

from __future__ import annotations

import re
from collections.abc import Mapping
from urllib.parse import quote

from ewp_transcripts.engines.openrouter import BASE
from ewp_transcripts.provider_http import open_provider, read_provider_response


def consent_route(provider: object) -> str:
    parameters = getattr(provider, "provenance_parameters", {})
    value = parameters.get("provider_route", "") if isinstance(parameters, Mapping) else ""
    return value if isinstance(value, str) else ""


def selected_route(model: str, selection: str) -> str:
    bound_model, separator, route = selection.partition("|")
    if (
        not separator
        or bound_model != model
        or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._/-]{0,127}", route)
    ):
        raise ValueError("Select an OpenRouter downstream provider for this exact model first.")
    return route


def text_routing_policy(model: str, selection: str) -> dict[str, object]:
    route = selected_route(model, selection)
    return {
        "only": [route],
        "order": [route],
        "allow_fallbacks": False,
        "require_parameters": True,
        "data_collection": "deny",
    }


def available_text_routes(model: str) -> dict[str, object]:
    """Explicit public metadata lookup; no API key or transcript is sent."""
    import json
    import urllib.request

    if len(model) > 256 or not re.fullmatch(
        r"[a-zA-Z0-9][a-zA-Z0-9._-]*/[a-zA-Z0-9][a-zA-Z0-9._:-]*", model
    ):
        raise ValueError("Choose a model before loading providers.")
    url = f"{BASE}/models/{quote(model, safe='/')}/endpoints"
    with open_provider(urllib.request.Request(url), timeout=10) as response:
        document = json.loads(read_provider_response(response, limit=1_048_576))
    data = document.get("data") if isinstance(document, dict) else None
    endpoints = data.get("endpoints") if isinstance(data, dict) else None
    if not isinstance(endpoints, list):
        raise ValueError("OpenRouter provider list is unavailable.")
    routes: dict[str, dict[str, str]] = {}
    for item in endpoints:
        if not isinstance(item, dict) or not isinstance(item.get("tag"), str):
            continue
        selection = f"{model}|{item['tag']}"
        try:
            route = selected_route(model, selection)
        except ValueError:
            continue
        routes[route] = {
            "selection": selection,
            "route": route,
            "name": str(item.get("provider_name") or route)[:160],
        }
    return {"model": model, "routes": list(routes.values())}
