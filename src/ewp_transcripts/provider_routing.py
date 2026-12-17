"""Exact user-selected text-model/provider bindings; no provider auto-selection."""

from __future__ import annotations

import json
import re
from collections.abc import Mapping
from urllib.parse import quote
from urllib.request import Request

from ewp_transcripts.engines.openrouter import BASE
from ewp_transcripts.provider_http import open_provider, read_provider_response

_TEXT_MODEL_ID = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9._-]*/[a-zA-Z0-9][a-zA-Z0-9._:-]*")


def _is_text_model_id(model: object) -> bool:
    return isinstance(model, str) and len(model) <= 256 and bool(_TEXT_MODEL_ID.fullmatch(model))


def _supports_parameters(item: dict[str, object], required: set[str]) -> bool:
    if not required:
        return True
    parameters = item.get("supported_parameters")
    return isinstance(parameters, list) and all(parameter in parameters for parameter in required)


def available_text_models() -> dict[str, object]:
    """List public text-to-text models advertising structured output."""
    request = Request(f"{BASE}/models?input_modalities=text&output_modalities=text")  # noqa: S310
    with open_provider(request, timeout=10) as response:
        document = json.loads(read_provider_response(response, limit=4 * 1024 * 1024))
    models = document.get("data") if isinstance(document, dict) else None
    if not isinstance(models, list):
        raise ValueError("OpenRouter model list is unavailable.")
    names: dict[str, str] = {}
    for item in models:
        if not isinstance(item, dict) or not _supports_parameters(
            item, {"temperature", "response_format", "structured_outputs"}
        ):
            continue
        model = item.get("id")
        if not isinstance(model, str) or not _is_text_model_id(model):
            continue
        architecture = item.get("architecture")
        if not isinstance(architecture, dict):
            continue
        inputs = architecture.get("input_modalities")
        outputs = architecture.get("output_modalities")
        if not isinstance(inputs, list) or not isinstance(outputs, list):
            continue
        if "text" in inputs and "text" in outputs:
            name = item.get("name")
            names[model] = name[:160] if isinstance(name, str) and name else model
    return {
        "models": [
            {"id": model, "name": name}
            for model, name in sorted(names.items(), key=lambda item: (item[1].casefold(), item[0]))
        ]
    }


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


def available_text_routes(
    model: str, *, translation: bool = False, json_schema: bool = False, reasoning: bool = False
) -> dict[str, object]:
    """Explicit public metadata lookup; no API key or transcript is sent."""
    if not _is_text_model_id(model):
        raise ValueError("Choose a model before loading providers.")
    url = f"{BASE}/models/{quote(model, safe='/')}/endpoints"
    with open_provider(Request(url), timeout=10) as response:  # noqa: S310
        document = json.loads(read_provider_response(response, limit=1_048_576))
    data = document.get("data") if isinstance(document, dict) else None
    endpoints = data.get("endpoints") if isinstance(data, dict) else None
    if not isinstance(endpoints, list):
        raise ValueError("OpenRouter provider list is unavailable.")
    required = {"temperature"} if translation else set()
    if json_schema:
        required.update({"response_format", "structured_outputs"})
    if reasoning:
        required.add("reasoning")
    routes: dict[str, dict[str, str]] = {}
    for item in endpoints:
        if not isinstance(item, dict) or not isinstance(item.get("tag"), str):
            continue
        if not _supports_parameters(item, required):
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
