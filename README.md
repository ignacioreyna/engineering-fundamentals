# Engineering Fundamentals for the AI Era

Programa autoservicio de formación en fundamentos de ingeniería, empaquetado como skill de Claude Code.

La premisa: con IA, los lenguajes y las tecnologías pierden peso como *objetivo* de aprendizaje, pero no como *instrumento*. El valor se desplaza a descomponer problemas, elegir abstracciones, razonar sobre sistemas, identificar trade-offs y verificar implementaciones, las haya escrito quien las haya escrito. El programa enseña esas disciplinas y usa las tecnologías como vehículo.

## Qué incluye

- **34 unidades en 9 módulos**: Computational Foundations, Software Engineering, Computer Systems, Data & Information Engineering, Distributed Systems, Infrastructure & Platform Engineering, Mathematical & Analytical Thinking, AI Engineering, Architecture & Engineering Judgment.
- **Niveles L0-L4** por unidad. Con L3 se puede saltear la unidad.
- **Diagnóstico general**: mapa estimado de las 34 unidades para decidir por dónde empezar.
- **Evaluación por unidad**: escalera de ejercicios (predicción, diagnóstico de código defectuoso, defensa de decisiones) que asigna un nivel con evidencia.
- **Sesiones de estudio** guiadas, con ejercicios en un sandbox local (Python, DuckDB).
- **Ejercicios con clave en todas las unidades**: 4 por unidad (Reasoning, Implementation, Diagnosis, Defense), con claves verificadas ejecutando el código cuando lo hay.
- **7 proyectos integradores**.

## Requisitos

- [Claude Code](https://docs.claude.com/en/docs/claude-code/overview).
- [`uv`](https://docs.astral.sh/uv/) para los ejercicios con código: instala Python 3.12 y los paquetes con las mismas versiones con las que se verificaron las claves, sin tocar tu entorno.
- [`gh`](https://cli.github.com/) autenticado, solo si lo usás sin instalar (opción 1).

## Cómo usarlo

La instalación es opcional. El skill son archivos markdown que Claude lee a demanda, así que hay tres formas de usarlo:

**1. Sin instalar nada.** Requiere [`gh`](https://cli.github.com/) autenticado. En cualquier sesión de Claude Code, pegá:

```
Leé con `gh api -H "Accept: application/vnd.github.raw" repos/ignacioreyna/engineering-fundamentals/contents/plugins/engineering-fundamentals/skills/formacion/SKILL.md` y seguilo como un skill. Quiero ver qué hay disponible.
```

Contras: hay que pedirlo en cada sesión (no se activa solo) y cada archivo que lee es una llamada a `gh`, que puede pedir permiso. Conviene `gh` y no WebFetch, que devuelve un resumen en lugar del texto literal.

**2. Clonando el repo.** Se activa solo y se actualiza con `git pull`:

```
git clone https://github.com/ignacioreyna/engineering-fundamentals.git
```

Después, una de dos:
- Abrir Claude Code dentro del repo: el skill está en `.claude/skills/formacion`.
- Disponible en cualquier proyecto: `ln -s "$PWD/engineering-fundamentals/plugins/engineering-fundamentals/skills/formacion" ~/.claude/skills/formacion`.

**3. Como plugin.** Se activa solo y se actualiza desde el marketplace:

```
/plugin marketplace add ignacioreyna/engineering-fundamentals
/plugin install engineering-fundamentals@engineering-fundamentals
```

## Uso

Hablale a Claude Code en lenguaje natural (con las opciones 2 y 3 el skill se activa solo):

- "¿qué unidades hay en el programa de formación?"
- "hagamos el diagnóstico general"
- "evaluame en la unidad 15" / "evaluame en concurrencia"
- "quiero cursar Data Modeling"
- "¿cómo vengo? ¿qué sigo?"

O invocalo directo: `/formacion` (clonado) o `/engineering-fundamentals:formacion` (plugin).

## Privacidad

El progreso se guarda en `~/.engineering-fundamentals/progreso.md`, en tu máquina. El programa no lo sube a ningún lado; como cualquier archivo que Claude lee, su contenido pasa por el modelo durante la sesión.

## Sobre la evaluación

Sirve para saber en qué capacitarse, no para certificar. La califica Claude con reglas que evitan inflar el nivel: sin pistas, respuesta antes de ejecutar, repreguntas de profundidad con respuesta esperada, una tabla fija para pasar de los resultados de cada ítem al nivel y, ante la duda, el nivel menor. Los ejercicios de razonamiento y diagnóstico se reservan para evaluar; al estudiar se practican variantes. Un nivel inflado te haría saltear justo lo que necesitabas cursar.

## Contribuir

Cada unidad es un markdown en `plugins/engineering-fundamentals/skills/formacion/unidades/`. Antes de commitear, correr:

```
python3 scripts/validate_units.py
```
