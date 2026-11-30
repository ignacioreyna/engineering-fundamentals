---
id: 31
titulo: AI Systems Architecture
modulo: VIII — AI Engineering & AI-Assisted Development
track: complementaria
prerrequisitos: [08, 30]
curada: false
---

# 31 · AI Systems Architecture

## Por qué importa en la era de la IA

Meter un LLM dentro de un sistema introduce un componente probabilístico, con costo y latencia variables, que puede fallar de formas nuevas. La arquitectura decide qué decisiones se le delegan, cuáles quedan en código determinístico, cómo se mide si funciona y qué pasa cuando se equivoca.

## Temas

- Retrieval-Augmented Generation.
- Tool calling.
- Agents.
- Structured outputs.
- Workflows determinísticos y probabilísticos.
- Evaluations.
- Guardrails.
- Human-in-the-loop.
- Cost, latency y quality trade-offs.

## Criterio de skip (L3)

Puede diseñar un sistema que incorpore IA sin delegarle decisiones que requieran garantías determinísticas.

## Rúbrica

| Nivel | Evidencia observable |
|-------|----------------------|
| L0 | Diseña "un agente que hace todo" sin límites, evaluación ni manejo de errores. |
| L1 | Explica tool calling, RAG, structured outputs y qué es un set de evaluación. |
| L2 | Arma un flujo con LLM y tools que funciona en el caso feliz, pero sin evaluaciones ni guardrails. |
| L3 | Separa lo determinístico de lo probabilístico, define evaluaciones antes de iterar el prompt, valida outputs estructurados, limita los permisos de las tools y pone humanos en las acciones irreversibles. |
| L4 | Elige entre workflow fijo y agente autónomo según el problema, razona costo/latencia/calidad con datos de evaluación, y diseña cómo evoluciona el sistema cuando cambia el modelo. |

## Preguntas de diagnóstico

1. **(L1)** ¿Qué es tool calling y quién ejecuta la tool?
   - *Buscar:* el modelo emite una llamada estructurada; la ejecuta la aplicación, que devuelve el resultado al modelo. El modelo no ejecuta nada.
2. **(L2)** ¿Cuándo usarías un workflow fijo (pasos definidos en código) en vez de un agente que decide sus pasos?
   - *Buscar:* workflow cuando los pasos son conocidos y se necesita predictibilidad; agente cuando el camino depende del caso y se tolera variabilidad.
3. **(L3)** Un agente puede ejecutar SQL contra el warehouse para responder preguntas de negocio. ¿Qué controles ponés?
   - *Buscar:* rol de solo lectura con permisos mínimos (en la base, no en el prompt), límites de filas/costo/timeout, sin acceso a PII, logging de queries, evaluación de respuestas.
4. **(L3)** ¿Cómo sabés si un cambio de prompt mejoró o empeoró el sistema?
   - *Buscar:* set de evaluación fijo con casos representativos y bordes, métricas definidas (exactitud, formato, costo), correr antes y después; no alcanza con probar dos ejemplos a mano.
5. **(L4)** Un sistema RAG responde mal ciertas preguntas. ¿Cómo separás si el problema es el retrieval o la generación?
   - *Buscar:* evaluar el retrieval por separado (¿el documento correcto estaba en el contexto?), y la generación dado el contexto correcto.
6. **(L4)** ¿Qué decisiones nunca le delegarías al modelo en un sistema de pagos?
   - *Buscar:* montos, autorizaciones, cálculos y validaciones que requieren exactitud y auditoría; el modelo puede clasificar o redactar, el código decide y valida.

## Ejercicios

### E1 — Reasoning: ¿dónde está la garantía?

Diseño propuesto: un agente lee mails de clientes pidiendo reintegros, decide si corresponden y ejecuta el reintegro vía una tool. **Marcá qué partes son determinísticas, cuáles probabilísticas y dónde falta una garantía.**

**Qué buscar:** la decisión de reintegro y el monto tienen que validarse con reglas en código; el modelo puede extraer y clasificar; la ejecución requiere aprobación humana o límites estrictos; idempotencia de la tool; registro de auditoría.

### E2 — Diagnosis: el output que rompe el parser

Un pipeline le pide al modelo un JSON con `categoria` y `prioridad`. El 2% de las veces falla el parseo y el pipeline se cae. Proponer qué cambiar y en qué orden.

**Qué buscar:** structured outputs o tool calling con esquema, validación con esquema y reintento acotado, valor por defecto o cola de revisión ante falla, métrica de tasa de falla; no "pedirle más fuerte en el prompt".

### E3 — Implementation: evaluaciones primero

Construir un clasificador de tickets con un LLM (vía API o Claude Code) y, antes de iterar el prompt, un set de 30-50 casos etiquetados con casos borde. Medir exactitud, costo y latencia por versión del prompt y documentar al menos dos iteraciones.

**Qué buscar:** el set existe antes de iterar; casos borde deliberados; comparación numérica entre versiones; análisis de errores por tipo.

### E4 — Defense: agente o workflow

Para el proyecto P7 (agente sobre plataforma de datos) defender: qué tools expone, con qué permisos, qué se evalúa, dónde hay humano en el loop, y qué pasa si el proveedor cambia la versión del modelo.

**Qué buscar:** mínimo privilegio en la capa de datos, evaluación como gate de cambios, versionado de prompt y modelo, presupuesto de costo/latencia explícito.

## Recursos

- Anthropic, "Building effective agents" (blog de ingeniería).
- Anthropic, "Effective context engineering for AI agents" (blog de ingeniería).
- Documentación de Anthropic sobre tool use, structured outputs y evaluaciones.
- Chip Huyen, *AI Engineering*.
- OWASP, "Top 10 for Large Language Model Applications".

## Vehículos tecnológicos

Claude API (tool use, structured outputs), Model Context Protocol (MCP), Claude Agent SDK, frameworks de evaluación, vector stores para RAG.
