"""Deduplicação das vagas por URL."""

from __future__ import annotations

from app.jobs_feed.dedupe import dedupe_jobs
from tests.jobs_feed_helpers import make_job


def test_mesma_url_e_deduplicada_mantendo_a_primeira():
    jobs = [
        make_job(id="greenhouse:1", url="https://example.com/vagas/1"),
        make_job(id="inhire:x", source="inhire", url="https://example.com/vagas/1/"),
    ]
    result = dedupe_jobs(jobs)
    assert [job.id for job in result] == ["greenhouse:1"]


def test_urls_diferentes_nao_sao_deduplicadas_mesmo_com_mesmo_titulo():
    jobs = [
        make_job(id="greenhouse:1", url="https://example.com/vagas/1"),
        make_job(id="greenhouse:2", url="https://example.com/vagas/2"),
    ]
    assert len(dedupe_jobs(jobs)) == 2
