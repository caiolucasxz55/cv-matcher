"""Orquestra a aba "Vagas": coleta as empresas da config nas duas fontes
(Greenhouse e InHire), aplica filtro de local -> preset, tira vagas
exclusivas para mulheres/PcD, deduplica por URL, completa a descrição das
vagas que sobraram, pontua contra o currículo base e decora com as ações já
tomadas pela pessoa.

- Cache em memória por empresa (TTL de 6h) e por detalhe de vaga do InHire.
  Fica só em memória de propósito: o README promete que descrição de vaga
  não é persistida em disco. O custo é perder o cache quando o backend
  reinicia.
- No máximo 4 requisições simultâneas, timeout de 15s, User-Agent próprio.
- Uma empresa falhando não derruba a busca: entra em `failed_companies`.
"""

from __future__ import annotations

import asyncio
import logging
import time
from datetime import datetime, timezone

import httpx

from app.jobs_feed import actions_store
from app.jobs_feed.brazil import is_brazil_job
from app.jobs_feed.collectors.base import JobCollector
from app.jobs_feed.collectors.greenhouse import GreenhouseCollector
from app.jobs_feed.collectors.inhire import InHireCollector
from app.jobs_feed.config import Preset, load_companies
from app.jobs_feed.dedupe import dedupe_jobs
from app.jobs_feed.exclusive import is_exclusive_job
from app.jobs_feed.match import score_job
from app.jobs_feed.models import Company, JobListing, NormalizedJob, SearchSummary
from app.jobs_feed.presets import matches_preset
from app.resume.evidence import build_evidence_index
from app.resume.skills_store import get_base_resume

logger = logging.getLogger(__name__)

COLLECTORS: dict[str, JobCollector] = {
    "greenhouse": GreenhouseCollector(),
    "inhire": InHireCollector(),
}

CACHE_TTL_SECONDS = 6 * 60 * 60
MAX_CONCURRENT_REQUESTS = 4
REQUEST_TIMEOUT_SECONDS = 15.0
USER_AGENT = "cv-matcher/1.0 (busca pessoal de vagas)"

#: (fonte, slug) -> (momento da coleta, vagas da empresa)
_company_cache: dict[tuple[str, str], tuple[float, list[NormalizedJob]]] = {}
#: id da vaga -> (momento, vaga com descricao/data completas)
_detail_cache: dict[str, tuple[float, NormalizedJob]] = {}


_OLDEST = datetime.min.replace(tzinfo=timezone.utc)


def _posted_key(job: NormalizedJob) -> datetime:
    """As fontes usam fusos diferentes ("-03:00" x "Z"): compara como data."""
    try:
        parsed = datetime.fromisoformat(job.posted_at)
    except ValueError:
        return _OLDEST
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)


def clear_cache() -> None:
    _company_cache.clear()
    _detail_cache.clear()


def _fresh(fetched_at: float) -> bool:
    return (time.monotonic() - fetched_at) < CACHE_TTL_SECONDS


async def _company_jobs(
    company: Company,
    client: httpx.AsyncClient,
    semaphore: asyncio.Semaphore,
    *,
    refresh: bool,
) -> list[NormalizedJob]:
    key = (company.source, company.slug)
    cached = _company_cache.get(key)
    if cached and not refresh and _fresh(cached[0]):
        return cached[1]

    async with semaphore:
        jobs = await COLLECTORS[company.source].fetch_jobs(company, client)
    _company_cache[key] = (time.monotonic(), jobs)
    return jobs


async def _enriched(
    job: NormalizedJob,
    client: httpx.AsyncClient,
    semaphore: asyncio.Semaphore,
    *,
    refresh: bool,
) -> NormalizedJob:
    if job.description:
        return job
    cached = _detail_cache.get(job.id)
    if cached and not refresh and _fresh(cached[0]):
        return cached[1]
    try:
        async with semaphore:
            full = await COLLECTORS[job.source].enrich(job, client)
    except Exception as error:  # noqa: BLE001
        # Sem detalhe a vaga ainda aparece (titulo, local, link) — so sem
        # descricao/data e com score menor.
        logger.warning("Detalhe da vaga %s falhou: %s", job.id, error)
        return job
    _detail_cache[job.id] = (time.monotonic(), full)
    return full


def _client() -> httpx.AsyncClient:
    return httpx.AsyncClient(timeout=REQUEST_TIMEOUT_SECONDS, headers={"User-Agent": USER_AGENT})


