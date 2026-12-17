"""Filtro de local da aba "Vagas": remota precisa aceitar o Brasil;
presencial/híbrida precisa ser na cidade de São Paulo."""

from __future__ import annotations

import pytest

from app.jobs_feed.brazil import in_onsite_city, is_brazil_job
from tests.jobs_feed_helpers import make_company, make_job

BR_COMPANY = make_company(brazil_company=True)
FOREIGN_COMPANY = make_company(brazil_company=False)


@pytest.mark.parametrize(
    "location",
    [
        "São Paulo, SP, BR",
        "SÃO PAULO",
        "Sao Paulo / SP / Brazil",
        "Brazil (São Paulo - Hybrid)",
        "Brazil - São Paulo/SP",
        "Curitiba or São Paulo | Hybrid",
        "São Paulo ou Rio de Janeiro",
        "São Paulo e Rio de Janeiro",
        "Belo Horizonte, MG; São Paulo, SP",
        "Bogota / CUN / Colombia; Sao Paulo / SP / Brazil",
    ],
)
@pytest.mark.parametrize("modality", ["presencial", "híbrido", "desconhecido"])
def test_nao_remota_em_sao_paulo_fica(location: str, modality: str):
    job = make_job(location_raw=location, modality=modality)
    assert is_brazil_job(job, FOREIGN_COMPANY)


@pytest.mark.parametrize(
    "location",
    [
        "Campinas, São Paulo, Brasil",  # cidade Campinas, estado SP
        "Campinas, SP, BR",
        "Barueri, SP, BR",
        "Rio de Janeiro, RJ, BR",
        "Belo Horizonte, MG",
        "Brasil",
        "",
        "Lisbon",
    ],
)
def test_nao_remota_fora_da_cidade_de_sao_paulo_sai(location: str):
    job = make_job(location_raw=location, modality="híbrido")
    assert not is_brazil_job(job, BR_COMPANY)


@pytest.mark.parametrize(
    "location",
    ["Remote, Brazil", "Brasil", "Campinas, SP, BR", "Florianópolis", "Brazil (Remote)"],
)
def test_remota_que_cita_o_brasil_fica_em_qualquer_cidade(location: str):
    job = make_job(location_raw=location, modality="remoto")
    assert is_brazil_job(job, FOREIGN_COMPANY)


@pytest.mark.parametrize(
    "location",
    [
        "Remote - US",
        "Lisbon",
        "Mexico City",
        "London, UK",
        "Boston, MA",
        "Remote, Any, United States, AMER",
        "Europe - Remote",
    ],
)
def test_remota_explicitamente_estrangeira_sai(location: str):
    job = make_job(location_raw=location, modality="remoto")
    assert not is_brazil_job(job, BR_COMPANY)


def test_remota_sem_pais_fica_so_se_a_empresa_for_brasileira():
    job = make_job(location_raw="Remote", modality="remoto")
    assert is_brazil_job(job, BR_COMPANY)
    assert not is_brazil_job(job, FOREIGN_COMPANY)


def test_remota_latam_conta_como_brasil():
    job = make_job(location_raw="Remote - LATAM", modality="remoto")
    assert is_brazil_job(job, FOREIGN_COMPANY)


def test_cidade_e_a_primeira_parte_de_cada_opcao():
    assert in_onsite_city("Brazil- São Paulo")
    assert not in_onsite_city("Osasco, Sao Paulo, Brasil")


@pytest.mark.parametrize(
    "location", ["Worldwide", "Remote - Anywhere", "Global - Remote", "Home Based - Americas"]
)
def test_remota_aberta_a_qualquer_pais_aceita_o_brasil(location: str):
    job = make_job(location_raw=location, modality="remoto")
    assert is_brazil_job(job, FOREIGN_COMPANY)
