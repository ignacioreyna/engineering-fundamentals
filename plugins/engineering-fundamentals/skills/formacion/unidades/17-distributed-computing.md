---
id: 17
titulo: Distributed Computing
modulo: V — Distributed Systems
track: data-platform
prerrequisitos: [10, 15]
curada: true
---

# 17 · Distributed Computing

## Por qué importa en la era de la IA

Una IA escribe un job de Spark o una query de warehouse que corre bien con datos de prueba. Con el volumen real, el mismo código puede tardar horas por un shuffle innecesario, una partición con el 80% de los datos o un join que se replica en todos los nodos. Eso no se ve en el código: hay que saber cómo se ejecuta una transformación distribuida para leerlo.

## Temas

- MapReduce.
- Directed Acyclic Graphs.
- Task scheduling.
- Data locality.
- Shuffling.
- Data skew.
- Distributed aggregation.
- Horizontal vs. vertical scaling.

## Criterio de skip (L3)

Puede explicar cómo se ejecuta una transformación distribuida y anticipar sus costos de comunicación y procesamiento.

## Rúbrica

| Nivel | Evidencia observable |
|-------|----------------------|
| L0 | Piensa un job distribuido como un programa normal que "corre en más máquinas"; no sabe qué es un shuffle. |
| L1 | Explica map, shuffle y reduce con un ejemplo (word count); sabe que el motor arma un DAG de etapas. |
| L2 | Lee la UI de Spark o un query profile y reconoce etapas y shuffles, pero necesita ayuda para vincularlos con el código o explicar por qué una tarea tarda más. |
| L3 | Dada una transformación (joins, agregaciones, window functions), predice dónde hay shuffles, estima cuántos datos se mueven, detecta skew por la distribución de claves y propone una corrección verificable (broadcast, pre-agregación, salting, reparticionado). |
| L4 | Decide entre escalar vertical u horizontal, o entre un motor distribuido y uno de un solo nodo, según volumen, costo y latencia; explica cuándo la distribución agrega más costo del que ahorra. |

## Preguntas de diagnóstico

1. **(L1)** Explicá cómo se ejecuta un word count en MapReduce. ¿Dónde se mueven datos entre máquinas?
   - *Buscar:* map emite (palabra, 1) por partición; shuffle agrupa por clave (hash de la palabra) moviendo datos por red; reduce suma. El shuffle es la parte cara.
2. **(L2)** ¿Qué operaciones de un DataFrame provocan shuffle y cuáles no?
   - *Buscar:* sin shuffle: filter, select, map (transformaciones estrechas). Con shuffle: groupBy, join (salvo broadcast), distinct, orderBy, repartition, window con `partitionBy`.
3. **(L3)** En un `groupBy(merchant_id)`, 199 tareas terminan en 1 minuto y una tarda 40. ¿Qué pasa y qué hacés?
   - *Buscar:* data skew: un merchant con muchas más filas cae en una sola tarea. Opciones: pre-agregación parcial (combiner), salting de la clave con agregación en dos fases, tratar la clave caliente aparte; verificar con la distribución de filas por clave.
4. **(L3)** Join de una tabla de hechos de 2 TB con una dimensión de 50 MB. ¿Cómo debería ejecutarse y por qué?
   - *Buscar:* broadcast de la dimensión a todos los ejecutores, evita shuffle de los 2 TB. Riesgo si la dimensión crece o el motor estima mal el tamaño.
5. **(L4)** Tenés 30 GB de datos por día. ¿Spark en un cluster o DuckDB/Polars en una máquina grande?
   - *Buscar:* 30 GB entra en una máquina grande; un solo nodo evita overhead de coordinación y shuffle por red, y es más simple de operar. Distribuido cuando el volumen o el paralelismo de I/O lo exigen; considerar crecimiento y lo que ya opera el equipo.
6. **(L4)** ¿Por qué agregar el doble de nodos no siempre reduce el tiempo a la mitad?
   - *Buscar:* partes secuenciales (Amdahl), shuffle que crece con el número de nodos, skew que concentra el trabajo, overhead de scheduling, límites de I/O de la fuente.

## Ejercicios

### E1 — Reasoning: cuánto se mueve por la red [sin IA]

Tabla `events`: 1.000 millones de filas de ~100 bytes, leídas por 500 tareas. Tabla `users`: 50 millones de filas de ~200 bytes. El cluster tiene 50 ejecutores.

