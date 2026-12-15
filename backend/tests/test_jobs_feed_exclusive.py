"""Vagas exclusivas/afirmativas para mulheres ou PcD saem da busca."""

from __future__ import annotations

import pytest

from app.jobs_feed.exclusive import (
    is_exclusive_description,
    is_exclusive_job,
    is_exclusive_title,
)
from tests.jobs_feed_helpers import make_job


@pytest.mark.parametrize(
    "title",
    [
        "Backend Developer (Java/Node.js) | Vaga Afirmativa para Pessoas com Deficiência (PcD)",
        "[Exclusiva PcD] Consultor(a) Comercial Interno",
        "Engenheiro(a) de Software - Júnior | Vaga exclusiva para Pessoa com Deficiência",
        "Desenvolvedor(a) .NET (Afirmativa para Mulheres) | Banco de Talentos",
        "Staff Data Engineer (Women Applicants Only)",
        "Software Engineer - All Levels (Affirmative for PwD)",
        "Talent Pool - Exclusively for People with Disabilities",
        "Banco de Talentos - Mulheres em Tech",
    ],
)
def test_titulo_com_publico_exclusivo(title: str):
    assert is_exclusive_title(title)


@pytest.mark.parametrize(
    "title",
    [
        "Desenvolvedor Júnior",
        "Banco de Talentos - Exclusivo para .NET",  # exclusivo de tecnologia, nao de publico
        "Analista de Pessoas Sênior (Clima e Diversidade)",
    ],
)
def test_titulo_comum_nao_e_exclusivo(title: str):
    assert not is_exclusive_title(title)


@pytest.mark.parametrize(
    "description",
    [
        "Sobre a vaga: esta vaga é afirmativa e exclusiva para pessoas com deficiência (PcD).",
        "Por que essa vaga é afirmativa para pessoas com deficiência?",
        "Banco de talentos destinado a profissionais com deficiência.",
        "Modelo de trabalho: presencial • Afirmativa para Pessoas com Deficiência",
        "Aracaju/SE (Exclusiva PCDs)",
        "Vaga exclusiva para mulheres.",
        "Why is this a diversity-focused position for women?",
    ],
)
def test_descricao_que_restringe_esta_vaga(description: str):
    assert is_exclusive_description(description)


@pytest.mark.parametrize(
    "description",
    [
        "Todas as nossas vagas são abertas a pessoas com deficiência.",
        "Temos um programa de vagas afirmativas para pessoas com deficiência.",
        "Oportunidades para todos, independentemente de raça, gênero ou deficiência.",
        "Plano de saúde (exceto para profissionais com deficiência, sem coparticipação).",
    ],
)
def test_frase_institucional_de_diversidade_nao_conta(description: str):
    assert not is_exclusive_description(description)


def test_vaga_olha_titulo_e_descricao():
    assert is_exclusive_job(make_job(title="Dev Júnior", description="Vaga exclusiva para PcD."))
    assert not is_exclusive_job(make_job(title="Dev Júnior", description="Python e FastAPI."))
