"""CURRICULO BASE — VERSAO EM ESPANHOL (ES).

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

BASE_RESUME_ES = Resume(
    id="base",
    version="BASE-v1",
    kind="base",
    locale="es",
    basics=ResumeBasics(
        name="Caio Lucas Silva Gomes",
        headline="Desarrollador Full Stack",
        location="São Paulo, Brasil",
        email="caiolucasxz55@gmail.com",
        phone="(11) 91281-7389",
        links=(
            ResumeLink(label="GitHub", url="https://github.com/caiolucasxz55"),
            ResumeLink(
                label="LinkedIn", url="https://www.linkedin.com/in/caio-lucas-a892b4324"
            ),
            ResumeLink(label="Portafolio", url="https://portifolio-caio-umber.vercel.app/"),
        ),
    ),
    summary=(
        "Desarrollador Full Stack con experiencia en Python/FastAPI y "
        "Next.js/TypeScript, que actúa desde el frontend hasta la infraestructura "
        "en la nube. En Inoltra-Tech, desarrollé e implementé en Microsoft Azure "
        "una arquitectura RAG que redujo en cerca de un 70% el costo de tokens de "
        "LLMs. En proyectos personales, aplico machine learning a problemas de "
        "negocio, como la conciliación bancaria y la detección de anomalías."
    ),
    experience=(
        ResumeExperience(
            id="exp-inoltra",
            role="Desarrollador Full Stack Júnior",
            company="Inoltra-Tech",
            location="São Paulo, Brasil",
            period="Ene 2026 – Nov 2026",
            current=False,
            bullets=(
                ResumeExperienceBullet(
                    id="exp-inoltra-b3",
                    text=(
                        "Reduje en cerca de un 70% el costo de tokens de la plataforma principal "
                        "con una arquitectura RAG integrada con chatbots y LLMs, que también "
                        "implementé y alojé (self-hosting) en Microsoft Azure."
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
                        "Desarrollé desde cero, con Next.js y TypeScript, el frontend de una "
                        "plataforma de investigación y análisis utilizada por cientos de usuarios, "
                        "mejorando continuamente su UI/UX y usabilidad."
                    ),
                    terms=("Frontend", "Next.js", "React", "TypeScript", "UI/UX", "Usabilidade"),
                ),
                ResumeExperienceBullet(
                    id="exp-inoltra-b2",
                    text=(
                        "Implementé autenticación y control de permisos en el backend con "
                        "Python/FastAPI, además de desarrollar y optimizar funcionalidades y reglas "
                        "de negocio de la plataforma."
                    ),
                    terms=("Backend", "Python", "FastAPI", "Segurança", "Performance"),
                ),
                ResumeExperienceBullet(
                    id="exp-inoltra-b4",
                    text=(
                        "Integré una tecnología comercial de Eye Tracking a la plataforma, "
                        "permitiendo generar mapas de calor y análisis de UX a partir de la mirada "
                        "de los usuarios."
                    ),
                    terms=("Eye Tracking", "Integração de APIs", "UI/UX"),
                ),
                ResumeExperienceBullet(
                    id="exp-inoltra-b5",
                    text=(
                        "Mejoré, junto al equipo, los pipelines de CI/CD con GitHub Actions, "
                        "estandarizando el flujo de entrega y reduciendo fallas en producción."
                    ),
                    terms=("CI/CD", "GitHub Actions", "DevOps", "Segurança"),
                ),
            ),
        ),
    ),
    projects=(
        ResumeProject(
            id="proj-bank-recon",
            name="Bank Reconciliation — Conciliación Bancaria y Detección de Anomalías",
            description=(
                "Plataforma full stack que concilia extractos bancarios (OFX/CSV) con "
                "facturas electrónicas (NF-e) y clasifica las transacciones inusuales para "
                "revisión de un analista."
            ),
            terms=("Backend", "Frontend", "Machine Learning", "Python", "FastAPI", "Next.js"),
            bullets=(
                ResumeProjectBullet(
                    id="proj-bank-recon-b1",
                    text=(
                        "Creé un motor de conciliación en 3 capas (exacta, tolerante y varias "
                        "facturas por pago), con 99,7% de acierto sobre un conjunto de referencia "
                        "de 608 transacciones sintéticas."
                    ),
                    terms=("Python", "Backend", "Arquitetura de Software"),
                ),
                ResumeProjectBullet(
                    id="proj-bank-recon-b2",
                    text=(
                        "Implementé detección de anomalías con Isolation Forest (scikit-learn) y "
                        "motivos explicables, priorizando casos sospechosos con una precisión ~10 "
                        "veces mayor que una muestra aleatoria."
                    ),
                    terms=("Machine Learning", "Python"),
                ),
                ResumeProjectBullet(
                    id="proj-bank-recon-b3",
                    text=(
                        "Desarrollé la API REST en FastAPI con PostgreSQL y migraciones Alembic, y "
                        "la interfaz en Next.js/TypeScript para importar archivos y aprobar o "
                        "rechazar sugerencias."
                    ),
                    terms=("FastAPI", "REST APIs", "PostgreSQL", "Next.js", "TypeScript", "Backend", "Frontend"),
                ),
                ResumeProjectBullet(
                    id="proj-bank-recon-b4",
                    text=(
                        "Garanticé la calidad con más de 330 pruebas automatizadas (pytest y "
                        "Vitest) y CI en GitHub Actions que valida lint, build y el entorno en "
                        "Docker Compose."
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
            label="Bases de datos",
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
                "Integración y entrenamiento de modelos",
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
            label="Ingeniería",
            items=(
                "Git",
                "GitHub",
                "Clean Code",
                "Arquitectura de Software",
                "Integración de APIs",
            ),
        ),
    ),
    education=(
        ResumeEducation(
            id="edu-fiap",
            degree="Tecnólogo en Análisis y Desarrollo de Sistemas",
            institution="FIAP – Centro Universitario",
            period="Finalizado en jul 2026",
        ),
    ),
    courses=(
        ResumeCourse(
            id="course-java-spring",
            name="Desarrollo Backend con Java y Spring Boot",
            institution="Alura",
            terms=("Java", "Spring Boot", "Backend"),
        ),
        ResumeCourse(
            id="course-react-ts",
            name="Desarrollo Web con React y TypeScript",
            institution="Alura",
            terms=("React", "TypeScript", "Frontend"),
        ),
        ResumeCourse(
            id="course-node-api",
            name="Desarrollo de APIs con Node.js",
            institution="Alura",
            terms=("Node.js", "REST APIs", "Backend"),
        ),
        ResumeCourse(
            id="course-python-ia",
            name="Python aplicado a la Inteligencia Artificial",
            institution="Alura",
            terms=("Python", "Machine Learning"),
        ),
        ResumeCourse(
            id="course-azure",
            name="Fundamentos de Cloud Computing con Microsoft Azure",
            institution="Alura",
            terms=("Azure", "Cloud"),
        ),
    ),
    languages=(
        ResumeLanguage(name="Inglés", level="Avanzado"),
    ),
    # Fragmentos aprobados para recomposicion del resumen — traduccion del
    # summary_template original. Todo el texto de abajo deriva directamente
    # del resumen profesional y de las experiencias/proyectos de arriba.
    summary_template=ResumeSummaryTemplate(
        role="Desarrollador Full Stack",
        opening="que actúa desde el frontend hasta la infraestructura en la nube con",
        capabilities=(
            SummaryFragment(
                id="cap-ia",
                text="arquitectura RAG para LLMs que redujo en cerca de un 70% el costo de tokens",
                terms=("Machine Learning", "LLMs", "RAG", "Chatbots"),
            ),
            SummaryFragment(
                id="cap-frontend",
                text="frontend desarrollado desde cero con enfoque en UI/UX",
                terms=("Frontend", "UI/UX", "Usabilidade", "React", "Next.js"),
            ),
            SummaryFragment(
                id="cap-apis",
                text="APIs REST para reglas de negocio en el backend",
                terms=("REST APIs", "Backend"),
            ),
            SummaryFragment(
                id="cap-cicd",
                text="pipelines de CI/CD con GitHub Actions",
                terms=("CI/CD", "DevOps", "GitHub Actions"),
            ),
            SummaryFragment(
                id="cap-infra",
                text="self-hosting de una solución de IA en Microsoft Azure",
                terms=("Self-hosting", "Azure", "DevOps", "Docker"),
            ),
            SummaryFragment(
                id="cap-cloud",
                text="Cloud Computing en Microsoft Azure",
                terms=("Cloud", "Azure", "AWS"),
            ),
            SummaryFragment(
                id="cap-ml",
                text="machine learning aplicado a la detección de anomalías financieras",
                terms=("Machine Learning",),
            ),
            SummaryFragment(
                id="cap-testes",
                text="pruebas automatizadas (pytest/Vitest)",
                terms=("Testes",),
            ),
        ),
        focus=(
            SummaryFragment(id="foc-sec", text="seguridad", terms=("Segurança",)),
            SummaryFragment(id="foc-perf", text="rendimiento", terms=("Performance",)),
            SummaryFragment(id="foc-scale", text="escalabilidad", terms=("Escalabilidade",)),
            SummaryFragment(
                id="foc-best",
                text="buenas prácticas de ingeniería de software",
                terms=("Clean Code", "Arquitetura de Software"),
            ),
        ),
        fallback=(
            "Desarrollador Full Stack que actúa desde el frontend hasta la "
            "infraestructura en la nube, con experiencia en arquitectura RAG, pipelines "
            "de CI/CD y machine learning aplicado a problemas de negocio."
        ),
    ),
)
