# Sondeo — diagnóstico general

Dos preguntas por unidad para el Protocolo A de `evaluacion.md`: una **L1-L2** (explicar o aplicar el concepto) y una **L3** (aplicarlo con autonomía o verificar). Se responden en el chat en pocos minutos. *Buscar:* describe una respuesta completa; para un `pass` alcanza con su idea central, aunque la respuesta sea breve (criterio permisivo, ver Protocolo A). No mostrarlo antes de que responda.

Ninguna repite los ejercicios E1-E4 de la unidad, que se reservan para la evaluación por unidad.

### 01 — Problem Solving & Computational Thinking
- **L1-L2:** Escribí en pseudocódigo cómo detectarías si una lista de reservas `(inicio, fin)` tiene algún solapamiento. *Buscar:* ordenar por inicio y comparar vecinos (o el enfoque cuadrático explicando su costo); que defina qué significa "solaparse" en los bordes.
- **L3:** "Necesito saber qué clientes están inactivos." Antes de escribir nada, ¿qué preguntas hacés y cómo lo convertís en un algoritmo verificable? *Buscar:* definir inactivo (sin qué evento, en qué ventana, respecto de qué fecha), qué es un cliente (alta, baja), qué hacer con los nuevos; una postcondición explícita ("clientes con alta anterior a X y sin transacciones en [X-90d, X]") y casos de prueba que salen de la definición.

### 02 — Data Structures & Algorithms
- **L1-L2:** ¿Qué complejidad tiene buscar un elemento en una lista, en un set y en una lista ordenada? *Buscar:* O(n), O(1) promedio (hash), O(log n) con búsqueda binaria.
- **L3:** Necesitás los 10 productos más vendidos de un stream de 100 millones de ventas sin guardar todo en memoria. ¿Qué estructura usás y qué complejidad tiene? *Buscar:* contar por producto en un dict (memoria O(productos distintos)) y después un heap de tamaño 10: O(n + p log 10); si los distintos tampoco entran, count-min sketch o heavy hitters aproximados.

### 03 — Programming Paradigms
- **L1-L2:** ¿Qué es una función pura? Dame un ejemplo de una que no lo es. *Buscar:* mismo input → mismo output y sin side effects; ejemplos impuros: lee la hora, escribe a disco, modifica un argumento.
- **L3:** ¿Por qué Spark exige que las funciones que pasás a `map` no dependan de variables mutables del driver? *Buscar:* se serializan y corren en otros procesos o máquinas; la mutación no vuelve al driver y los reintentos re-ejecutan la función, así que tiene que ser determinística y sin side effects.

### 04 — Type Systems & Language Semantics
- **L1-L2:** ¿Qué diferencia hay entre tipado estático y dinámico? ¿Python con type hints es estático? *Buscar:* chequeo antes de ejecutar vs. en ejecución; los hints no se aplican en runtime, los verifica una herramienta externa (mypy, pyright).
- **L3:** Una función devuelve `dict | None` y el llamador hace `resultado["id"]`. ¿Qué detecta un type checker y cómo lo modelás mejor? *Buscar:* posible `None`; narrowing con `if resultado is None`; alternativas: lanzar excepción, tipo resultado explícito, `TypedDict` o dataclass en lugar de dict.

### 05 — Software Design & Abstraction
- **L1-L2:** ¿Qué es inyección de dependencias y para qué sirve al testear? *Buscar:* recibir las dependencias desde afuera en vez de crearlas adentro; permite pasar un fake en tests y cambiar implementaciones sin tocar el código.
- **L3:** Tenés tres funciones casi idénticas que exportan a CSV, Parquet y JSON. ¿Las unificás? ¿Cómo? *Buscar:* separar lo común (obtener y transformar) de lo que varía (serialización): una función que recibe un writer o un Strategy simple; preguntar si van a cambiar juntas o por separado antes de unificar.

