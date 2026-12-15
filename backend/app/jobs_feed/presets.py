"""Aplica uma busca pré-definida (`config/presets.json`) ao título da vaga.

Tudo sobre o título normalizado (minúsculas, sem acento):
  - precisa casar pelo menos um termo de `include_any`;
  - não pode casar nenhum de `exclude_any` (sênior, pleno, lead...);
  - precisa casar um termo de `level_terms` — a menos que
    `include_unleveled` esteja ligado E o título não tenha termo de nível
    NENHUM, nem de outro preset (muita vaga júnior não diz "júnior");
  - com `remote_only`, só vaga com modalidade "remoto".

"Júnior/Pleno" (e "Jr/Pl", "Júnior ou Pleno") conta como júnior.

O nível em romano "I" ("Analista Desenvolvedor I", "Data Analyst I | Bizops")
vira o termo "nivel i" — só quando fecha o cargo (fim do título ou antes de
"|", "-", "("). No meio do título o "I" costuma ser separador ("Hunter I
Mercado Futuro") e não conta.
"""

from __future__ import annotations

import re

from app.jobs_feed.config import Preset
from app.jobs_feed.models import NormalizedJob
from app.jobs_feed.textnorm import has_any, normalize


_LEVEL_I = re.compile(r"(?<![a-z0-9])i(?=\s*(?:$|[|\-–(]))")
#: "Junior/Pleno", "Jr/Pl", "Junior ou Pleno": aceita junior, entao conta como
#: junior (sem isto o "pleno" do exclude_any descartaria a vaga).
_JUNIOR_OR_PLENO = re.compile(
    r"(?<![a-z0-9])(junior|jr)\.?\s*(/|\bou\b|\be\b|-|\ba\b)\s*(pleno|pl)(?![a-z0-9])"
)


def _normalize_title(title: str) -> str:
    # "PL/SQL" e tecnologia, nao nivel "pleno": sem isto, "pl" do exclude_any
    # descartaria "Desenvolvedor PL/SQL Junior".
    text = normalize(title).strip().replace("pl/sql", "plsql")
    text = _JUNIOR_OR_PLENO.sub(r"\1", text)
    return _LEVEL_I.sub("nivel i", text)


def matches_preset(job: NormalizedJob, preset: Preset, *, include_unleveled: bool) -> bool:
    if preset.remote_only and job.modality != "remoto":
        return False

    title = _normalize_title(job.title)
    if not has_any(title, preset.include_any):
        return False
    if has_any(title, preset.exclude_any):
        return False
    if has_any(title, preset.level_terms):
        return True
    return include_unleveled and not has_any(title, preset.any_level_terms)
