"""Bounded native Ollama metadata/chat transport with explicit local-model checks."""

from __future__ import annotations

import json
import re
import time
import urllib.error
import urllib.request
from collections.abc import Callable
from typing import Any
from urllib.parse import urlsplit, urlunsplit

from ewp_transcripts.domain.errors import ApplicationError
from ewp_transcripts.provider_http import open_provider, read_provider_response

DEFAULT_ENDPOINT = "http://127.0.0.1:11434"
JsonObject = dict[str, Any]
Transport = Callable[[str, str, JsonObject | None, float], JsonObject]


class OllamaError(ApplicationError):
    """Content-free failure; never expose a server body, prompt or returned reasoning."""

    def __init__(self, code: str, message: str, *, retryable: bool = False) -> None:
        self.code = code
        self.retryable = retryable
        super().__init__(f"{code}: {message}")


def normalized_endpoint(endpoint: str, *, allow_remote: bool = False) -> str:
    parsed = urlsplit(endpoint.strip())
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise ValueError("Ollama requires an absolute HTTP(S) server address")
    if parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise ValueError("Ollama address must not contain credentials, query or fragment")
    if parsed.port is not None and not 1 <= parsed.port <= 65535:
        raise ValueError("Ollama address has an invalid port")
    host = parsed.hostname.lower().rstrip(".")
    if host == "ollama.com" or host.endswith(".ollama.com"):
        raise ValueError("This Ollama integration supports local models, not Ollama cloud")
    if not allow_remote and host not in {"127.0.0.1", "localhost", "::1"}:
        raise ValueError("Ollama server must be loopback unless explicitly allowed")
    path = parsed.path.rstrip("/")
    for suffix in ("/v1", "/api"):
        if path.endswith(suffix):
            path = path[: -len(suffix)]
            break
    return urlunsplit((parsed.scheme, parsed.netloc, path, "", ""))


def _remote(record: JsonObject) -> bool:
    name = str(record.get("name", record.get("model", ""))).lower()
    return bool(
        record.get("remote_host")
        or record.get("remote_model")
        or re.search(r"(?:^|[:_-])cloud(?:$|[:_-])", name)
    )


def _digest(record: JsonObject) -> str | None:
    value = record.get("digest")
    size = record.get("size")
    if not isinstance(value, str) or not re.fullmatch(r"(?:sha256:)?[a-f0-9]{64}", value):
        return None
    if not isinstance(size, int) or isinstance(size, bool) or size <= 0:
        return None
    return value.removeprefix("sha256:")


