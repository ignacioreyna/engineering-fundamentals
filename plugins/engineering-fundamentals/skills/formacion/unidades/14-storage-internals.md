---
id: 14
titulo: Storage & Database Internals
modulo: IV — Data & Information Engineering
track: data-platform
prerrequisitos: [9, 13]
curada: true
---

# 14 · Storage & Database Internals

## Por qué importa en la era de la IA

Pedirle a una IA "una tabla para guardar X" da un `CREATE TABLE` correcto en cualquier motor. Elegir el motor, la clave de partición, el índice o el nivel de aislamiento es otra cosa: depende de cómo se lee y se escribe el dato y de qué garantías se necesitan. Esas decisiones son baratas al principio y muy caras de revertir, y la IA las toma por defecto si nadie las toma.

## Temas

- Row-oriented vs. column-oriented storage.
- Índices, B-trees y LSM trees.
- Particionamiento.
- Compresión.
- Transactions y ACID.
- Isolation levels y MVCC.
- OLTP vs. OLAP.
- Object storage.

## Criterio de skip (L3)

Puede seleccionar un mecanismo de persistencia en función de los access patterns y las garantías requeridas.

## Rúbrica

| Nivel | Evidencia observable |
|-------|----------------------|
| L0 | Trata a todas las bases de datos como intercambiables. No sabe qué es un índice ni una transacción. |
| L1 | Explica row vs. columnar, qué hace un índice, qué significa ACID y la diferencia entre OLTP y OLAP. |
| L2 | Elige un motor razonable para un caso típico y crea índices o particiones, pero no estima cuántos datos lee una consulta ni anticipa anomalías de concurrencia. |
| L3 | Estima el volumen leído por una consulta según layout, particionamiento e índices; reconoce anomalías de concurrencia (lost update, write skew) y elige el mecanismo para evitarlas; justifica la elección de motor por patrones de acceso y garantías. |
| L4 | Razona trade-offs internos (amplificación de escritura vs. lectura en B-tree y LSM, costo de MVCC, granularidad de particiones) y sabe que el mismo nombre de nivel de aislamiento se comporta distinto entre motores. Diseña combinaciones (OLTP + CDC + columnar) en lugar de forzar un motor a todo. |

## Preguntas de diagnóstico

1. **(L1)** ¿Por qué una consulta que suma una columna de una tabla de 200 columnas es mucho más barata en un motor columnar que en uno orientado a filas?
   - *Buscar:* el columnar lee solo las columnas involucradas y las comprime mejor (valores del mismo tipo y dominio juntos); el de filas lee filas enteras.
2. **(L2)** ¿Por qué agregar índices a una tabla puede empeorar el rendimiento?
   - *Buscar:* cada escritura actualiza también cada índice; más espacio; el optimizador puede no usarlos si la consulta es poco selectiva.
3. **(L3)** Tenés que ingerir 50.000 eventos por segundo y leerlos por clave. ¿B-tree o LSM tree? ¿Qué pagás con cada uno?
   - *Buscar:* LSM convierte escrituras en secuenciales (memtable + SSTables), bueno para write-heavy; paga en lecturas (varios niveles, bloom filters) y en compactación en segundo plano. B-tree actualiza en el lugar, lecturas predecibles, escrituras aleatorias más caras.
4. **(L3)** Dos médicos de guardia; la regla es que al menos uno quede de guardia. Ambos piden la baja a la vez: cada transacción verifica "hay 2 de guardia" y se da de baja. Con snapshot isolation, ¿qué pasa?
   - *Buscar:* write skew: cada una lee un snapshot donde hay 2, escriben filas distintas, no hay conflicto de escritura y ambas commitean, así que quedan 0 de guardia. Evitarlo con serializable (en Postgres, SSI) o con `SELECT ... FOR UPDATE` sobre las filas que fundamentan la decisión.
5. **(L3)** Una tabla de eventos se consulta casi siempre por rango de fechas y a veces por usuario. ¿Cómo la particionás? ¿Qué pasa si particionás por `user_id`?
   - *Buscar:* por fecha (coincide con el filtro dominante, permite pruning y borrado por retención). Por `user_id`: millones de particiones chicas, metadata enorme, archivos chicos, y las consultas por fecha leen todo. Para filtrar por usuario, mejor ordenar o clusterizar dentro de la partición.
6. **(L4)** ¿Por qué no correr los reportes analíticos directamente sobre la base OLTP de producción? ¿Qué alternativas hay y qué cuesta cada una?
   - *Buscar:* scans largos compiten por CPU, IO y buffer cache con transacciones cortas; snapshots largos retienen versiones (en Postgres demoran el vacuum). Alternativas: réplica de lectura (mismo layout de filas, lag), CDC hacia un warehouse columnar (latencia, complejidad, modelo distinto), HTAP. Elegir según la frescura que se necesita.

## Ejercicios

### E1 — Reasoning: cuántos bytes lee una consulta [sin IA]

Tabla `events`: 1.000 millones de filas, 50 columnas de 8 bytes cada una, datos de 365 días distribuidos uniformemente.