### 06 — Software Correctness & Testing
- **L1-L2:** Tenés `parse_amount(s: str) -> Decimal` que convierte "1.234,56" en `Decimal("1234.56")`. Listá los casos que testearías. *Buscar:* vacío, solo enteros, negativos, separadores invertidos, espacios, símbolo de moneda, muchos decimales, input inválido y qué debe pasar (error explícito); que piense en el contrato antes que en la implementación.
- **L3:** Un test usa `@patch("requests.get")` y pasa, pero en producción la función falla con timeout. ¿Qué no está probando ese test? *Buscar:* el mock reemplaza justo el comportamiento riesgoso (red, timeouts, errores, formato real de la respuesta); propone un test de integración contra un fake server o un contrato, y tests del manejo de errores con el mock lanzando excepciones.

### 07 — Software Lifecycle & Delivery
- **L1-L2:** Una librería pasa de 2.3.1 a 3.0.0. ¿Qué te dice el número según semver y qué hacés antes de actualizar? *Buscar:* MAJOR = cambio incompatible hacia atrás; leer el changelog, actualizar en un PR propio con los tests corriendo.
- **L3:** Mergeaste un cambio que rompió producción y ya hay otros dos commits encima. ¿Cómo revertís sin perder lo demás? *Buscar:* `git revert <sha>` (commit nuevo que deshace), no reescribir historia publicada; redeploy; si el cambio incluía una migración de datos, revertir el código no alcanza.

### 08 — Interfaces, APIs & Contracts
- **L1-L2:** ¿Qué código HTTP devolvés si el cliente manda un campo inválido? ¿Y si la base está caída? ¿Por qué le importa al cliente la diferencia? *Buscar:* 4xx (400/422) para errores del cliente, 5xx (500/503) para errores del servidor; el cliente reintenta los 5xx (y 429), no los 4xx.
- **L3:** `GET /orders?page=N` pagina por offset ordenando por fecha. Mientras un cliente recorre las páginas se insertan órdenes nuevas. ¿Qué ve el cliente y cómo lo diseñarías? *Buscar:* el offset se corre: aparecen duplicados (o se saltean filas si se borran); paginación por cursor (keyset) sobre un orden estable y único, por ejemplo `(created_at, id)`, con el cursor como parte del contrato.

### 09 — Computer Architecture & Operating Systems
- **L1-L2:** ¿Cuál es la diferencia entre un proceso y un thread? ¿Qué comparten los threads de un mismo proceso? *Buscar:* el proceso tiene su propio espacio de memoria; los threads comparten heap, código y file descriptors, y cada uno tiene su stack y sus registros.
- **L3:** Un job muestra 15% de CPU y mucho tiempo en I/O wait. ¿Qué hipótesis tenés y cómo las verificás? *Buscar:* limitado por I/O (disco o red), no por CPU; muchas lecturas chicas o almacenamiento lento o remoto; verificar con `iostat`/`vmstat`, `strace -c` o un profiler, y probar buffers más grandes o lectura en lotes.

### 10 — Concurrency & Parallelism
- **L1-L2:** ¿Qué diferencia hay entre concurrencia y paralelismo? Dame un ejemplo de algo concurrente que no es paralelo. *Buscar:* concurrencia = varias tareas en progreso con ejecución intercalada; paralelismo = ejecución simultánea en varios núcleos; ejemplo: un event loop de un solo thread atendiendo muchas conexiones.
- **L3:** Un proceso consume mensajes de una cola y por cada uno llama a una API externa. Pasan de 1 thread a 64, el throughput mejora poco y la API empieza a devolver 429. ¿Qué pasa y qué hacés? *Buscar:* el cuello de botella es el servicio externo, no el consumidor; sin límite de concurrencia se lo satura; limitar concurrencia (semáforo, rate limiter) y reintentar con backoff respetando el 429.

### 11 — Networking Fundamentals
- **L1-L2:** ¿Cuál es la diferencia entre latencia y ancho de banda? ¿Cuál domina al mandar 1.000 requests chicas en serie? *Buscar:* latencia = tiempo de ida y vuelta; ancho de banda = volumen por unidad de tiempo; con requests chicas en serie domina la latencia (≈ 1.000 × RTT).
- **L3:** Detrás de un load balancer, un servicio devuelve 502 de forma intermitente justo después de períodos sin tráfico. ¿Hipótesis y fix? *Buscar:* el backend cierra conexiones keep-alive ociosas antes que el LB, que las sigue creyendo vivas; el keep-alive timeout del backend tiene que ser mayor que el idle timeout del LB.

