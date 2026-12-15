"""Fábricas compartilhadas pelos testes da aba "Vagas"."""

from __future__ import annotations

from app.jobs_feed.models import Company, NormalizedJob


def make_job(**overrides) -> NormalizedJob:
    defaults = dict(
        id="greenhouse:1",
        source="greenhouse",
        source_job_id="1",
        title="Desenvolvedor Backend Júnior",
        company="Acme",
        company_slug="acme",
        location_raw="São Paulo, SP, BR",
        modality="híbrido",
        url="https://example.com/vagas/1",
        posted_at="2026-12-01T00:00:00Z",
        description="Python, FastAPI e PostgreSQL.",
    )
    defaults.update(overrides)
    return NormalizedJob(**defaults)


def make_company(**overrides) -> Company:
    defaults = dict(source="greenhouse", slug="acme", name="Acme", brazil_company=True)
    defaults.update(overrides)
    return Company(**defaults)
