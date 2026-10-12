"""Score de cada vaga contra o currículo base — reaproveita o MESMO motor
determinístico de análise/matching que o resto do CV Matcher usa para a
vaga colada manualmente (`app.job.analyze`, `app.job.matching`), em vez de
construir um sistema de embeddings à parte. Nenhuma chamada de IA aqui."""

from __future__ import annotations

from app.job.analyze import analyze_job_deterministic
from app.job.matching import build_match_report
from app.job.models import JobInput, MatchReport
from app.resume.evidence import EvidenceIndex


def score_job(*, title: str, company: str, description: str, index: EvidenceIndex) -> MatchReport:
    job = JobInput(description=description, company=company or None, job_title=title or None)
    analysis = analyze_job_deterministic(job)
    return build_match_report(analysis, index)
