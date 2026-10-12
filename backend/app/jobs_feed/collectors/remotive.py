"""Coletor da API pública da Remotive (https://remotive.com/api-documentation).

Termos de uso da Remotive: sempre linkar de volta para a vaga original e
citar a Remotive como fonte (feito na aba — `source` + `url` de cada vaga),
nunca consultar com mais frequência que o necessário (o cache em
`app.jobs_feed.service` cuida disso)."""

from __future__ import annotations

import httpx

from app.jobs_feed.collectors.base import JobCollector
from app.jobs_feed.html_text import html_to_text
from app.jobs_feed.models import NormalizedJob

REMOTIVE_URL = "https://remotive.com/api/remote-jobs"

#: Só categorias relevantes para desenvolvimento de software — a Remotive
#: lista vagas de todo tipo (vendas, escrita, etc.).
_TECH_CATEGORIES = frozenset(
    {"Software Development", "Information Technology", "Data and Analytics", "Artificial Intelligence"}
)


class RemotiveCollector(JobCollector):
    source = "remotive"

    async def fetch(self) -> list[NormalizedJob]:
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.get(REMOTIVE_URL)
            response.raise_for_status()
            payload = response.json()

        jobs: list[NormalizedJob] = []
        for raw in payload.get("jobs", ()):
            if raw.get("category") not in _TECH_CATEGORIES:
                continue
            job_id = raw.get("id")
            if job_id is None:
                continue
            jobs.append(
                NormalizedJob(
                    id=f"remotive:{job_id}",
                    source=self.source,
                    source_job_id=str(job_id),
                    title=raw.get("title", ""),
                    company=raw.get("company_name", ""),
                    location_raw=raw.get("candidate_required_location", ""),
                    country="",
                    url=raw.get("url", ""),
                    posted_at=raw.get("publication_date", ""),
                    description=html_to_text(raw.get("description", "")),
                    remote=True,
                )
            )
        return jobs
