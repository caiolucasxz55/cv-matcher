"""Implementacao do AIProvider sobre a Messages API da Anthropic.

Usa structured outputs (`output_config.format`) para garantir JSON valido, e
revalida a resposta com Pydantic antes de devolver — a IA nunca entrega dado
nao verificado ao restante do sistema.

Cache exato em processo (`AsyncLRUCache`): pedidos IDÊNTICOS (mesma vaga,
mesma empresa/cargo) reaproveitam a resposta anterior sem chamar a API de
novo — ver `app.ai.cache` para o racional completo.
"""

from __future__ import annotations

import json
from typing import Any, Type, TypeVar

from anthropic import AsyncAnthropic
from pydantic import BaseModel

from app.ai.cache import AsyncLRUCache
from app.ai.prompts.job_analysis import (
    JOB_ANALYSIS_SYSTEM_PROMPT,
    build_job_analysis_user_prompt,
)
from app.ai.provider import AIProvider, JobAnalysisRequest
from app.ai.schemas import JOB_ANALYSIS_JSON_SCHEMA, JobAnalysisAiOutput

MAX_TOKENS = 16_000

TModel = TypeVar("TModel", bound=BaseModel)


class AnthropicProvider(AIProvider):
    name = "anthropic"
    is_remote = True

    def __init__(self, *, api_key: str, model: str = "claude-opus-5") -> None:
        self._client = AsyncAnthropic(api_key=api_key)
        self._model = model
        self._job_analysis_cache: AsyncLRUCache[JobAnalysisAiOutput] = AsyncLRUCache()

    async def _request_json(
        self,
        *,
        system: str | list[dict[str, Any]],
        messages: list[dict[str, Any]],
        json_schema: dict[str, Any],
        model_type: Type[TModel],
    ) -> TModel:
        response = await self._client.messages.create(
            model=self._model,
            max_tokens=MAX_TOKENS,
            system=system,
            messages=messages,
            # `output_config` ainda nao esta tipado no SDK 0.68, mas e aceito
            # pela Messages API — o corpo e enviado como fornecido.
            extra_body={
                "output_config": {
                    "format": {"type": "json_schema", "schema": json_schema}
                }
            },
        )

        if response.stop_reason == "refusal":
            raise RuntimeError("A IA recusou a requisição por política de segurança.")

        text = next(
            (block.text for block in response.content if getattr(block, "type", None) == "text"),
            None,
        )
        if text is None:
            raise RuntimeError("Resposta da IA sem bloco de texto.")

        return model_type.model_validate(json.loads(text))

    async def analyze_job_description(
        self, request: JobAnalysisRequest
    ) -> JobAnalysisAiOutput:
        async def compute() -> JobAnalysisAiOutput:
            user = build_job_analysis_user_prompt(
                description=request.description,
                company=request.company,
                job_title=request.job_title,
            )
            return await self._request_json(
                system=JOB_ANALYSIS_SYSTEM_PROMPT,
                messages=[{"role": "user", "content": user}],
                json_schema=JOB_ANALYSIS_JSON_SCHEMA,
                model_type=JobAnalysisAiOutput,
            )

        return await self._job_analysis_cache.get_or_compute(request, compute)