### 12 — Performance Engineering
- **L1-L2:** ¿Cómo distinguís si un programa es CPU-bound o I/O-bound? *Buscar:* CPU del proceso cerca del 100% de un núcleo (o de los que usa) vs. CPU baja con tiempo esperando; un profiler que muestra cómputo vs. llamadas bloqueantes; probar cambiando uno de los recursos.
- **L3:** Un servicio Java aumenta su memoria lentamente durante días hasta que se reinicia. ¿Cómo confirmás si es un leak y cómo lo ubicás? *Buscar:* memoria que sigue creciendo después de GC completos (no solo heap en uso); dos heap dumps separados en el tiempo y comparar qué objetos crecen; causas típicas: cachés sin límite, listeners no removidos, colecciones estáticas.

### 13 — Data Modeling & Relational Theory
- **L1-L2:** Tenés `orders` y `order_items` (1:N). ¿Cuántas filas devuelve el join? ¿Qué pasa con `sum(orders.shipping_cost)` después del join? *Buscar:* tantas filas como ítems (de órdenes con ítems); el costo de envío se suma una vez por ítem y queda inflado.
- **L3:** Un reporte de ventas por categoría de comercio cambia los números de meses pasados cada vez que un comercio cambia de rubro. ¿Qué está pasando y qué opciones tenés? *Buscar:* la dimensión guarda solo el valor actual (SCD1) y reescribe la historia; opciones: SCD2 con vigencias y join temporal, o snapshotear el atributo en el hecho; elegir según si la pregunta es "como era" o "como es hoy".

### 14 — Storage & Database Internals
- **L1-L2:** ¿Por qué agregar índices a una tabla puede empeorar el rendimiento? *Buscar:* cada escritura actualiza también cada índice; más espacio; el optimizador puede no usarlos si la consulta es poco selectiva.
- **L3:** Dos médicos de guardia; la regla es que al menos uno quede de guardia. Ambos piden la baja a la vez: cada transacción verifica "hay 2 de guardia" y se da de baja. Con snapshot isolation, ¿qué pasa? *Buscar:* write skew: cada una lee un snapshot con 2, escriben filas distintas, no hay conflicto de escritura y ambas commitean (quedan 0); evitarlo con serializable (SSI en Postgres) o `SELECT ... FOR UPDATE` sobre las filas que fundamentan la decisión.

### 15 — Query Processing & Optimization
- **L1-L2:** ¿Qué son predicate pushdown y projection pushdown, y por qué importan en un motor columnar o sobre Parquet? *Buscar:* aplicar filtros y elegir columnas lo más cerca posible del scan para leer y mover menos datos; en columnar la proyección decide qué columnas se leen y los filtros permiten saltar bloques con estadísticas min/max.
- **L3:** ¿Qué es la estimación de cardinalidad y qué pasa cuando sale muy mal? *Buscar:* el optimizador estima cuántas filas salen de cada operador con estadísticas y supuestos (uniformidad, independencia); si se equivoca puede construir el hash con el lado equivocado, elegir mal el orden de joins o un nested loop, y asignar mal la memoria (spill). Distinguir estimación mala de plan malo.

### 16 — Data Processing Semantics
- **L1-L2:** Tenés una tabla de eventos con `event_ts` y `loaded_at`. ¿Cuál usás como cursor de un incremental y por qué? *Buscar:* `loaded_at` (tiempo de ingesta) es monótono respecto de lo ya procesado; `event_ts` pierde eventos tardíos. Matiz: `loaded_at` también falla si la ingesta no es monótona (cargas paralelas, relojes).
- **L3:** Tenés que reprocesar los últimos 30 días de un modelo incremental por un bug en la lógica. ¿Qué hacés y qué puede salir mal? *Buscar:* reemplazar el rango de forma atómica (delete+insert por partición o MERGE), no duplicar, avisar o recalcular downstream, y revisar si hay estado acumulado (ej. "primer evento del usuario") que depende de datos fuera del rango.

