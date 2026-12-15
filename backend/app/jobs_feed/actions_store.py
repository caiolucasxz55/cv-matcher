"""Persistência das ações da pessoa sobre cada vaga (salva/descartada/
candidatada) e de quais vagas já foram vistas (para o selo "nova").

Guarda `job_id` + ação + data e, quando a tela manda, uma ficha mínima da
vaga (título, empresa, local, link, fonte, modalidade) — é o que a aba
"Candidatadas" mostra depois que a vaga sai das fontes. NUNCA a descrição,
consistente com a postura de privacidade já declarada no README: descrição
de vaga não é persistida. Ela vive só no cache em memória de
`app.jobs_feed.service`.

Mesmo padrão de arquivo simples de `app.resume.skills_store`
(`custom_skills.json`): um JSON em `data/`, sem banco de dados — a vaga
original já falou em "próxima iteração" para fontes/agendamento adicionais;
esta primeira fatia não introduz infraestrutura nova.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

from app.jobs_feed.models import JobActionType

_VALID_ACTIONS: frozenset[JobActionType] = frozenset({"saved", "discarded", "applied"})


def _store_path() -> Path:
    override = os.environ.get("JOB_ACTIONS_PATH")
    if override:
        return Path(override)
    return Path(__file__).resolve().parent.parent.parent / "data" / "job_actions.json"


def _load() -> dict:
    path = _store_path()
    if not path.exists():
        return {"actions": {}, "seen_ids": []}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {"actions": {}, "seen_ids": []}
    data.setdefault("actions", {})
    data.setdefault("seen_ids", [])
    return data


def _save(data: dict) -> None:
    path = _store_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def get_actions() -> dict[str, JobActionType]:
    """`job_id -> ação`, para a listagem decorar cada vaga com o que a
    pessoa já fez com ela."""
    data = _load()
    return {
        job_id: entry["action"]
        for job_id, entry in data["actions"].items()
        if entry.get("action") in _VALID_ACTIONS
    }


#: Campos da ficha da vaga que podem ser guardados — a descrição fica de fora.
SNAPSHOT_FIELDS = ("title", "company", "location_raw", "url", "source", "modality")


def set_action(
    *, job_id: str, action: JobActionType, created_at: str, snapshot: dict | None = None
) -> None:
    data = _load()
    entry: dict = {"action": action, "created_at": created_at}
    previous = data["actions"].get(job_id, {}).get("job")
    job = {key: str(value) for key, value in (snapshot or {}).items() if key in SNAPSHOT_FIELDS and value}
    if job or previous:
        entry["job"] = job or previous
    data["actions"][job_id] = entry
    _save(data)


def get_entries(action: JobActionType) -> list[tuple[str, dict]]:
    """`(job_id, registro)` das vagas com esta ação, mais recentes primeiro."""
    data = _load()
    entries = [
        (job_id, entry) for job_id, entry in data["actions"].items() if entry.get("action") == action
    ]
    return sorted(entries, key=lambda item: item[1].get("created_at", ""), reverse=True)


def set_snapshot(job_id: str, snapshot: dict) -> None:
    """Completa a ficha de uma ação antiga (gravada antes de existir ficha)."""
    data = _load()
    entry = data["actions"].get(job_id)
    if entry is None:
        return
    entry["job"] = {key: str(value) for key, value in snapshot.items() if key in SNAPSHOT_FIELDS and value}
    _save(data)


def get_seen_ids() -> frozenset[str]:
    data = _load()
    return frozenset(data["seen_ids"])


def mark_seen(job_ids: list[str]) -> None:
    """Registra quais vagas já apareceram numa atualização — a próxima
    atualização usa isso para marcar só as realmente novas."""
    data = _load()
    data["seen_ids"] = sorted(set(data["seen_ids"]) | set(job_ids))
    _save(data)
