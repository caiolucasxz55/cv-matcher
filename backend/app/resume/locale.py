"""Strings localizadas usadas para COMPOR o currículo (conectores do resumo
recomposto, títulos de seção do PDF/preview) — texto do autor, escrito à
mão, nunca gerado em tempo de execução. Mesmo status de `summary_template`
e `archetypes.py`: só muda qual conjunto fixo é escolhido, conforme
`Resume.locale` (`CvLocale`)."""

from __future__ import annotations

from dataclasses import dataclass

from app.resume.models import CvLocale


@dataclass(frozen=True)
class SummaryConnectors:
    #: Junta uma lista de itens: "Python, FastAPI e Docker" / "... and Docker".
    and_word: str
    #: Abre a frase de capacidades: "{connector} {capabilities}."
    experience_in: str
    #: Abre a frase de foco: "{connector} {focus}."
    focused_on: str


SUMMARY_CONNECTORS: dict[CvLocale, SummaryConnectors] = {
    "pt-br": SummaryConnectors(
        and_word=" e ", experience_in="Experiência em", focused_on="Atuação com foco em"
    ),
    "en": SummaryConnectors(
        and_word=" and ", experience_in="Experience with", focused_on="Focused on"
    ),
    "es": SummaryConnectors(
        and_word=" y ", experience_in="Experiencia en", focused_on="Enfoque en"
    ),
}


@dataclass(frozen=True)
class SectionTitles:
    summary: str
    experience: str
    education: str
    skills: str
    projects: str
    courses: str
    languages: str


SECTION_TITLES: dict[CvLocale, SectionTitles] = {
    "pt-br": SectionTitles(
        summary="Resumo profissional",
        experience="Experiência profissional",
        education="Formação",
        skills="Habilidades técnicas",
        projects="Projetos",
        courses="Cursos",
        languages="Idiomas",
    ),
    "en": SectionTitles(
        summary="Professional Summary",
        experience="Professional Experience",
        education="Education",
        skills="Technical Skills",
        projects="Projects",
        courses="Courses",
        languages="Languages",
    ),
    "es": SectionTitles(
        summary="Resumen profesional",
        experience="Experiencia profesional",
        education="Formación académica",
        skills="Habilidades técnicas",
        projects="Proyectos",
        courses="Cursos",
        languages="Idiomas",
    ),
}