### 17 — Distributed Computing
- **L1-L2:** ¿Qué operaciones de un DataFrame provocan shuffle y cuáles no? *Buscar:* sin shuffle: filter, select, map (transformaciones estrechas); con shuffle: groupBy, join (salvo broadcast), distinct, orderBy, repartition, window con `partitionBy`.
- **L3:** En un `groupBy(merchant_id)`, 199 tareas terminan en 1 minuto y una tarda 40. ¿Qué pasa y qué hacés? *Buscar:* data skew: un merchant con muchas más filas cae en una sola tarea; verificar con la distribución de filas por clave; opciones: agregación parcial, salting con agregación en dos fases, tratar la clave caliente aparte.

### 18 — Distributed State & Consistency
- **L1-L2:** ¿Qué dice realmente el teorema CAP? ¿Por qué "elegí 2 de 3" es una simplificación engañosa? *Buscar:* ante una partición de red hay que elegir entre consistencia (linearizable) y disponibilidad; sin partición no hay que elegir; las particiones no son opcionales. Matiz: PACELC.
- **L3:** Un usuario cambia su email, la app redirige a su perfil y ve el email viejo. La app escribe al primario y lee de réplicas. ¿Qué pasa y cómo lo arreglás? *Buscar:* el lag de replicación rompe read-your-writes; opciones: leer del primario después de una escritura propia (o por un tiempo), leer de una réplica que ya tenga la posición de esa escritura (LSN/timestamp), sticky session al primario.

### 19 — Event-Driven Architecture
- **L1-L2:** Un consumidor confirma el offset y después procesa el mensaje. ¿Qué garantía de entrega tiene? ¿Y si procesa y después confirma? *Buscar:* confirmar antes → at-most-once (una caída después de confirmar pierde el mensaje); procesar antes → at-least-once (una caída antes de confirmar lo reprocesa → duplicados).
- **L3:** Los eventos `UserUpdated` de un mismo usuario a veces se aplican en distinto orden en un consumidor de Kafka. ¿Qué revisás y cómo lo corregís? *Buscar:* Kafka ordena solo dentro de una partición: la clave tiene que ser el `user_id`; reintentos del productor sin idempotencia y procesamiento paralelo dentro de una partición pueden reordenar; defensa adicional: versión en el evento y descartar versiones viejas.

### 20 — Fault Tolerance & Reliability
- **L1-L2:** ¿Por qué se agrega jitter al backoff exponencial? *Buscar:* sin jitter, los clientes que fallaron juntos reintentan juntos (picos sincronizados, thundering herd); el jitter reparte los reintentos en el tiempo.
- **L3:** Un job batch procesa 10 millones de registros y se cae en el registro 7 millones. ¿Cómo lo diseñarías para retomar sin perder ni duplicar? *Buscar:* checkpoint del avance *después* de que la salida es durable, más escritura idempotente (por clave) o checkpoint y salida en la misma transacción; señala que checkpoint antes de escribir pierde datos y salida no idempotente con checkpoint después duplica.

### 21 — Infrastructure & Execution Models
- **L1-L2:** ¿Qué diferencia hay entre una VM y un contenedor en términos de qué se comparte con el host? *Buscar:* la VM virtualiza hardware y corre su propio kernel; el contenedor comparte el kernel del host y se aísla con namespaces y cgroups.
- **L3:** Un contenedor se reinicia cada tanto con exit code 137. ¿Qué pasa y cómo lo investigás? *Buscar:* 137 = 128 + 9 (SIGKILL), típicamente OOMKill por superar el límite de memoria del cgroup; revisar eventos del orquestador (`OOMKilled`), uso de memoria vs. límite, y si la app conoce el límite del contenedor (heap de la JVM, carga de archivos completos).

### 22 — Observability & Operations
- **L1-L2:** ¿Por qué se mira el p99 y no el promedio de latencia? *Buscar:* el promedio esconde la cola; una minoría de requests muy lentos afecta a usuarios reales (y más a los que hacen muchas requests); el promedio puede verse bien con un p99 inaceptable.
- **L3:** Tenés el p99 de latencia de cada una de 10 instancias. ¿Cómo calculás el p99 global del servicio? *Buscar:* no se puede promediando (ni tomando el máximo de) los percentiles; hace falta la distribución: histogramas con buckets comunes que se suman, o los datos crudos.

