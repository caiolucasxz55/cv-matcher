"""Orquestração do feed: dedup + filtro de relevância + classificação +
score + cache + ações persistidas — com os coletores trocados por fakes
(sem rede real)."""

from __future__ import annotations

import pytest

from app.jobs_feed import service
from app.jobs_feed.collectors.base import JobCollector
from app.jobs_feed.models import NormalizedJob


def _job(**overrides) -> NormalizedJob:
    defaults = dict(
        id="fake:1",
        source="fake",
        source_job_id="1",
        title="Junior Backend Developer",
        company="Acme Inc",
        location_raw="Worldwide",
        country="",
        url="https://example.com/1",
        posted_at="2026-10-01T00:00:00",
        description="Python, FastAPI and REST APIs.",
        remote=True,
    )
    defaults.update(overrides)
    return NormalizedJob(**defaults)


class _FakeCollector(JobCollector):
    def __init__(self, source: str, jobs: list[NormalizedJob]) -> None:
        self.source = source
        self._jobs = jobs

    async def fetch(self) -> list[NormalizedJob]:
        return self._jobs


@pytest.fixture(autouse=True)
def _reset_cache():
    service._cache.listings = []
    service._cache.fetched_at = 0.0
    yield
    service._cache.listings = []
    service._cache.fetched_at = 0.0


@pytest.mark.anyio
async def test_classifica_pontua_e_ordena_por_score(monkeypatch: pytest.MonkeyPatch):
    jobs = [
        _job(id="fake:1", title="Account Manager", description="No tech requirements here."),
        _job(id="fake:2", title="Junior Python Developer", description="Python and FastAPI."),
    ]
    monkeypatch.setattr(service, "COLLECTORS", (_FakeCollector("fake", jobs),))

    listings = await service.get_listings(force_refresh=True)

    # "Account Manager" nao tem termo reconhecido -> filtrado por _is_tech_job.
    assert [item.job.id for item in listings] == ["fake:2"]
    assert listings[0].level == "junior_trainee"
    assert listings[0].score > 0


@pytest.mark.anyio
async def test_cache_evita_nova_busca_dentro_do_ttl(monkeypatch: pytest.MonkeyPatch):
    calls = {"count": 0}

    class _CountingCollector(JobCollector):
        source = "fake"

        async def fetch(self) -> list[NormalizedJob]:
            calls["count"] += 1
            return [_job()]

    monkeypatch.setattr(service, "COLLECTORS", (_CountingCollector(),))

    await service.get_listings()
    await service.get_listings()
    assert calls["count"] == 1

    await service.get_listings(force_refresh=True)
    assert calls["count"] == 2


@pytest.mark.anyio
async def test_uma_fonte_falhando_nao_derruba_as_outras(monkeypatch: pytest.MonkeyPatch):
    class _BrokenCollector(JobCollector):
        source = "broken"

        async def fetch(self) -> list[NormalizedJob]:
            raise RuntimeError("fonte fora do ar")

    good_job = _job(id="fake:ok", description="Python and Docker.")
    monkeypatch.setattr(
        service,
        "COLLECTORS",
        (_BrokenCollector(), _FakeCollector("fake", [good_job])),
    )

    listings = await service.get_listings(force_refresh=True)
    assert [item.job.id for item in listings] == ["fake:ok"]


@pytest.mark.anyio
async def test_acao_registrada_persiste_e_reflete_no_cache(monkeypatch: pytest.MonkeyPatch):
    job = _job(id="fake:save-me", description="Python and Docker.")
    monkeypatch.setattr(service, "COLLECTORS", (_FakeCollector("fake", [job]),))

    await service.get_listings(force_refresh=True)
    service.record_action(job_id="fake:save-me", action="saved")

    listings = await service.get_listings()
    assert listings[0].action == "saved"


@pytest.mark.anyio
async def test_vaga_so_fica_marcada_como_nova_na_primeira_vez(monkeypatch: pytest.MonkeyPatch):
    job = _job(id="fake:new", description="Python and Docker.")
    monkeypatch.setattr(service, "COLLECTORS", (_FakeCollector("fake", [job]),))

    first = await service.get_listings(force_refresh=True)
    assert first[0].is_new is True

    second = await service.get_listings(force_refresh=True)
    assert second[0].is_new is False
