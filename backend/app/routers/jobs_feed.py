"""Rotas da aba "Vagas": buscas pré-definidas sobre Greenhouse + InHire, só
vagas no Brasil (ver `app.jobs_feed.service`)."""

from __future__ import annotations

import logging

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

from app.jobs_feed import service
from app.jobs_feed.config import (
    best_match_min_score,
    best_match_preset,
    get_preset,
    load_presets,
)
from app.jobs_feed.models import JobActionType, JobListing, NormalizedJob, SearchSummary

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/jobs-feed", tags=["jobs-feed"])


class PresetOut(BaseModel):
    id: str
    label: str
    remote_only: bool


class NormalizedJobOut(BaseModel):
    id: str
    source: str
    title: str
    company: str
    location_raw: str
    modality: str
    url: str
    posted_at: str
    description: str

    @classmethod
    def of(cls, job: NormalizedJob) -> "NormalizedJobOut":
        return cls(**job.model_dump(exclude={"source_job_id", "company_slug"}))


class JobListingOut(BaseModel):
    job: NormalizedJobOut
    score: int
    covered: tuple[str, ...]
    missing: tuple[str, ...]
    action: JobActionType | None
    is_new: bool

    @classmethod
    def of(cls, listing: JobListing) -> "JobListingOut":
        return cls(
            job=NormalizedJobOut.of(listing.job),
            score=listing.score,
            covered=listing.covered,
            missing=listing.missing,
            action=listing.action,
            is_new=listing.is_new,
        )


class SearchSummaryOut(BaseModel):
    total: int
    by_source: dict[str, int]
    companies_total: int
    failed_companies: tuple[str, ...]

    @classmethod
    def of(cls, summary: SearchSummary) -> "SearchSummaryOut":
        return cls(**summary.model_dump())


class JobsFeedResponse(BaseModel):
    listings: tuple[JobListingOut, ...]
    summary: SearchSummaryOut


class JobSnapshot(BaseModel):
    """Ficha mínima da vaga guardada junto com a ação — sem descrição."""

    title: str = ""
    company: str = ""
    location_raw: str = ""
    url: str = ""
    source: str = ""
    modality: str = ""


class JobActionPayload(BaseModel):
    action: JobActionType = Field(description="saved | discarded | applied")
    job: JobSnapshot | None = None


class AppliedJobOut(BaseModel):
    job_id: str
    applied_at: str
    title: str = ""
    company: str = ""
    location_raw: str = ""
    url: str = ""
    source: str = ""
    modality: str = ""


class JobActionResponse(BaseModel):
    job_id: str
    action: JobActionType


@router.get("/presets", response_model=list[PresetOut])
def list_presets() -> list[PresetOut]:
    return [
        PresetOut(id=preset.id, label=preset.label, remote_only=preset.remote_only)
        for preset in load_presets()
    ]


async def _run_search(**kwargs) -> JobsFeedResponse:
    try:
        listings, summary = await service.search(**kwargs)
    except Exception:  # noqa: BLE001
        logger.exception("Falha ao buscar vagas")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Não foi possível buscar vagas agora. Tente novamente em instantes.",
        ) from None

    return JobsFeedResponse(
        listings=tuple(JobListingOut.of(item) for item in listings),
        summary=SearchSummaryOut.of(summary),
    )


@router.get("", response_model=JobsFeedResponse)
async def search_jobs(
    preset: str, include_unleveled: bool = False, refresh: bool = False
) -> JobsFeedResponse:
    chosen = get_preset(preset)
    if chosen is None:
        raise HTTPException(status_code=404, detail=f"Busca pré-definida '{preset}' não existe.")
    return await _run_search(preset=chosen, include_unleveled=include_unleveled, refresh=refresh)


@router.get("/best", response_model=JobsFeedResponse)
async def best_matches(refresh: bool = False) -> JobsFeedResponse:
    """Todas as vagas de tecnologia (júnior ou sem nível) que passam no filtro
    de local, com score >= `best_match.min_score`, ordenadas pelo score."""
    return await _run_search(
        preset=best_match_preset(),
        include_unleveled=True,
        refresh=refresh,
        min_score=best_match_min_score(),
        order="score",
    )


@router.get("/applied", response_model=list[AppliedJobOut])
async def applied_jobs() -> list[AppliedJobOut]:
    return [AppliedJobOut(**item) for item in await service.applied_jobs()]


@router.post("/{job_id:path}/action", response_model=JobActionResponse)
def act_on_job(job_id: str, payload: JobActionPayload) -> JobActionResponse:
    service.record_action(
        job_id=job_id,
        action=payload.action,
        snapshot=payload.job.model_dump() if payload.job else None,
    )
    return JobActionResponse(job_id=job_id, action=payload.action)
