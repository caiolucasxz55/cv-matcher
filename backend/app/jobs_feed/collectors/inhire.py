"""Adapter do InHire.

Como foi descoberto (dez/2026, inspecionando a rede das páginas de carreira
`https://{empresa}.inhire.app/vagas` com Playwright — o scraper em si NÃO usa
navegador):

- Listagem: `GET https://api.inhire.app/job-posts/public/pages`
  - Header obrigatório: `x-tenant: {slug}` (o subdomínio da empresa).
  - Sem token nem cookie: funciona com `httpx` simples. Os headers
    `x-inhire-session-tag`/`x-inhire-client*` que o front manda não são exigidos.
  - Sem paginação: devolve todas as vagas publicadas de uma vez.
  - Resposta: `{"tenantName", "about", ..., "jobsPage": [{"jobId",
    "displayName", "location", "workplaceType", "status", ...}]}`.
    `workplaceType` ∈ {"Remote", "Hybrid", "On-site"}; `location` no formato
    "São Paulo, SP, BR".
  - Tenant inexistente: 404 `{"message": "Tenant not found"}`.
- Detalhe: `GET https://api.inhire.app/job-posts/public/pages/{jobId}`, mesmo
  header `x-tenant`. Traz `description` (HTML), `publishedAt`, `createdAt`.
  A listagem NÃO traz descrição nem data, então o detalhe é buscado só para
  as vagas que já passaram nos filtros (`enrich`), não para todas.
- URL pública da vaga: `https://{slug}.inhire.app/vagas/{jobId}/{titulo-em-slug}`.

`robots.txt` (api.inhire.app e *.inhire.app): `User-agent: *` + `Allow: /`,
com `Content-Signal: search=yes, ai-train=no, use=reference`. Bloqueia só
crawlers de IA nomeados (GPTBot, ClaudeBot etc.); este coletor se identifica
como `cv-matcher` e o uso é busca pessoal de vagas, sem treino de modelo.
"""

from __future__ import annotations

import re

import httpx

from app.jobs_feed.collectors.base import JobCollector
from app.jobs_feed.html_text import html_to_text
from app.jobs_feed.models import Company, Modality, NormalizedJob
from app.jobs_feed.textnorm import normalize

INHIRE_LIST_URL = "https://api.inhire.app/job-posts/public/pages"
INHIRE_DETAIL_URL = "https://api.inhire.app/job-posts/public/pages/{job_id}"
INHIRE_JOB_URL = "https://{slug}.inhire.app/vagas/{job_id}/{title_slug}"

_MODALITY: dict[str, Modality] = {
    "remote": "remoto",
    "hybrid": "híbrido",
    "on-site": "presencial",
}


def _title_slug(title: str) -> str:
    """Mesmo slug que a página do InHire gera: "Analista/Especialista PL/SR"
    vira "analistaespecialista-plsr"."""
    cleaned = re.sub(r"[^a-z0-9\s-]", "", normalize(title))
    return re.sub(r"[\s-]+", "-", cleaned).strip("-")


class InHireCollector(JobCollector):
    source = "inhire"

    async def fetch_jobs(self, company: Company, client: httpx.AsyncClient) -> list[NormalizedJob]:
        response = await client.get(INHIRE_LIST_URL, headers={"x-tenant": company.slug})
        response.raise_for_status()

        jobs: list[NormalizedJob] = []
        for raw in response.json().get("jobsPage") or ():
            job_id = raw.get("jobId")
            if not job_id or raw.get("status", "published") != "published":
                continue
            title = (raw.get("displayName") or "").strip()
            jobs.append(
                NormalizedJob(
                    id=f"inhire:{job_id}",
                    source="inhire",
                    source_job_id=job_id,
                    title=title,
                    company=company.name,
                    company_slug=company.slug,
                    location_raw=raw.get("location") or "",
                    modality=_MODALITY.get((raw.get("workplaceType") or "").lower(), "desconhecido"),
                    url=INHIRE_JOB_URL.format(
                        slug=company.slug, job_id=job_id, title_slug=_title_slug(title)
                    ),
                    posted_at="",
                    description="",
                )
            )
        return jobs

    async def enrich(self, job: NormalizedJob, client: httpx.AsyncClient) -> NormalizedJob:
        response = await client.get(
            INHIRE_DETAIL_URL.format(job_id=job.source_job_id),
            headers={"x-tenant": job.company_slug},
        )
        response.raise_for_status()
        detail = response.json()
        return job.model_copy(
            update={
                "description": html_to_text(detail.get("description") or ""),
                "posted_at": detail.get("publishedAt") or detail.get("createdAt") or "",
            }
        )
