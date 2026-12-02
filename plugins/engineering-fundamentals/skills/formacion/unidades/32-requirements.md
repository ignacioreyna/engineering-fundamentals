---
id: 32
titulo: Requirements & Problem Framing
modulo: IX — Architecture & Engineering Judgment
track: core
prerrequisitos: []
curada: true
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

### E1 — Reasoning: pedido de clientes perdidos [sin IA]

Pedido textual de un gerente: "Necesitamos saber cuántos clientes perdimos el mes pasado, para mañana".

**Pregunta:** listar todas las ambigüedades y, para cada una, cómo cambia la implementación según la respuesta. Después, ordenarlas: ¿cuáles hay que resolver sí o sí antes de mañana y cuáles se pueden asumir y explicitar?

#### Clave

Ambigüedades esperadas:

1. **"Cliente":** cualquier registrado, solo los que alguna vez transaccionaron, solo los activos al inicio del mes. Cambia el denominador y el universo.
2. **"Perdido":** baja explícita (cerró la cuenta) vs. inactividad (sin transacciones en N días). Si es inactividad, hay que fijar N, y con N = 30 un cliente "perdido" en el mes pasado puede no haberse perdido todavía de verdad.
3. **"Mes pasado":** mes calendario o últimos 30 días; zona horaria del corte.
4. **Reactivados:** ¿un cliente que se fue y volvió en el mismo mes cuenta?
5. **Neto o bruto:** ¿solo los perdidos o el balance contra los ganados?
6. **Número absoluto o tasa:** 1.000 perdidos dice poco sin la base.
7. **Desagregación:** total o por segmento, canal, producto.
8. **Para qué decisión:** es la pregunta que ordena todas las anteriores (¿evaluar una campaña de retención? ¿reportar a dirección?).
9. **Fuente de verdad y precisión aceptable** dado el plazo de un día.

Orden: hay que resolver sí o sí la definición de "perdido" (2) y la decisión que se toma (8), porque cambian el resultado por completo y una pregunta de cinco minutos las resuelve. El resto se puede asumir con un default razonable y explicitarlo en la entrega ("mes calendario, hora Argentina, sin contar reactivados; si necesitás otra definición, se recalcula en una hora").

- **L3:** encuentra al menos 6, incluidos 1, 2 y 8, y explica el impacto de cada uno.
- **L4:** además prioriza qué preguntar y qué asumir, y propone entregar con supuestos explícitos en vez de bloquear.

**Repregunta:** si el gerente aclara "es para decidir a quién llamar esta semana con una oferta de retención", ¿qué ambigüedades cambian de prioridad y qué cambia en el entregable? → **Esperado:** el entregable deja de ser un número y pasa a ser una lista accionable de clientes. "Perdido" tiene que definirse como algo todavía recuperable (inactividad reciente o señales de riesgo, no bajas ya cerradas); neto/bruto y tasa dejan de importar; aparecen preguntas nuevas: permiso para contactar, datos de contacto (PII) y a quién se le entrega la lista. Quien solo repite la lista original sin reordenarla no entendió que la decisión ordena las ambigüedades.

### E2 — Diagnosis: ticket del tablero de usuarios activos

Ticket recibido:

> **Título:** Tablero de usuarios activos
>
> **Descripción:** Queremos un tablero en tiempo real con la cantidad de usuarios activos, para que todo el equipo comercial pueda seguir el crecimiento. El tablero tiene que mostrar todos los usuarios, incluyendo nombre, email y teléfono para que comerciales puedan contactarlos. Los datos se actualizan una vez por día a la madrugada desde el warehouse. Tiene que ser rápido y los números tienen que ser correctos. Usar la misma definición de usuario activo que el reporte de Finanzas, pero sin contar a los usuarios que solo entraron a la app sin operar.
>
> **Criterio de aceptación:** el tablero funciona y los usuarios están contentos.

**Pregunta:** encontrar todos los problemas de la especificación y reescribirla como una spec verificable. Indicar qué hay que preguntarle a quién.

#### Clave

Problemas plantados:

1. **Contradicción de frescura:** "tiempo real" vs. "se actualiza una vez por día". Hay que preguntar qué decisión se toma y con qué frecuencia; probablemente diario alcanza.
2. **Contradicción de definición:** "la misma definición que Finanzas" vs. "sin contar a los que solo entraron sin operar". O es la de Finanzas o es otra; si es otra, necesita otro nombre y un dueño.
3. **PII con audiencia amplia:** nombre, email y teléfono visibles para "todo el equipo comercial". Requiere revisar con quien gobierna los datos personales: quién necesita contactar, si alcanza con un listado acotado y con acceso controlado, si la base legal permite usar esos datos para contacto comercial.
4. **Dos productos en uno:** una métrica agregada de seguimiento y un listado operativo de contactos. Tienen audiencias, permisos y frescura distintos.
5. **"Todos los usuarios" en un tablero:** un listado de todos los usuarios no es un tablero; no escala ni es usable.
6. **No verificable:** "rápido" (sin umbral), "los números tienen que ser correctos" (¿contra qué? ¿reconciliados con qué fuente?).
7. **Criterio de aceptación vacío:** "funciona y los usuarios están contentos" no se puede verificar.
8. **Falta problema y métrica de éxito:** "seguir el crecimiento" no dice qué decisión se toma ni cómo se sabe si el tablero sirvió.
9. **Faltan stakeholders y fuera de alcance:** quién es el dueño de la definición, quién aprueba el acceso a PII, qué no se incluye.