async def _collect(
    companies: tuple[Company, ...],
    client: httpx.AsyncClient,
    semaphore: asyncio.Semaphore,
    *,
    refresh: bool,
) -> tuple[list[NormalizedJob], list[str]]:
    """Vagas de todas as empresas (com cache) + nomes das que falharam."""
    results = await asyncio.gather(
        *(_company_jobs(c, client, semaphore, refresh=refresh) for c in companies),
        return_exceptions=True,
    )
    failed: list[str] = []
    collected: list[NormalizedJob] = []
    for company, result in zip(companies, results):
        if isinstance(result, BaseException):
            logger.warning("Empresa %s (%s) falhou: %s", company.name, company.source, result)
            failed.append(company.name)
            continue
        collected.extend(result)
    return collected, failed


async def search(
    preset: Preset,
    *,
    include_unleveled: bool = False,
    refresh: bool = False,
    min_score: int = 0,
    order: str = "date",
) -> tuple[list[JobListing], SearchSummary]:
    """`order="score"` ordena pelo match (desempate: mais recente); com
    `min_score` só ficam as vagas com score >= ele."""
    companies = load_companies()
    by_key = {(company.source, company.slug): company for company in companies}
    semaphore = asyncio.Semaphore(MAX_CONCURRENT_REQUESTS)

    async with _client() as client:
        collected, failed = await _collect(companies, client, semaphore, refresh=refresh)

        # Filtro de local -> preset -> exclusivas (so olham local/titulo:
        # baratos) e so depois a parte cara (detalhe por vaga, score).
        selected = [
            job
            for job in collected
            if is_brazil_job(job, by_key.get((job.source, job.company_slug)))
            and matches_preset(job, preset, include_unleveled=include_unleveled)
            and not is_exclusive_job(job)
        ]
        selected = dedupe_jobs(selected)
        selected = list(
            await asyncio.gather(
                *(_enriched(job, client, semaphore, refresh=refresh) for job in selected)
            )
        )
        # A descricao do InHire so chega no detalhe: confere de novo.
        selected = [job for job in selected if not is_exclusive_job(job)]

    seen_before = actions_store.get_seen_ids()
    actions = actions_store.get_actions()
    index = build_evidence_index(get_base_resume())

    listings: list[JobListing] = []
    for job in selected:
        match = score_job(
            title=job.title, company=job.company, description=job.description, index=index
        )
        if match.job_match_score < min_score:
            continue
        listings.append(
            JobListing(
                job=job,
                score=match.job_match_score,
                covered=tuple(item.term for item in (*match.strong, *match.medium)),
                missing=tuple(item.term for item in match.missing),
                action=actions.get(job.id),
                is_new=job.id not in seen_before,
            )
        )

    # Mais recentes primeiro; vaga sem data vai para o fim.
    listings.sort(key=lambda item: _posted_key(item.job), reverse=True)
    if order == "score":
        listings.sort(key=lambda item: item.score, reverse=True)  # sort estavel
    actions_store.mark_seen([listing.job.id for listing in listings])

    by_source: dict[str, int] = {source: 0 for source in COLLECTORS}
    for listing in listings:
        by_source[listing.job.source] = by_source.get(listing.job.source, 0) + 1

    summary = SearchSummary(
        total=len(listings),
        by_source=by_source,
        companies_total=len(companies),
        failed_companies=tuple(failed),
    )
    return listings, summary


def record_action(*, job_id: str, action: str, snapshot: dict | None = None) -> None:
    actions_store.set_action(
        job_id=job_id,
        action=action,  # type: ignore[arg-type]
        created_at=datetime.now(timezone.utc).isoformat(),
        snapshot=snapshot,
    )


def _snapshot(job: NormalizedJob) -> dict:
    return {field: getattr(job, field) for field in actions_store.SNAPSHOT_FIELDS}


async def applied_jobs() -> list[dict]:
    """Vagas marcadas como candidatadas, mais recentes primeiro. Ação antiga
    sem ficha (gravada antes da aba existir) é completada procurando a vaga
    nas empresas — se ela já saiu das fontes, aparece só com o id."""
    entries = actions_store.get_entries("applied")
    missing = {job_id for job_id, entry in entries if not entry.get("job")}
    if missing:
        semaphore = asyncio.Semaphore(MAX_CONCURRENT_REQUESTS)
        async with _client() as client:
            collected, _ = await _collect(load_companies(), client, semaphore, refresh=False)
        for job in collected:
            if job.id in missing:
                actions_store.set_snapshot(job.id, _snapshot(job))
        entries = actions_store.get_entries("applied")

    return [
        {"job_id": job_id, "applied_at": entry.get("created_at", ""), **entry.get("job", {})}
        for job_id, entry in entries
    ]
