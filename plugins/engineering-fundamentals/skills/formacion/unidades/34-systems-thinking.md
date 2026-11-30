---
id: 34
titulo: Systems Thinking & Technical Decision Making
modulo: IX — Architecture & Engineering Judgment
track: core
prerrequisitos: [33]
curada: false
---

# 34 · Systems Thinking & Technical Decision Making

## Por qué importa en la era de la IA

La IA acelera la ejecución, pero no carga con las consecuencias. Las decisiones técnicas tienen efectos de segundo orden sobre costos, equipos, incentivos y otros sistemas, y alguien tiene que verlos, comunicarlos y hacerse cargo. Es lo que distingue a quien produce código de quien es dueño de un resultado.

## Temas

- Feedback loops.
- Second-order effects.
- Local vs. global optimization.
- Risk assessment.
- Reversibilidad de decisiones.
- Gestión de incertidumbre.
- Comunicación técnica.
- Engineering ownership.

## Criterio de skip (L3)

Puede defender una decisión técnica considerando sus consecuencias sistémicas, económicas y organizacionales.

## Rúbrica

| Nivel | Evidencia observable |
|-------|----------------------|
| L0 | Evalúa decisiones solo por su efecto inmediato en su propio componente. |
| L1 | Explica feedback loops, efectos de segundo orden y la diferencia entre decisiones reversibles e irreversibles. |
| L2 | Identifica consecuencias de segundo orden cuando se las preguntan, pero no las incluye por iniciativa propia al proponer algo. |
| L3 | Al proponer una decisión, anticipa efectos sobre otros equipos, costos e incentivos, evalúa riesgo y reversibilidad, y la comunica por escrito a la audiencia adecuada. |
| L4 | Ajusta la velocidad y el rigor de la decisión según su reversibilidad, decide bajo incertidumbre con experimentos baratos, y se hace cargo del resultado (incluido corregir en público). |

## Preguntas de diagnóstico

1. **(L1)** Dame un ejemplo de feedback loop en un sistema de datos.
   - *Buscar:* reforzador (más usuarios del warehouse → más costo → límites → shadow IT) o balanceador (alertas → corrección → menos alertas); identifica la variable y el lazo.
2. **(L2)** Tu equipo baja el costo de su pipeline moviendo una validación al consumidor. ¿Qué preguntás?
   - *Buscar:* optimización local: el costo se trasladó, posiblemente multiplicado por N consumidores; costo total vs. costo propio.
3. **(L3)** Proponés cambiar el formato de una tabla muy usada. ¿Qué analizás antes y cómo lo comunicás?
   - *Buscar:* consumidores conocidos y desconocidos (lineage, logs de acceso), compatibilidad o período de transición, reversibilidad, aviso escrito con fecha, motivo e impacto, canal adecuado.
4. **(L3)** ¿Qué diferencia hay entre una decisión de "puerta de una vía" y una de "dos vías"? Dame un ejemplo técnico de cada una.
   - *Buscar:* irreversible o cara de revertir (elección de modelo de datos core, borrar datos, contratos públicos) vs. reversible (flag, config, herramienta interna); rigor proporcional.
5. **(L4)** Tomaste una decisión que resultó equivocada y afectó a otro equipo. ¿Qué hacés?
   - *Buscar:* reconocerlo rápido y por escrito, mitigar, análisis sin culpa, qué cambia en el proceso; ownership no es tener razón sino hacerse cargo.

## Ejercicios

### E1 — Reasoning: la métrica que se optimiza sola

Para reducir incidentes, el equipo empieza a medir "cantidad de alertas por semana" y se fija un objetivo de bajarla un 50%. **Predecir qué pasa en 3 meses.**

**Qué buscar:** ley de Goodhart: se silencian o se suben umbrales de alertas en vez de resolver causas; la métrica mejora y la confiabilidad no. Propuesta: medir resultados (SLOs, impacto en usuarios) y alertas accionables.

### E2 — Diagnosis: el ahorro que costó caro

Un equipo apagó un cluster de staging para ahorrar costo. Dos meses después, los incidentes en producción aumentaron porque los cambios se probaban directamente ahí. Mapear el sistema: variables, lazos y qué información faltaba al decidir.

**Qué buscar:** efecto de segundo orden, costo visible vs. costo oculto (incidentes, tiempo del equipo), decisión reversible tratada sin medir el efecto, propuesta de experimento o métrica de control.

### E3 — Implementation: un memo de decisión

Elegir una decisión técnica pendiente y escribir un memo de una página para quien decide: problema, opciones, recomendación, efectos de segundo orden, riesgos y mitigación, reversibilidad, y qué se mediría para saber si fue correcta. Usar una IA para que haga de stakeholder escéptico y responder sus objeciones.

**Qué buscar:** recomendación clara (no un menú), consecuencias para otros equipos, criterio de éxito medible, adaptación al lector.

### E4 — Defense: decidir sin toda la información

Tenés que elegir entre dos proveedores para un componente crítico con información incompleta y un plazo de dos semanas. Defender cómo decidís: qué incertidumbre reducís primero, qué experimento barato hacés y cómo preservás la opción de cambiar.

**Qué buscar:** identificar la incertidumbre que más pesa, prueba de concepto acotada, capa de abstracción para reducir lock-in, criterio explícito para revisar la decisión.

## Recursos

- Donella Meadows, *Thinking in Systems*.
- Will Larson, *An Elegant Puzzle* y *Staff Engineer*.
- Annie Duke, *Thinking in Bets*.
- Tanya Reilly, *The Staff Engineer's Path*.
- Google SRE, *Site Reliability Engineering* (postmortems sin culpa).

## Vehículos tecnológicos

RFCs y memos de decisión, ADRs, postmortems, dashboards de costo y lineage para ver efectos sistémicos, Claude Code como contraparte para contrastar argumentos.
