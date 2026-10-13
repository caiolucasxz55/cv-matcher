"""Resume Validator — 100% deterministico.

A checagem factual do currículo adaptado (`FactualGuard`) já é a
autoridade: compara cada token do currículo adaptado com o vocabulário do
currículo base, então alucinação é estruturalmente quase impossível aqui —
a adaptação só reordena conteúdo pré-aprovado, nunca escreve texto novo.

Este módulo chegou a chamar uma IA para uma auditoria semântica
complementar ("unsupported_claims" — afirmações que vão além do que o base
sustenta, sem serem uma alucinação literal). Foi removida: em teste,
produzia resultado instável — o mesmo par currículo+vaga podia ser aprovado
numa chamada e reprovado na seguinte, sem nada ter mudado — e a checagem
determinística abaixo já cobre a garantia central do sistema (nunca
inventar). A IA continua em uso só na análise da vaga
(`app.job.analyze`/`app.ai.provider.AIProvider.analyze_job_description`),
onde o ganho é real e verificado: corrige classificação obrigatório vs
desejável que o parser determinístico erra em vagas com frase corrida.
"""

from __future__ import annotations

from app.job.models import JobAnalysis, MatchReport
from app.resume.evidence import EvidenceIndex
from app.resume.models import Resume
from app.resume.serialize import resume_to_text
from app.validation.ats import evaluate_ats
from app.validation.factual_guard import run_factual_guard
from app.validation.models import ValidationIssue, ValidationResult

HALLUCINATION_PENALTY = 30
UNSUPPORTED_PENALTY = 8


def _clamp(value: float, minimum: int = 0, maximum: int = 100) -> int:
    return max(minimum, min(maximum, round(value)))


async def validate_adaptation(
    *,
    base: Resume,
    adapted: Resume,
    index: EvidenceIndex,
    analysis: JobAnalysis,
    match: MatchReport,
) -> ValidationResult:
    guard = run_factual_guard(adapted, index)
    ats = evaluate_ats(adapted)

    hallucinations = tuple(
        ValidationIssue(
            value=finding.value,
            location=finding.location,
            reason=finding.reason,
            source="deterministic",
        )
        for finding in guard.hallucinations
    )
    unsupported = tuple(
        ValidationIssue(
            value=finding.value,
            location=finding.location,
            reason=finding.reason,
            source="deterministic",
        )
        for finding in guard.unsupported_claims
    )

    # Keywords com evidencia real exigidas pela vaga e ausentes do adaptado.
    missing_relevant: set[str] = set()
    adapted_text = resume_to_text(adapted).lower()
    for requirement in analysis.requirements:
        if not index.has_any_evidence(requirement.term):
            continue
        if requirement.term.lower() in adapted_text:
            continue
        missing_relevant.add(requirement.term)

    factual_score = _clamp(
        100
        - len(hallucinations) * HALLUCINATION_PENALTY
        - len(unsupported) * UNSUPPORTED_PENALTY
    )
    is_valid = not hallucinations and not unsupported
    job_alignment = match.job_match_score

    recommendations: list[str] = []
    # Lacunas: sem evidencia direta (NONE) ou apenas conceito relacionado (WEAK).
    # Ambos sao reportados e nenhum e adicionado ao curriculo.
    for gap in (*match.missing, *match.weak)[:6]:
        detail = (
            f" (apenas conceito relacionado a {gap.related_via})" if gap.related_via else ""
        )
        recommendations.append(
            f"GAP: {gap.term} não identificado no currículo base{detail} — "
            "não foi adicionado ao currículo."
        )

    return ValidationResult(
        is_valid=is_valid,
        score=_clamp((factual_score + ats.score + job_alignment) / 3),
        hallucinations=hallucinations,
        unsupported_claims=unsupported,
        missing_relevant_keywords=tuple(sorted(missing_relevant)),
        overused_keywords=ats.overused_keywords,
        factual_consistency=not hallucinations,
        ats_quality=ats.score,
        job_alignment=_clamp(job_alignment),
        recommendations=tuple(dict.fromkeys(recommendations))[:10],
        ats_checks=ats.checks,
    )
