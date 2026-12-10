"""Arquetipos de perfil profissional.

Cada arquetipo carrega redacoes de resumo ESCRITAS A MAO, derivadas apenas de
fatos que existem no curriculo base. Assim como `summary_template`, este
modulo e DADO IMUTAVEL do autor — nao e texto gerado por IA.

O `{techs}` de cada redacao e preenchido dinamicamente com as tecnologias que
(a) pertencem ao pool do arquetipo, (b) tem evidencia real no curriculo base e
(c) sao relevantes para a vaga. Nada entra sem evidencia.

Um arquetipo so fica disponivel se seus `required_terms` tiverem evidencia —
por isso nao existe arquetipo de "Dados": os bancos aparecem apenas como
habilidade declarada, nunca em experiencia profissional.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ArchetypeSummaryVariant:
    id: str
    label: str
    #: Redação com o marcador {techs}. Texto do autor, nunca gerado.
    template: str
    #: Termos que precisam ter evidência para esta redação ser oferecida.
    required_terms: tuple[str, ...]


@dataclass(frozen=True)
class Archetype:
    id: str
    label: str
    description: str
    #: Termos da vaga que ativam este arquetipo.
    signals: tuple[str, ...]
    #: Tecnologias candidatas a preencher {techs}, em ordem de preferencia.
    tech_pool: tuple[str, ...]
    variants: tuple[ArchetypeSummaryVariant, ...]


ARCHETYPES: tuple[Archetype, ...] = (
    Archetype(
        id="frontend",
        label="Frontend",
        description="Vagas centradas em interface, UI/UX e aplicações web no cliente.",
        signals=(
            "Frontend",
            "React",
            "Next.js",
            "TypeScript",
            "JavaScript",
            "Angular",
            "UI/UX",
            "Usabilidade",
            "Acessibilidade",
            "Tailwind CSS",
            "Vue",
        ),
        tech_pool=("TypeScript", "React", "Next.js", "JavaScript", "Angular"),
        variants=(
            ArchetypeSummaryVariant(
                id="frontend-conciso",
                label="Conciso",
                template=(
                    "Desenvolvedor Full Stack com foco em frontend, utilizando {techs}. Na "
                    "Inoltra-Tech, desenvolvi do zero o frontend de uma plataforma de pesquisa "
                    "e análise usada por centenas de usuários e integrei Eye Tracking para "
                    "gerar mapas de calor e análises de UX."
                ),
                required_terms=("Frontend", "UI/UX", "Usabilidade"),
            ),
            ArchetypeSummaryVariant(
                id="frontend-completo",
                label="Completo",
                template=(
                    "Desenvolvedor Full Stack com foco em frontend, utilizando {techs}. "
                    "Desenvolvi do zero o frontend de uma plataforma de pesquisa e análise "
                    "usada por centenas de usuários e atuo também no backend com APIs REST em "
                    "Python/FastAPI."
                ),
                required_terms=("Frontend", "UI/UX", "REST APIs", "Python", "FastAPI"),
            ),
        ),
    ),
    Archetype(
        id="backend",
        label="Backend",
        description="Vagas centradas em APIs, regras de negócio e serviços no servidor.",
        signals=(
            "Backend",
            "Python",
            "FastAPI",
            "REST APIs",
            "Node.js",
            "Java",
            "Flask",
            "Django",
            "Spring Boot",
            "PostgreSQL",
            "MySQL",
            "MongoDB",
            "Segurança",
            "Performance",
            "Escalabilidade",
        ),
        tech_pool=("Python", "FastAPI", "REST APIs", "Node.js", "Java"),
        variants=(
            ArchetypeSummaryVariant(
                id="backend-conciso",
                label="Conciso",
                template=(
                    "Desenvolvedor Full Stack com foco em backend, utilizando {techs}. "
                    "Desenvolvo APIs REST e regras de negócio e, em projeto próprio, criei um "
                    "motor de conciliação bancária com 99,7% de acerto em dados sintéticos e "
                    "detecção de anomalias com machine learning."
                ),
                required_terms=("Backend", "Python", "FastAPI", "REST APIs"),
            ),
            ArchetypeSummaryVariant(
                id="backend-infra",
                label="Com ênfase em entrega",
                template=(
                    "Desenvolvedor Full Stack com foco em backend, utilizando {techs}. "
                    "Implementei autenticação, controle de permissões e regras de negócio, "
                    "aprimorei pipelines de CI/CD com GitHub Actions e implantei uma solução de "
                    "IA na Microsoft Azure."
                ),
                required_terms=("Backend", "Python", "FastAPI", "CI/CD", "Cloud"),
            ),
        ),
    ),
    Archetype(
        id="fullstack",
        label="Full Stack",
        description="Vagas que cobrem frontend e backend na mesma posição.",
        signals=(
            "Full Stack",
            "Frontend",
            "Backend",
            "TypeScript",
            "Python",
            "React",
            "Next.js",
            "FastAPI",
            "REST APIs",
            "Node.js",
        ),
        tech_pool=("Python", "FastAPI", "Next.js", "TypeScript", "React", "Node.js"),
        variants=(
            ArchetypeSummaryVariant(
                id="fullstack-padrao",
                label="Padrão",
                template=(
                    "Desenvolvedor Full Stack atuando do frontend à infraestrutura em nuvem, "
                    "utilizando {techs}. Na Inoltra-Tech, desenvolvi do zero o frontend de uma "
                    "plataforma usada por centenas de usuários e uma arquitetura RAG que "
                    "reduziu em cerca de 70% o custo com tokens de LLMs."
                ),
                required_terms=("Frontend", "Backend", "REST APIs"),
            ),
            ArchetypeSummaryVariant(
                id="fullstack-ponta-a-ponta",
                label="Ponta a ponta",
                template=(
                    "Desenvolvedor Full Stack com atuação de ponta a ponta, do frontend à "
                    "infraestrutura, utilizando {techs}. Experiência com UI/UX, APIs REST, "
                    "integração de LLMs, pipelines de CI/CD com GitHub Actions e self-hosting "
                    "na Microsoft Azure."
                ),
                required_terms=("Frontend", "Backend", "UI/UX", "Cloud", "CI/CD"),
            ),
        ),
    ),
    Archetype(
        id="devops",
        label="DevOps / Cloud",
        description="Vagas de infraestrutura, nuvem, containers e pipelines de entrega.",
        signals=(
            "DevOps",
            "Azure",
            "AWS",
            "Cloud",
            "Docker",
            "Kubernetes",
            "CI/CD",
            "GitHub Actions",
            "Self-hosting",
            "Terraform",
            "Linux",
            "Observabilidade",
            "Azure Web Apps",
            "Azure Container Registry",
        ),
        tech_pool=("Azure", "AWS", "Docker", "CI/CD", "GitHub Actions", "Self-hosting"),
        variants=(
            ArchetypeSummaryVariant(
                id="devops-conciso",
                label="Conciso",
                template=(
                    "Desenvolvedor Full Stack com experiência em Cloud e DevOps, utilizando "
                    "{techs}. Implantei e fiz o self-hosting de uma solução de IA na Microsoft "
                    "Azure e aprimorei pipelines de CI/CD com GitHub Actions, reduzindo falhas "
                    "em produção."
                ),
                required_terms=("Azure", "CI/CD", "Self-hosting", "DevOps"),
            ),
            ArchetypeSummaryVariant(
                id="devops-infra",
                label="Ênfase em infraestrutura",
                template=(
                    "Desenvolvedor Full Stack com atuação em infraestrutura e DevOps, "
                    "utilizando {techs}. Fiz o self-hosting de uma solução de IA/RAG na "
                    "Microsoft Azure e mantenho projetos com Docker Compose e CI no GitHub "
                    "Actions validando lint, testes e build."
                ),
                required_terms=("Azure", "Docker", "CI/CD", "Self-hosting", "RAG"),
            ),
        ),
    ),
    Archetype(
        id="ai_ml",
        label="IA / Machine Learning",
        description="Vagas de IA aplicada, LLMs, RAG e integração de modelos.",
        signals=(
            "Machine Learning",
            "LLMs",
            "RAG",
            "Chatbots",
            "Vector Database",
            "Prompt Engineering",
            "Deep Learning",
            "Eye Tracking",
            "Integração e treinamento de modelos",
            "Python",
        ),
        tech_pool=("Python", "RAG", "LLMs", "Chatbots", "Machine Learning", "FastAPI"),
        variants=(
            ArchetypeSummaryVariant(
                id="ai-conciso",
                label="Conciso",
                template=(
                    "Desenvolvedor Full Stack com foco em IA aplicada, utilizando {techs}. "
                    "Desenvolvi uma arquitetura RAG integrada a chatbots e LLMs que reduziu em "
                    "cerca de 70% o custo de tokens e, em projeto próprio, apliquei Isolation "
                    "Forest à detecção de anomalias financeiras."
                ),
                required_terms=("RAG", "Chatbots", "LLMs", "Machine Learning"),
            ),
            ArchetypeSummaryVariant(
                id="ai-aplicada",
                label="IA aplicada + infraestrutura",
                template=(
                    "Desenvolvedor Full Stack com foco em IA aplicada, utilizando {techs}. "
                    "Desenvolvi uma arquitetura RAG integrada a chatbots e LLMs e fiz seu self-"
                    "hosting na Microsoft Azure, cuidando de infraestrutura, DevOps, segurança "
                    "e deploy."
                ),
                required_terms=("RAG", "Chatbots", "Azure", "Self-hosting", "DevOps"),
            ),
        ),
    ),
)


def all_archetype_texts() -> tuple[str, ...]:
    """Todo o texto declarado pelo autor, para absorcao no vocabulario base."""
    return tuple(
        variant.template.replace("{techs}", "")
        for archetype in ARCHETYPES
        for variant in archetype.variants
    )


def get_archetype(archetype_id: str) -> Archetype | None:
    return next((item for item in ARCHETYPES if item.id == archetype_id), None)
