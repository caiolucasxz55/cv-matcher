"""Modelos de dados do feed de vagas internacionais.

Primeira fatia da funcionalidade descrita em "Vagas internacionais no
cv-matcher": só 2 fontes (Remotive e Greenhouse), sem agendamento diário
nem persistência de descrição de vaga — consistente com a postura de
privacidade já declarada no README ("descrições de vaga e textos de
currículo não são persistidos"). As vagas em si vivem só em cache em
memória (`app.jobs_feed.service`); o que persiste em disco
(`app.jobs_feed.actions_store`) é só a ação da pessoa sobre uma vaga
(salva/descartada/candidatada) — nunca o conteúdo da vaga.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict

JobLevel = Literal["junior_trainee", "outro"]

EligibilityCategory = Literal[
    "remoto_global",
    "remoto_latam_br",
    "presencial_com_visto",
    "remoto_restrito",
    "presencial_sem_visto",
    "indefinida",
]

#: Ordem de prioridade (mais relevante primeiro) e se fica escondida por padrão.
ELIGIBILITY_HIDDEN_BY_DEFAULT: frozenset[EligibilityCategory] = frozenset(
    {"remoto_restrito", "presencial_sem_visto"}
)

JobActionType = Literal["saved", "discarded", "applied"]


class Frozen(BaseModel):
    model_config = ConfigDict(frozen=True)


class NormalizedJob(Frozen):
    """Vaga normalizada — mesma forma, independente da fonte de origem."""

    id: str
    source: str  # "remotive" | "greenhouse"
    source_job_id: str
    title: str
    company: str
    location_raw: str
    country: str  # melhor palpite; "" se não identificado
    url: str
    posted_at: str  # ISO 8601, "" se a fonte não informou
    description: str  # texto puro, HTML já removido
    remote: bool


class JobListing(Frozen):
    """Vaga pronta para a aba: normalizada + classificada + com score."""

    job: NormalizedJob
    level: JobLevel
    eligibility: EligibilityCategory
    extra_language_required: str | None
    score: int
    covered: tuple[str, ...]
    missing: tuple[str, ...]
    action: JobActionType | None
    is_new: bool
