"""Adapter da API pública de job boards da Greenhouse
(https://developers.greenhouse.io/job-board.html), uma API por empresa:
`GET https://boards-api.greenhouse.io/v1/boards/{board_token}/jobs?content=true`.

A listagem já traz descrição (`content`, HTML escapado) e data, então não
precisa de `enrich`. `robots.txt` de boards-api.greenhouse.io só bloqueia
`/embed/`."""

from __future__ import annotations

import httpx

from app.jobs_feed.collectors.base import JobCollector
from app.jobs_feed.html_text import html_to_text
from app.jobs_feed.models import Company, Modality, NormalizedJob
from app.jobs_feed.textnorm import has_any, normalize

GREENHOUSE_URL = "https://boards-api.greenhouse.io/v1/boards/{board}/jobs"

_REMOTE = ("remote", "remoto", "home office", "anywhere", "100% remoto")
_HYBRID = ("hybrid", "hibrido", "hibrida")
_ONSITE = ("on-site", "onsite", "on site", "presencial", "in-office", "in office")


def detect_modality(location: str, title: str) -> Modality:
    """A Greenhouse não tem campo de modalidade: deduz do local e do título."""
    text = normalize(f"{location} {title}")
    if has_any(text, _HYBRID):
        return "híbrido"
    if has_any(text, _REMOTE):
        return "remoto"
    if has_any(text, _ONSITE):
        return "presencial"
    return "desconhecido"


class GreenhouseCollector(JobCollector):
    source = "greenhouse"

    async def fetch_jobs(self, company: Company, client: httpx.AsyncClient) -> list[NormalizedJob]:
        response = await client.get(
            GREENHOUSE_URL.format(board=company.slug), params={"content": "true"}
        )
        response.raise_for_status()

        jobs: list[NormalizedJob] = []
        for raw in response.json().get("jobs", ()):
            job_id = raw.get("id")
            if job_id is None:
                continue
            location = (raw.get("location") or {}).get("name", "") or ""
            title = raw.get("title", "")
            jobs.append(
                NormalizedJob(
                    id=f"greenhouse:{job_id}",
                    source="greenhouse",
                    source_job_id=str(job_id),
                    title=title,
                    company=company.name,
                    company_slug=company.slug,
                    location_raw=location,
                    modality=detect_modality(location, title),
                    url=raw.get("absolute_url", ""),
                    posted_at=raw.get("first_published") or raw.get("updated_at") or "",
                    description=html_to_text(raw.get("content", "")),
                )
            )
        return jobs
