"""Camada de abstracao de IA.

Permite trocar de provedor sem tocar no restante do sistema. A IA atua como
ANALISTA da vaga — nunca como geradora livre do curriculo, e nunca mais como
validadora dele (ver `app.validation.validate`: a checagem factual do
curriculo adaptado e 100% deterministica — `FactualGuard`; a auditoria por
IA que existia ali foi removida por ser redundante com essa checagem e, na
pratica, instavel: o mesmo par curriculo+vaga podia ser aprovado numa
chamada e reprovado na seguinte, sem nada ter mudado).
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass

from app.ai.schemas import JobAnalysisAiOutput


@dataclass(frozen=True)
class JobAnalysisRequest:
    description: str
    company: str | None = None
    job_title: str | None = None


class AIProvider(ABC):
    name: str
    is_remote: bool

    @abstractmethod
    async def analyze_job_description(
        self, request: JobAnalysisRequest
    ) -> JobAnalysisAiOutput: ...
