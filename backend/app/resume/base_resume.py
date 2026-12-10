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
        "Desenvolvedor Full Stack com experiência no desenvolvimento e evolução de "
        "aplicações web utilizando Python, FastAPI, Next.js e TypeScript. Experiência "
        "em desenvolvimento de APIs REST, integração de soluções de Inteligência "
        "Artificial e Machine Learning, CI/CD e Cloud Computing. Atuação com foco em "
        "segurança, performance, escalabilidade e boas práticas de engenharia de software."
    ),
    experience=(
        ResumeExperience(
            id="exp-inoltra",
            role="Desenvolvedor Full Stack Júnior",
            company="Inoltra-Tech",
            location="São Paulo, Brasil",
            period="Jan 2026 – Agosto 2026",
            current=False,
            bullets=(
                ResumeExperienceBullet(
                    id="exp-inoltra-b1",
                    text=(
                        "Desenvolvi do zero, com Next.js e TypeScript, o frontend de uma das "
                        "principais plataformas de pesquisa e análise da empresa, evoluindo "
                        "continuamente UI/UX e usabilidade."
                    ),
                    terms=("Frontend", "Next.js", "React", "TypeScript", "UI/UX", "Usabilidade"),
                ),
                ResumeExperienceBullet(
                    id="exp-inoltra-b2",
                    text=(
                        "Desenvolvi e otimizei funcionalidades e regras de negócio no backend com "
                        "Python/FastAPI, com foco em segurança, performance e confiabilidade."
                    ),
                    terms=("Backend", "Python", "FastAPI", "Segurança", "Performance"),
                ),
                ResumeExperienceBullet(
                    id="exp-inoltra-b3",
                    text=(
                        "Desenvolvi uma arquitetura RAG (Retrieval-Augmented Generation) integrada "
                        "a chatbots e LLMs, reduzindo significativamente o consumo e o custo de "
                        "tokens da plataforma principal da empresa."
                    ),
                    terms=("RAG", "Chatbots", "LLMs", "Machine Learning", "Arquitetura de Software"),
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
                        "padronizando e tornando mais seguro o fluxo de entrega."
                    ),
                    terms=("CI/CD", "GitHub Actions", "DevOps", "Segurança"),
                ),
                ResumeExperienceBullet(
                    id="exp-inoltra-b6",
                    text=(
                        "Implantei e fiz o self-hosting da solução de IA/RAG na Microsoft Azure, "
                        "cuidando de infraestrutura, DevOps, segurança e deploy."
                    ),
                    terms=("Azure", "Self-hosting", "DevOps", "RAG", "Segurança", "Cloud"),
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
            period="Conclusão: Jul 2026",
        ),
    ),
    courses=(
        ResumeCourse(
            id="course-java-spring",
            name="Desenvolvimento Backend com Java e Spring Boot",
            terms=("Java", "Spring Boot", "Backend"),
        ),
        ResumeCourse(
            id="course-react-ts",
            name="Desenvolvimento Web com React e TypeScript",
            terms=("React", "TypeScript", "Frontend"),
        ),
        ResumeCourse(
            id="course-node-api",
            name="Desenvolvimento de APIs com Node.js",
            terms=("Node.js", "REST APIs", "Backend"),
        ),
        ResumeCourse(
            id="course-python-ia",
            name="Python aplicado à Inteligência Artificial",
            terms=("Python", "Machine Learning"),
        ),
        ResumeCourse(
            id="course-azure",
            name="Fundamentos de Cloud Computing com Microsoft Azure",
            terms=("Azure", "Cloud"),
        ),
    ),
    languages=(
        ResumeLanguage(name="Inglês", level="Avançado"),
    ),
    # Fragmentos aprovados para recomposicao do resumo. Todo texto abaixo e
    # derivado diretamente do resumo profissional do curriculo base.
    summary_template=ResumeSummaryTemplate(
        role="Desenvolvedor Full Stack",
        opening="com experiência no desenvolvimento e evolução de aplicações web utilizando",
        capabilities=(
            SummaryFragment(
                id="cap-apis",
                text="desenvolvimento de APIs REST",
                terms=("REST APIs", "Backend"),
            ),
            SummaryFragment(
                id="cap-ia",
                text="integração de soluções de Inteligência Artificial e Machine Learning",
                terms=("Machine Learning", "LLMs", "RAG", "Chatbots"),
            ),
            SummaryFragment(id="cap-cicd", text="CI/CD", terms=("CI/CD", "DevOps")),
            SummaryFragment(id="cap-cloud", text="Cloud Computing", terms=("Cloud", "Azure", "AWS")),
            SummaryFragment(
                id="cap-frontend",
                text="construção de interfaces com foco em UI/UX e usabilidade",
                terms=("Frontend", "UI/UX", "Usabilidade", "React", "Next.js"),
            ),
            SummaryFragment(
                id="cap-infra",
                text="infraestrutura e self-hosting de aplicações em nuvem",
                terms=("Self-hosting", "Azure", "DevOps", "Docker"),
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
            "Desenvolvedor Full Stack com experiência no desenvolvimento e evolução de "
            "aplicações web, atuando em frontend e backend com foco em segurança, "
            "performance, escalabilidade e boas práticas de engenharia de software."
        ),
    ),
)