**Preguntas:**
1. `events.groupBy(country).count()`, con 200 países: ¿cuántos registros cruzan el shuffle sin agregación parcial y cuántos con agregación parcial (combiner)?
2. `events` filtrado al último día (10% de las filas) join `users` por `user_id`: ¿cuánto se mueve con un join por shuffle de ambos lados? ¿Y si se hace broadcast de `users`?
3. Si de `events` solo hacen falta `user_id` y `event_type` (~16 bytes), ¿cuánto se mueve del lado de `events` en el join?

#### Clave

1. Sin combiner, cada fila viaja: 1.000 millones de registros, ~100 GB si viaja la fila entera. Con agregación parcial, cada tarea manda como mucho un registro por país: 500 × 200 = **100.000 registros**.
2. Shuffle de ambos lados: 10 GB de `events` filtrados (100 millones de filas × 100 bytes) + 10 GB de `users` ≈ **20 GB**. Broadcast de `users`: 10 GB copiados a cada uno de los 50 ejecutores = **500 GB** de red, más 10 GB de memoria por ejecutor. No es viable: el broadcast conviene solo con dimensiones chicas.
3. 100 millones de filas × 16 bytes ≈ **1,6 GB** en vez de 10 GB.
- Los optimizadores suelen empujar filtros y proyecciones solos (predicate pushdown, column pruning), pero no siempre: UDFs opacas, datos cacheados con todas las columnas o lecturas de formatos sin estadísticas lo impiden.
- **L3:** hace las tres cuentas y concluye que broadcast es inviable acá. **L4:** sabe cuándo el optimizador no puede empujar filtros o proyecciones y cómo verificarlo en el plan.

**Repregunta:** en la pregunta 1, se agrupa por `user_id` (50 millones de usuarios, repartidos al azar) en vez de por país. ¿Cuánto ahorra el combiner? → **Esperado:** casi nada. Cada tarea tiene 2 millones de filas y ~1,96 millones de usuarios distintos, así que manda ~98% de sus filas: ~980 millones de registros en vez de 1.000 millones (verificado con una simulación a escala). La agregación parcial sirve cuando hay muchas filas por clave dentro de cada tarea.

### E2 — Diagnosis: join de eventos con comercios [sin IA]

```python
enriched = events.join(merchants, events.merchant_id == merchants.id, "left")
daily = enriched.groupBy("event_date", "merchant_category").count()
```

En el stage del join, 199 tareas terminan en ~20 s y una tarda 25 minutos. Esa tarea procesa el 60% de las filas. El 60% de los eventos no tiene comercio asociado (`merchant_id` nulo: logins, navegación).

**Preguntas:** ¿qué pasa? ¿Cómo lo arreglás?

#### Clave

- **Skew por clave nula:** en un left join las filas con `merchant_id` nulo se conservan, y todas tienen la misma clave de particionado → caen en la misma partición. Simulado en el sandbox (1 millón de filas, 60% nulas, 200 particiones por hash): la partición más grande tiene **602.925 filas** contra una mediana de **2.006**. Sin las nulas, el máximo es 2.188.
- En un inner join los optimizadores suelen agregar un filtro `IS NOT NULL` sobre la clave, porque un nulo nunca matchea. En un left join no pueden descartarlas.
- **Fix:** separar las filas nulas, que no necesitan join (nunca van a matchear), y unirlas al resultado del join de las no nulas:

```python
nulls = events.where("merchant_id is null")          # columnas de merchants en null
joined = events.where("merchant_id is not null").join(merchants, ..., "left")
enriched = joined.unionByName(nulls, allowMissingColumns=True)
```

  Alternativa: reemplazar el nulo por un valor aleatorio que no matchee con ningún id, para repartir esas filas.
- Para una clave caliente **no nula**, salting: agregar un sufijo aleatorio a la clave caliente y replicar la fila del otro lado por cada sufijo. Simulado con 20 sufijos: el máximo bajó de ~602.000 a ~62.000 filas, pero los 20 sufijos cayeron en solo 18 particiones por colisiones de hash.
- Spark 3 con Adaptive Query Execution puede dividir particiones con skew en joins automáticamente; conviene verificar si está activo antes de reescribir.
- **L3:** identifica el skew por nulos y propone separarlos. **L4:** distingue el caso de inner join, generaliza a salting para claves calientes no nulas, mide la distribución antes y después, y conoce AQE.

