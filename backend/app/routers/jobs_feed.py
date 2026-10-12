"""Rotas da aba "Vagas internacionais" — primeira fatia: 2 fontes
(Remotive + Greenhouse), filtros e score determinísticos, sem agendamento
diário (ver `app.jobs_feed.service`)."""

from __future__ import annotations

import logging

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

from app.jobs_feed import service
from app.jobs_feed.models import (
    EligibilityCategory,
    JobActionType,
    JobLevel,
    JobListing,
    NormalizedJob,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/jobs-feed", tags=["jobs-feed"])


class NormalizedJobOut(BaseModel):
    id: str
    source: str
    title: str
    company: str
    location_raw: str
    country: str
    url: str
    posted_at: str
    description: str
    remote: bool

    @classmethod
    def of(cls, job: NormalizedJob) -> "NormalizedJobOut":
        return cls(**job.model_dump())


class JobListingOut(BaseModel):
    job: NormalizedJobOut
    level: JobLevel
    eligibility: EligibilityCategory
    extra_language_required: str | None
    score: int
    covered: tuple[str, ...]
    missing: tuple[str, ...]
    action: JobActionType | None
    is_new: bool

    @classmethod
    def of(cls, listing: JobListing) -> "JobListingOut":
        return cls(
            job=NormalizedJobOut.of(listing.job),
            level=listing.level,
            eligibility=listing.eligibility,
            extra_language_required=listing.extra_language_required,
            score=listing.score,
            covered=listing.covered,
            missing=listing.missing,
            action=listing.action,
            is_new=listing.is_new,
        )


class JobsFeedResponse(BaseModel):
    listings: tuple[JobListingOut, ...]


class JobActionPayload(BaseModel):
    action: JobActionType = Field(description="saved | discarded | applied")


@router.get("", response_model=JobsFeedResponse)
async def list_jobs(refresh: bool = False) -> JobsFeedResponse:
    try:
        listings = await service.get_listings(force_refresh=refresh)
    except Exception:  # noqa: BLE001
        logger.exception("Falha ao buscar vagas internacionais")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Não foi possível buscar vagas agora. Tente novamente em instantes.",
        ) from None

    return JobsFeedResponse(listings=tuple(JobListingOut.of(item) for item in listings))


@router.post("/{job_id:path}/action", response_model=JobsFeedResponse)
async def act_on_job(job_id: str, payload: JobActionPayload) -> JobsFeedResponse:
    service.record_action(job_id=job_id, action=payload.action)
    listings = await service.get_listings()
    return JobsFeedResponse(listings=tuple(JobListingOut.of(item) for item in listings))