### 23 — Security & Governance
- **L1-L2:** ¿Por qué un secreto commiteado en un repo privado es un problema aunque después se borre el commit? *Buscar:* queda en el historial de git, en clones, forks y caches; el acceso al repo es más amplio que el acceso al recurso; hay que rotarlo, no solo borrarlo.
- **L3:** Describí los trust boundaries de una app web que recibe uploads de usuarios y los procesa en un worker. ¿Qué validás en cada uno? *Buscar:* internet → API, API → storage, storage → worker; el archivo subido sigue siendo input no confiable dentro del worker (tamaño, tipo real, parsing, path traversal); autenticación y autorización en la API, permisos mínimos del worker sobre el storage.

### 24 — FinOps & Cost-Aware Engineering
- **L1-L2:** Un warehouse se cobra por tiempo encendido. ¿Qué factores determinan el costo de un job que corre ahí? *Buscar:* tamaño del warehouse, duración, mínimo facturable y auto-suspend, concurrencia con otros jobs, si el tiempo de espera también se factura.
- **L3:** Duplicar el tamaño de un warehouse duplica el costo por hora. ¿Duplica el costo del job? *Buscar:* depende de si escala: si tarda la mitad, el costo queda igual y baja la latencia; si no escala (I/O, un solo hilo, skew), sube el costo sin ganancia; hay que medirlo.

### 25 — Platform as a Product
- **L1-L2:** Explicá control plane vs. data plane con un ejemplo de plataforma de datos. *Buscar:* control plane = configuración, orquestación, permisos, metadata (el servicio que registra un pipeline y le asigna recursos); data plane = donde fluyen los datos (el job que procesa); una caída del control plane no debería frenar el data plane en curso.
- **L3:** Tres equipos pidieron, por separado, una forma de exportar datos a un bucket de un partner. ¿Qué hacés? *Buscar:* identificar lo común y lo variable, hablar con los tres, diseñar una capacidad configurable (no tres scripts) con permisos, auditoría y contrato; empezar por el caso más común y medir uso.

### 26 — Probability & Statistics
- **L1-L2:** Un dashboard muestra que el tiempo promedio de respuesta bajó de 300 ms a 280 ms. ¿Qué más necesitás saber antes de decir que mejoró? *Buscar:* dispersión y tamaño de muestra, percentiles (el promedio esconde la cola), si cambió la mezcla de requests.
- **L3:** Los usuarios que usan la feature X tienen 2x de retención. Producto propone forzar X a todos. ¿Qué objetás? *Buscar:* sesgo de selección o confusor (los usuarios comprometidos usan más features), causalidad inversa; propone un experimento aleatorizado o al menos controlar por actividad previa.

### 27 — Mathematical Modeling & Simulation
- **L1-L2:** ¿Qué dice la ley de Little? Dame un ejemplo con un sistema que conozcas. *Buscar:* L = λ·W (elementos en el sistema = tasa de llegada × tiempo en el sistema), con un ejemplo concreto; vale en estado estacionario sin supuestos de distribución.
- **L3:** Un servicio M/M/1 recibe 8 requests/s, procesa 10/s y tiene latencia media de 0,5 s. Si la carga se duplica a 16/s y duplicás la capacidad a 20/s, ¿qué pasa con la latencia media? *Buscar:* W = 1/(μ − λ) = 1/(20 − 16) = 0,25 s: baja a la mitad con la misma utilización (0,8); la utilización sola no determina la latencia, y un servidor más rápido tiene economía de escala.

### 28 — Machine Learning Fundamentals
- **L1-L2:** Un modelo de churn tiene 97% de accuracy y el churn real es del 3%. ¿Es bueno? *Buscar:* un modelo que predice "nadie churnea" tiene 97%; mirar precision/recall, PR-AUC o la matriz de confusión según el costo de cada error.
- **L3:** Un modelo de fraude da AUC 0,99 en validación y en producción rinde mucho peor. El split fue aleatorio sobre transacciones de 2 años. ¿Qué sospechás? *Buscar:* leakage temporal (entrena con el futuro), features calculadas con información posterior al evento (por ejemplo, contracargos totales del usuario), el mismo usuario en train y test; propone split temporal y agrupado por entidad.

