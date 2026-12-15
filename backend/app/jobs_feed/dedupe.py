"""Deduplicação das vagas da aba "Vagas": a chave é a URL da vaga (sem
barra final e sem diferença de maiúsculas), já que as duas fontes geram uma
URL própria e estável por vaga."""

from __future__ import annotations

from app.jobs_feed.models import NormalizedJob


def _dedupe_key(job: NormalizedJob) -> str:
    return job.url.strip().rstrip("/").lower() or job.id


def dedupe_jobs(jobs: list[NormalizedJob]) -> list[NormalizedJob]:
    """Mantém a primeira ocorrência de cada URL (ordem de entrada)."""
    seen: set[str] = set()
    result: list[NormalizedJob] = []
    for job in jobs:
        key = _dedupe_key(job)
        if key in seen:
            continue
        seen.add(key)
        result.append(job)
    return result
