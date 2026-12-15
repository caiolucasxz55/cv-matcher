"""Adapters Greenhouse e InHire — normalização a partir de respostas mockadas
(sem rede real: a suíte precisa ser determinística e funcionar offline)."""

from __future__ import annotations

import httpx
import pytest

from app.jobs_feed.collectors.greenhouse import GreenhouseCollector, detect_modality
from app.jobs_feed.collectors.inhire import InHireCollector
from tests.jobs_feed_helpers import make_company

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

INHIRE_LIST = {
    "tenantName": "Acme",
    "jobsPage": [
        {
            "jobId": "abc-123",
            "displayName": "Pessoa Desenvolvedora Back-end / Python Jr.",
            "location": "São Paulo, SP, BR",
            "workplaceType": "Remote",
            "status": "published",
        },
        {"jobId": "old", "displayName": "Fechada", "status": "closed", "workplaceType": "Hybrid"},
    ],
}

INHIRE_DETAIL = {
    "jobId": "abc-123",
    "description": "<p>Vaga com <strong>Python</strong> &amp; FastAPI.</p>",
    "publishedAt": "2026-12-11T14:24:56.403Z",
    "createdAt": "2026-12-10T10:00:00.000Z",
}


def _client(handler) -> httpx.AsyncClient:
    return httpx.AsyncClient(transport=httpx.MockTransport(handler))


class TestGreenhouse:
    @pytest.mark.anyio
    async def test_normaliza_vagas_da_empresa(self):
        seen = {}

        def handler(request: httpx.Request) -> httpx.Response:
            seen["url"] = str(request.url)
            return httpx.Response(200, json=GREENHOUSE_PAYLOAD)

        company = make_company(slug="acme", name="Acme Brasil")
        async with _client(handler) as client:
            jobs = await GreenhouseCollector().fetch_jobs(company, client)

        assert seen["url"] == "https://boards-api.greenhouse.io/v1/boards/acme/jobs?content=true"
        [job] = jobs
        assert job.id == "greenhouse:333"
        assert job.source == "greenhouse"
        assert job.company == "Acme Brasil"  # nome da config, nao o da API
        assert job.company_slug == "acme"
        assert job.location_raw == "Remote, Brazil"
        assert job.modality == "remoto"
        assert job.description == "We use Python and PostgreSQL."

    @pytest.mark.anyio
    async def test_erro_http_levanta_para_o_service_isolar(self):
        async with _client(lambda request: httpx.Response(404)) as client:
            with pytest.raises(httpx.HTTPStatusError):
                await GreenhouseCollector().fetch_jobs(make_company(), client)

    @pytest.mark.parametrize(
        ("location", "title", "expected"),
        [
            ("Brazil (São Paulo - Hybrid)", "Dev", "híbrido"),
            ("Remoto, Brasil", "Dev", "remoto"),
            ("Curitiba or São Paulo | On-site", "Dev", "presencial"),
            ("São Paulo", "Dev", "desconhecido"),
        ],
    )
    def test_detecta_modalidade_pelo_local(self, location, title, expected):
        assert detect_modality(location, title) == expected


class TestInHire:
    @pytest.mark.anyio
    async def test_lista_com_header_de_tenant_e_monta_url_publica(self):
        seen = {}

        def handler(request: httpx.Request) -> httpx.Response:
            seen["tenant"] = request.headers.get("x-tenant")
            seen["url"] = str(request.url)
            return httpx.Response(200, json=INHIRE_LIST)

        company = make_company(source="inhire", slug="acme", name="Acme")
        async with _client(handler) as client:
            jobs = await InHireCollector().fetch_jobs(company, client)

        assert seen == {"tenant": "acme", "url": "https://api.inhire.app/job-posts/public/pages"}
        [job] = jobs  # a vaga "closed" fica de fora
        assert job.id == "inhire:abc-123"
        assert job.modality == "remoto"
        assert job.location_raw == "São Paulo, SP, BR"
        assert job.url == (
            "https://acme.inhire.app/vagas/abc-123/pessoa-desenvolvedora-back-end-python-jr"
        )
        assert job.description == "" and job.posted_at == ""

    @pytest.mark.anyio
    async def test_enrich_busca_descricao_e_data_no_detalhe(self):
        def handler(request: httpx.Request) -> httpx.Response:
            if request.url.path.endswith("/abc-123"):
                assert request.headers.get("x-tenant") == "acme"
                return httpx.Response(200, json=INHIRE_DETAIL)
            return httpx.Response(200, json=INHIRE_LIST)

        collector = InHireCollector()
        company = make_company(source="inhire", slug="acme")
        async with _client(handler) as client:
            [job] = await collector.fetch_jobs(company, client)
            full = await collector.enrich(job, client)

        assert full.description == "Vaga com Python & FastAPI."
        assert full.posted_at == "2026-12-11T14:24:56.403Z"
