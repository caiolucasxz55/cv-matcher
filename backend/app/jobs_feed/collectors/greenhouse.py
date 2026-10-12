"""Coletor da API pública de job boards da Greenhouse
(https://developers.greenhouse.io/job-board.html), uma API por empresa.

A lista de empresas-alvo fica em `data/greenhouse_companies.json` — um
arquivo simples de editar (mesmo padrão de `data/custom_skills.json`),
nunca precisa mexer em código para adicionar/remover uma empresa."""

from __future__ import annotations

import json
import os
from pathlib import Path

import httpx

from app.jobs_feed.collectors.base import JobCollector
from app.jobs_feed.html_text import html_to_text
from app.jobs_feed.models import NormalizedJob

GREENHOUSE_URL = "https://boards-api.greenhouse.io/v1/boards/{board}/jobs"

#: Usado só se `greenhouse_companies.json` não existir ou estiver vazio.
DEFAULT_COMPANIES: tuple[str, ...] = ("gitlab", "stripe", "asana")


def _companies_path() -> Path:
    override = os.environ.get("GREENHOUSE_COMPANIES_PATH")
    if override:
        return Path(override)
    return Path(__file__).resolve().parent.parent.parent.parent / "data" / "greenhouse_companies.json"


def load_target_companies() -> tuple[str, ...]:
    path = _companies_path()
    if not path.exists():
        return DEFAULT_COMPANIES
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return DEFAULT_COMPANIES
    companies = tuple(str(item).strip() for item in raw if str(item).strip())
    return companies or DEFAULT_COMPANIES


class GreenhouseCollector(JobCollector):
    source = "greenhouse"

    def __init__(self, companies: tuple[str, ...] | None = None) -> None:
        self.companies = companies if companies is not None else load_target_companies()

    async def fetch(self) -> list[NormalizedJob]:
        jobs: list[NormalizedJob] = []
        async with httpx.AsyncClient(timeout=15.0) as client:
            for board in self.companies:
                try:
                    response = await client.get(
                        GREENHOUSE_URL.format(board=board), params={"content": "true"}
                    )
                    response.raise_for_status()
                except httpx.HTTPError:
                    # Uma empresa fora do ar/token invalido nao derruba as demais.
                    continue
                payload = response.json()
                for raw in payload.get("jobs", ()):
                    job_id = raw.get("id")
                    if job_id is None:
                        continue
                    location = (raw.get("location") or {}).get("name", "") or ""
                    jobs.append(
                        NormalizedJob(
                            id=f"greenhouse:{job_id}",
                            source=self.source,
                            source_job_id=str(job_id),
                            title=raw.get("title", ""),
                            company=raw.get("company_name", board),
                            location_raw=location,
                            country="",
                            url=raw.get("absolute_url", ""),
                            posted_at=raw.get("first_published") or raw.get("updated_at") or "",
                            description=html_to_text(raw.get("content", "")),
                            remote="remote" in location.lower(),
                        )
                    )
        return jobs
