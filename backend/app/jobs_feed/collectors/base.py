from __future__ import annotations

from abc import ABC, abstractmethod

from app.jobs_feed.models import NormalizedJob


class JobCollector(ABC):
    """Interface comum a toda fonte de vagas — cada fonte vira um coletor
    separado, mas todos devolvem a mesma forma (`NormalizedJob`)."""

    source: str

    @abstractmethod
    async def fetch(self) -> list[NormalizedJob]:
        """Busca e normaliza as vagas da fonte. Uma falha de rede nesta
        fonte não deve impedir as outras — quem orquestra (`app.jobs_feed.
        service`) decide se isola a exceção."""
        raise NotImplementedError