```sql
select sum(amount) from events where event_date = date '2024-03-15';
```

**Pregunta:** estimá el volumen leído (sin compresión) en cada escenario: (a) almacenamiento por filas sin índices; (b) columnar sin particionar; (c) columnar particionado por `event_date`; (d) por filas con un índice B-tree sobre `event_date`.

#### Clave

- Tamaño de fila: 50 × 8 = 400 bytes. Tabla: 10⁹ × 400 B = **400 GB**. Filas del día: 10⁹ / 365 ≈ 2,74 millones.
- (a) Lee toda la tabla: **~400 GB**.
- (b) Lee 2 columnas completas (`event_date` y `amount`): 10⁹ × 16 B = **~16 GB**, mucho menos comprimido (`event_date` tiene 365 valores distintos y comprime muchísimo).
- (c) Solo la partición del día: ~16 GB / 365 ≈ **~44 MB**. Y como dentro de la partición `event_date` es constante, en la práctica se lee casi solo `amount`: 2,74 M × 8 B ≈ **~22 MB**.
- (d) Depende de cómo están físicamente ordenadas las filas. Si se insertaron en orden de fecha (filas del día contiguas): 2,74 M × 400 B ≈ **~1,1 GB** más el índice. Si están desordenadas, cada fila puede estar en una página distinta: hasta 2,74 M lecturas aleatorias de página, que en volumen puede acercarse a leer la tabla completa. Por eso los optimizadores suelen preferir un scan completo a un índice poco selectivo o mal correlacionado.
- **L3:** (a), (b) y (c) con orden de magnitud correcto. **L4:** el matiz de (d) sobre la correlación física y el de (c) sobre la columna de partición.

**Repregunta:** misma tabla columnar particionada por `event_date` (escenario c), pero la consulta es `select * from events where event_date = date '2024-03-15'`. ¿Cuánto lee? → **Esperado:** las 50 columnas de la partición: 2,74 M × 400 B ≈ **1,1 GB**, el mismo orden que el escenario (d) con filas ordenadas. La ventaja del columnar viene de leer pocas columnas; con `select *` solo queda la poda por partición y la compresión.

### E2 — Diagnosis: débitos concurrentes sobre una cuenta

Postgres, nivel de aislamiento por defecto (`READ COMMITTED`). Dos requests concurrentes debitan de la misma cuenta. La aplicación lee el saldo, calcula el nuevo valor y lo escribe:

```text
T1                                         T2
begin;                                     begin;
select balance from accounts where id=1;
  -- 1000
                                           select balance from accounts where id=1;
                                             -- 1000
update accounts set balance = 900
  where id=1;   -- 1000 - 100
commit;
                                           update accounts set balance = 800
                                             where id=1;   -- 1000 - 200
                                           commit;
```

**Preguntas:** ¿qué saldo queda y cuál debería quedar? ¿Qué cambia si ambas transacciones corren en `REPEATABLE READ`? ¿Cómo lo arreglás?

#### Clave

- Queda **800**; debería quedar **700**. Es un *lost update*: T2 calculó sobre un valor viejo y pisó la escritura de T1. En `READ COMMITTED`, el `UPDATE` de T2 no espera nada porque T1 ya commiteó, y escribe el valor literal que calculó la aplicación.
- En Postgres con `REPEATABLE READ`, el snapshot de T2 se toma en su primera sentencia (antes del commit de T1). Al intentar actualizar una fila que otra transacción modificó después de ese snapshot, falla con `could not serialize access due to concurrent update`. La aplicación tiene que reintentar la transacción.
- Fixes, de más simple a más general:
  1. Update atómico: `update accounts set balance = balance - 200 where id = 1 and balance >= 200`.
  2. Lock pesimista: `select balance from accounts where id = 1 for update`.
  3. Control optimista: columna `version` y `update ... where id = 1 and version = :v`; si afecta 0 filas, reintentar.
  4. `REPEATABLE READ` o `SERIALIZABLE` con reintento ante error de serialización.
- **L4:** el mismo nombre de nivel no garantiza el mismo comportamiento. En MySQL/InnoDB, `REPEATABLE READ` no detecta este caso: el `UPDATE` lee la versión vigente de la fila y el lost update ocurre igual. Hay que conocer las garantías concretas del motor.

**Repregunta:** misma secuencia en `READ COMMITTED`, pero T2 ejecuta su `UPDATE` (con el 800 ya calculado) mientras T1 todavía no commiteó. ¿Cambia el resultado? → **Esperado:** no. El `UPDATE` de T2 se bloquea por el lock de fila de T1 y, cuando T1 commitea, escribe igual el literal 800: el lock protege la escritura, no el valor que la aplicación calculó con una lectura vieja. Queda 800. Lo que lo evita es que la lectura participe del lock (`for update`) o que el cálculo esté en el `UPDATE` (`balance = balance - 200`). (Por documentación de PostgreSQL; no ejecutado.)

### E3 — Implementation: filas vs. columnas, medido

