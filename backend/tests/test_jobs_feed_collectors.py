"""Coletores Remotive e Greenhouse — normalização a partir de respostas
mockadas (sem bater na rede real: suíte precisa ser determinística e
funcionar offline, como o resto do projeto)."""

from __future__ import annotations

from unittest.mock import AsyncMock, patch

import httpx
import pytest

from app.jobs_feed.collectors.greenhouse import GreenhouseCollector, load_target_companies
from app.jobs_feed.collectors.remotive import RemotiveCollector

REMOTIVE_PAYLOAD = {
    "jobs": [
        {
            "id": 111,
            "url": "https://remotive.com/remote-jobs/software-dev/junior-dev-111",
            "title": "Junior Python Developer",
            "company_name": "Acme Inc",
            "category": "Software Development",
            "job_type": "full_time",
            "publication_date": "2026-10-10T00:00:00",
            "candidate_required_location": "Worldwide",
            "description": "<p>Work with <b>Python</b> &amp; FastAPI.</p>",
        },
        {
            "id": 222,
            "url": "https://remotive.com/remote-jobs/sales/account-exec-222",
            "title": "Account Executive",
            "company_name": "SalesCo",
            "category": "Sales",
            "job_type": "full_time",
            "publication_date": "2026-10-10T00:00:00",
            "candidate_required_location": "USA",
            "description": "<p>Close deals.</p>",
        },
    ]
}

GREENHOUSE_PAYLOAD = {
    "jobs": [
        {
            "id": 333,
            "absolute_url": "https://job-boards.greenhouse.io/acme/jobs/333",
            "title": "Junior Backend Engineer",
            "company_name": "Acme Inc",
            "location": {"name": "Remote, Brazil"},
            "first_published": "2026-10-09T00:00:00-03:00",
            "updated_at": "2026-10-09T00:00:00-03:00",
            "content": "&lt;p&gt;We use &lt;b&gt;Python&lt;/b&gt; and PostgreSQL.&lt;/p&gt;",
        }
    ]
}


class _FakeResponse:
    def __init__(self, payload: dict) -> None:
        self._payload = payload

    def raise_for_status(self) -> None:
        return None

    def json(self) -> dict:
        return self._payload


class TestRemotiveCollector:
    @pytest.mark.anyio
    async def test_normaliza_e_filtra_por_categoria_tecnica(self):
        fake_get = AsyncMock(return_value=_FakeResponse(REMOTIVE_PAYLOAD))
        with patch("httpx.AsyncClient.get", fake_get):
            jobs = await RemotiveCollector().fetch()

        assert len(jobs) == 1  # a vaga de Sales fica de fora
        job = jobs[0]
        assert job.id == "remotive:111"
        assert job.source == "remotive"
        assert job.title == "Junior Python Developer"
        assert job.company == "Acme Inc"
        assert job.remote is True
        # HTML foi removido e as entidades desescapadas.
        assert job.description == "Work with Python & FastAPI."


class TestGreenhouseCollector:
    @pytest.mark.anyio
    async def test_normaliza_vagas_da_empresa_configurada(self):
        fake_get = AsyncMock(return_value=_FakeResponse(GREENHOUSE_PAYLOAD))
        with patch("httpx.AsyncClient.get", fake_get):
            jobs = await GreenhouseCollector(companies=("acme",)).fetch()

        assert len(jobs) == 1
        job = jobs[0]
        assert job.id == "greenhouse:333"
        assert job.source == "greenhouse"
        assert job.company == "Acme Inc"
        assert job.location_raw == "Remote, Brazil"
        assert job.remote is True  # "remote" esta em location.name
        assert job.description == "We use Python and PostgreSQL."

    @pytest.mark.anyio
    async def test_uma_empresa_fora_do_ar_nao_derruba_as_demais(self):
        async def fake_get(self, url, **kwargs):  # noqa: ANN001
            if "quebrada" in url:
                raise httpx.ConnectError("boom")
            return _FakeResponse(GREENHOUSE_PAYLOAD)

        with patch("httpx.AsyncClient.get", fake_get):
            jobs = await GreenhouseCollector(companies=("quebrada", "acme")).fetch()

        assert len(jobs) == 1
        assert jobs[0].company == "Acme Inc"

    def test_usa_lista_padrao_quando_arquivo_nao_existe(self):
        # O conftest aponta GREENHOUSE_COMPANIES_PATH para um arquivo inexistente.
        assert load_target_companies() == ("gitlab", "stripe", "asana")
