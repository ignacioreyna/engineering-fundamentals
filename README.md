# Engineering Fundamentals for the AI Era

Programa autoservicio de formación en fundamentos de ingeniería, empaquetado como skill de Claude Code.

La premisa: con IA, los lenguajes y las tecnologías pierden peso como *objetivo* de aprendizaje, pero no como *instrumento*. El valor se desplaza a descomponer problemas, elegir abstracciones, razonar sobre sistemas, identificar trade-offs y verificar implementaciones, las haya escrito quien las haya escrito. El programa enseña esas disciplinas y usa las tecnologías como vehículo.

## Qué incluye

- **34 unidades en 9 módulos**: Computational Foundations, Software Engineering, Computer Systems, Data & Information Engineering, Distributed Systems, Infrastructure & Platform Engineering, Mathematical & Analytical Thinking, AI Engineering, Architecture & Engineering Judgment.
- **Niveles L0-L4** por unidad. Con L3 se puede saltear la unidad.
- **Diagnóstico general**: mapa estimado de las 34 unidades para decidir por dónde empezar.
- **Evaluación por unidad**: escalera de ejercicios (predicción, diagnóstico de código defectuoso, defensa de decisiones) que asigna un nivel con evidencia.
- **Sesiones de estudio** guiadas, con ejercicios en un sandbox local (Python, DuckDB).
- **8 unidades curadas** (06, 13, 14, 15, 16, 20, 22, 30) con ejercicios y claves de corrección; el resto trae rúbrica, preguntas de diagnóstico y semillas de ejercicios.
- **7 proyectos integradores**.

## Instalación

```
/plugin marketplace add ignacioreyna/engineering-fundamentals
/plugin install engineering-fundamentals@engineering-fundamentals
```

## Uso

Hablale a Claude Code en lenguaje natural:

- "¿qué unidades hay en el programa de formación?"
- "hagamos el diagnóstico general"
- "evaluame en la unidad 15" / "evaluame en concurrencia"
- "quiero cursar Data Modeling"
- "¿cómo vengo? ¿qué sigo?"

O invocalo directo: `/engineering-fundamentals:formacion`.

## Privacidad

El progreso se guarda en `~/.engineering-fundamentals/progreso.md`, en tu máquina. No se sube a ningún lado.

## Sobre la evaluación

La califica Claude siguiendo reglas estrictas (sin pistas, respuesta antes de ejecutar, repreguntas de control, ante la duda el nivel menor). Es una herramienta de desarrollo propio, no una certificación: las claves están en el repo y engañarla es fácil. El valor está en no hacerlo.

## Contribuir

Cada unidad es un markdown en `plugins/engineering-fundamentals/skills/formacion/unidades/`. Antes de commitear, correr:

```
python3 scripts/validate_units.py
```
