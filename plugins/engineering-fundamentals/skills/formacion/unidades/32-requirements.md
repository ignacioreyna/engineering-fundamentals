---
id: 32
titulo: Requirements & Problem Framing
modulo: IX — Architecture & Engineering Judgment
track: core
prerrequisitos: []
curada: false
---

# 32 · Requirements & Problem Framing

## Por qué importa en la era de la IA

Con IA, construir lo equivocado es más rápido que nunca. El cuello de botella se mueve a entender qué hay que resolver: una especificación precisa es a la vez lo que permite delegar en un agente y lo que permite verificar el resultado. Una necesidad ambigua delegada tal cual produce una solución plausible al problema incorrecto.

## Temas

- Functional y non-functional requirements.
- Domain modeling.
- Identificación de stakeholders.
- Constraints.
- Acceptance criteria.
- Gestión de ambigüedad.
- Definición de métricas de éxito.

## Criterio de skip (L3)

Puede convertir una necesidad de negocio ambigua en una especificación técnica verificable.

## Rúbrica

| Nivel | Evidencia observable |
|-------|----------------------|
| L0 | Empieza a implementar a partir del pedido tal como llegó. |
| L1 | Distingue requisitos funcionales de no funcionales y explica qué es un criterio de aceptación. |
| L2 | Hace preguntas de aclaración, pero la especificación resultante deja criterios no verificables ("rápido", "confiable") o stakeholders afuera. |
| L3 | Identifica el problema detrás del pedido, los stakeholders y las restricciones, y produce criterios de aceptación y métricas de éxito verificables, explicitando lo que queda fuera de alcance. |
| L4 | Reencuadra el problema cuando el pedido apunta a una solución equivocada, negocia alcance según valor y costo, y decide qué ambigüedad resolver ahora y cuál se puede dejar abierta. |

## Preguntas de diagnóstico

1. **(L1)** ¿Qué diferencia hay entre "el reporte muestra las ventas por región" y "el reporte carga en menos de 3 segundos"?
   - *Buscar:* funcional vs. no funcional; el segundo es verificable porque tiene un umbral.
2. **(L2)** Te piden "un dashboard de ventas en tiempo real". ¿Qué preguntás antes de diseñar?
   - *Buscar:* qué decisión se toma con el dashboard, quién lo usa, qué significa "tiempo real" para ese uso (segundos, minutos, horas), qué es una "venta" (bruta, neta, con devoluciones).
3. **(L3)** Convertí "el pipeline tiene que ser confiable" en criterios verificables.
   - *Buscar:* SLO de frescura (ej. datos de ayer disponibles a las 8 h el 99% de los días), completitud (conteos reconciliados con la fuente), tiempo de detección de fallas, qué pasa ante una falla.
4. **(L3)** ¿Cómo detectás que el pedido es una solución disfrazada de problema?
   - *Buscar:* preguntar "¿para qué?" hasta llegar a la decisión o el dolor; el pedido nombra una tecnología o una forma ("necesito una API") en vez de un resultado.
5. **(L4)** Dos stakeholders tienen definiciones distintas de "usuario activo". ¿Qué hacés?
   - *Buscar:* hacer explícito el conflicto, entender qué decisión toma cada uno, proponer definiciones con nombre distinto o una canónica con dueño; no elegir uno en silencio.

## Ejercicios

### E1 — Reasoning: el pedido ambiguo

Pedido textual: "Necesitamos saber cuántos clientes perdimos el mes pasado, para mañana". Listar todas las ambigüedades y, para cada una, cómo cambia la implementación según la respuesta.

**Qué buscar:** definición de "cliente" y de "perdido" (sin actividad N días, baja explícita), ventana temporal, para qué decisión, nivel de precisión aceptable dado el plazo, si hace falta desagregado.

### E2 — Diagnosis: la spec que no se puede verificar

Revisar esta especificación y reescribirla: "El sistema debe procesar los eventos de forma eficiente y escalable, garantizando la calidad de los datos y una buena experiencia para los analistas".

**Qué buscar:** cada adjetivo convertido en criterio medible (latencia, volumen, tests de calidad concretos, frescura), stakeholders identificados, fuera de alcance explícito.

### E3 — Implementation: de necesidad a spec

Tomar una necesidad real del trabajo (o inventada pero concreta) y producir una especificación de una página: problema, stakeholders, requisitos funcionales y no funcionales, restricciones, criterios de aceptación verificables, métricas de éxito y fuera de alcance. Después, usarla como brief para que un agente implemente un prototipo y anotar qué ambigüedades aparecieron.

**Qué buscar:** criterios que un tercero puede verificar sin preguntar; las ambigüedades que surgieron al delegar muestran qué le faltaba a la spec.

### E4 — Defense: decir que no

Un pedido urgente implica duplicar una métrica que ya existe con otra definición. Defender cómo responderías: qué proponés, qué costo tiene duplicar y cómo lo comunicás.

**Qué buscar:** entender la necesidad detrás, costo de dos definiciones (inconsistencia, mantenimiento), alternativa que resuelve la urgencia sin deuda, comunicación clara.

## Recursos

- Karl Wiegers, Joy Beatty, *Software Requirements*.
- Eric Evans, *Domain-Driven Design* (lenguaje ubicuo y modelado del dominio).
- Gojko Adzic, *Specification by Example*.
- Google SRE, *Site Reliability Engineering* (definición de SLIs y SLOs).

## Vehículos tecnológicos

Documentos de especificación y RFCs, tickets con criterios de aceptación, tests de aceptación (BDD), Claude Code en modo de planificación para contrastar la spec contra el código.