### 29 — LLM Fundamentals
- **L1-L2:** ¿Qué pasa con la información que le diste a un LLM al principio de una conversación muy larga? *Buscar:* el contexto es finito; si se excede, se trunca o se resume; aun dentro del límite, la atención no es uniforme y la información puede "perderse".
- **L3:** ¿Qué es un embedding y para qué sirve la similitud entre embeddings? ¿Qué no captura bien? *Buscar:* un vector que representa significado; cercanía semántica para búsqueda o clustering; no distingue bien negaciones, números exactos ni identificadores, así que sirve para recuperar candidatos y no para decidir.

### 30 — AI-Assisted Software Engineering
- **L1-L2:** El agente te dice "listo, todos los tests pasan". ¿Qué chequeás antes de creerle? *Buscar:* correr los tests vos, ver si modificó o borró tests, si los tests nuevos verifican la spec o reflejan la implementación, si cubren los casos borde.
- **L3:** Un agente lleva 40 minutos dando vueltas con un bug y cada intento rompe otra cosa. ¿Qué hacés? *Buscar:* cortar, volver a un estado conocido, reproducir el bug con un test mínimo, achicar el problema, darle contexto nuevo (a veces una sesión limpia), entender vos la causa antes de seguir delegando.

### 31 — AI Systems Architecture
- **L1-L2:** ¿Qué es tool calling y quién ejecuta la tool? *Buscar:* el modelo emite una llamada estructurada; la ejecuta la aplicación, que devuelve el resultado al modelo; el modelo no ejecuta nada (y por eso los permisos se controlan en el código que ejecuta la tool).
- **L3:** ¿Cómo sabés si un cambio de prompt mejoró o empeoró el sistema? *Buscar:* set de evaluación fijo con casos representativos, bordes y casos negativos; métricas definidas (exactitud, formato, costo); correr antes y después y comparar; no alcanza con probar dos ejemplos a mano.

### 32 — Requirements & Problem Framing
- **L1-L2:** Te piden "un reporte de ventas por región". ¿Qué preguntás antes de construirlo? *Buscar:* qué decisión se toma con el reporte y quién lo usa, qué es una "venta" (bruta, neta, con devoluciones), qué es una "región", con qué frecuencia y período, contra qué fuente se considera correcto.
- **L3:** ¿Cómo detectás que un pedido es una solución disfrazada de problema, y qué hacés cuando lo detectás? *Buscar:* el pedido nombra una tecnología o una forma ("necesito una API", "un dashboard") en vez de un resultado; preguntar "¿para qué?" hasta llegar a la decisión o el dolor; proponer el resultado verificable y evaluar alternativas más baratas.

### 33 — System Design & Architectural Patterns
- **L1-L2:** ¿Qué problema resuelve la arquitectura hexagonal? *Buscar:* aislar el dominio de la infraestructura mediante puertos y adaptadores; permite cambiar base de datos o proveedor y testear el dominio sin infraestructura.
- **L3:** ¿Cuándo extraerías un módulo de un monolito modular a un servicio aparte? Dame dos razones válidas y una que no lo sea. *Buscar:* razones válidas: necesidad de escala muy distinta, cadencia de deploy o equipo dedicado, aislamiento de fallas, requisitos de seguridad o compliance; razón no válida: prolijidad, moda o "es otro dominio" sin otra presión; nombra el costo (red, consistencia entre servicios, operación).

### 34 — Systems Thinking & Technical Decision Making
- **L1-L2:** Tu equipo baja el costo de su pipeline moviendo una validación al consumidor. ¿Qué preguntás? *Buscar:* optimización local: el costo se trasladó, posiblemente multiplicado por N consumidores; costo total vs. costo propio; quién detecta ahora los datos inválidos.
- **L3:** Proponés cambiar el formato de una tabla muy usada. ¿Qué analizás antes y cómo lo comunicás? *Buscar:* consumidores conocidos y desconocidos (lineage, logs de acceso), compatibilidad o período de transición, reversibilidad, aviso escrito con fecha, motivo e impacto, canal adecuado.
