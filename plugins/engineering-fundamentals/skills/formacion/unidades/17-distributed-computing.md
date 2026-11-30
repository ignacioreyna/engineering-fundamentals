---
id: 17
titulo: Distributed Computing
modulo: V — Distributed Systems
track: data-platform
prerrequisitos: [10, 15]
curada: false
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

### E1 — Reasoning: contar shuffles

Dar un pipeline de DataFrame: leer `events`, filtrar por fecha, join con `users` (grande), `groupBy(country)` con count, `orderBy(count desc)`. Pedir que prediga cuántos shuffles hay y cuáles se podrían evitar, antes de mirar el plan (`explain()` en PySpark o `EXPLAIN` en DuckDB/Snowflake).

- *Qué buscar:* shuffle en el join (salvo broadcast), en el groupBy y en el orderBy global; filtrar antes del join reduce lo que se mueve; si solo se necesita el país, proyectar columnas temprano.

### E2 — Diagnosis: skew

En el sandbox, generar en Python un dataset de 10 millones de filas donde una clave concentra el 60% y simular el particionado por hash en 100 particiones. Pedir que mida filas por partición y que explique qué pasaría con el tiempo del stage.

- *Qué buscar:* la partición caliente define el tiempo total; propone y mide salting (clave + sufijo aleatorio, agregación en dos fases) mostrando la nueva distribución.

### E3 — Implementation: MapReduce a mano

Implementar en el sandbox un mini MapReduce con `multiprocessing`: map por chunk de archivo, partición por hash, reduce por partición. Agregar un combiner y medir cuántos registros cruzan el "shuffle" con y sin él. Se puede usar IA.

- *Qué buscar:* entiende que el combiner solo sirve para operaciones asociativas y conmutativas; cuantifica la reducción de datos movidos.

### E4 — Defense: ¿cluster o un nodo?

Un equipo procesa 200 GB diarios con un cluster de 20 nodos que tarda 2 horas y cuesta caro. Alguien propone migrar a una sola máquina con 512 GB de RAM y un motor columnar. Pedir que defienda o rechace la propuesta y qué mediría para decidir.

- *Qué buscar:* tamaño del working set vs. datos crudos, utilización real del cluster, cuánto del tiempo es shuffle o I/O, crecimiento esperado, tolerancia a fallos (un nodo es un punto único de falla), costo de operar cada opción.

## Recursos

- Jeffrey Dean y Sanjay Ghemawat, "MapReduce: Simplified Data Processing on Large Clusters" (OSDI, 2004).
- Matei Zaharia et al., "Resilient Distributed Datasets: A Fault-Tolerant Abstraction for In-Memory Cluster Computing" (NSDI, 2012).
- Martin Kleppmann, *Designing Data-Intensive Applications* — capítulo de procesamiento batch.
- Bill Chambers y Matei Zaharia, *Spark: The Definitive Guide*.
- Documentación de Apache Spark: tuning y Adaptive Query Execution.

## Vehículos tecnológicos

Apache Spark (Spark UI, AQE), Snowflake y BigQuery (query profiles con etapas de redistribución), Dask, Ray, DuckDB y Polars como contrapunto de un solo nodo, Hadoop MapReduce como referencia histórica.
