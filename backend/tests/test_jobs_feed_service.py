"""Orquestração da aba "Vagas": filtro Brasil -> preset, dedupe, detalhe só
das vagas filtradas, cache por empresa, falha isolada e ordenação — com
coletores falsos (sem rede real)."""

from __future__ import annotations

import json

import httpx
import pytest

from app.jobs_feed import service
from app.jobs_feed.collectors.base import JobCollector
from app.jobs_feed.config import get_preset
from app.jobs_feed.models import Company, NormalizedJob
from tests.jobs_feed_helpers import make_job


class _FakeCollector(JobCollector):
    def __init__(self, source: str, jobs_by_slug: dict[str, list[NormalizedJob]]) -> None:
        self.source = source
        self.jobs_by_slug = jobs_by_slug
        self.fetch_calls: list[str] = []
        self.enrich_calls: list[str] = []

    async def fetch_jobs(self, company: Company, client: httpx.AsyncClient) -> list[NormalizedJob]:
        self.fetch_calls.append(company.slug)
        if company.slug == "quebrada":
            raise httpx.ConnectError("fora do ar")
        return self.jobs_by_slug.get(company.slug, [])

    async def enrich(self, job: NormalizedJob, client: httpx.AsyncClient) -> NormalizedJob:
        self.enrich_calls.append(job.id)
        return job.model_copy(
            update={"description": "Python e FastAPI.", "posted_at": "2026-12-12T00:00:00Z"}
        )


COMPANIES = [
    {"source": "greenhouse", "slug": "acme", "name": "Acme", "brazil_company": False},
    {"source": "inhire", "slug": "brasilco", "name": "BrasilCo", "brazil_company": True},
    {"source": "inhire", "slug": "quebrada", "name": "Quebrada", "brazil_company": True},
]


@pytest.fixture
def fakes(tmp_path, monkeypatch: pytest.MonkeyPatch):
    path = tmp_path / "companies.json"
    path.write_text(json.dumps(COMPANIES), encoding="utf-8")
    monkeypatch.setenv("JOBS_COMPANIES_PATH", str(path))

    greenhouse = _FakeCollector(
        "greenhouse",
        {
            "acme": [
                make_job(id="greenhouse:1", title="Desenvolvedor Júnior", url="https://g/1",
                         location_raw="Remote, Brazil", modality="remoto",
                         posted_at="2026-12-01T00:00:00-03:00"),
                make_job(id="greenhouse:2", title="Desenvolvedor Júnior", url="https://g/2",
                         location_raw="Remote - US", modality="remoto"),
                make_job(id="greenhouse:3", title="Desenvolvedor Sênior", url="https://g/3",
                         location_raw="Remote, Brazil", modality="remoto"),
                # Remota sem pais, empresa NAO brasileira: sai.
                make_job(id="greenhouse:4", title="Desenvolvedor Júnior", url="https://g/4",
                         location_raw="Remote", modality="remoto"),
            ]
        },
    )
    inhire = _FakeCollector(
        "inhire",
        {
            "brasilco": [
                make_job(id="inhire:a", source="inhire", company_slug="brasilco",
                         title="Pessoa Desenvolvedora Jr", url="https://i/a",
                         location_raw="Remoto", modality="remoto", posted_at="",
                         description=""),
                make_job(id="inhire:b", source="inhire", company_slug="brasilco",
                         title="Analista Financeiro Júnior", url="https://i/b",
                         location_raw="São Paulo, SP, BR", modality="presencial",
                         posted_at="", description=""),
                # Mesma URL da vaga "a": deduplicada.
                make_job(id="inhire:a2", source="inhire", company_slug="brasilco",
                         title="Pessoa Desenvolvedora Jr", url="https://i/a",
                         location_raw="Remoto", modality="remoto", posted_at="",
                         description=""),
            ]
        },
    )
    monkeypatch.setattr(service, "COLLECTORS", {"greenhouse": greenhouse, "inhire": inhire})
    return greenhouse, inhire


@pytest.mark.anyio
async def test_dev_junior_remoto_traz_so_brasil_das_duas_fontes(fakes):
    listings, summary = await service.search(get_preset("dev-junior-remoto"))

    assert [item.job.id for item in listings] == ["inhire:a", "greenhouse:1"]
    assert summary.total == 2
    assert summary.by_source == {"greenhouse": 1, "inhire": 1}
    assert summary.companies_total == 3
    assert summary.failed_companies == ("Quebrada",)


@pytest.mark.anyio
async def test_detalhe_so_e_buscado_para_vagas_que_passaram_nos_filtros(fakes):
    _, inhire = fakes
    listings, _ = await service.search(get_preset("dev-junior"))

    assert inhire.enrich_calls == ["inhire:a"]  # nao a vaga financeira, nem a duplicada
    detailed = next(item for item in listings if item.job.id == "inhire:a")
    assert detailed.job.description == "Python e FastAPI."
    assert detailed.score > 0


@pytest.mark.anyio
async def test_mais_recentes_primeiro_comparando_fusos(fakes):
    listings, _ = await service.search(get_preset("dev-junior"))
    # 2026-12-12Z (InHire) vem antes de 2026-12-01-03:00 (Greenhouse).
    assert [item.job.id for item in listings] == ["inhire:a", "greenhouse:1"]


