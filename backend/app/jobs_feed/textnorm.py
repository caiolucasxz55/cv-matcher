"""Normalização de texto usada nos filtros da aba "Vagas": minúsculas, sem
acento, e casamento de termo inteiro (não pedaço de palavra)."""

from __future__ import annotations

import re
import unicodedata
from functools import lru_cache


def normalize(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text or "")
    without_accents = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    return without_accents.lower()


@lru_cache(maxsize=2048)
def _term_pattern(term: str) -> re.Pattern[str]:
    # Limite = não ser letra/dígito dos dois lados. Funciona também para
    # termos com pontuação (".net", "c#", "node.js"), onde `\b` falharia.
    return re.compile(rf"(?<![a-z0-9]){re.escape(normalize(term))}(?![a-z0-9])")


def has_term(normalized_text: str, term: str) -> bool:
    """`normalized_text` já precisa vir de `normalize()`."""
    return bool(_term_pattern(term).search(normalized_text))


def has_any(normalized_text: str, terms: tuple[str, ...] | list[str]) -> bool:
    return any(has_term(normalized_text, term) for term in terms)
