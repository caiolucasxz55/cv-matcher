"""Currículo em inglês/espanhol — tradução humana pré-aprovada
(`base_resume_en.py`/`base_resume_es.py`), nunca gerada em runtime. Padrão
continua pt-br; o idioma é uma escolha explícita (`language=...`)."""

from __future__ import annotations

import pytest

from app.ai.heuristic_provider import HeuristicProvider
from app.job.models import JobInput
from app.pdf.renderer import render_resume_pdf
from app.pipeline import run_version_pipeline
from app.resume.adapt import reset_version_counter
from app.resume.base_resume import BASE_RESUME
from app.resume.base_resume_en import BASE_RESUME_EN
from app.resume.base_resume_es import BASE_RESUME_ES
from app.resume.skills_store import add_custom_skill, get_base_resume
from app.validation.factual_guard import run_factual_guard
from app.resume.evidence import build_evidence_index
from tests.fixtures import BACKEND_PYTHON_JOB
from tests.test_pdf import decode_content_streams

provider = HeuristicProvider()


@pytest.fixture(autouse=True)
def _reset_state():
    reset_version_counter()
    yield


class TestBaseResumesPorIdioma:
    def test_tres_idiomas_tem_os_mesmos_ids_estruturais(self):
        """Mesma identidade estrutural entre idiomas — so o texto muda —
        para que habilidades customizadas mesclem na categoria certa em
        qualquer um dos tres."""
        for other in (BASE_RESUME_EN, BASE_RESUME_ES):
            assert [c.id for c in other.experience] == [c.id for c in BASE_RESUME.experience]
            assert [c.id for c in other.skill_categories] == [
                c.id for c in BASE_RESUME.skill_categories
            ]
            assert [c.id for c in other.courses] == [c.id for c in BASE_RESUME.courses]

    def test_tres_idiomas_tem_os_mesmos_termos_canonicos_por_bullet(self):
        """Os `terms` (usados para matching) sao universais — so o texto ao
        redor muda de idioma."""
        base_bullets = BASE_RESUME.experience[0].bullets
        for other in (BASE_RESUME_EN, BASE_RESUME_ES):
            other_bullets = other.experience[0].bullets
            for original, translated in zip(base_bullets, other_bullets):
                assert original.id == translated.id
                assert original.terms == translated.terms
                assert original.text != translated.text  # de fato traduzido

    def test_locale_correto_em_cada_um(self):
        assert BASE_RESUME.locale == "pt-br"
        assert BASE_RESUME_EN.locale == "en"
        assert BASE_RESUME_ES.locale == "es"

    def test_get_base_resume_resolve_pelo_idioma_pedido(self):
        assert get_base_resume("pt-br").locale == "pt-br"
        assert get_base_resume("en").locale == "en"
        assert get_base_resume("es").locale == "es"
        assert get_base_resume() is get_base_resume("pt-br")  # padrao

    def test_habilidade_customizada_aparece_nos_tres_idiomas(self):
        add_custom_skill(category_id="skills-eng", term="Observabilidade")

        for locale in ("pt-br", "en", "es"):
            resume = get_base_resume(locale)
            eng = next(c for c in resume.skill_categories if c.id == "skills-eng")
            assert "Observabilidade" in eng.items


class TestGeracaoDeVersaoEmOutroIdioma:
    @pytest.mark.anyio
    async def test_curriculo_em_ingles_tem_locale_en_e_nada_em_portugues_nos_conectores(self):
        result = await run_version_pipeline(
            JobInput(description=BACKEND_PYTHON_JOB), provider=provider, language="en"
        )
        resume = result.balanced.adaptation.resume
        assert resume.locale == "en"
        # Conectores do resumo recomposto sao em ingles, nao em portugues.
        assert " e " not in resume.summary or " and " in resume.summary
        assert "Atuação com foco em" not in resume.summary
        assert "Experiência em" not in resume.summary

    @pytest.mark.anyio
    async def test_curriculo_em_espanhol_tem_locale_es(self):
        result = await run_version_pipeline(
            JobInput(description=BACKEND_PYTHON_JOB), provider=provider, language="es"
        )
        resume = result.balanced.adaptation.resume
        assert resume.locale == "es"
        assert "Atuação com foco em" not in resume.summary
        assert "Experiência em" not in resume.summary

    @pytest.mark.anyio
    async def test_padrao_continua_pt_br_sem_especificar_idioma(self):
        result = await run_version_pipeline(JobInput(description=BACKEND_PYTHON_JOB), provider=provider)
        assert result.balanced.adaptation.resume.locale == "pt-br"

    @pytest.mark.anyio
    async def test_curriculo_em_ingles_passa_na_checagem_factual_determinista(self):
        """O FactualGuard audita o adaptado contra o vocabulario do PROPRIO
        idioma — nao contra o vocabulario em portugues."""
        result = await run_version_pipeline(
            JobInput(description=BACKEND_PYTHON_JOB), provider=provider, language="en"
        )
        resume = result.balanced.adaptation.resume
        index = build_evidence_index(BASE_RESUME_EN)
        guard = run_factual_guard(resume, index)
        assert guard.ok, (guard.hallucinations, guard.unsupported_claims)

    @pytest.mark.anyio
    async def test_redacoes_de_arquetipo_nao_sao_oferecidas_fora_do_pt_br(self):
        """As redacoes escritas a mao em `archetypes.py` so existem em
        portugues — em outro idioma, cai no resumo recomposto
        dinamicamente (summary_template ja traduzido), nunca mistura
        idioma."""
        result = await run_version_pipeline(
            JobInput(description=BACKEND_PYTHON_JOB), provider=provider, language="en"
        )
        assert result.summary_options == ()


class TestPdfLocalizado:
    def test_titulos_de_secao_em_ingles(self):
        pdf = render_resume_pdf(BASE_RESUME_EN, "resume-caio.pdf")
        text = decode_content_streams(pdf.content)
        assert "PROFESSIONAL SUMMARY" in text
        assert "PROFESSIONAL EXPERIENCE" in text
        assert "RESUMO PROFISSIONAL" not in text

    def test_titulos_de_secao_em_espanhol(self):
        pdf = render_resume_pdf(BASE_RESUME_ES, "curriculum-caio.pdf")
        text = decode_content_streams(pdf.content)
        assert "RESUMEN PROFESIONAL" in text
        assert "EXPERIENCIA PROFESIONAL" in text

    def test_titulos_de_secao_em_portugues_continuam_default(self):
        pdf = render_resume_pdf(BASE_RESUME, "curriculo-caio.pdf")
        text = decode_content_streams(pdf.content)
        assert "RESUMO PROFISSIONAL" in text
