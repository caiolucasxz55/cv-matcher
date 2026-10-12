"""Classificação determinística de nível, elegibilidade e idioma de uma vaga
externa — por palavra-chave, mesma filosofia da taxonomia de tecnologias do
resto do CV Matcher (`app.job.taxonomy`): regras resolvem a maioria dos
casos, sem inventar julgamento no lugar da pessoa.

O doc original previa um LLM barato para os casos ambíguos (que as regras
abaixo deixam como "outro"/"indefinida"). Fica para uma próxima iteração —
esta primeira fatia é só as 2 fontes + regras determinísticas.
"""

from __future__ import annotations

import re

from app.jobs_feed.models import EligibilityCategory, JobLevel

_JUNIOR_TITLE = re.compile(
    r"\b(junior|j[uú]nior|jr\.?|entry[- ]level|graduate|new grad|trainee|"
    r"est[aá]gio|intern(ship)?)\b",
    re.IGNORECASE,
)
_SENIOR_TITLE = re.compile(
    r"\b(senior|s[eê]nior|sr\.?|lead|staff|principal|head of|director|"
    r"diretor|gerente|manager)\b",
    re.IGNORECASE,
)
#: "3+ years", "5 years of experience", "2+ anos de experiência".
_YEARS_REQUIRED = re.compile(
    r"(\d+)\s*\+?\s*(?:years?|anos?)\s+(?:of\s+)?(?:experien|de experi[eê]nc)",
    re.IGNORECASE,
)
MAX_JUNIOR_YEARS = 2


def classify_level(title: str, description: str) -> JobLevel:
    """"Júnior/trainee" exige um sinal explícito no título — nunca inferido
    só pela ausência de sinal sênior (regra 2 do CV Matcher: nunca assumir)."""
    if _SENIOR_TITLE.search(title):
        return "outro"
    if not _JUNIOR_TITLE.search(title):
        return "outro"

    years_match = _YEARS_REQUIRED.search(description)
    if years_match and int(years_match.group(1)) > MAX_JUNIOR_YEARS:
        return "outro"
    return "junior_trainee"


_GLOBAL_REMOTE = re.compile(
    r"\b(worldwide|anywhere|remote[- ]first|fully remote|global|"
    r"qualquer pa[ií]s|qualquer lugar)\b",
    re.IGNORECASE,
)
_LATAM_BR = re.compile(
    r"\b(latam|latin america|am[eé]rica latina|brazil|brasil|"
    r"south america|am[eé]rica do sul)\b",
    re.IGNORECASE,
)
_VISA_SPONSORSHIP = re.compile(
    r"\b(visa sponsorship|sponsors? visa|sponsor.{0,15}visa|relocation (?:assistance|package)|"
    r"work permit assistance|patroc[ií]nio de visto|aux[ií]lio.{0,10}realoca)\b",
    re.IGNORECASE,
)
#: "US only", "must be located in the UK", "must be authorized to work in the US".
_RESTRICTED_LOCATION = re.compile(
    r"\b(us only|usa only|u\.s\. only|eu only|uk only|"
    r"must (?:be|currently be) (?:located|based|residing) in|"
    r"must be authorized to work in|must have (?:the )?right to work in|"
    r"somente (?:para |)(?:residentes|candidatos) (?:do|no) brasil)\b",
    re.IGNORECASE,
)


def classify_eligibility(
    *, location_raw: str, description: str, remote: bool
) -> EligibilityCategory:
    """Elegibilidade por candidatos fora do país da vaga — regra 2: nunca
    assume, classifica como "indefinida" quando não há sinal claro."""
    haystack = f"{location_raw}\n{description}"

    if remote:
        if _GLOBAL_REMOTE.search(location_raw) or (
            not location_raw.strip() and _GLOBAL_REMOTE.search(description)
        ):
            return "remoto_global"
        if _LATAM_BR.search(haystack):
            return "remoto_latam_br"
        if _RESTRICTED_LOCATION.search(haystack):
            return "remoto_restrito"
        if location_raw.strip() and not _VISA_SPONSORSHIP.search(haystack):
            # Remoto com país(es) específico(s) nomeado(s), sem sinal de
            # abertura global nem de patrocínio — trata como restrito por
            # padrão em vez de assumir que aceita qualquer candidato.
            return "remoto_restrito"
        return "indefinida"

    if _VISA_SPONSORSHIP.search(haystack):
        return "presencial_com_visto"
    if _RESTRICTED_LOCATION.search(haystack):
        return "presencial_sem_visto"
    return "indefinida"


_SUPPORTED_LANGUAGES = {
    "english",
    "inglês",
    "ingles",
    "spanish",
    "español",
    "espanhol",
    "portuguese",
    "português",
    "portugues",
}
_EXTRA_LANGUAGE = re.compile(
    r"\b(?:fluent|native|proficient|fluente|nativo)\s+(?:in\s+|em\s+)?"
    r"(german|alem[aã]o|french|franc[eê]s|italian|italiano|dutch|holand[eê]s|"
    r"mandarin|chinese|chin[eê]s|japanese|japon[eê]s|korean|coreano)\b",
    re.IGNORECASE,
)


def detect_extra_language(description: str) -> str | None:
    """Idioma exigido além de inglês/espanhol/português, se houver."""
    match = _EXTRA_LANGUAGE.search(description)
    if not match:
        return None
    return match.group(1).title()
