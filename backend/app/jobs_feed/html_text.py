"""Conversão simples de HTML de descrição de vaga para texto puro — ambas as
fontes (Greenhouse, InHire) devolvem a descrição como HTML, às vezes com entidades
escapadas."""

from __future__ import annotations

import html
import re

_TAG = re.compile(r"<[^>]+>")
_WHITESPACE = re.compile(r"\s+")


def html_to_text(raw: str) -> str:
    unescaped = html.unescape(raw)
    without_tags = _TAG.sub(" ", unescaped)
    return _WHITESPACE.sub(" ", without_tags).strip()