class OllamaClient:
    def __init__(
        self,
        endpoint: str = DEFAULT_ENDPOINT,
        *,
        allow_remote: bool = False,
        transport: Transport | None = None,
    ) -> None:
        self.endpoint = normalized_endpoint(endpoint, allow_remote=allow_remote)
        self.transport = transport or _http_transport
        self._digests: dict[str, str] = {}

    def _send(
        self, method: str, path: str, payload: JsonObject | None, deadline: float
    ) -> JsonObject:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise OllamaError("OLLAMA_TIMEOUT", "The Ollama request timed out.", retryable=True)
        timeout = remaining if path == "/api/chat" else min(3.0, remaining)
        document = self.transport(method, self.endpoint + path, payload, timeout)
        if not isinstance(document, dict):
            raise OllamaError("OLLAMA_RESPONSE_INVALID", "Ollama returned an invalid response.")
        return document

    def _records(self, deadline: float) -> list[JsonObject]:
        value = self._send("GET", "/api/tags", None, deadline).get("models")
        if not isinstance(value, list) or not all(isinstance(item, dict) for item in value):
            raise OllamaError("OLLAMA_RESPONSE_INVALID", "Ollama returned an invalid model list.")
        return value

    def models(self, *, timeout_seconds: float = 3.0) -> list[JsonObject]:
        """Read advertised local tags only; never load, pull or generate a model."""
        records = self._records(time.monotonic() + timeout_seconds)
        models = {}
        for item in records:
            name, digest = item.get("name"), _digest(item)
            if isinstance(name, str) and name.strip() and digest and not _remote(item):
                models[name] = {"id": name, "digest": digest, "bytes": item["size"]}
        return [models[name] for name in sorted(models)]

    def inspect(self, model: str, *, timeout_seconds: float = 3.0) -> JsonObject:
        return self._inspect(model, time.monotonic() + timeout_seconds)

    def selected_digest(self, model: str) -> str:
        if model not in self._digests:
            raise OllamaError(
                "OLLAMA_PREFLIGHT_REQUIRED", "Check the local model before starting this operation."
            )
        return self._digests[model]

    def known_digest(self, model: str) -> str | None:
        """Read metadata without a lookup, including while consent scope is constructed."""
        return self._digests.get(model)

    def _inspect(self, model: str, deadline: float) -> JsonObject:
        records = [item for item in self._records(deadline) if item.get("name") == model]
        if len(records) != 1:
            raise OllamaError(
                "OLLAMA_MODEL_MISSING",
                "The selected model is not installed. Download it in Ollama and check again.",
            )
        record = records[0]
        if _remote(record):
            raise OllamaError("OLLAMA_CLOUD_MODEL", "Select a downloaded local Ollama model.")
        digest = _digest(record)
        if digest is None:
            raise OllamaError("OLLAMA_MODEL_INVALID", "Local model metadata is incomplete.")
        document = self._send("POST", "/api/show", {"model": model}, deadline)
        if _remote(document):
            raise OllamaError("OLLAMA_CLOUD_MODEL", "Select a downloaded local Ollama model.")
        capabilities = document.get("capabilities")
        if not isinstance(capabilities, list) or "completion" not in capabilities:
            raise OllamaError("OLLAMA_MODEL_INVALID", "Select an Ollama text-generation model.")
        if model in self._digests and self._digests[model] != digest:
            raise OllamaError(
                "OLLAMA_MODEL_CHANGED", "The model changed during this operation. Start again."
            )
        self._digests[model] = digest
        return {"id": model, "digest": digest, "bytes": record["size"]}

    def chat(self, model: str, request: JsonObject, *, timeout_seconds: float) -> JsonObject:
        """Validate metadata before each transfer; return the shared chat response shape."""
        if timeout_seconds <= 0:
            raise ValueError("Ollama calls require a positive timeout")
        deadline = time.monotonic() + timeout_seconds
        self._inspect(model, deadline)
        payload: JsonObject = {
            "model": model,
            "messages": request["messages"],
            "stream": False,
            "think": False,
            "truncate": False,
            "shift": False,
            "tools": [],
            "options": {
                "temperature": request.get("temperature", 0.0),
                "num_ctx": 8192,
                "num_predict": 4096,
            },
        }
        response_format = request.get("response_format")
        if isinstance(response_format, dict):
            payload["format"] = response_format["json_schema"]["schema"]
        document = self._send("POST", "/api/chat", payload, deadline)
        if _remote(document) or document.get("model") != model:
            raise OllamaError("OLLAMA_RESPONSE_INVALID", "Ollama returned a different model.")
        if document.get("done") is not True or document.get("done_reason") != "stop":
            raise OllamaError("OLLAMA_RESPONSE_TRUNCATED", "Ollama did not complete the response.")
        message = document.get("message")
        if not isinstance(message, dict) or not isinstance(message.get("content"), str):
            raise OllamaError("OLLAMA_RESPONSE_INVALID", "Ollama returned an invalid response.")
        if not message["content"].strip() or message.get("tool_calls"):
            raise OllamaError("OLLAMA_RESPONSE_INVALID", "Ollama returned no usable text.")
        return {
            "choices": [{"message": {"content": message["content"]}, "finish_reason": "stop"}],
            "usage": {
                "prompt_tokens": document.get("prompt_eval_count"),
                "completion_tokens": document.get("eval_count"),
            },
        }


def _http_transport(
    method: str, url: str, payload: JsonObject | None, timeout: float
) -> JsonObject:
    body = json.dumps(payload, ensure_ascii=False).encode() if payload is not None else None
    request = urllib.request.Request(
        url,
        data=body,
        method=method,
        headers={"Accept": "application/json", "Content-Type": "application/json"},
    )
    try:
        with open_provider(request, timeout=timeout) as response:  # noqa: S310
            data = read_provider_response(
                response, limit=4_194_304 if url.endswith("/api/chat") else 1_048_576
            )
        document = json.loads(data)
    except urllib.error.HTTPError as error:
        if _is_context_limit(error):
            raise OllamaError(
                "OLLAMA_CONTEXT_LIMIT", "Ollama input exceeds the local context limit."
            ) from None
        raise OllamaError(
            "OLLAMA_HTTP_REJECTED",
            f"Ollama rejected the request (HTTP {error.code}).",
            retryable=error.code == 429 or error.code >= 500,
        ) from None
    except (TimeoutError, urllib.error.URLError):
        raise OllamaError(
            "OLLAMA_UNAVAILABLE", "Start Ollama and check the server address.", retryable=True
        ) from None
    except (OSError, UnicodeError, ValueError):
        raise OllamaError(
            "OLLAMA_RESPONSE_INVALID", "Ollama returned an invalid response."
        ) from None
    if not isinstance(document, dict):
        raise OllamaError("OLLAMA_RESPONSE_INVALID", "Ollama returned an invalid response.")
    return document


def _is_context_limit(error: urllib.error.HTTPError) -> bool:
    try:
        if error.code not in {400, 413}:
            return False
        document = json.loads(read_provider_response(error, limit=16_384))
        message = document.get("error") if isinstance(document, dict) else None
        return isinstance(message, str) and any(
            fragment in message.lower()
            for fragment in (
                "input length exceeds",
                "context length",
                "context window",
                "too many tokens",
                "prompt is too long",
                "input is too long",
            )
        )
    except (OSError, ValueError, UnicodeError):
        return False
    finally:
        error.close()
