"""Filtro de local da aba "Vagas".

- Vaga **remota** fica se aceita o Brasil:
    1. o local menciona o Brasil: "Brasil"/"Brazil", o código "BR" (formato do
       InHire: "São Paulo, SP, BR"), uma cidade brasileira ou uma UF que não
       se confunde com sigla estrangeira; ou
    2. o local cita "LATAM"/"América Latina"; ou
    3. o local é aberto a qualquer país ou às Américas ("Worldwide",
       "Anywhere", "Global - Remote", "Home Based - Americas") e não cita um
       país estrangeiro específico; ou
    4. o local não cita nenhum país/região estrangeira e a empresa da config
       tem `brazil_company: true`.
  Quando o local cita o Brasil E outro país ("Bogotá; Mexico City; São
  Paulo"), a vaga fica: o Brasil é uma das opções.
- Vaga **presencial, híbrida ou sem modalidade conhecida** só fica se for na
  cidade de São Paulo (`ONSITE_CITIES`). Olha a cidade de cada opção do
  local, não só a palavra: "Campinas, São Paulo, Brasil" é o estado, sai.
"""

from __future__ import annotations

import re

from app.jobs_feed.models import Company, NormalizedJob
from app.jobs_feed.textnorm import has_any, normalize

_BRAZIL_WORDS = ("brasil", "brazil", "br")

#: UFs que NÃO colidem com sigla de estado americano, país ou região. As
#: ambíguas (SC, PR, PA, MA, MS, MT, AL, AM, ES, TO) só contam via cidade.
_SAFE_UFS = (
    "sp", "rj", "mg", "rs", "df", "ba", "ce", "pe", "go", "pb", "pi", "rn",
    "ro", "rr", "se", "ac", "ap",
)

_BRAZIL_CITIES = (
    "sao paulo", "rio de janeiro", "belo horizonte", "curitiba", "porto alegre",
    "florianopolis", "recife", "salvador", "fortaleza", "brasilia", "campinas",
    "goiania", "manaus", "belem", "vitoria", "joinville", "blumenau", "ribeirao preto",
    "sao jose dos campos", "santos", "sorocaba", "uberlandia", "londrina", "maringa",
    "natal", "joao pessoa", "maceio", "aracaju", "teresina", "sao luis", "cuiaba",
    "campo grande", "barueri", "osasco", "alphaville", "santo andre",
    "sao bernardo do campo", "sao caetano do sul", "guarulhos", "niteroi",
    "juiz de fora", "caxias do sul", "itajai", "balneario camboriu", "chapeco",
    "cascavel", "foz do iguacu", "ponta grossa", "feira de santana", "campina grande",
    "palmas", "porto velho", "jundiai", "piracicaba", "bauru", "sao carlos",
    "indaiatuba", "contagem", "betim", "nova lima", "vila velha", "abc paulista",
    "grande sao paulo", "sao leopoldo", "novo hamburgo", "pelotas", "santa maria",
)

_LATAM_WORDS = ("latam", "latin america", "america latina", "south america", "america do sul")

#: Remota aberta a qualquer país (ou às Américas): aceita o Brasil, desde que o
#: local não cite também um país estrangeiro ("Remote, United States, AMER" sai).
_GLOBAL_WORDS = (
    "worldwide", "anywhere", "global", "globally", "work from anywhere", "americas", "amer",
)

#: Países, regiões e cidades estrangeiras comuns em boards de vagas.
_FOREIGN_WORDS = (
    "united states", "usa", "us", "u.s.", "canada", "mexico", "argentina", "chile",
    "colombia", "peru", "uruguay", "uruguai", "paraguay", "paraguai", "bolivia",
    "ecuador", "venezuela", "portugal", "spain", "espanha", "united kingdom", "uk",
    "england", "ireland", "irlanda", "germany", "alemanha", "france", "franca",
    "netherlands", "holanda", "italy", "italia", "poland", "polonia", "india",
    "singapore", "japan", "japao", "china", "australia", "israel", "europe", "europa",
    "emea", "apac", "north america", "na", "eu", "lisbon", "lisboa",
    "porto", "madrid", "barcelona", "london", "londres", "dublin", "berlin", "amsterdam",
    "paris", "new york", "san francisco", "seattle", "austin", "chicago", "boston",
    "toronto", "vancouver", "mexico city", "cidade do mexico", "bogota", "buenos aires",
    "santiago", "lima", "montevideo", "bangalore", "bengaluru", "tokyo", "sydney",
)


def mentions_brazil(location: str) -> bool:
    text = normalize(location)
    return has_any(text, _BRAZIL_WORDS) or has_any(text, _BRAZIL_CITIES) or has_any(text, _SAFE_UFS)


def mentions_foreign(location: str) -> bool:
    return has_any(normalize(location), _FOREIGN_WORDS)


#: Cidades aceitas para vaga presencial/híbrida. Para incluir a Grande SP,
#: acrescente aqui ("barueri", "osasco", "santo andre"...).
ONSITE_CITIES = ("sao paulo",)

#: Separa as opções de um local ("Belo Horizonte, MG; São Paulo, SP").
_OPTION_SPLIT = re.compile(r";|\||\bou\b|\bor\b|\be\b")
#: Separa as partes de uma opção ("Brazil - São Paulo/SP", "São Paulo (Hybrid)").
_PART_SPLIT = re.compile(r"[,/()\-–]")
#: Partes que não são cidade: país, UF/estado e modalidade.
_NOT_CITY = (
    *_BRAZIL_WORDS, *_SAFE_UFS, "sc", "pr", "pa", "ma", "ms", "mt", "al", "am", "es", "to",
    "hybrid", "hibrido", "hibrida", "remote", "remoto", "presencial", "on", "site",
    "onsite", "office", "in office", "home office",
)


def _option_city(option: str) -> str:
    """Primeira parte de uma opção de local que é uma cidade."""
    for part in _PART_SPLIT.split(option):
        part = " ".join(part.split())
        if part and part not in _NOT_CITY:
            return part
    return ""


def in_onsite_city(location: str) -> bool:
    text = normalize(location)
    return any(
        _option_city(option) in ONSITE_CITIES for option in _OPTION_SPLIT.split(text)
    )


def is_brazil_job(job: NormalizedJob, company: Company | None) -> bool:
    location = job.location_raw
    if job.modality != "remoto":
        return in_onsite_city(location)
    if mentions_brazil(location):
        return True
    text = normalize(location)
    if has_any(text, _LATAM_WORDS):
        return True
    if mentions_foreign(location):
        return False
    if has_any(text, _GLOBAL_WORDS):
        return True
    return bool(company and company.brazil_company)
