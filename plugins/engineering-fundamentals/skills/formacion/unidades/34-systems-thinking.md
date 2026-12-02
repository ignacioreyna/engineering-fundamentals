---
id: 34
titulo: Systems Thinking & Technical Decision Making
modulo: IX — Architecture & Engineering Judgment
track: core
prerrequisitos: [33]
curada: true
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
| L3 | Al proponer una decisión, anticipa efectos sobre otros equipos, costos e incentivos, evalúa riesgo y reversibilidad, y redacta en la sesión cómo la comunicaría (a quién, qué y por qué canal) a la audiencia adecuada. |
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

### E1 — Reasoning: objetivo trimestral de alertas [sin IA]

Para reducir incidentes, el equipo empieza a medir "cantidad de alertas por semana" y se fija el objetivo de bajarla un 50% en un trimestre. El objetivo entra en la evaluación de desempeño del equipo.

**Pregunta:** predecir qué pasa en 3 meses con la métrica y con la confiabilidad real. ¿Qué medirías en su lugar?

#### Clave

Predicción esperada:

1. **Ley de Goodhart:** cuando la métrica se convierte en objetivo, deja de medir lo que medía. La forma más barata de bajar alertas no es arreglar causas sino subir umbrales, silenciar o borrar alertas, y agruparlas.
2. **La métrica mejora y la confiabilidad no** (o empeora): incidentes que antes se detectaban temprano ahora los detectan los usuarios.
3. **Incentivo atado a evaluación de desempeño** refuerza el efecto: nadie quiere crear una alerta nueva aunque haga falta.
4. **Lazo reforzador:** menos alertas, menos visibilidad, más incidentes no detectados, más presión, más alertas silenciadas.

Qué medir en su lugar: resultados para el usuario (SLOs y su error budget, incidentes con impacto, tiempo de detección y de resolución) y calidad de las alertas (proporción de alertas accionables, alertas que no derivaron en acción), no su cantidad.

- **L3:** predice la manipulación de la métrica (1, 2) y propone medir resultados.
- **L4:** además identifica el lazo (4) y el efecto del incentivo (3), y propone métricas pareadas que se controlen entre sí (ej. alertas accionables junto con tiempo de detección).

**Repregunta:** si el objetivo atado a la evaluación de desempeño fuera "bajar a la mitad el tiempo de detección de incidentes", ¿desaparece el problema? → **Esperado:** mejora, porque mide un resultado, pero Goodhart aplica a cualquier métrica convertida en objetivo: se puede mover cuándo se registra el inicio del incidente, dejar de declarar incidentes, o sobrealertar (más alertas detectan antes pero generan fatiga y alertas ignoradas). La respuesta es parear métricas que se controlen entre sí (detección, alertas accionables, incidentes reportados por usuarios) y no atar una sola a la evaluación.

### E2 — Diagnosis: memo sobre los tests de integración

Memo de decisión enviado al equipo:

> **Propuesta: correr los tests de integración solo en el build nocturno**
>
> El pipeline de CI de cada PR tarda 25 minutos, de los cuales 18 son tests de integración. Proponemos sacarlos del pipeline de PR y correrlos una vez por noche sobre `main`. Esto baja el tiempo de CI de PR a 7 minutos (-72%) y ahorra aproximadamente 300 USD por mes de runners. Los tests unitarios siguen corriendo en cada PR. Si el build nocturno falla, el equipo lo revisa a la mañana. Se aplica desde el lunes.

**Pregunta:** encontrar los efectos de segundo orden y los huecos del memo, y decir qué condiciones pondrías para aprobarlo.

#### Clave

Problemas plantados:

1. **Atribución de fallas:** si el build nocturno falla, hay 10-30 PRs mergeados ese día; encontrar cuál rompió cuesta horas y nadie es dueño claro ("el equipo lo revisa" no tiene responsable).
2. **`main` roto más seguido:** los errores de integración llegan a `main` y bloquean a todos los que deployan o ramifican al otro día.
3. **Costo trasladado, no eliminado:** se ahorran 18 minutos por PR pero se agregan horas de investigación cuando falla el nocturno, y los bugs se detectan más tarde, cuando son más caros de arreglar.
4. **Normalización del rojo:** si el nocturno falla seguido (incluidos tests flaky), el equipo aprende a ignorarlo y los tests de integración pierden todo valor.
5. **Métrica local:** "tiempo de CI de PR" mejora; el tiempo total hasta producción y la tasa de cambios fallidos pueden empeorar, y el memo no los mide.
6. **No explora alternativas:** paralelizar los tests de integración, correr solo los afectados por el cambio, arreglar los lentos o flaky, o correrlos en el merge queue antes de entrar a `main`.
7. **Sin criterio de reversión ni medición:** se aplica el lunes sin definir qué se mira para saber si salió bien, ni cuándo volver atrás.

Condiciones razonables para aprobar: dueño rotativo del nocturno con tiempo acotado de respuesta; medir antes y después tasa de `main` roto, tiempo hasta producción y bugs detectados después del merge; criterio explícito de reversión; probar primero alternativas que no trasladan el costo (paralelizar, merge queue).

