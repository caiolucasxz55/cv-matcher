"""Deduplicação de vagas vindas de fontes diferentes — a mesma vaga pode
aparecer em mais de uma fonte. Chave: empresa + título normalizado (a
Greenhouse e a Remotive não expõem país em formato comparável o bastante
para entrar na chave sem gerar falso negativo)."""

from __future__ import annotations

import re

from app.jobs_feed.models import NormalizedJob

_NON_ALNUM = re.compile(r"[^a-z0-9]+")


def _dedupe_key(job: NormalizedJob) -> str:
    company = _NON_ALNUM.sub(" ", job.company.lower()).strip()
    title = _NON_ALNUM.sub(" ", job.title.lower()).strip()
    return f"{company}|{title}"


def dedupe_jobs(jobs: list[NormalizedJob]) -> list[NormalizedJob]:
    """Mantém a primeira ocorrência de cada chave (ordem de entrada =
    prioridade das fontes, definida por quem chama)."""
    seen: set[str] = set()
    result: list[NormalizedJob] = []
    for job in jobs:
        key = _dedupe_key(job)
        if key in seen:
            continue
        seen.add(key)
        result.append(job)
    return result
