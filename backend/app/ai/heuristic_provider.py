"""Provider heuristico: implementa o contrato AIProvider sem chamadas de rede.

Serve como (1) fallback quando AI_API_KEY nao esta configurada e (2) base
deterministica dos testes automatizados. Nunca inventa nada — a saida
deriva da analise deterministica.
"""

from __future__ import annotations

from app.ai.provider import AIProvider, JobAnalysisRequest
from app.ai.schemas import JobAnalysisAiOutput
from app.job.analyze import analyze_job_deterministic
from app.job.models import JobInput


class HeuristicProvider(AIProvider):
    name = "heuristic"
    is_remote = False

    async def analyze_job_description(
        self, request: JobAnalysisRequest
    ) -> JobAnalysisAiOutput:
        analysis = analyze_job_deterministic(
            JobInput(
                description=request.description,
                company=request.company,
                job_title=request.job_title,
            )
        )
        return JobAnalysisAiOutput(
            job_title=analysis.job_title,
            seniority=analysis.seniority,
            required_terms=list(analysis.required_skills),
            preferred_terms=list(analysis.preferred_skills),
            responsibilities=list(analysis.responsibilities),
            extra_keywords=list(analysis.keywords),
            notes=["Análise produzida pelo provider heurístico (sem chamada de IA)."],
        )
