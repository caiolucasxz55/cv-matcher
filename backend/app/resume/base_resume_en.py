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
        "Full Stack Developer experienced in Python/FastAPI and Next.js/TypeScript, "
        "working from frontend to cloud infrastructure. At Inoltra-Tech, I built "
        "and deployed on Microsoft Azure a RAG architecture that cut LLM token "
        "costs by about 70%. In personal projects, I apply machine learning to "
        "business problems such as bank reconciliation and anomaly detection."
    ),
    experience=(
        ResumeExperience(
            id="exp-inoltra",
            role="Junior Full Stack Developer",
            company="Inoltra-Tech",
            location="São Paulo, Brazil",
            period="Jan 2026 – Nov 2026",
            current=False,
            bullets=(
                ResumeExperienceBullet(
                    id="exp-inoltra-b3",
                    text=(
                        "Cut token costs on the company's main platform by about 70% with a RAG "
                        "architecture integrated with chatbots and LLMs, which I also deployed and "
                        "self-hosted on Microsoft Azure."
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
                        "Built the frontend of a research and analytics platform used by hundreds "
                        "of users from the ground up with Next.js and TypeScript, continuously "
                        "improving its UI/UX and usability."
                    ),
                    terms=("Frontend", "Next.js", "React", "TypeScript", "UI/UX", "Usabilidade"),
                ),
                ResumeExperienceBullet(
                    id="exp-inoltra-b2",
                    text=(
                        "Implemented authentication and access control in the Python/FastAPI "
                        "backend, and developed and optimized platform features and business rules."
                    ),
                    terms=("Backend", "Python", "FastAPI", "Segurança", "Performance"),
                ),
                ResumeExperienceBullet(
                    id="exp-inoltra-b4",
                    text=(
                        "Integrated a commercial Eye Tracking technology into the platform, "
                        "enabling heatmaps and UX analysis based on users' gaze."
                    ),
                    terms=("Eye Tracking", "Integração de APIs", "UI/UX"),
                ),
                ResumeExperienceBullet(
                    id="exp-inoltra-b5",
                    text=(
                        "Improved CI/CD pipelines with GitHub Actions alongside the team, "
                        "standardizing the delivery workflow and reducing production failures."
                    ),
                    terms=("CI/CD", "GitHub Actions", "DevOps", "Segurança"),
                ),
            ),
        ),
    ),
    projects=(
        ResumeProject(
            id="proj-bank-recon",
            name="Bank Reconciliation — Bank Reconciliation and Anomaly Detection",
            description=(
                "Full stack platform that reconciles bank statements (OFX/CSV) with "
                "invoices (Brazilian NF-e) and ranks unusual transactions for analyst "
                "review."
            ),
            terms=("Backend", "Frontend", "Machine Learning", "Python", "FastAPI", "Next.js"),
            bullets=(
                ResumeProjectBullet(
                    id="proj-bank-recon-b1",
                    text=(
                        "Built a 3-layer reconciliation engine (exact, tolerant and multi-invoice "
                        "payments), reaching 99.7% accuracy against a ground truth of 608 synthetic "
                        "transactions."
                    ),
                    terms=("Python", "Backend", "Arquitetura de Software"),
                ),
                ResumeProjectBullet(
                    id="proj-bank-recon-b2",
                    text=(
                        "Implemented anomaly detection with Isolation Forest (scikit-learn) and "
                        "explainable reasons, prioritizing suspicious cases with ~10x the precision "
                        "of a random sample."
                    ),
                    terms=("Machine Learning", "Python"),
                ),
                ResumeProjectBullet(
                    id="proj-bank-recon-b3",
                    text=(
                        "Developed the REST API in FastAPI with PostgreSQL and Alembic migrations, "
                        "plus a Next.js/TypeScript interface to import files and approve or reject "
                        "suggestions."
                    ),
                    terms=("FastAPI", "REST APIs", "PostgreSQL", "Next.js", "TypeScript", "Backend", "Frontend"),
                ),
                ResumeProjectBullet(
                    id="proj-bank-recon-b4",
                    text=(
                        "Ensured quality with 330+ automated tests (pytest and Vitest) and GitHub "
                        "Actions CI that validates lint, build and the Docker Compose environment."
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
            period="Graduated: Jul 2026",
        ),
    ),
    courses=(
        ResumeCourse(
            id="course-java-spring",
            name="Backend Development with Java and Spring Boot",
            institution="Alura",
            terms=("Java", "Spring Boot", "Backend"),
        ),
        ResumeCourse(
            id="course-react-ts",
            name="Web Development with React and TypeScript",
            institution="Alura",
            terms=("React", "TypeScript", "Frontend"),
        ),
        ResumeCourse(
            id="course-node-api",
            name="API Development with Node.js",
            institution="Alura",
            terms=("Node.js", "REST APIs", "Backend"),
        ),
        ResumeCourse(
            id="course-python-ia",
            name="Python for Artificial Intelligence",
            institution="Alura",
            terms=("Python", "Machine Learning"),
        ),
        ResumeCourse(
            id="course-azure",
            name="Cloud Computing Fundamentals with Microsoft Azure",
            institution="Alura",
            terms=("Azure", "Cloud"),
        ),
    ),
    languages=(
        ResumeLanguage(name="English", level="Advanced"),
    ),
    # Fragmentos aprovados para recomposicao do resumo — traducao do
    # summary_template original. Todo texto abaixo e derivado diretamente do
    # resumo profissional e das experiencias/projetos acima.
    summary_template=ResumeSummaryTemplate(
        role="Full Stack Developer",
        opening="working from frontend to cloud infrastructure with",
        capabilities=(
            SummaryFragment(
                id="cap-ia",
                text="a RAG architecture for LLMs that cut token costs by about 70%",
                terms=("Machine Learning", "LLMs", "RAG", "Chatbots"),
            ),
            SummaryFragment(
                id="cap-frontend",
                text="a frontend built from scratch with a focus on UI/UX",
                terms=("Frontend", "UI/UX", "Usabilidade", "React", "Next.js"),
            ),
            SummaryFragment(
                id="cap-apis",
                text="REST APIs for backend business rules",
                terms=("REST APIs", "Backend"),
            ),
            SummaryFragment(
                id="cap-cicd",
                text="CI/CD pipelines with GitHub Actions",
                terms=("CI/CD", "DevOps", "GitHub Actions"),
            ),
            SummaryFragment(
                id="cap-infra",
                text="self-hosting an AI solution on Microsoft Azure",
                terms=("Self-hosting", "Azure", "DevOps", "Docker"),
            ),
            SummaryFragment(
                id="cap-cloud",
                text="Cloud Computing on Microsoft Azure",
                terms=("Cloud", "Azure", "AWS"),
            ),
            SummaryFragment(
                id="cap-ml",
                text="machine learning applied to financial anomaly detection",
                terms=("Machine Learning",),
            ),
            SummaryFragment(
                id="cap-testes",
                text="automated testing (pytest/Vitest)",
                terms=("Testes",),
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
            "Full Stack Developer working from frontend to cloud infrastructure, with "
            "experience in RAG architecture, CI/CD pipelines and machine learning "
            "applied to business problems."
        ),
    ),
)