- **L3:** encuentra al menos 5, incluidos 1, 3 y 7.
- **L4:** además propone alternativas que eliminan el costo en vez de moverlo (6) y diseña la decisión como experimento reversible con métricas pareadas.

**Repregunta:** si el memo propusiera correr los tests de integración en el merge queue (antes de entrar a `main`) en vez del build nocturno, ¿qué problemas siguen? → **Esperado:** se resuelven la atribución (1) y `main` roto (2), porque cada cambio se prueba antes de entrar. Pero el tiempo hasta mergear sigue en ~25 minutos y, si la cola serializa, limita cuántos PRs entran por día (hay que agrupar); los tests flaky ahora bloquean a todos; el costo de runners no baja; y siguen faltando medición y criterio de reversión (7).

### E3 — Implementation: mapear el sistema

Caso: un equipo apagó el ambiente de staging para ahorrar 2.000 USD por mes. Dos meses después, los incidentes en producción por cambios mal probados se duplicaron, y el equipo dedica más tiempo a resolverlos.

Construir un mapa causal del sistema (diagrama de lazos en Mermaid, o una lista de relaciones "A aumenta/disminuye B"): variables, lazos reforzadores y balanceadores, y qué información faltaba al decidir. Después, escribir un memo de una página que proponga qué hacer ahora, con la métrica que permitiría saber si funcionó. Se puede usar IA para el diagrama y como stakeholder escéptico del memo.

#### Clave

Variables y relaciones esperadas (como mínimo):

- Ambiente de staging disponible → (−) cambios probados directamente en producción.
- Cambios sin probar → (+) incidentes en producción.
- Incidentes → (+) tiempo del equipo en resolverlos → (−) tiempo para mejoras de calidad (tests, automatización) → (+) cambios sin probar. **Lazo reforzador:** menos tiempo para calidad genera más incidentes, que dejan menos tiempo.
- Incidentes → (+) presión para ir más rápido → (+) atajos → (+) incidentes (otro reforzador).
- Costo de infraestructura → (+) presión por recortar → (−) staging (el lazo balanceador original de la decisión, que solo miraba el costo visible).

Información que faltaba al decidir: costo de los incidentes (horas del equipo, impacto en usuarios), cuántos cambios se validaban en staging, alternativas más baratas.

El memo debe tener: recomendación concreta (por ejemplo, staging efímero por PR o encendido solo en horario laboral, que conserva la mayor parte del ahorro), costo comparado con el de los incidentes, métrica de éxito (incidentes por cambio o tasa de cambios fallidos vuelve a la línea base) y punto de revisión.

- **L3:** identifica el lazo reforzador entre incidentes y tiempo para calidad, y el costo oculto.
- **L4:** además propone una opción que no es binaria (ni "staging completo" ni "nada") y una métrica normalizada por cantidad de cambios, no un conteo absoluto.

### E4 — Defense: decidir sin toda la información

Hay que elegir entre dos proveedores para un componente crítico (por ejemplo, la herramienta de orquestación de pipelines). Hay dos semanas de plazo y la información es incompleta: no se sabe cómo escala cada uno con el volumen real ni cuánto costará operar cada uno. Defender cómo decidís.

#### Clave

Una buena defensa cubre:

1. **Clasificar la decisión:** ¿qué tan cara es de revertir? Si el lock-in es alto, merece más rigor; si es reversible, decidir rápido y ajustar.
2. **Identificar la incertidumbre que más pesa:** de todo lo desconocido, cuál cambiaría la decisión (por ejemplo, escala con el volumen real). Las demás no merecen el tiempo.
3. **Experimento barato y acotado:** prueba de concepto con el caso más exigente real (no un "hola mundo"), con criterios de éxito definidos antes de empezar, dentro de las dos semanas.
4. **Preservar la opción de cambiar:** aislar el componente detrás de una interfaz propia, no esparcir llamadas al proveedor por todo el código, evitar features exclusivas que no se necesitan.
5. **Criterios explícitos y por escrito:** qué tiene que pasar para elegir A o B, y qué señal haría revisar la decisión después (ej. costo mensual arriba de X, latencia arriba de Y).
6. **Comunicar el nivel de confianza:** decidir con la información disponible y decir qué no se sabe, en vez de esperar certeza.

- **L3:** cubre 2, 3 y 5.
- **L4:** además ajusta el rigor según la reversibilidad (1), diseña la salida (4) y comunica la incertidumbre (6).

## Recursos

- Donella Meadows, *Thinking in Systems*.
- Will Larson, *An Elegant Puzzle* y *Staff Engineer*.
- Annie Duke, *Thinking in Bets*.
- Tanya Reilly, *The Staff Engineer's Path*.
- Google SRE, *Site Reliability Engineering* (postmortems sin culpa).

## Vehículos tecnológicos

RFCs y memos de decisión, ADRs, postmortems, dashboards de costo y lineage para ver efectos sistémicos, Claude Code como contraparte para contrastar argumentos.
