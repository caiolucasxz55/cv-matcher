"""Config editável da aba "Vagas": empresas por fonte (`companies.json`) e
buscas pré-definidas (`presets.json`). Adicionar uma empresa ou um preset é
só editar o JSON — nenhum código muda (no Docker, rode
`docker compose up -d --build` para a imagem pegar o arquivo novo)."""

from __future__ import annotations

import json
import os
from pathlib import Path

from pydantic import BaseModel, ConfigDict

from app.jobs_feed.models import Company

_CONFIG_DIR = Path(__file__).resolve().parent


class Preset(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str
    label: str
    include_any: tuple[str, ...]
    level_terms: tuple[str, ...]
    exclude_any: tuple[str, ...]
    remote_only: bool
    #: Todo termo de nivel conhecido (padrao + do preset): um titulo so conta
    #: como "sem nivel" se nao tiver NENHUM destes.
    any_level_terms: tuple[str, ...] = ()


def _path(env_var: str, filename: str) -> Path:
    override = os.environ.get(env_var)
    return Path(override) if override else _CONFIG_DIR / filename


def load_companies() -> tuple[Company, ...]:
    raw = json.loads(_path("JOBS_COMPANIES_PATH", "companies.json").read_text(encoding="utf-8"))
    return tuple(Company(**item) for item in raw)


def load_presets() -> tuple[Preset, ...]:
    raw = json.loads(_path("JOBS_PRESETS_PATH", "presets.json").read_text(encoding="utf-8"))
    defaults = raw.get("defaults", {})
    presets = []
    for item in raw["presets"]:
        merged = {**defaults, **item}
        known_levels = (*defaults.get("level_terms", ()), *merged.get("level_terms", ()))
        presets.append(Preset(**merged, any_level_terms=tuple(dict.fromkeys(known_levels))))
    return tuple(presets)


def get_preset(preset_id: str) -> Preset | None:
    return next((preset for preset in load_presets() if preset.id == preset_id), None)


BEST_MATCH_ID = "melhores-matches"


def best_match_preset() -> Preset:
    """Busca "invisível" da aba Melhores matches: junta os termos de TODAS as
    buscas (qualquer vaga de tecnologia), mantém o `exclude_any` padrão
    (sênior, pleno, lead...) e aceita título sem nível. Quem ordena é o score."""
    presets = load_presets()
    include = tuple(dict.fromkeys(term for p in presets for term in p.include_any))
    levels = tuple(dict.fromkeys(term for p in presets for term in p.any_level_terms))
    raw = json.loads(_path("JOBS_PRESETS_PATH", "presets.json").read_text(encoding="utf-8"))
    return Preset(
        id=BEST_MATCH_ID,
        label="Melhores matches",
        include_any=include,
        level_terms=levels,
        exclude_any=tuple(raw.get("defaults", {}).get("exclude_any", ())),
        remote_only=False,
        any_level_terms=levels,
    )


def best_match_min_score() -> int:
    raw = json.loads(_path("JOBS_PRESETS_PATH", "presets.json").read_text(encoding="utf-8"))
    return int(raw.get("best_match", {}).get("min_score", 60))