**Repregunta:** el 60% de los eventos no es nulo sino de un único comercio real (un marketplace, `merchant_id = 42`). ¿Sirve separar esas filas como con los nulos? → **Esperado:** no así nomás: esas filas sí matchean y necesitan el join. Si `merchants` es chica, un broadcast join elimina el shuffle del lado de `events` y con él el skew del join; si no, salting de la clave 42 replicando su fila de `merchants`, o tratar el 42 aparte con su propio join. Hay que medir la distribución por clave antes de elegir.

### E3 — Implementation: MapReduce a mano con combiner

En el sandbox, implementar un mini MapReduce de word count: map por chunk, partición por hash de la palabra, reduce por partición. Datos: 1 millón de palabras de un vocabulario de 1.000, con distribución sesgada (`random.choices(vocab, weights=[1/(i+1) for i in range(1000)], k=1_000_000)` con `random.seed(7)`), en 10 chunks de 100.000. Medir cuántos registros cruzan el "shuffle" con y sin combiner. Después, implementar el **promedio** de una métrica por clave con combiner. Se puede usar IA.

#### Clave

- Verificado: sin combiner cruzan **1.000.000** de registros; con combiner, **10.000** (cada chunk tiene las 1.000 palabras, así que manda 1.000 pares) → 100 veces menos.
- La reducción depende de cuántas claves distintas hay por chunk. Con claves de alta cardinalidad (por ejemplo `user_id` casi único por chunk), el combiner casi no ayuda.
- El combiner vale para operaciones asociativas y conmutativas (suma, conteo, máximo). El promedio no: promediar promedios de `[1, 2, 3]` y `[10]` da 6,0, cuando el promedio real es 4,0. Hay que combinar `(suma, conteo)` y dividir al final.
- **L3:** implementa, mide la reducción y combina el promedio como `(suma, conteo)`. **L4:** predice cuándo el combiner no ayuda y lo relaciona con la agregación parcial de E1 y de los motores SQL.

### E4 — Defense: ¿cluster o un nodo?

Un equipo procesa 200 GB diarios con un cluster de 20 nodos que tarda 2 horas y cuesta caro. Alguien propone migrar a una sola máquina con 512 GB de RAM y un motor columnar (DuckDB o Polars). **Pedir que defienda o rechace la propuesta y qué mediría para decidir.**

#### Clave

Una buena respuesta cubre:
- **Working set vs. datos crudos:** 200 GB crudos pueden ser bastante menos después de proyectar columnas y comprimir en formato columnar; un motor columnar en un nodo además puede procesar por streaming sin tener todo en memoria.
- **Utilización real del cluster:** cuánto de las 2 horas es shuffle, espera de I/O o scheduling, y no cómputo. Si gran parte es shuffle, un nodo lo elimina.
- **I/O de la fuente:** un solo nodo tiene ancho de banda de red y disco limitado para leer de object storage; medirlo.
- **Crecimiento esperado:** si el volumen se multiplica, ¿cuándo deja de entrar?
- **Fallos:** un nodo es un punto único de falla. Si el job es idempotente y reintentable, puede ser aceptable.
- **Costo de operar:** cluster vs. una máquina, y lo que el equipo ya sabe operar.
- **Experimento:** correr el job real (o un día) en la máquina grande y comparar tiempo y costo.
- **L3:** pide las mediciones correctas antes de opinar. **L4:** cuantifica el trade-off (costo, tiempo, riesgo) y deja explícito qué haría cambiar la decisión.

## Recursos

- Jeffrey Dean y Sanjay Ghemawat, "MapReduce: Simplified Data Processing on Large Clusters" (OSDI, 2004).
- Matei Zaharia et al., "Resilient Distributed Datasets: A Fault-Tolerant Abstraction for In-Memory Cluster Computing" (NSDI, 2012).
- Martin Kleppmann, *Designing Data-Intensive Applications* — capítulo de procesamiento batch.
- Bill Chambers y Matei Zaharia, *Spark: The Definitive Guide*.
- Documentación de Apache Spark: tuning y Adaptive Query Execution.

## Vehículos tecnológicos

Apache Spark (Spark UI, AQE), Snowflake y BigQuery (query profiles con etapas de redistribución), Dask, Ray, DuckDB y Polars como contrapunto de un solo nodo, Hadoop MapReduce como referencia histórica.
