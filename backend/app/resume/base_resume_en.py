"""CURRICULO BASE — VERSAO EM INGLES (EN).

Traducao HUMANA, feita a mao, do currículo base oficial em português
(`app.resume.base_resume.BASE_RESUME`) — nunca gerada em tempo de execução
por IA. Mesmo princípio do resto do sistema: nada aqui pode divergir
factualmente do original — mesmas empresas, mesmas tecnologias, mesmos
períodos, mesmos `id`s de experiência/projeto/categoria/curso (para que
habilidades customizadas adicionadas via `/habilidades` continuem
mesclando pela categoria certa, independente do idioma escolhido) e os
MESMOS `terms` canônicos (os nomes de tecnologia não mudam de idioma — só o
texto ao redor deles muda).

Se o currículo base em português mudar, esta tradução precisa ser atualizada
manualmente junto — não há sincronização automática.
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

BASE_RESUME_EN = Resume(
    id="base",
    version="BASE-v1",
    kind="base",
    locale="en",
    basics=ResumeBasics(
        name="Caio Lucas Silva Gomes",
        headline="Full Stack Developer",
        location="São Paulo, Brazil",
        email="caiolucasxz55@gmail.com",
        phone="(11) 91281-7389",
        links=(
            ResumeLink(label="GitHub", url="https://github.com/caiolucasxz55"),
            ResumeLink(
                label="LinkedIn", url="https://www.linkedin.com/in/caio-lucas-a892b4324"
            ),
            ResumeLink(label="Portfolio", url="https://portifolio-caio-umber.vercel.app/"),
        ),
    ),
    summary=(
        "Full Stack Developer with experience developing and evolving web applications "
        "using Python, FastAPI, Next.js and TypeScript. Experience building REST APIs, "
        "integrating Artificial Intelligence and Machine Learning solutions, CI/CD and "
        "Cloud Computing. Focused on security, performance, scalability and software "
        "engineering best practices."
    ),
    experience=(
        ResumeExperience(
            id="exp-inoltra",
            role="Junior Full Stack Developer",
            company="Inoltra-Tech",
            location="São Paulo, Brazil",
            period="Jan 2026 – Aug 2026",
            current=False,
            bullets=(
                ResumeExperienceBullet(
                    id="exp-inoltra-b1",
                    text=(
                        "Responsible for the complete frontend development of one of the "
                        "company's main solutions, improving UI/UX, usability and user "
                        "experience from initial structuring through the product's "
                        "continuous evolution."
                    ),
                    terms=("Frontend", "UI/UX", "Usabilidade"),
                ),
                ResumeExperienceBullet(
                    id="exp-inoltra-b2",
                    text=(
                        "Development and optimization of features and business rules in "
                        "the backend with Python/FastAPI, prioritizing security, "
                        "performance and reliability."
                    ),
                    terms=("Backend", "Python", "FastAPI", "Segurança", "Performance"),
                ),
                ResumeExperienceBullet(
                    id="exp-inoltra-b3",
                    text=(
                        "Development of RAG (Retrieval-Augmented Generation) architecture "
                        "integrated with chatbots and AI models, significantly reducing "
                        "token consumption and cost for the company's main solution."
                    ),
                    terms=("RAG", "Chatbots", "LLMs", "Machine Learning", "Arquitetura de Software"),
                ),
                ResumeExperienceBullet(
                    id="exp-inoltra-b4",
                    text=(
                        "Integration of commercial Eye Tracking technology into the "
                        "platform, adding an innovative, differentiating feature to the "
                        "product."
                    ),
                    terms=("Eye Tracking", "Integração de APIs"),
                ),
                ResumeExperienceBullet(
                    id="exp-inoltra-b5",
                    text=(
                        "Contributed to the evolution of CI/CD processes, increasing "
                        "security, standardization and reliability of the team's "
                        "development and delivery workflow."
                    ),
                    terms=("CI/CD", "DevOps", "Segurança"),
                ),
                ResumeExperienceBullet(
                    id="exp-inoltra-b6",
                    text=(
                        "Implementation and self-hosting of the AI/RAG solution on "
                        "Microsoft Azure, working on the infrastructure and on the "
                        "DevOps, security and deployment requirements needed for its "
                        "operation."
                    ),
                    terms=("Azure", "Self-hosting", "DevOps", "RAG", "Segurança", "Cloud"),
                ),
            ),
        ),
    ),
    projects=(
        ResumeProject(
            id="proj-smart-guide",
            name="Smart Guide — São Paulo Metro Route Planner",
            description=(
                "Interactive web application that makes route planning easier on the "
                "São Paulo metro system. Focused on accessibility and usability, it lets "
                "users view stations, calculate efficient routes, save favorite trips and "
                "check detailed information for each station."
            ),
            terms=("Frontend", "Usabilidade", "Acessibilidade"),
            bullets=(
                ResumeProjectBullet(
                    id="proj-smart-guide-b1",
                    text="Frontend built with React and Next.js, using JavaScript.",
                    terms=("React", "Next.js", "JavaScript", "Frontend"),
                ),
                ResumeProjectBullet(
                    id="proj-smart-guide-b2",
                    text="Backend in Java with Spring Boot.",
                    terms=("Java", "Spring Boot", "Backend"),
                ),
                ResumeProjectBullet(
                    id="proj-smart-guide-b3",
                    text="Code versioned with Git.",
                    terms=("Git",),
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
            label="Databases",
            items=("PostgreSQL", "MySQL", "MongoDB", "Oracle SQL"),
        ),
        ResumeSkillCategory(
            id="skills-ai",
            label="AI / Machine Learning",
            items=(
                "LLMs",
                "RAG",
                "Chatbots",
                "Machine Learning",
                "Model integration and training",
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
            label="Engineering",
            items=(
                "Git",
                "GitHub",
                "Clean Code",
                "Software Architecture",
                "API Integration",
            ),
        ),
    ),
    education=(
        ResumeEducation(
            id="edu-fiap",
            degree="Associate Degree in Systems Analysis and Development",
            institution="FIAP – University Center",
            period="Expected graduation: Jul 2026",
        ),
    ),
    courses=(
        ResumeCourse(
            id="course-java-spring",
            name="Backend Development with Java and Spring Boot",
            terms=("Java", "Spring Boot", "Backend"),
        ),
        ResumeCourse(
            id="course-react-ts",
            name="Web Development with React and TypeScript",
            terms=("React", "TypeScript", "Frontend"),
        ),
        ResumeCourse(
            id="course-node-api",
            name="API Development with Node.js",
            terms=("Node.js", "REST APIs", "Backend"),
        ),
        ResumeCourse(
            id="course-python-ia",
            name="Python for Artificial Intelligence",
            terms=("Python", "Machine Learning"),
        ),
        ResumeCourse(
            id="course-azure",
            name="Cloud Computing Fundamentals with Microsoft Azure",
            terms=("Azure", "Cloud"),
        ),
    ),
    languages=(
        ResumeLanguage(name="English", level="Advanced"),
    ),
    # Fragmentos aprovados para recomposicao do resumo — traducao do
    # summary_template original. Todo texto abaixo e derivado diretamente do
    # resumo profissional acima.
    summary_template=ResumeSummaryTemplate(
        role="Full Stack Developer",
        opening="with experience developing and evolving web applications using",
        capabilities=(
            SummaryFragment(
                id="cap-apis",
                text="building REST APIs",
                terms=("REST APIs", "Backend"),
            ),
            SummaryFragment(
                id="cap-ia",
                text="integrating Artificial Intelligence and Machine Learning solutions",
                terms=("Machine Learning", "LLMs", "RAG", "Chatbots"),
            ),
            SummaryFragment(id="cap-cicd", text="CI/CD", terms=("CI/CD", "DevOps")),
            SummaryFragment(id="cap-cloud", text="Cloud Computing", terms=("Cloud", "Azure", "AWS")),
            SummaryFragment(
                id="cap-frontend",
                text="building interfaces focused on UI/UX and usability",
                terms=("Frontend", "UI/UX", "Usabilidade", "React", "Next.js"),
            ),
            SummaryFragment(
                id="cap-infra",
                text="infrastructure and self-hosting of cloud applications",
                terms=("Self-hosting", "Azure", "DevOps", "Docker"),
            ),
        ),
        focus=(
            SummaryFragment(id="foc-sec", text="security", terms=("Segurança",)),
            SummaryFragment(id="foc-perf", text="performance", terms=("Performance",)),
            SummaryFragment(id="foc-scale", text="scalability", terms=("Escalabilidade",)),
            SummaryFragment(
                id="foc-best",
                text="software engineering best practices",
                terms=("Clean Code", "Arquitetura de Software"),
            ),
        ),
        fallback=(
            "Full Stack Developer with experience developing and evolving web "
            "applications, working across frontend and backend with a focus on "
            "security, performance, scalability and software engineering best "
            "practices."
        ),
    ),
)