@pytest.mark.anyio
async def test_segunda_busca_usa_cache_e_atualizar_ignora(fakes):
    greenhouse, inhire = fakes
    await service.search(get_preset("dev-junior"))
    await service.search(get_preset("dev-backend-junior"))
    assert greenhouse.fetch_calls == ["acme"]
    assert inhire.enrich_calls == ["inhire:a"]

    await service.search(get_preset("dev-junior"), refresh=True)
    assert greenhouse.fetch_calls == ["acme", "acme"]
    assert inhire.enrich_calls == ["inhire:a", "inhire:a"]


@pytest.mark.anyio
async def test_empresa_que_falhou_e_tentada_de_novo_na_proxima_busca(fakes):
    _, inhire = fakes
    await service.search(get_preset("dev-junior"))
    await service.search(get_preset("dev-junior"))
    assert inhire.fetch_calls.count("quebrada") == 2


@pytest.mark.anyio
async def test_acao_registrada_aparece_na_busca_seguinte(fakes):
    service.record_action(job_id="greenhouse:1", action="saved")
    listings, _ = await service.search(get_preset("dev-junior"))
    saved = next(item for item in listings if item.job.id == "greenhouse:1")
    assert saved.action == "saved"


@pytest.mark.anyio
async def test_vaga_so_fica_marcada_como_nova_na_primeira_vez(fakes):
    first, _ = await service.search(get_preset("dev-junior"))
    assert all(item.is_new for item in first)
    second, _ = await service.search(get_preset("dev-junior"))
    assert not any(item.is_new for item in second)


@pytest.mark.anyio
async def test_fora_de_sao_paulo_e_exclusivas_ficam_de_fora(tmp_path, monkeypatch):
    path = tmp_path / "companies.json"
    path.write_text(json.dumps([COMPANIES[1]]), encoding="utf-8")
    monkeypatch.setenv("JOBS_COMPANIES_PATH", str(path))

    def job(job_id: str, **overrides) -> NormalizedJob:
        base = dict(id=job_id, source="inhire", company_slug="brasilco",
                    title="Desenvolvedor Júnior", url=f"https://i/{job_id}",
                    modality="híbrido", location_raw="São Paulo, SP, BR", description="")
        base.update(overrides)
        return make_job(**base)

    inhire = _FakeCollector("inhire", {"brasilco": [
        job("sp"),
        job("campinas", location_raw="Campinas, SP, BR"),
        job("remota-curitiba", location_raw="Curitiba, PR, BR", modality="remoto"),
        job("pcd-titulo", title="Desenvolvedor Júnior | Vaga Afirmativa PcD"),
        job("pcd-descricao"),
    ]})

    async def enrich(item: NormalizedJob, client: httpx.AsyncClient) -> NormalizedJob:
        inhire.enrich_calls.append(item.id)
        text = "Esta vaga é exclusiva para pessoas com deficiência." if item.id == "pcd-descricao" else "Python."
        return item.model_copy(update={"description": text})

    inhire.enrich = enrich
    monkeypatch.setattr(service, "COLLECTORS", {"greenhouse": _FakeCollector("greenhouse", {}), "inhire": inhire})

    listings, _ = await service.search(get_preset("dev-junior"))

    assert sorted(item.job.id for item in listings) == ["remota-curitiba", "sp"]
    # O titulo PcD sai antes de buscar o detalhe; a descricao so depois.
    assert "pcd-titulo" not in inhire.enrich_calls


@pytest.mark.anyio
async def test_ordem_por_score_e_score_minimo(fakes, monkeypatch):
    from app.jobs_feed import match as match_module

    scores = {"Desenvolvedor Júnior": 40, "Pessoa Desenvolvedora Jr": 90}

    def fake_score(*, title, company, description, index):
        report = match_module.score_job(title=title, company=company, description=description, index=index)
        return report.model_copy(update={"job_match_score": scores.get(title, 0)})

    monkeypatch.setattr(service, "score_job", fake_score)

    listings, _ = await service.search(get_preset("dev-junior"), order="score")
    assert [item.score for item in listings] == [90, 40]

    listings, summary = await service.search(get_preset("dev-junior"), min_score=50)
    assert [item.job.id for item in listings] == ["inhire:a"]
    assert summary.total == 1


@pytest.mark.anyio
async def test_candidatada_antiga_sem_ficha_e_completada_pelas_fontes(fakes):
    from app.jobs_feed import actions_store

    actions_store.set_action(job_id="greenhouse:1", action="applied", created_at="2026-12-14T00:00:00Z")
    actions_store.set_action(job_id="sumiu:9", action="applied", created_at="2026-12-13T00:00:00Z")

    applied = await service.applied_jobs()

    assert [item["job_id"] for item in applied] == ["greenhouse:1", "sumiu:9"]
    assert applied[0]["url"] == "https://g/1"
    assert "description" not in applied[0]
    assert "url" not in applied[1]  # vaga que saiu das fontes: so o id
