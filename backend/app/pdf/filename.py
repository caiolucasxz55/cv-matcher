from __future__ import annotations

import re

from app.job.taxonomy import normalize_term
from app.resume.models import CvLocale

#: Palavra-base do nome do arquivo por idioma do currículo.
_FILENAME_WORD: dict[CvLocale, str] = {"pt-br": "curriculo", "en": "resume", "es": "curriculum"}


def _slug(value: str) -> str:
    """Slug curto e minusculo: sem acento, sem simbolo, palavras unidas por hifen."""
    normalized = re.sub(r"[^a-z0-9]+", "-", normalize_term(value)).strip("-")
    return normalized


def build_pdf_filename(
    *, company: str | None = None, job_title: str | None = None, locale: CvLocale = "pt-br"
) -> str:
    """Convencao de nomes curta (regra 15).

    curriculo-caio-[empresa].pdf   (pt-br)
    resume-caio-[empresa].pdf      (en)
    curriculum-caio-[empresa].pdf  (es)
    curriculo-caio.pdf                 (sem empresa)

    Nunca inclui cargo, score, versao ou timestamp. `job_title` e aceito
    apenas por compatibilidade de assinatura com quem ainda o passa, mas e
    ignorado deliberadamente.
    """
    del job_title  # nunca entra no nome do arquivo (regra 15)
    word = _FILENAME_WORD[locale]
    company_slug = _slug(company or "")
    if company_slug:
        return f"{word}-caio-{company_slug}.pdf"
    return f"{word}-caio.pdf"
