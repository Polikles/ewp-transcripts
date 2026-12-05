"""Local Ollama correction/translation using the existing faithful text contracts."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Literal

from ewp_transcripts.domain.automated_translation import (
    AutomatedTranslationRequest,
    AutomatedTranslationResponse,
)
from ewp_transcripts.domain.correction import CorrectionRequest, CorrectionResponse
from ewp_transcripts.domain.errors import (
    PermanentCorrectionProviderError,
    PermanentTranslationProviderError,
    RetryableCorrectionProviderError,
    RetryableTranslationProviderError,
)
from ewp_transcripts.lm_studio_adapter import (
    LmStudioAdapterConfig,
    LmStudioCorrectionProvider,
)
from ewp_transcripts.lm_studio_adapter import (
    _chat_request as correction_request,
)
from ewp_transcripts.lm_studio_adapter import (
    _parse_chat_response as correction_response,
)
from ewp_transcripts.ollama_api import DEFAULT_ENDPOINT, OllamaClient, OllamaError, Transport
from ewp_transcripts.translation_lm_studio import (
    LmStudioTranslationConfig,
    LmStudioTranslationProvider,
)
from ewp_transcripts.translation_lm_studio import (
    _chat_request as translation_request,
)
from ewp_transcripts.translation_lm_studio import (
    _parse_chat_response as translation_response,
)


@dataclass(frozen=True, slots=True)
class OllamaConfig:
    model_id: str
    endpoint: str = DEFAULT_ENDPOINT
    allow_remote_endpoint: bool = False
    output_mode: Literal["json-schema", "json-text", "plain-text"] = "json-schema"
    temperature: float = 0.0

    def __post_init__(self) -> None:
        if not self.model_id.strip() or self.model_id != self.model_id.strip():
            raise ValueError("An exact installed Ollama model ID is required")
        if not 0 <= self.temperature <= 2:
            raise ValueError("Ollama temperature must be between 0 and 2")
        if self.output_mode not in {"json-schema", "json-text", "plain-text"}:
            raise ValueError("Unsupported Ollama output mode")
        OllamaClient(self.endpoint, allow_remote=self.allow_remote_endpoint)


class _OllamaProvider:
    def __init__(self, config: OllamaConfig, *, transport: Transport | None = None) -> None:
        self._config = config
        self._client = OllamaClient(
            config.endpoint, allow_remote=config.allow_remote_endpoint, transport=transport
        )

    @property
    def provider_id(self) -> str:
        return "ollama"

    @property
    def model_id(self) -> str:
        return self._config.model_id

    @property
    def endpoint_kind(self) -> Literal["local"]:
        return "local"

    @property
    def endpoint_identity(self) -> str:
        return self._client.endpoint

    @property
    def provenance_parameters(self) -> dict[str, str | int | float | bool | None]:
        # Bound by explicit preflight; per-call checks reject changes to the advertised digest.
        return {
            "api_contract": "ollama-native-chat-v1",
            "output_mode": self._config.output_mode,
            "temperature": self._config.temperature,
            "think": False,
            "num_ctx": 8192,
            "num_predict": 4096,
            "local_model_check": "tags-and-show-before-each-request",
            "model_digest": self._client.known_digest(self.model_id),
        }

    def preflight(self, *, timeout_seconds: float = 3.0) -> None:
        self._client.inspect(self.model_id, timeout_seconds=timeout_seconds)

    def prepare_operation(self) -> None:
        """Bind the advertised model digest after application-level consent succeeds."""
        self.preflight()

    def _prompt_digest(self, base: str) -> str:
        self._client.selected_digest(self.model_id)
        material = json.dumps(
            {"base_prompt_sha256": base, "provider_parameters": self.provenance_parameters},
            sort_keys=True,
            separators=(",", ":"),
        )
        return hashlib.sha256(material.encode()).hexdigest()


class OllamaCorrectionProvider(_OllamaProvider):
    def __init__(self, config: OllamaConfig, *, transport: Transport | None = None) -> None:
        if config.output_mode == "plain-text":
            raise ValueError("Ollama correction requires JSON schema or JSON text")
        super().__init__(config, transport=transport)
        self.completed_responses = 0
        self._wire = LmStudioAdapterConfig(
            model_id=config.model_id,
            output_mode=config.output_mode,
            temperature=config.temperature,
        )

    def prompt_sha256(self, prompt_id: str) -> str:
        return self._prompt_digest(LmStudioCorrectionProvider(self._wire).prompt_sha256(prompt_id))

    def correct(
        self, request: CorrectionRequest, *, timeout_seconds: float | None = None
    ) -> CorrectionResponse:
        if timeout_seconds is None or timeout_seconds <= 0:
            raise ValueError("Ollama calls require a positive timeout")
        try:
            document = self._client.chat(
                self.model_id,
                correction_request(self._wire, request),
                timeout_seconds=timeout_seconds,
            )
        except OllamaError as error:
            error_type = (
                RetryableCorrectionProviderError
                if error.retryable
                else PermanentCorrectionProviderError
            )
            raise error_type(str(error)) from None
        response = correction_response(
            document, request, output_mode=self._wire.output_mode, provider_label="Ollama"
        )
        self.completed_responses += 1
        return response


class OllamaTranslationProvider(_OllamaProvider):
    def __init__(self, config: OllamaConfig, *, transport: Transport | None = None) -> None:
        super().__init__(config, transport=transport)
        self._wire = LmStudioTranslationConfig(
            model_id=config.model_id, output_mode=config.output_mode, temperature=config.temperature
        )

    def prompt_sha256(self, prompt_id: str) -> str:
        return self._prompt_digest(LmStudioTranslationProvider(self._wire).prompt_sha256(prompt_id))

    def translate(
        self, request: AutomatedTranslationRequest, *, timeout_seconds: float | None = None
    ) -> AutomatedTranslationResponse:
        if timeout_seconds is None or timeout_seconds <= 0:
            raise ValueError("Ollama calls require a positive timeout")
        try:
            document = self._client.chat(
                self.model_id,
                translation_request(self._wire, request),
                timeout_seconds=timeout_seconds,
            )
        except OllamaError as error:
            error_type = (
                RetryableTranslationProviderError
                if error.retryable
                else PermanentTranslationProviderError
            )
            raise error_type(str(error)) from None
        return translation_response(
            document, request, output_mode=self._wire.output_mode, provider_label="Ollama"
        )
