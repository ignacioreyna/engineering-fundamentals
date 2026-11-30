# Catálogo — Engineering Fundamentals for the AI Era

34 unidades en 9 módulos. Cada unidad vive en `unidades/NN-slug.md`.

**Tracks**
- **core** — Core Engineering: lo que todo ingeniero necesita.
- **data-platform** — Data & Platform Specialization.
- **complementaria** — Complementary Specialization.

**Curada** = la unidad trae ejercicios con clave de corrección (más confiable para evaluar). Las no curadas traen preguntas de diagnóstico y semillas de ejercicios que el agente instancia en el momento.

Los prerrequisitos son orientativos, no bloqueantes.

## Módulo I — Computational Foundations

| # | Unidad | Track | Prerreq. | Curada |
|---|--------|-------|----------|--------|
| 01 | Problem Solving & Computational Thinking | core | — | no |
| 02 | Data Structures & Algorithms | core | 01 | no |
| 03 | Programming Paradigms | core | 01 | no |
| 04 | Type Systems & Language Semantics | core | 03 | no |

## Módulo II — Software Engineering

| # | Unidad | Track | Prerreq. | Curada |
|---|--------|-------|----------|--------|
| 05 | Software Design & Abstraction | core | 03 | no |
| 06 | Software Correctness & Testing | core | 05 | sí |
| 07 | Software Lifecycle & Delivery | core | 06 | no |
| 08 | Interfaces, APIs & Contracts | core | 05 | no |

## Módulo III — Computer Systems

| # | Unidad | Track | Prerreq. | Curada |
|---|--------|-------|----------|--------|
| 09 | Computer Architecture & Operating Systems | core | 02 | no |
| 10 | Concurrency & Parallelism | core | 09 | no |
| 11 | Networking Fundamentals | core | 09 | no |
| 12 | Performance Engineering | core | 09, 10 | no |

## Módulo IV — Data & Information Engineering

| # | Unidad | Track | Prerreq. | Curada |
|---|--------|-------|----------|--------|
| 13 | Data Modeling & Relational Theory | data-platform | 01 | sí |
| 14 | Storage & Database Internals | data-platform | 09, 13 | sí |
| 15 | Query Processing & Optimization | data-platform | 13, 14 | sí |
| 16 | Data Processing Semantics | data-platform | 13, 15 | sí |

## Módulo V — Distributed Systems

| # | Unidad | Track | Prerreq. | Curada |
|---|--------|-------|----------|--------|
| 17 | Distributed Computing | data-platform | 10, 15 | no |
| 18 | Distributed State & Consistency | data-platform | 11, 17 | no |
| 19 | Event-Driven Architecture | data-platform | 08, 18 | no |
| 20 | Reliability & Fault Tolerance | data-platform | 19 | sí |

## Módulo VI — Infrastructure & Platform Engineering

| # | Unidad | Track | Prerreq. | Curada |
|---|--------|-------|----------|--------|
| 21 | Infrastructure & Runtime Abstractions | data-platform | 09, 11 | no |
| 22 | Observability & Operations | data-platform | 20, 21 | sí |
| 23 | Security & Governance | core | 08, 21 | no |
| 24 | Resource Economics & FinOps | data-platform | 12, 21 | no |
| 25 | Platform as a Product | data-platform | 08, 22 | no |

## Módulo VII — Mathematical & Analytical Thinking

| # | Unidad | Track | Prerreq. | Curada |
|---|--------|-------|----------|--------|
| 26 | Probability & Statistics | complementaria | — | no |
| 27 | Mathematical Modeling & Simulation | complementaria | 26 | no |
| 28 | Machine Learning Fundamentals | complementaria | 26 | no |

## Módulo VIII — AI Engineering & AI-Assisted Development

| # | Unidad | Track | Prerreq. | Curada |
|---|--------|-------|----------|--------|
| 29 | LLM Fundamentals | core | 02 | no |
| 30 | AI-Assisted Software Engineering | core | 06, 29 | sí |
| 31 | AI Systems Architecture | complementaria | 08, 30 | no |

## Módulo IX — Architecture & Engineering Judgment

| # | Unidad | Track | Prerreq. | Curada |
|---|--------|-------|----------|--------|
| 32 | Requirements & Problem Framing | core | — | no |
| 33 | System Design & Architectural Patterns | data-platform | 05, 18, 32 | no |
| 34 | Systems Thinking & Technical Decision Making | core | 33 | no |

## Recorrido sugerido

No es lineal. Un orden razonable para alguien que arranca:

1. 01 → 02 → 03 → 05 → 06 (base para poder verificar lo que genera la IA).
2. 29 → 30 temprano: la IA se usa desde la primera unidad, así que conviene entender cómo delegar con criterio.
3. 09 → 10 → 11 → 12 (dónde y cómo corre el software).
4. Track de especialización (13 → 16, 17 → 20, 21 → 25).
5. 32 → 33 → 34 como integración, en paralelo con proyectos (`proyectos.md`).

## Prioridad formativa en la era de la IA

Mayor retorno: problem framing y razonamiento, correctness y verificación, systems thinking, arquitectura y trade-offs, fundamentos de sistemas. Menor retorno: conocimiento específico de frameworks y memorización de sintaxis o APIs. La fluidez real en al menos un lenguaje sigue siendo necesaria: no se puede evaluar una implementación que no se entiende.
