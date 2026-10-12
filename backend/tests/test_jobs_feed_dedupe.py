"""Deduplicação de vagas vindas de fontes diferentes."""

from __future__ import annotations

from app.jobs_feed.dedupe import dedupe_jobs
from app.jobs_feed.models import NormalizedJob


def _job(**overrides) -> NormalizedJob:
    defaults = dict(
        id="remotive:1",
        source="remotive",
        source_job_id="1",
        title="Junior Backend Developer",
        company="Acme Inc",
        location_raw="Worldwide",
        country="",
        url="https://example.com/1",
        posted_at="2026-10-01T00:00:00",
        description="Python and FastAPI.",
        remote=True,
    )
    defaults.update(overrides)
    return NormalizedJob(**defaults)


def test_mesma_empresa_e_titulo_em_fontes_diferentes_sao_deduplicadas():
    jobs = [
        _job(id="remotive:1", source="remotive"),
        _job(id="greenhouse:9", source="greenhouse"),
    ]
    result = dedupe_jobs(jobs)
    assert len(result) == 1
    assert result[0].id == "remotive:1"  # mantem a primeira ocorrencia


def test_titulo_diferente_na_mesma_empresa_nao_e_deduplicado():
    jobs = [
        _job(id="remotive:1", title="Junior Backend Developer"),
        _job(id="remotive:2", title="Junior Frontend Developer"),
    ]
    result = dedupe_jobs(jobs)
    assert len(result) == 2


def test_empresa_diferente_mesmo_titulo_nao_e_deduplicado():
    jobs = [
        _job(id="remotive:1", company="Acme Inc"),
        _job(id="remotive:2", company="Other Co"),
    ]
    result = dedupe_jobs(jobs)
    assert len(result) == 2


def test_diferenca_de_maiusculas_e_pontuacao_ainda_deduplica():
    jobs = [
        _job(id="remotive:1", company="Acme Inc.", title="Junior Backend Developer"),
        _job(id="greenhouse:2", company="ACME INC", title="junior backend developer"),
    ]
    result = dedupe_jobs(jobs)
    assert len(result) == 1