Reescritura esperada (forma, no texto exacto): problema y decisión; dos entregables separados (métrica agregada y, si se aprueba, listado con acceso restringido); definición de "usuario activo" con nombre propio y dueño; frescura diaria con hora de disponibilidad; criterio de exactitud (ej. el total diario coincide con la tabla fuente); tiempo de carga con umbral; fuera de alcance explícito.

- **L3:** encuentra al menos 7, incluidas las dos contradicciones y el problema de PII, y produce criterios de aceptación verificables.
- **L4:** además separa los dos productos y propone qué resolver antes de empezar (definición, PII) y qué después (desagregaciones).

**Repregunta:** si el ticket dijera "se actualiza cada 5 minutos" en vez de "una vez por día a la madrugada", ¿desaparece el problema de frescura? → **Esperado:** desaparece la contradicción textual, no el problema. Sigue sin saberse qué decisión necesita 5 minutos ("seguir el crecimiento" es una tendencia: diario alcanza), cuesta bastante más (otra fuente o refresco continuo, no el warehouse diario) y choca con "la misma definición que Finanzas", que normalmente se calcula sobre días cerrados. El requisito de frescura sale de la decisión, no de que el texto sea coherente.

### E3 — Implementation: de "confiable" a verificable

Contexto: un pipeline diario carga las transacciones del día anterior a una tabla que Finanzas usa todos los días hábiles a las 9:00 para conciliar con el banco. El pedido es "el pipeline tiene que ser confiable". Hoy falla en silencio una o dos veces por mes y Finanzas se entera cuando los números no le cierran.

Escribir la especificación de una página: problema, stakeholders, requisitos funcionales y no funcionales, criterios de aceptación verificables, métricas de éxito, qué pasa ante una falla y fuera de alcance. Después, usarla como brief para que un agente implemente los chequeos en un prototipo (DuckDB en el sandbox) y anotar qué ambigüedades aparecieron al delegar.

#### Clave

La spec debe convertir "confiable" en al menos estas dimensiones medibles (los números son de referencia; lo que se evalúa es que existan y estén atados a la necesidad de Finanzas):

1. **Frescura:** datos del día anterior disponibles antes de las 8:00 (una hora antes del uso), en el 99% de los días hábiles del mes.
2. **Completitud:** cantidad de transacciones y suma de montos reconciliados contra la fuente, con tolerancia explícita (ej. diferencia 0 en cantidad, o una tolerancia acordada si hay transacciones en tránsito).
3. **Unicidad:** sin duplicados por ID de transacción.
4. **Detección:** si alguno de los chequeos falla, alerta a un canal con dueño antes de las 8:00; Finanzas no debe ser quien detecte la falla.
5. **Recuperación:** reproceso de un día sin duplicar (idempotente) y tiempo máximo de corrección acordado.
6. **Stakeholders:** Finanzas (usuario), equipo dueño del pipeline (on-call), dueño de la fuente.
7. **Fuera de alcance:** por ejemplo, datos intradiarios y otras tablas.
8. **Métrica de éxito:** fallas detectadas por Finanzas antes que por el equipo pasan de 1-2 por mes a 0.

Ambigüedades típicas que aparecen al delegar y que la spec debería haber resuelto: qué cuenta como "día" (zona horaria del corte), qué hacer con transacciones revertidas, contra qué fuente exacta se reconcilia.

- **L3:** cubre 1-4 con umbrales y quién se entera.
- **L4:** además define recuperación, separa la métrica de éxito de los criterios de aceptación y usa las ambigüedades del agente para corregir la spec.

### E4 — Defense: la conversión de Marketing

Un pedido urgente de Marketing: una métrica de "conversión" para una campaña que sale la semana próxima. Ya existe una métrica de conversión oficial (de Producto), pero Marketing quiere contar como convertido a quien completa el registro, mientras que la oficial cuenta a quien hace su primera operación. Defender cómo respondés: qué proponés, qué costo tiene duplicar y cómo lo comunicás.

#### Clave

Una buena respuesta cubre:

1. **Entender la necesidad:** Marketing mide el efecto de la campaña en el registro, que es lo que la campaña controla. Es una necesidad legítima, no un capricho.
2. **No son la misma métrica:** registro y primera operación son etapas distintas del embudo. El problema no es tener dos métricas, sino tener dos con el mismo nombre.
3. **Propuesta:** crear la métrica con nombre propio ("tasa de registro" o "conversión a registro"), con definición documentada y dueño en Marketing, en lugar de redefinir "conversión" o crear una "conversión v2".
4. **Costo de duplicar con el mismo nombre:** dos números distintos para "conversión" en reuniones, tiempo perdido conciliándolos, pérdida de confianza en los datos, mantenimiento doble.
5. **Urgencia:** la métrica nueva con nombre propio se puede entregar en el mismo plazo; no hace falta elegir entre rápido y prolijo.
6. **Comunicación:** por escrito a Marketing y al dueño de la métrica oficial, con las dos definiciones lado a lado y dónde se encuentra cada una.

- **L3:** cubre 1, 3, 4 y 6.
- **L4:** además reencuadra el conflicto (etapas del embudo, no definiciones rivales) y propone mostrar ambas métricas juntas en el embudo de la campaña.

## Recursos

- Karl Wiegers, Joy Beatty, *Software Requirements*.
- Eric Evans, *Domain-Driven Design* (lenguaje ubicuo y modelado del dominio).
- Gojko Adzic, *Specification by Example*.
- Google SRE, *Site Reliability Engineering* (definición de SLIs y SLOs).

## Vehículos tecnológicos

Documentos de especificación y RFCs, tickets con criterios de aceptación, tests de aceptación (BDD), Claude Code en modo de planificación para contrastar la spec contra el código.
