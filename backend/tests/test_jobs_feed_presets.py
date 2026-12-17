"""Buscas pré-definidas: config carregada de `config/presets.json` real e
aplicação sobre o título."""

from __future__ import annotations

from app.jobs_feed.config import get_preset, load_presets
from app.jobs_feed.presets import matches_preset
from tests.jobs_feed_helpers import make_job


def _matches(preset_id: str, title: str, *, modality: str = "híbrido", unleveled: bool = False):
    preset = get_preset(preset_id)
    assert preset is not None
    return matches_preset(
        make_job(title=title, modality=modality), preset, include_unleveled=unleveled
    )


def test_config_real_tem_os_8_presets_iniciais():
    labels = [preset.label for preset in load_presets()]
    assert labels == [
        "Dev Júnior",
        "Dev Backend Júnior",
        "Dev Frontend Júnior",
        "Dev Full Stack Júnior",
        "Dev Python Júnior",
        "Dev Júnior (só remoto)",
        "Estágio / Trainee em Tecnologia",
        "IA / Dados / Automação Júnior",
    ]


def test_defaults_sao_herdados_pelos_presets():
    preset = get_preset("dev-junior")
    assert "senior" in preset.exclude_any
    assert "junior" in preset.level_terms
    assert preset.remote_only is False


def test_casa_com_termo_de_nivel_sem_acento():
    assert _matches("dev-junior", "Desenvolvedor Júnior")
    assert _matches("dev-junior", "Software Engineer Jr.")
    assert _matches("dev-backend-junior", "Desenvolvedor .NET Júnior")


def test_exclui_senior_pleno_e_niveis_numericos():
    assert not _matches("dev-junior", "Desenvolvedor Sênior")
    assert not _matches("dev-junior", "Desenvolvedor Pleno")
    assert not _matches("dev-junior", "Pessoa Desenvolvedora PL/SR")
    assert not _matches("dev-junior", "Software Engineer II", unleveled=True)
    assert not _matches("dev-junior", "Tech Lead Júnior")


def test_pl_sql_nao_e_confundido_com_pleno():
    assert _matches("dev-junior", "Desenvolvedor PL/SQL Júnior")


def test_sem_nivel_no_titulo_so_entra_com_o_checkbox():
    assert not _matches("dev-junior", "Desenvolvedor Backend")
    assert _matches("dev-junior", "Desenvolvedor Backend", unleveled=True)


def test_checkbox_nao_trata_nivel_de_outro_preset_como_sem_nivel():
    # "Junior" e nivel, so que nao o nivel do preset de estagio.
    assert not _matches("estagio-trainee-dev", "Desenvolvedor Júnior", unleveled=True)
    assert _matches("estagio-trainee-dev", "Estágio em Desenvolvimento")


def test_remote_only_exige_modalidade_remota():
    assert _matches("dev-junior-remoto", "Desenvolvedor Júnior", modality="remoto")
    assert not _matches("dev-junior-remoto", "Desenvolvedor Júnior", modality="híbrido")


def test_termo_inteiro_nao_casa_pedaco_de_palavra():
    # "ai" nao pode casar dentro de "Mainframe"; "ia" nao casa em "Social".
    assert not _matches("ia-automacao-junior", "Analista Mainframe Júnior")
    assert _matches("ia-automacao-junior", "Engenheiro de IA Júnior")
    assert _matches("ia-automacao-junior", "Analista de Automação Júnior")


def test_titulos_reais_de_dev_junior_que_nao_dizem_desenvolvedor():
    assert _matches("dev-junior", "Analista de Sistemas Jr.")
    assert _matches("dev-junior", "Analista de Desenvolvimento Jr")
    assert _matches("dev-junior", "Estágio Short Job | Automation - Development")
    assert _matches("dev-junior", "iOS Engineer Júnior")


def test_desenvolvimento_de_negocio_nao_e_dev():
    assert not _matches("dev-junior", "Pessoa SDR - Sales Development Representative Jr")
    assert not _matches("dev-junior", "BDR Business Development Representative", unleveled=True)
    assert not _matches("dev-junior", "Analista de Market Development Jr")


def test_nivel_i_em_romano_so_quando_fecha_o_cargo():
    assert _matches("dev-junior", "ANALISTA DESENVOLVEDOR I")
    assert _matches("ia-automacao-junior", "DATA ANALYST I | BIZOPS CREDIT SOLUTIONS")
    # "I" no meio do titulo e separador, nao nivel.
    assert not _matches("dev-junior", "Software Engineer (foco em back-end) I Híbrido")


def test_associate_e_nivel_de_entrada_e_specialist_nao():
    assert _matches("ia-automacao-junior", "Associate Data Engineer")
    assert not _matches("dev-junior", "SOFTWARE DEVELOPER SPECIALIST I")


def test_junior_ou_pleno_conta_como_junior():
    assert _matches("dev-junior", "Engenheiro(a) de Software Junior/Pleno")
    assert _matches("dev-junior", "Desenvolvedor Jr/Pl")
    assert _matches("dev-junior", "Desenvolvedor Júnior ou Pleno")
    assert not _matches("dev-junior", "Desenvolvedor Pleno/Sênior")


def test_vagas_de_venda_e_ensino_com_palavra_de_dev_saem():
    assert not _matches("dev-junior", "Executivo de Desenvolvimento de Canais", unleveled=True)
    assert not _matches("dev-junior", "Desenvolvedor de Mercado", unleveled=True)
    assert not _matches("dev-junior", "Tutor(a) de Avaliação - Engenharia de Software", unleveled=True)
    assert not _matches("dev-junior", "Business Developer (FX Sales Associate)")


def test_graduate_e_nivel_de_entrada():
    assert _matches("dev-junior", "Graduate Software Engineer")
