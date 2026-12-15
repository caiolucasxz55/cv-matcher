"""Testes HTTP da aba "Vagas" (`/api/jobs-feed`)."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.jobs_feed import service
from app.jobs_feed.models import JobListing, SearchSummary
from app.main import app
from tests.jobs_feed_helpers import make_job

client = TestClient(app)


@pytest.fixture(autouse=True)
def _fake_search(monkeypatch: pytest.MonkeyPatch):
    calls = []

    async def fake_search(preset, *, include_unleveled=False, refresh=False, **extra):
        calls.append((preset.id, include_unleveled, refresh, *extra.values()))
        listing = JobListing(
            job=make_job(), score=80, covered=("Python",), missing=(), action=None, is_new=True
        )
        summary = SearchSummary(
            total=1, by_source={"greenhouse": 1, "inhire": 0}, companies_total=2,
            failed_companies=("Quebrada",),
        )
        return [listing], summary

    monkeypatch.setattr(service, "search", fake_search)
    return calls


def test_lista_os_presets_da_config():
    response = client.get("/api/jobs-feed/presets")
    assert response.status_code == 200
    presets = response.json()
    assert presets[0] == {"id": "dev-junior", "label": "Dev Júnior", "remote_only": False}
    assert any(item["remote_only"] for item in presets)


def test_busca_repassa_parametros_e_devolve_resumo(_fake_search):
    response = client.get(
        "/api/jobs-feed",
        params={"preset": "dev-junior-remoto", "include_unleveled": "true", "refresh": "true"},
    )
    assert response.status_code == 200
    assert _fake_search == [("dev-junior-remoto", True, True)]

    payload = response.json()
    assert payload["summary"] == {
        "total": 1,
        "by_source": {"greenhouse": 1, "inhire": 0},
        "companies_total": 2,
        "failed_companies": ["Quebrada"],
    }
    job = payload["listings"][0]["job"]
    assert job["modality"] == "híbrido"
    assert "company_slug" not in job and "source_job_id" not in job


def test_preset_inexistente_da_404():
    assert client.get("/api/jobs-feed", params={"preset": "nao-existe"}).status_code == 404


def test_registra_acao():
    response = client.post("/api/jobs-feed/greenhouse:1/action", json={"action": "saved"})
    assert response.status_code == 200
    assert response.json() == {"job_id": "greenhouse:1", "action": "saved"}


def test_melhores_matches_usa_busca_invisivel_ordenada_por_score(_fake_search):
    response = client.get("/api/jobs-feed/best")
    assert response.status_code == 200
    # preset sintetico, aceita titulo sem nivel, corta pelo score minimo da config
    assert _fake_search == [("melhores-matches", True, False, 60, "score")]


def test_candidatada_guarda_ficha_sem_descricao_e_aparece_na_lista():
    response = client.post(
        "/api/jobs-feed/inhire:abc/action",
        json={
            "action": "applied",
            "job": {"title": "Dev Júnior", "company": "Acme", "url": "https://acme.inhire.app/vagas/abc",
                    "location_raw": "São Paulo, SP, BR", "source": "inhire", "modality": "híbrido"},
        },
    )
    assert response.status_code == 200

    applied = client.get("/api/jobs-feed/applied").json()
    assert [item["job_id"] for item in applied] == ["inhire:abc"]
    assert applied[0]["title"] == "Dev Júnior"
    assert applied[0]["url"] == "https://acme.inhire.app/vagas/abc"
    assert "description" not in applied[0]


def test_ficha_ignora_campos_fora_da_lista():
    from app.jobs_feed import actions_store

    actions_store.set_action(
        job_id="x", action="applied", created_at="2026-12-14T00:00:00Z",
        snapshot={"title": "Dev", "description": "texto longo da vaga"},
    )
    assert actions_store.get_entries("applied")[0][1]["job"] == {"title": "Dev"}
