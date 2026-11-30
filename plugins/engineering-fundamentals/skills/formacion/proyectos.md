# Proyectos integradores

Cada proyecto integra varias unidades. Se construyen con IA disponible; lo que se evalúa es la Defense final: decisiones, alternativas descartadas, cómo se verificó y qué pasa ante fallos.

## P1 — Key-value store

Integra: 02, 09, 10, 14, 06.

Un KV store en un solo proceso con persistencia en disco (append-only log + índice en memoria), compactación y acceso concurrente seguro.

**Hitos:** get/put/delete en memoria → log en disco y recuperación tras reinicio → compactación → lecturas y escrituras concurrentes → tests que maten el proceso a mitad de una escritura.

**Defense:** ¿qué garantías de durabilidad da? ¿qué pasa si se corta la luz entre `write` y `fsync`? ¿por qué un log y no actualizar en el lugar?

## P2 — Configuration as a Service

Integra: 05, 08, 07, 23, 25.

Un servicio que entrega configuración versionada a otros servicios, con historial, rollback y permisos por namespace.

**Hitos:** API de lectura y escritura con contrato versionado → historial y rollback → permisos → cliente con caché y fallback si el servicio no responde → un consumidor que evoluciona sin romper a otro.

**Defense:** ¿cómo evoluciona el contrato sin romper consumidores? ¿qué pasa si el servicio cae? ¿quién puede cambiar qué y cómo se audita?

## P3 — Query engine simplificado

Integra: 13, 15, 02, 12.

Un motor que ejecuta un subconjunto de SQL (SELECT, WHERE, JOIN, GROUP BY) sobre archivos CSV o Parquet.

**Hitos:** parser mínimo → plan lógico (álgebra relacional) → ejecución con iteradores → dos algoritmos de join → predicate pushdown → comparación de planes con EXPLAIN de DuckDB.

**Defense:** ¿cuándo conviene hash join sobre nested loop? ¿qué estadísticas necesitaría el optimizador para elegir solo?

## P4 — Task scheduler distribuido

Integra: 10, 17, 18, 20, 22.

Un scheduler con varios workers que ejecutan tareas con dependencias (DAG), reintentos y tolerancia a la caída de un worker.

**Hitos:** DAG y orden topológico → workers en procesos separados → leasing de tareas con timeout → reintentos idempotentes → métricas y logs → matar un worker en medio de una tarea.

**Defense:** ¿una tarea puede ejecutarse dos veces? ¿cómo se evita o se tolera? ¿qué pasa si el coordinador cae?

## P5 — Pipeline de CDC

Integra: 16, 19, 13, 20.

Captura de cambios de una base OLTP (SQLite o Postgres) hacia un modelo analítico, incremental y correcto frente a duplicados, updates, deletes y eventos fuera de orden.

**Hitos:** captura de cambios → carga incremental idempotente → manejo de deletes → reprocesar un rango (backfill) sin duplicar → schema evolution (agregar una columna).

**Defense:** ¿el resultado es el mismo si el pipeline corre dos veces? ¿cómo se detecta que divergió de la fuente?

## P6 — Optimizar un workload con restricción de costo

Integra: 12, 15, 24, 22.

Partir de un workload lento y caro (queries o un job batch), medir, formular hipótesis, optimizar y documentar el antes/después en tiempo y costo.

**Hitos:** baseline medido → profiling → 2-3 hipótesis con predicción de impacto → cambios de a uno, medidos → informe con costo por unidad de trabajo.

**Defense:** ¿qué hipótesis resultaron falsas? ¿qué optimización no vale su complejidad?

## P7 — Agente sobre una plataforma de datos

Integra: 29, 30, 31, 23, 22.

Un agente que responde preguntas sobre un dataset usando tool calling (consultar esquema, ejecutar SQL de solo lectura), con evaluaciones y guardrails.

**Hitos:** tools de solo lectura → set de evaluación con respuestas esperadas → medir calidad, costo y latencia → guardrails (límite de filas, solo SELECT, sin PII) → human-in-the-loop para acciones con efectos.

**Defense:** ¿qué decisiones no se le delegan al modelo y por qué? ¿cómo se sabe si una versión nueva del prompt empeoró?
