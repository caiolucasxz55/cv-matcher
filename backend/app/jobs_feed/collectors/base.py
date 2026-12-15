from __future__ import annotations

from abc import ABC, abstractmethod

import httpx

from app.jobs_feed.models import Company, NormalizedJob


class JobCollector(ABC):
    """Interface comum a toda fonte de vagas — um adapter por fonte, todos
    devolvendo a mesma forma (`NormalizedJob`). Uma chamada = uma empresa =
    uma requisição, para o service controlar cache e concorrência por empresa."""

    source: str

    @abstractmethod
    async def fetch_jobs(self, company: Company, client: httpx.AsyncClient) -> list[NormalizedJob]:
        """Busca e normaliza as vagas de UMA empresa. Pode levantar exceção:
        quem orquestra (`app.jobs_feed.service`) isola a falha."""
        raise NotImplementedError

    async def enrich(self, job: NormalizedJob, client: httpx.AsyncClient) -> NormalizedJob:
        """Completa o que a listagem não traz (descrição, data). Por padrão
        não faz nada; o service só chama para as vagas que passaram nos filtros."""
        return job
