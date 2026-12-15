"""Descarta vagas exclusivas (ou afirmativas) para mulheres ou para pessoas
com deficiência (PcD): a busca é para quem não é público dessas vagas.

- Título: qualquer menção ao público ("Vaga Afirmativa para PcD",
  "[Exclusiva PcD]", "Women Applicants Only", "Mulheres em Tech").
- Descrição: só a frase que restringe ESTA vaga ("esta vaga é exclusiva para
  pessoas com deficiência", "vaga afirmativa para mulheres"). Frases comuns
  de diversidade ("todas as vagas são abertas a PcD", "temos vagas
  afirmativas") não contam.
"""

from __future__ import annotations

import re

from app.jobs_feed.models import NormalizedJob
from app.jobs_feed.textnorm import has_any, normalize

_TITLE_TERMS = (
    "pcd", "pcds", "pwd", "pessoa com deficiencia", "pessoas com deficiencia", "deficiencia",
    "disability", "disabilities", "mulher", "mulheres", "women", "woman", "female",
)

_AUDIENCE = (
    r"(pessoas?\s+com\s+deficiencia|profissionais\s+com\s+deficiencia|pcds?|pwd|"
    r"mulher(es)?|pessoas\s+que\s+se\s+identificam\s+como\s+mulher(es)?|"
    r"women|people\s+with\s+disabilit\w*)"
)
#: Singular de propósito: "vagas afirmativas para PcD" (plural) é frase
#: institucional, não restringe esta vaga.
_RESTRICTED = r"(exclusiv[ao]|afirmativ[ao]|destinad[ao]|direcionad[ao]|reservad[ao])"
_DESCRIPTION_PATTERNS = (
    # "vaga exclusiva para PcD", "esta vaga é afirmativa e exclusiva para
    # pessoas com deficiência", "banco de talentos destinado a profissionais
    # com deficiência", "• afirmativa para pessoas com deficiência"
    re.compile(
        r"(?<![a-z])" + _RESTRICTED + r"(\s+e\s+" + _RESTRICTED + r")?\s+"
        r"(somente\s+|apenas\s+|exclusivamente\s+)?(para|a|as|ao|aos)\s+" + _AUDIENCE
    ),
    # "(exclusiva pcds)", "afirmativa pcd"
    re.compile(r"(?<![a-z])" + _RESTRICTED + r"\s+pcds?(?![a-z])"),
    re.compile(r"(?<![a-z])(women|female)\s+(applicants|candidates)\s+only"),
    re.compile(r"(?<![a-z])exclusively\s+for\s+" + _AUDIENCE),
    re.compile(r"(?<![a-z])(diversity-focused|affirmative)\s+(job\s+)?(opening|position|vacancy|role)\s+for\s+" + _AUDIENCE),
    re.compile(r"(?<![a-z])affirmative\s+for\s+" + _AUDIENCE),
)


def is_exclusive_title(title: str) -> bool:
    return has_any(normalize(title), _TITLE_TERMS)


def is_exclusive_description(description: str) -> bool:
    text = " ".join(normalize(description).split())
    return any(pattern.search(text) for pattern in _DESCRIPTION_PATTERNS)


def is_exclusive_job(job: NormalizedJob) -> bool:
    return is_exclusive_title(job.title) or is_exclusive_description(job.description)
