"""Testes HTTP da aba de vagas internacionais (`/api/jobs-feed`)."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.jobs_feed import service
from app.jobs_feed.collectors.base import JobCollector
from app.jobs_feed.models import NormalizedJob
from app.main import app

client = TestClient(app)


def _job(**overrides) -> NormalizedJob:
    defaults = dict(
        id="fake:1",
        source="fake",
        source_job_id="1",
        title="Junior Python Developer",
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
    source = "fake"

    def __init__(self, jobs: list[NormalizedJob]) -> None:
        self._jobs = jobs

    async def fetch(self) -> list[NormalizedJob]:
        return self._jobs


@pytest.fixture(autouse=True)
def _fake_source(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(service, "COLLECTORS", (_FakeCollector([_job()]),))
    service._cache.listings = []
    service._cache.fetched_at = 0.0
    yield
    service._cache.listings = []
    service._cache.fetched_at = 0.0


def test_lista_vagas_classificadas_e_pontuadas():
    response = client.get("/api/jobs-feed")
    assert response.status_code == 200
    payload = response.json()

    assert len(payload["listings"]) == 1
    listing = payload["listings"][0]
    assert listing["job"]["title"] == "Junior Python Developer"
    assert listing["level"] == "junior_trainee"
    assert listing["score"] > 0
    assert listing["action"] is None


def test_registra_acao_e_reflete_na_proxima_listagem():
    response = client.post("/api/jobs-feed/fake:1/action", json={"action": "saved"})
    assert response.status_code == 200
    listing = response.json()["listings"][0]
    assert listing["action"] == "saved"

    second = client.get("/api/jobs-feed")
    assert second.json()["listings"][0]["action"] == "saved"


def test_acao_invalida_e_rejeitada():
    response = client.post("/api/jobs-feed/fake:1/action", json={"action": "invalida"})
    assert response.status_code == 422
