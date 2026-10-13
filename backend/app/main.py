from __future__ import annotations

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.ai.factory import get_ai_provider
from app.config import get_settings
from app.routers import adapt, focused, gupy, jobs_feed, pdf, skills

logging.basicConfig(level=logging.INFO)

settings = get_settings()

app = FastAPI(
    title="CV Matcher API",
    description=(
        "Adapta um currículo base para vagas específicas sem inventar experiência. "
        "A adaptação é 100% determinística; a IA atua só como analista da vaga."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

app.include_router(adapt.router, prefix="/api")
app.include_router(focused.router, prefix="/api")
app.include_router(gupy.router, prefix="/api")
app.include_router(jobs_feed.router, prefix="/api")
app.include_router(pdf.router, prefix="/api")
app.include_router(skills.router, prefix="/api")


@app.get("/api/health", tags=["health"])
async def health() -> dict[str, object]:
    provider = get_ai_provider()
    payload: dict[str, object] = {
        "status": "ok",
        "ai_provider": provider.name,
        "ai_remote": provider.is_remote,
    }

    # Observabilidade do cache de IA (app.ai.cache) — só existe em providers
    # remotos (Anthropic/Gemini); o heurístico não faz chamadas externas. A
    # IA só participa da análise da vaga (ver `app.ai.provider`), então o
    # único cache relevante agora é o de `analyze_job_description`.
    job_analysis_cache = getattr(provider, "_job_analysis_cache", None)
    if job_analysis_cache is not None:
        payload["ai_cache"] = {
            "job_analysis_entries": len(job_analysis_cache),
            "job_analysis_hit_rate": job_analysis_cache.stats.hit_rate,
        }

    return payload
