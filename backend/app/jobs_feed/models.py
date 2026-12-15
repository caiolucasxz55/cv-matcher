"""Modelos de dados da aba "Vagas".

Duas fontes (Greenhouse e InHire), só vagas no Brasil, filtradas por buscas
pré-definidas (`config/presets.json`). As vagas vivem só em cache em memória
(`app.jobs_feed.service`), consistente com a postura de privacidade do README
("descrições de vaga e textos de currículo não são persistidos"); o que
persiste em disco (`app.jobs_feed.actions_store`) é só a ação da pessoa sobre
uma vaga (salva/descartada/candidatada) — nunca o conteúdo da vaga.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict

JobSource = Literal["greenhouse", "inhire"]
Modality = Literal["remoto", "híbrido", "presencial", "desconhecido"]
JobActionType = Literal["saved", "discarded", "applied"]


class Frozen(BaseModel):
    model_config = ConfigDict(frozen=True)


class Company(Frozen):
    """Uma empresa da config (`config/companies.json`)."""

    source: JobSource
    slug: str
    name: str
    #: Empresa brasileira: uma vaga remota SEM país definido entra no filtro
    #: Brasil só quando isto é verdadeiro.
    brazil_company: bool = False
    #: Marca as empresas adicionadas pelo Claude, para revisão manual.
    added_by_claude: bool = False


class NormalizedJob(Frozen):
    """Vaga normalizada — mesma forma, independente da fonte de origem."""

    id: str
    source: JobSource
    source_job_id: str
    title: str
    company: str
    #: Slug da empresa na config, para achar `brazil_company` no filtro.
    company_slug: str
    location_raw: str
    modality: Modality
    url: str
    posted_at: str  # ISO 8601, "" se a fonte não informou
    description: str  # texto puro, HTML já removido; "" se ainda não buscado


class JobListing(Frozen):
    """Vaga pronta para a aba: normalizada + score + ação da pessoa."""

    job: NormalizedJob
    score: int
    covered: tuple[str, ...]
    missing: tuple[str, ...]
    action: JobActionType | None
    is_new: bool


class SearchSummary(Frozen):
    total: int
    by_source: dict[str, int]
    companies_total: int
    #: Nomes das empresas cuja coleta falhou nesta busca.
    failed_companies: tuple[str, ...]
