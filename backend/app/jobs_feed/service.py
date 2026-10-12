"""Orquestra o feed de vagas internacionais: busca nas fontes, deduplica,
classifica (nível/elegibilidade/idioma), pontua contra o currículo base e
decora com as ações já tomadas pela pessoa.

Cache em memória com TTL — sem agendamento diário ainda (fica para uma
próxima iteração, junto com as fontes restantes do documento original).
Evita reconsultar as fontes a cada clique na aba, respeitando os limites de
uso que a Remotive pede explicitamente (poucas chamadas por dia)."""

from __future__ import annotations

import asyncio
import logging
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone

from app.job.taxonomy import detect_terms
from app.jobs_feed import actions_store, rules
from app.jobs_feed.collectors.base import JobCollector
from app.jobs_feed.collectors.greenhouse import GreenhouseCollector
from app.jobs_feed.collectors.remotive import RemotiveCollector
from app.jobs_feed.dedupe import dedupe_jobs
from app.jobs_feed.match import score_job
from app.jobs_feed.models import JobListing, NormalizedJob
from app.resume.evidence import EvidenceIndex, build_evidence_index
from app.resume.skills_store import get_base_resume

logger = logging.getLogger(__name__)

#: Primeira fatia: só estas 2 fontes (regra explícita do pedido). Mais
#: fontes entram depois, uma por vez, sem mudar o resto do pipeline.
COLLECTORS: tuple[JobCollector, ...] = (RemotiveCollector(), GreenhouseCollector())

#: A Remotive pede no máximo ~4 chamadas por dia; a cada atualização aqui
#: batem as duas fontes de uma vez, então uma hora de cache é folgado.
CACHE_TTL_SECONDS = 60 * 60


@dataclass
class _Cache:
    listings: list[JobListing] = field(default_factory=list)
    fetched_at: float = 0.0

    def is_fresh(self) -> bool:
        return self.listings and (time.monotonic() - self.fetched_at) < CACHE_TTL_SECONDS


_cache = _Cache()
_lock = asyncio.Lock()


def _is_tech_job(job: NormalizedJob) -> bool:
    """A Greenhouse não separa vagas por área tão bem quanto a Remotive (que
    já filtramos por categoria) — exclui vagas sem nenhuma tecnologia ou
    competência reconhecida (`app.job.taxonomy`, a mesma usada no resto do
    app) no título ou na descrição, em vez de uma lista de departamentos
    frágil e diferente por empresa."""
    return bool(detect_terms(f"{job.title} {job.description}"))


async def _fetch_all() -> list[NormalizedJob]:
    results = await asyncio.gather(
        *(collector.fetch() for collector in COLLECTORS), return_exceptions=True
    )
    jobs: list[NormalizedJob] = []
    for collector, result in zip(COLLECTORS, results):
        if isinstance(result, BaseException):
            logger.warning("Fonte %s falhou: %s", collector.source, result)
            continue
        jobs.extend(result)
    return jobs


def _classify_and_score(job: NormalizedJob, index: EvidenceIndex) -> JobListing:
    level = rules.classify_level(job.title, job.description)
    eligibility = rules.classify_eligibility(
        location_raw=job.location_raw, description=job.description, remote=job.remote
    )
    extra_language = rules.detect_extra_language(job.description)
    match = score_job(title=job.title, company=job.company, description=job.description, index=index)

    return JobListing(
        job=job,
        level=level,
        eligibility=eligibility,
        extra_language_required=extra_language,
        score=match.job_match_score,
        covered=tuple(item.term for item in (*match.strong, *match.medium)),
        missing=tuple(item.term for item in match.missing),
        action=None,
        is_new=False,
    )


async def _refresh() -> list[JobListing]:
    raw_jobs = await _fetch_all()
    deduped = dedupe_jobs(raw_jobs)

    # Nivel primeiro (2 regex no titulo, quase gratis), ANTES de
    # `_is_tech_job`/score (ambos rodam `detect_terms` sobre titulo+descricao
    # inteiros — caro, da ordem de 1 a 2 segundos a cada ~100 vagas). Mesma
    # ordem do pipeline original (Filtros antes de Match): de ~900 vagas
    # coletadas, so uma fracao pequena e junior/trainee — rodar o filtro caro
    # nelas primeiro e nas demais depois seria desperdicio (era: ~60s por
    # atualizacao antes de inverter esta ordem).
    junior_jobs = [
        job for job in deduped if rules.classify_level(job.title, job.description) == "junior_trainee"
    ]
    junior_jobs = [job for job in junior_jobs if _is_tech_job(job)]

    seen_before = actions_store.get_seen_ids()
    actions = actions_store.get_actions()
    index = build_evidence_index(get_base_resume())

    listings = []
    for job in junior_jobs:
        listing = _classify_and_score(job, index)
        listings.append(
            listing.model_copy(
                update={
                    "action": actions.get(job.id),
                    "is_new": job.id not in seen_before,
                }
            )
        )

    listings.sort(key=lambda item: -item.score)
    actions_store.mark_seen([listing.job.id for listing in listings])
    return listings


async def get_listings(*, force_refresh: bool = False) -> list[JobListing]:
    async with _lock:
        if force_refresh or not _cache.is_fresh():
            _cache.listings = await _refresh()
            _cache.fetched_at = time.monotonic()
        return list(_cache.listings)


def record_action(*, job_id: str, action: str) -> None:
    actions_store.set_action(
        job_id=job_id,
        action=action,  # type: ignore[arg-type]
        created_at=datetime.now(timezone.utc).isoformat(),
    )
    # Reflete a acao no cache atual sem esperar a proxima atualizacao.
    _cache.listings = [
        listing.model_copy(update={"action": action}) if listing.job.id == job_id else listing
        for listing in _cache.listings
    ]