En el sandbox (`uv run -p 3.12 --with duckdb==2.0.1 python`; `sqlite3` viene con Python):

1. Generar una tabla de 1 millón de filas con `id`, `dt` (365 fechas), 18 columnas enteras y `amount`.
2. Cargarla en SQLite (orientado a filas, `id` como `INTEGER PRIMARY KEY`), en DuckDB y en un archivo Parquet.
3. Medir tamaño en disco, una agregación (`select dt, sum(amount) from t group by dt`) y un lookup puntual (`select * from t where id = 777777`).
4. Explicar cada resultado en términos de layout, compresión e índices.

**Predicción previa:** antes de medir, anotar cuál esperás que gane en cada medición y por cuánto (orden de magnitud).

#### Clave

- Corrida de referencia (laptop, DuckDB 2.0.1): tamaño ~74 MB SQLite, ~42 MB archivo DuckDB, ~7 MB Parquet. Agregación: ~700 ms SQLite vs. ~2 ms DuckDB. Lookup: ~0,01 ms SQLite vs. ~0,7 ms DuckDB. Los números exactos varían por máquina; lo que importa son los órdenes de magnitud y la dirección.
- Agregación: el columnar lee 2 de 21 columnas, comprimidas, y procesa por vectores. SQLite recorre fila por fila leyendo todas las columnas.
- Lookup: SQLite navega el B-tree de la clave primaria hasta una página y devuelve la fila contigua. DuckDB no tiene índice en este caso. Lo encuentra rápido igual porque `id` está ordenado y las estadísticas min/max por row group (zone maps) descartan casi todo, pero tiene que reconstruir la fila desde 21 columnas.
- Tamaño: Parquet comprime agresivamente (diccionario, RLE, codecs). El archivo de DuckDB incluye bloques y metadatos con espacio sin usar, y SQLite guarda filas sin compresión.
- **L3:** predice correctamente qué gana en cada caso y explica por qué. **L4:** señala que el lookup de DuckDB fue rápido gracias a los zone maps sobre un `id` ordenado, y que con un `id` desordenado sería mucho más lento.

### E4 — Defense: elegir persistencia

Una billetera digital tiene tres necesidades:

1. **Saldos y movimientos:** cada pago debita y acredita atómicamente; lecturas por cuenta; no se puede perder ni duplicar un movimiento.
2. **Eventos de producto (clickstream):** ~50.000 eventos por segundo en picos, append-only; se consultan los últimos eventos de un usuario para personalización.
3. **Analítica histórica:** 3 años de pagos y eventos para reportes, modelos y consultas ad hoc.

**Preguntas:** ¿qué mecanismo de persistencia usás para cada una y por qué? ¿Cómo fluye el dato entre ellas? Si la analítica vive en object storage (S3), ¿qué garantías te da y cuáles no?

#### Clave

- (1) OLTP relacional (Postgres, Aurora, MySQL): transacciones ACID multi-fila, constraints, índices por cuenta, aislamiento adecuado (ver E2). La garantía manda sobre el throughput.
- (2) Log o almacenamiento optimizado para escritura: Kafka como buffer, y para lecturas por usuario un store clave-valor o de columna ancha basado en LSM (Cassandra, DynamoDB, ScyllaDB) con clave de partición `user_id` y orden por tiempo. Se acepta consistencia eventual a cambio de throughput.
- (3) Columnar: warehouse (Snowflake, BigQuery) o lakehouse (Parquet + Iceberg/Delta sobre S3), particionado por fecha.
- Flujo: CDC desde (1) y el stream de (2) hacia (3). Nunca analítica pesada directo sobre (1) (ver pregunta 6 de diagnóstico).
- S3: desde diciembre de 2020 da consistencia fuerte read-after-write para PUT, overwrite y DELETE, y también para los listados. No es un file system: no hay rename atómico de directorios (renombrar es copiar y borrar), no hay transacciones entre varios objetos ni append. Por eso los table formats (Iceberg, Delta, Hudi) implementan commits atómicos con metadatos y un puntero que se actualiza atómicamente.
- **L4:** no fuerza un solo motor para todo, explica qué garantía se relaja en cada caso y por qué los table formats existen.

## Recursos

- Alex Petrov, *Database Internals* (O'Reilly).
- Martin Kleppmann, *Designing Data-Intensive Applications* — capítulos de almacenamiento y recuperación, y de transacciones.
- CMU 15-445/645 *Intro to Database Systems* (Andy Pavlo), clases grabadas disponibles en YouTube.
- Hal Berenson et al., "A Critique of ANSI SQL Isolation Levels" (SIGMOD 1995).
- Patrick O'Neil et al., "The Log-Structured Merge-Tree (LSM-Tree)" (Acta Informatica, 1996).
- Documentación de PostgreSQL, sección "Transaction Isolation".

## Vehículos tecnológicos

PostgreSQL, SQLite, DuckDB, Parquet, RocksDB, Cassandra/DynamoDB, Snowflake (micro-particiones), Iceberg/Delta Lake, Amazon S3.
