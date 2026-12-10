"""CURRICULO BASE OFICIAL - VERSAO IMUTAVEL.

Este objeto e a unica fonte de verdade factual do sistema. Nenhuma parte da
aplicacao pode altera-lo: adaptacoes sempre produzem novas versoes derivadas.
Qualquer informacao que nao esteja aqui e considerada alucinacao.
"""

from __future__ import annotations

from app.resume.models import (
    Resume,
    ResumeBasics,
    ResumeCourse,
    ResumeEducation,
    ResumeExperience,
    ResumeExperienceBullet,
    ResumeLanguage,
    ResumeLink,
    ResumeProject,
    ResumeProjectBullet,
    ResumeSkillCategory,
    ResumeSummaryTemplate,
    SummaryFragment,
)

BASE_RESUME = Resume(
    id="base",
    version="BASE-v1",
    kind="base",
    locale="pt-br",
    basics=ResumeBasics(
        name="Caio Lucas Silva Gomes",
        headline="Desenvolvedor Full Stack",
        location="São Paulo, Brasil",
        email="caiolucasxz55@gmail.com",
        phone="(11) 91281-7389",
        links=(
            ResumeLink(label="GitHub", url="https://github.com/caiolucasxz55"),
            ResumeLink(
                label="LinkedIn", url="https://www.linkedin.com/in/caio-lucas-a892b4324"
            ),
            ResumeLink(label="Portfólio", url="https://portifolio-caio-umber.vercel.app/"),
        ),
    ),
    summary=(
        "Desenvolvedor Full Stack com experiência em Python/FastAPI e "
        "Next.js/TypeScript, atuando do frontend à infraestrutura em nuvem. Na "
        "Inoltra-Tech, desenvolvi e implantei na Microsoft Azure uma arquitetura "
        "RAG que reduziu em cerca de 70% o custo com tokens de LLMs. Em projetos "
        "próprios, aplico machine learning a problemas de negócio, como conciliação "
        "bancária e detecção de anomalias."
    ),
    experience=(
        ResumeExperience(
            id="exp-inoltra",
            role="Desenvolvedor Full Stack Júnior",
            company="Inoltra-Tech",
            location="São Paulo, Brasil",
            period="Jan 2026 – Nov 2026",
            current=False,
            bullets=(
                ResumeExperienceBullet(
                    id="exp-inoltra-b3",
                    text=(
                        "Reduzi em cerca de 70% o custo de tokens da plataforma principal com uma "
                        "arquitetura RAG integrada a chatbots e LLMs, que também implantei e "
                        "hospedei (self-hosting) na Microsoft Azure."
                    ),
                    terms=(
                        "RAG",
                        "Chatbots",
                        "LLMs",
                        "Machine Learning",
                        "Arquitetura de Software",
                        "Azure",
                        "Self-hosting",
                        "DevOps",
                        "Segurança",
                        "Cloud",
                    ),
                ),
                ResumeExperienceBullet(
                    id="exp-inoltra-b1",
                    text=(
                        "Desenvolvi do zero, com Next.js e TypeScript, o frontend de uma plataforma "
                        "de pesquisa e análise usada por centenas de usuários, evoluindo "
                        "continuamente UI/UX e usabilidade."
                    ),
                    terms=("Frontend", "Next.js", "React", "TypeScript", "UI/UX", "Usabilidade"),
                ),
                ResumeExperienceBullet(
                    id="exp-inoltra-b2",
                    text=(
                        "Implementei autenticação e controle de permissões no backend com "
                        "Python/FastAPI, além de desenvolver e otimizar funcionalidades e regras de "
                        "negócio da plataforma."
                    ),
                    terms=("Backend", "Python", "FastAPI", "Segurança", "Performance"),
                ),
                ResumeExperienceBullet(
                    id="exp-inoltra-b4",
                    text=(
                        "Integrei uma tecnologia comercial de Eye Tracking à plataforma, permitindo "
                        "gerar mapas de calor e análises de UX a partir do olhar dos usuários."
                    ),
                    terms=("Eye Tracking", "Integração de APIs", "UI/UX"),
                ),
                ResumeExperienceBullet(
                    id="exp-inoltra-b5",
                    text=(
                        "Aprimorei, junto ao time, os pipelines de CI/CD com GitHub Actions, "
                        "padronizando o fluxo de entrega e reduzindo falhas em produção."
                    ),
                    terms=("CI/CD", "GitHub Actions", "DevOps", "Segurança"),
                ),
            ),
        ),
    ),
    projects=(
        ResumeProject(
            id="proj-bank-recon",
            name="Bank Reconciliation — Conciliação Bancária e Detecção de Anomalias",
            description=(
                "Plataforma full stack que concilia extratos bancários (OFX/CSV) com notas "
                "fiscais (NF-e) e ranqueia transações incomuns para revisão de um analista."
            ),
            terms=("Backend", "Frontend", "Machine Learning", "Python", "FastAPI", "Next.js"),
            bullets=(
                ResumeProjectBullet(
                    id="proj-bank-recon-b1",
                    text=(
                        "Criei um motor de conciliação em 3 camadas (exata, tolerante e várias "
                        "notas por pagamento), com 99,7% de acerto sobre um gabarito de 608 "
                        "transações sintéticas."
                    ),
                    terms=("Python", "Backend", "Arquitetura de Software"),
                ),
                ResumeProjectBullet(
                    id="proj-bank-recon-b2",
                    text=(
                        "Implementei detecção de anomalias com Isolation Forest (scikit-learn) e "
                        "motivos explicáveis, priorizando casos suspeitos com precisão ~10x maior "
                        "que uma amostra aleatória."
                    ),
                    terms=("Machine Learning", "Python"),
                ),
                ResumeProjectBullet(
                    id="proj-bank-recon-b3",
                    text=(
                        "Desenvolvi a API REST em FastAPI com PostgreSQL e migrações Alembic, e a "
                        "interface em Next.js/TypeScript para importar arquivos e aprovar ou "
                        "rejeitar sugestões."
                    ),
                    terms=("FastAPI", "REST APIs", "PostgreSQL", "Next.js", "TypeScript", "Backend", "Frontend"),
                ),
                ResumeProjectBullet(
                    id="proj-bank-recon-b4",
                    text=(
                        "Garanti a qualidade com mais de 330 testes automatizados (pytest e Vitest) "
                        "e CI no GitHub Actions que valida lint, build e o ambiente em Docker "
                        "Compose."
                    ),
                    terms=("Testes", "GitHub Actions", "CI/CD", "Docker"),
                ),
            ),
        ),
    ),
    skill_categories=(
        ResumeSkillCategory(
            id="skills-frontend",
            label="Frontend",
            items=("TypeScript", "JavaScript", "React", "Next.js", "Angular"),
        ),
        ResumeSkillCategory(
            id="skills-backend",
            label="Backend",
            items=("Python", "FastAPI", "Node.js", "Java", "REST APIs"),
        ),
        ResumeSkillCategory(
            id="skills-data",
            label="Bancos",
            items=("PostgreSQL", "MySQL", "MongoDB", "Oracle SQL"),
        ),
        ResumeSkillCategory(
            id="skills-ai",
            label="IA / Machine Learning",
            items=(
                "LLMs",
                "RAG",
                "Chatbots",
                "Machine Learning",
                "Integração e treinamento de modelos",
            ),
        ),
        ResumeSkillCategory(
            id="skills-cloud",
            label="Cloud / DevOps",
            items=(
                "Azure",
                "AWS",
                "Docker",
                "CI/CD",
                "GitHub Actions",
            ),
        ),
        ResumeSkillCategory(
            id="skills-eng",
            label="Engenharia",
            items=(
                "Git",
                "GitHub",
                "Clean Code",
                "Arquitetura de Software",
                "Integração de APIs",
            ),
        ),
    ),
    education=(
        ResumeEducation(
            id="edu-fiap",
            degree="Tecnólogo em Análise e Desenvolvimento de Sistemas",
            institution="FIAP – Centro Universitário",
            period="Concluído em Jul 2026",
        ),
    ),
    courses=(
        ResumeCourse(
            id="course-java-spring",
            name="Desenvolvimento Backend com Java e Spring Boot",
            institution="Alura",
            terms=("Java", "Spring Boot", "Backend"),
        ),
        ResumeCourse(
            id="course-react-ts",
            name="Desenvolvimento Web com React e TypeScript",
            institution="Alura",
            terms=("React", "TypeScript", "Frontend"),
        ),
        ResumeCourse(
            id="course-node-api",
            name="Desenvolvimento de APIs com Node.js",
            institution="Alura",
            terms=("Node.js", "REST APIs", "Backend"),
        ),
        ResumeCourse(
            id="course-python-ia",
            name="Python aplicado à Inteligência Artificial",
            institution="Alura",
            terms=("Python", "Machine Learning"),
        ),
        ResumeCourse(
            id="course-azure",
            name="Fundamentos de Cloud Computing com Microsoft Azure",
            institution="Alura",
            terms=("Azure", "Cloud"),
        ),
    ),
    languages=(
        ResumeLanguage(name="Inglês", level="Avançado"),
    ),
    # Fragmentos aprovados para recomposicao do resumo. Todo texto abaixo e
    # derivado diretamente do resumo profissional e das experiencias/projetos
    # do curriculo base.
    summary_template=ResumeSummaryTemplate(
        role="Desenvolvedor Full Stack",
        opening="atuando do frontend à infraestrutura em nuvem com",
        capabilities=(
            SummaryFragment(
                id="cap-ia",
                text="arquitetura RAG para LLMs que reduziu em cerca de 70% o custo de tokens",
                terms=("Machine Learning", "LLMs", "RAG", "Chatbots"),
            ),
            SummaryFragment(
                id="cap-frontend",
                text="frontend desenvolvido do zero com foco em UI/UX",
                terms=("Frontend", "UI/UX", "Usabilidade", "React", "Next.js"),
            ),
            SummaryFragment(
                id="cap-apis",
                text="APIs REST para regras de negócio no backend",
                terms=("REST APIs", "Backend"),
            ),
            SummaryFragment(
                id="cap-cicd",
                text="pipelines de CI/CD com GitHub Actions",
                terms=("CI/CD", "DevOps", "GitHub Actions"),
            ),
            SummaryFragment(
                id="cap-infra",
                text="self-hosting de solução de IA na Microsoft Azure",
                terms=("Self-hosting", "Azure", "DevOps", "Docker"),
            ),
            SummaryFragment(
                id="cap-cloud",
                text="Cloud Computing na Microsoft Azure",
                terms=("Cloud", "Azure", "AWS"),
            ),
            SummaryFragment(
                id="cap-ml",
                text="machine learning aplicado à detecção de anomalias financeiras",
                terms=("Machine Learning",),
            ),
            SummaryFragment(
                id="cap-testes",
                text="testes automatizados (pytest/Vitest)",
                terms=("Testes",),
            ),
        ),
        focus=(
            SummaryFragment(id="foc-sec", text="segurança", terms=("Segurança",)),
            SummaryFragment(id="foc-perf", text="performance", terms=("Performance",)),
            SummaryFragment(id="foc-scale", text="escalabilidade", terms=("Escalabilidade",)),
            SummaryFragment(
                id="foc-best",
                text="boas práticas de engenharia de software",
                terms=("Clean Code", "Arquitetura de Software"),
            ),
        ),
        fallback=(
            "Desenvolvedor Full Stack atuando do frontend à infraestrutura em nuvem, "
            "com experiência em arquitetura RAG, pipelines de CI/CD e machine learning "
            "aplicado a problemas de negócio."
        ),
    ),
)
