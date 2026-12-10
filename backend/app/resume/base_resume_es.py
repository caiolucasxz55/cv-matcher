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
        "Desarrollador Full Stack con experiencia en el desarrollo y evolución de "
        "aplicaciones web utilizando Python, FastAPI, Next.js y TypeScript. "
        "Experiencia en el desarrollo de APIs REST, integración de soluciones de "
        "Inteligencia Artificial y Machine Learning, CI/CD y Cloud Computing. "
        "Enfoque en seguridad, rendimiento, escalabilidad y buenas prácticas de "
        "ingeniería de software."
    ),
    experience=(
        ResumeExperience(
            id="exp-inoltra",
            role="Desarrollador Full Stack Júnior",
            company="Inoltra-Tech",
            location="São Paulo, Brasil",
            period="Ene 2026 – Ago 2026",
            current=False,
            bullets=(
                ResumeExperienceBullet(
                    id="exp-inoltra-b1",
                    text=(
                        "Responsable del desarrollo completo del frontend de una de las "
                        "principales soluciones de la empresa, mejorando la UI/UX, la "
                        "usabilidad y la experiencia de los usuarios desde la "
                        "estructuración inicial hasta la evolución continua del producto."
                    ),
                    terms=("Frontend", "UI/UX", "Usabilidade"),
                ),
                ResumeExperienceBullet(
                    id="exp-inoltra-b2",
                    text=(
                        "Desarrollo y optimización de funcionalidades y reglas de "
                        "negocio en el backend con Python/FastAPI, priorizando la "
                        "seguridad, el rendimiento y la confiabilidad."
                    ),
                    terms=("Backend", "Python", "FastAPI", "Segurança", "Performance"),
                ),
                ResumeExperienceBullet(
                    id="exp-inoltra-b3",
                    text=(
                        "Desarrollo de arquitectura RAG (Retrieval-Augmented Generation) "
                        "integrada con chatbots y modelos de IA, reduciendo "
                        "significativamente el consumo y el costo de tokens de la "
                        "principal solución de la empresa."
                    ),
                    terms=("RAG", "Chatbots", "LLMs", "Machine Learning", "Arquitetura de Software"),
                ),
                ResumeExperienceBullet(
                    id="exp-inoltra-b4",
                    text=(
                        "Integración de tecnología comercial de Eye Tracking a la "
                        "plataforma, añadiendo una funcionalidad innovadora y "
                        "diferencial al producto."
                    ),
                    terms=("Eye Tracking", "Integração de APIs"),
                ),
                ResumeExperienceBullet(
                    id="exp-inoltra-b5",
                    text=(
                        "Contribución en la evolución de los procesos de CI/CD, "
                        "aumentando la seguridad, la estandarización y la "
                        "confiabilidad del flujo de desarrollo y entrega en equipo."
                    ),
                    terms=("CI/CD", "DevOps", "Segurança"),
                ),
                ResumeExperienceBullet(
                    id="exp-inoltra-b6",
                    text=(
                        "Implementación y self-hosting de la solución de IA/RAG en "
                        "Microsoft Azure, trabajando en la infraestructura y en los "
                        "requisitos de DevOps, seguridad y despliegue necesarios para "
                        "su operación."
                    ),
                    terms=("Azure", "Self-hosting", "DevOps", "RAG", "Segurança", "Cloud"),
                ),
            ),
        ),
    ),
    projects=(
        ResumeProject(
            id="proj-smart-guide",
            name="Smart Guide — Planificador de Rutas del Metro de São Paulo",
            description=(
                "Aplicación web interactiva que facilita la planificación de rutas en "
                "el sistema de metro de São Paulo. Con enfoque en accesibilidad y "
                "usabilidad, permite visualizar estaciones, calcular rutas eficientes, "
                "guardar trayectos favoritos y consultar información detallada de cada "
                "estación."
            ),
            terms=("Frontend", "Usabilidade", "Acessibilidade"),
            bullets=(
                ResumeProjectBullet(
                    id="proj-smart-guide-b1",
                    text="Frontend desarrollado en React y Next.js, con JavaScript.",
                    terms=("React", "Next.js", "JavaScript", "Frontend"),
                ),
                ResumeProjectBullet(
                    id="proj-smart-guide-b2",
                    text="Backend en Java con Spring Boot.",
                    terms=("Java", "Spring Boot", "Backend"),
                ),
                ResumeProjectBullet(
                    id="proj-smart-guide-b3",
                    text="Código versionado con Git.",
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
            period="Finalización: Jul 2026",
        ),
    ),
    courses=(
        ResumeCourse(
            id="course-java-spring",
            name="Desarrollo Backend con Java y Spring Boot",
            terms=("Java", "Spring Boot", "Backend"),
        ),
        ResumeCourse(
            id="course-react-ts",
            name="Desarrollo Web con React y TypeScript",
            terms=("React", "TypeScript", "Frontend"),
        ),
        ResumeCourse(
            id="course-node-api",
            name="Desarrollo de APIs con Node.js",
            terms=("Node.js", "REST APIs", "Backend"),
        ),
        ResumeCourse(
            id="course-python-ia",
            name="Python aplicado a la Inteligencia Artificial",
            terms=("Python", "Machine Learning"),
        ),
        ResumeCourse(
            id="course-azure",
            name="Fundamentos de Cloud Computing con Microsoft Azure",
            terms=("Azure", "Cloud"),
        ),
    ),
    languages=(
        ResumeLanguage(name="Inglés", level="Avanzado"),
    ),
    # Fragmentos aprobados para recomposicion del resumen — traduccion del
    # summary_template original. Todo el texto de abajo deriva directamente
    # del resumen profesional de arriba.
    summary_template=ResumeSummaryTemplate(
        role="Desarrollador Full Stack",
        opening="con experiencia en el desarrollo y evolución de aplicaciones web utilizando",
        capabilities=(
            SummaryFragment(
                id="cap-apis",
                text="desarrollo de APIs REST",
                terms=("REST APIs", "Backend"),
            ),
            SummaryFragment(
                id="cap-ia",
                text="integración de soluciones de Inteligencia Artificial y Machine Learning",
                terms=("Machine Learning", "LLMs", "RAG", "Chatbots"),
            ),
            SummaryFragment(id="cap-cicd", text="CI/CD", terms=("CI/CD", "DevOps")),
            SummaryFragment(id="cap-cloud", text="Cloud Computing", terms=("Cloud", "Azure", "AWS")),
            SummaryFragment(
                id="cap-frontend",
                text="construcción de interfaces con enfoque en UI/UX y usabilidad",
                terms=("Frontend", "UI/UX", "Usabilidade", "React", "Next.js"),
            ),
            SummaryFragment(
                id="cap-infra",
                text="infraestructura y self-hosting de aplicaciones en la nube",
                terms=("Self-hosting", "Azure", "DevOps", "Docker"),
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
            "Desarrollador Full Stack con experiencia en el desarrollo y evolución "
            "de aplicaciones web, trabajando en frontend y backend con enfoque en "
            "seguridad, rendimiento, escalabilidad y buenas prácticas de "
            "ingeniería de software."
        ),
    ),
)
