"""Contratos de saida da IA + JSON Schemas usados em `output_config.format`."""

from __future__ import annotations

from pydantic import BaseModel, Field

from app.job.models import Seniority


class JobAnalysisAiOutput(BaseModel):
    job_title: str = ""
    seniority: Seniority = "nao_identificada"
    required_terms: list[str] = Field(default_factory=list)
    preferred_terms: list[str] = Field(default_factory=list)
    responsibilities: list[str] = Field(default_factory=list)
    extra_keywords: list[str] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)


_STRING_ARRAY = {"type": "array", "items": {"type": "string"}}

JOB_ANALYSIS_JSON_SCHEMA: dict = {
    "type": "object",
    "properties": {
        "job_title": {"type": "string"},
        "seniority": {
            "type": "string",
            "enum": [
                "estagio",
                "junior",
                "pleno",
                "senior",
                "especialista",
                "lead",
                "nao_identificada",
            ],
        },
        "required_terms": _STRING_ARRAY,
        "preferred_terms": _STRING_ARRAY,
        "responsibilities": _STRING_ARRAY,
        "extra_keywords": _STRING_ARRAY,
        "notes": _STRING_ARRAY,
    },
    "required": [
        "job_title",
        "seniority",
        "required_terms",
        "preferred_terms",
        "responsibilities",
        "extra_keywords",
        "notes",
    ],
    "additionalProperties": False,
}
