"""Regras determinísticas de nível, elegibilidade e idioma (regra 2: nunca
assumir — toda ambiguidade cai como "outro"/"indefinida", nunca é tratada
como positiva por padrão)."""

from __future__ import annotations

from app.jobs_feed.rules import classify_eligibility, classify_level, detect_extra_language


class TestClassifyLevel:
    def test_titulo_junior_em_ingles(self):
        assert classify_level("Junior Backend Developer", "") == "junior_trainee"

    def test_titulo_jr_abreviado(self):
        assert classify_level("Software Engineer, Jr.", "") == "junior_trainee"

    def test_titulo_trainee_em_portugues(self):
        assert classify_level("Programa Trainee Tech 2027", "") == "junior_trainee"

    def test_titulo_estagio(self):
        assert classify_level("Estágio em Desenvolvimento", "") == "junior_trainee"

    def test_titulo_entry_level(self):
        assert classify_level("Entry Level Software Engineer", "") == "junior_trainee"

    def test_titulo_sem_nenhum_sinal_fica_de_fora(self):
        """Regra 2 — nunca assume: sem sinal explícito, não é júnior."""
        assert classify_level("Software Engineer", "") == "outro"

    def test_titulo_senior_e_excluido_mesmo_com_sinal_junior(self):
        assert classify_level("Senior Associate Junior Mentor Program Lead", "") == "outro"

    def test_titulo_manager_e_excluido(self):
        assert classify_level("Engineering Manager", "") == "outro"

    def test_exige_mais_de_2_anos_derruba_para_outro(self):
        description = "Requires 5+ years of experience with Python."
        assert classify_level("Junior Python Developer", description) == "outro"

    def test_exige_ate_2_anos_mantem_junior(self):
        description = "1-2 years of experience is a plus."
        assert classify_level("Junior Python Developer", description) == "junior_trainee"


class TestClassifyEligibility:
    def test_remoto_worldwide(self):
        result = classify_eligibility(location_raw="Worldwide", description="", remote=True)
        assert result == "remoto_global"

    def test_remoto_latam(self):
        result = classify_eligibility(
            location_raw="Brazil, Mexico, Argentina", description="", remote=True
        )
        assert result == "remoto_latam_br"

    def test_remoto_restrito_pais_especifico_sem_abertura(self):
        result = classify_eligibility(location_raw="Germany", description="", remote=True)
        assert result == "remoto_restrito"

    def test_remoto_restrito_frase_explicita(self):
        result = classify_eligibility(
            location_raw="", description="This role is US only.", remote=True
        )
        assert result == "remoto_restrito"

    def test_remoto_sem_localizacao_e_sem_sinal_fica_indefinida(self):
        result = classify_eligibility(location_raw="", description="Great team culture!", remote=True)
        assert result == "indefinida"

    def test_presencial_com_patrocinio_de_visto(self):
        result = classify_eligibility(
            location_raw="Berlin, Germany",
            description="We offer visa sponsorship for international candidates.",
            remote=False,
        )
        assert result == "presencial_com_visto"

    def test_presencial_sem_visto_exige_autorizacao_local(self):
        result = classify_eligibility(
            location_raw="San Francisco, CA",
            description="Must be authorized to work in the US.",
            remote=False,
        )
        assert result == "presencial_sem_visto"

    def test_presencial_sem_sinal_fica_indefinida(self):
        result = classify_eligibility(location_raw="London, UK", description="", remote=False)
        assert result == "indefinida"


class TestDetectExtraLanguage:
    def test_detecta_idioma_fluente_fora_do_padrao(self):
        assert detect_extra_language("Must be fluent in German.") == "German"

    def test_portugues_ingles_espanhol_nao_contam_como_extra(self):
        assert detect_extra_language("Fluent in English and Portuguese required.") is None

    def test_sem_mencao_de_idioma(self):
        assert detect_extra_language("Experience with Python and FastAPI.") is None
