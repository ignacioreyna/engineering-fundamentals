---
id: 15
titulo: Query Processing & Optimization
modulo: IV — Data & Information Engineering
track: data-platform
prerrequisitos: [13, 14]
curada: true
---

# 15 · Query Processing & Optimization

## Por qué importa en la era de la IA

Una IA reescribe una consulta lenta en segundos, pero si nadie mira el plan de ejecución, la reescritura es una apuesta: puede ser equivalente, más lenta o incluso cambiar el resultado. Optimizar con criterio requiere leer lo que el motor *realmente* hace (qué lee, qué descarta, cómo une) y formular hipótesis verificables. Eso no se delega sin entenderlo.

## Temas

- Logical y physical execution plans.
- Query optimizers.
- Join algorithms.
- Predicate pushdown.
- Partition pruning.
- Materialización.
- Estadísticas y estimación de cardinalidad.
- Cost-based optimization.

## Criterio de skip (L3)

Puede interpretar un execution plan, explicar por qué una consulta es costosa y proponer una optimización fundamentada.

## Rúbrica

| Nivel | Evidencia observable |
|-------|----------------------|
| L0 | No sabe que existe un plan de ejecución; optimiza cambiando el SQL al azar. |
| L1 | Explica qué es un plan, qué hace un optimizador y qué significan predicate pushdown y partition pruning. |
| L2 | Corre `EXPLAIN`, identifica scans y joins, pero no relaciona lo que ve con el costo ni distingue estimado de real. |
| L3 | Lee un plan de abajo hacia arriba, ubica dónde se aplican los filtros, qué se poda y qué algoritmo de join se usa; compara estimado vs. real con `EXPLAIN ANALYZE`; propone una optimización con una hipótesis medible y la verifica. |
| L4 | Explica por qué el optimizador eligió ese plan (estadísticas, modelo de costos, heurísticas), anticipa cuándo un error de estimación produce un mal plan, y decide entre reescribir, materializar, cambiar el layout físico o no hacer nada según costo y beneficio. |

## Preguntas de diagnóstico

1. **(L1)** ¿Qué diferencia hay entre plan lógico y plan físico?
   - *Buscar:* el lógico describe *qué* operaciones relacionales (selección, proyección, join, agregación); el físico, *cómo* se ejecutan (hash join vs. merge join, scan vs. index lookup, paralelismo).
2. **(L2)** ¿Qué son predicate pushdown y projection pushdown, y por qué importan en un motor columnar o sobre Parquet?
   - *Buscar:* aplicar filtros y elegir columnas lo más cerca posible del scan, para leer y mover menos datos. En columnar, la proyección decide qué columnas se leen; los filtros permiten saltar bloques con estadísticas min/max.
3. **(L3)** Escribís `from orders o left join users u on ... where u.country = 'AR'`. ¿Qué tipo de join termina ejecutando el motor y por qué?
   - *Buscar:* un inner join. El `WHERE` sobre la tabla derecha descarta las filas completadas con `NULL`, así que el left join es semánticamente un inner y el optimizador lo simplifica. Si la intención era conservar todas las órdenes, la condición va en el `ON`.
4. **(L3)** Una consulta con `where to_char(created_at, 'YYYY-MM') = '2024-12'` sobre una tabla grande ordenada por fecha es lenta. ¿Qué sospechás y cómo lo confirmás?
   - *Buscar:* la función puede impedir que el motor use las estadísticas min/max para podar bloques o particiones. Confirmarlo con el plan o profile (bloques o particiones escaneados vs. totales), y probar un filtro de rango sobre la columna sin transformar. Depende del motor: algunos razonan sobre ciertas funciones y otros no.
5. **(L3)** ¿Qué es la estimación de cardinalidad y qué pasa cuando sale muy mal?
   - *Buscar:* el optimizador estima cuántas filas sale de cada operador con estadísticas y supuestos (uniformidad, independencia entre columnas). Si se equivoca puede elegir el lado equivocado para construir el hash, un mal orden de joins o un nested loop, y asignar mal la memoria (spill).
6. **(L4)** ¿Cuándo materializarías un resultado intermedio en lugar de dejarlo como vista o CTE?
   - *Buscar:* cuando se reutiliza mucho y es caro de recomputar, cuando fijar su tamaño real mejora los planes de lo que viene después, o cuando aísla una parte inestable. Costo: almacenamiento, frescura, mantenimiento. No materializar por reflejo.

## Ejercicios

Los ejercicios usan DuckDB (`uv run -p 3.12 --with duckdb==2.0.1 python`). Datos comunes para E1, E2 y E4:

```sql
create table users as
select i as user_id, case when i % 10 = 0 then 'AR' else 'UY' end as country
from range(100000) t(i);

create table orders as
select i as order_id, i % 100000 as user_id, (i % 997)::double as amount,
       date '2024-01-01' + (i % 365)::int as order_date
from range(2000000) t(i);
```

Las claves se verificaron con DuckDB 2.0.1. Otras versiones pueden cambiar el formato del plan o alguna decisión puntual del optimizador: si algo no coincide, el ejercicio pasa a ser averiguar por qué.

### E1 — Reasoning: predecir el plan

```sql
select o.order_id, u.country
from orders o
left join users u on o.user_id = u.user_id
where u.country = 'AR';
```

**Pregunta:** antes de correr `EXPLAIN`, predecí: (a) qué tipo de join ejecuta el motor, (b) en qué operador se aplica el filtro `country = 'AR'`, (c) qué columnas lee de `orders`, (d) cuál tabla usa para construir la tabla hash.

#### Clave

Plan real (resumido):

```text
Hash Join  (Join Type: INNER, user_id = user_id)
├── Seq Scan orders   Projections: user_id, order_id        ~2,000,000 rows
└── Seq Scan users    Projections: user_id, country
                      Filters: country = 'AR'               ~50,000 rows
```

- (a) **INNER.** El `WHERE` sobre `u.country` descarta las filas sin match (que tendrían `country` nulo), así que el left join se reescribe como inner.
- (b) El filtro baja al **scan de `users`** (predicate pushdown), no se aplica después del join.
- (c) Solo `user_id` y `order_id` (projection pushdown): `amount` y `order_date` no se leen.
- (d) `users`, el lado más chico, es el lado derecho del plan y es el que se construye como hash. `orders` se recorre como probe.
- **L3:** acierta (a), (b) y (c) y sabe explicar (a). Si la intención era "todas las órdenes, con el país si es AR", la condición va en el `ON`.

**Repregunta:** se mueve `u.country = 'AR'` del `WHERE` al `ON`. ¿Qué join ejecuta, dónde se aplica el filtro y cuántas filas devuelve? → **Esperado:** sigue siendo **LEFT**; el filtro igual baja al scan de `users` (restringe qué usuarios pueden matchear, no qué órdenes salen). Devuelve las 2.000.000 de órdenes, 200.000 con `country = 'AR'` y el resto con `NULL` (verificado con DuckDB 2.0.1).

### E2 — Diagnosis: filtros por fecha sobre dos copias de una tabla [sin IA]

Se crean dos copias de `orders`: `orders_random` (como arriba) y `orders_sorted` (`create table orders_sorted as select * from orders_random order by order_date`). Para cada una se corre `explain analyze select sum(amount) from <tabla> where <filtro>` y se mira la línea `Row Groups Scanned` del scan:

| Filtro | `orders_random` | `orders_sorted` |
|--------|-----------------|-----------------|
| `order_date >= date '2024-12-01'` | 17 / 17 | 3 / 17 |
| `year(order_date) = 2024 and month(order_date) = 12` | 17 / 17 | 3 / 17 |
| `order_date + interval 1 day > date '2024-12-02'` | 17 / 17 | 3 / 17 |
| `strftime(order_date, '%Y-%m') = '2024-12'` | 17 / 17 | 17 / 17 |

**Preguntas:** ¿por qué `orders_random` nunca poda? ¿Por qué en `orders_sorted` el filtro con `strftime` no poda y los otros sí? ¿Qué regla general sacás?

#### Clave

- DuckDB guarda estadísticas min/max por *row group* (~122.880 filas; 2 M filas → 17 grupos). Un grupo se saltea si sus estadísticas prueban que ninguna fila cumple el filtro (zone maps).
- `orders_random`: `order_date` se genera con `i % 365`, así que cada row group contiene todas las fechas del año. Min y max de cada grupo cubren todo el rango y no hay nada que podar. **La poda depende del orden físico de los datos, no solo del filtro.**
- `orders_sorted`: cada grupo cubre un rango acotado de fechas. El rango directo poda. `year`/`month` y `+ interval` también, porque DuckDB sabe propagar estadísticas a través de esas funciones (son monótonas sobre la fecha). `strftime` devuelve un string y el motor no deriva un rango desde las estadísticas de la fecha, así que no puede descartar grupos.
- Regla general: escribir el filtro como rango sobre la columna sin transformar es lo portable. Si una función bloquea o no la poda depende del motor y de la versión, así que hay que **verificarlo en el plan o profile**, no suponerlo. El equivalente en Snowflake es comparar *partitions scanned* vs. *partitions total* en el query profile.
- **L3:** explica la causa de ambas columnas (orden físico y función). **L4:** generaliza a clustering o sort keys en otros motores y explica por qué `year()` poda acá aunque "la regla" diga que las funciones impiden la poda.

**Repregunta:** sobre `orders_sorted` se insertan 300.000 correcciones con fechas al azar de todo 2024. ¿Qué pasa con `order_date < date '2024-01-15'`, que antes escaneaba 1 / 17? → **Esperado:** los row groups nuevos tienen min y max de todo el año, así que no se pueden podar con ningún filtro de fecha: pasa a **4 / 20** (verificado con DuckDB 2.0.1). La tabla sigue "ordenada" en su mayor parte, pero la poda se degrada con cada carga desordenada; reordenar la tabla la devuelve a 1 / 19. En Snowflake es lo que mide la profundidad de clustering y lo que corrige el reclustering.

### E3 — Implementation: algoritmos de join

1. En Python puro, implementar `nested_loop_join(left, right, key)` y `hash_join(left, right, key)` sobre listas de tuplas. Medir con 1.000, 10.000 y 100.000 filas por lado (el nested loop con 100.000 puede tardar demasiado: cortar donde tenga sentido y extrapolar).
2. Implementar un join por rango (`left.amount >= right.lo and left.amount < right.hi`). ¿Sirve el hash join?
3. En DuckDB, con `explain`, ver qué operador elige para:
   - `orders o join tiers t on o.amount >= t.lo and o.amount < t.hi` (con `tiers` de 10 filas),
   - `orders o, tiers t where o.amount + t.lo = 5 or o.order_id = t.tier`.

Se puede usar IA para escribir el código. Lo que se evalúa es la explicación de las mediciones y de los operadores.

#### Clave

- Nested loop: O(n·m) comparaciones; pasar de 10.000 a 100.000 por lado multiplica el tiempo por ~100. Hash join: O(n + m) esperado (construir el hash con el lado chico y recorrer el grande); crece casi lineal.
- El hash join solo sirve para igualdad: el hash no preserva orden, así que no responde "está en este rango". Para rangos: ordenar y hacer merge, o un índice por intervalo.
- DuckDB (2.0.1): el join por rango usa **Piecewise Merge Join** (ordena y avanza por rangos). La condición arbitraria con `OR` y expresiones usa **Blockwise NL Join**, un nested loop por bloques, porque no hay estructura que explotar. Un equijoin usa **Hash Join** (E1).
- **L3:** relaciona la complejidad medida con el algoritmo y explica por qué el motor elige cada operador según el tipo de condición. **L4:** menciona que un join escrito con una condición no-equi por descuido (por ejemplo, un `OR` en el `ON`) puede degradar a nested loop en datos grandes, y cómo reescribirlo (por ejemplo, `UNION ALL` de dos equijoins, excluyendo en la segunda rama los pares que ya matchean la primera para no duplicar).

### E4 — Defense: el optimizador que estima mal

Consulta:

```sql
select u.country, sum(o.amount)
from orders o join users u on o.user_id = u.user_id
where u.country = 'AR' and o.order_date >= date '2024-12-01'
group by u.country;
```

`EXPLAIN` (estimado) vs. `EXPLAIN ANALYZE` (real):

| Operador | Estimado | Real |
|----------|----------|------|
| Scan `users` con `country = 'AR'` | ~50.000 | 10.000 |
| Scan `orders` con filtro de fecha | ~400.000 | 16.437 (ver nota) |
| Hash Join | ~195.658 | 16.437 |

Nota: el scan real de `orders` muestra además `Dynamic Filters: optional: user_id IN PRF(user_id)`. Solo con el filtro de fecha pasarían 164.370 filas.

**Preguntas:** ¿por qué el optimizador se equivoca en cada scan? ¿Importa en esta consulta? ¿En qué situación un error así produciría un mal plan? ¿Qué es el filtro dinámico y por qué el scan devuelve 16.437 y no 164.370?

#### Clave

- `users`: en los datos, `AR` es el 10%, pero el optimizador estima la mitad de la tabla. No conoce la distribución real de valores (o no la usa) y asume algo cercano a uniformidad. Un valor sesgado engaña a cualquier estimador basado en supuestos simples.
- `orders`: ~400.000 es exactamente el 20% de 2 M, lo que sugiere una selectividad por defecto para el filtro de rango y no una estimación con estadísticas de la distribución de fechas. El real (164.370, ~8%) es menor.
- ¿Importa acá? Poco: aun estimando mal, `users` sigue siendo el lado chico, así que la tabla hash se construye con el lado correcto. Un plan con estimaciones malas puede ser bueno igual; lo que importa es si el error cambia una decisión.
- Cuándo importa: cuando invierte qué lado se construye (hash enorme, spill a disco), cambia el orden de joins en consultas con varios joins (un intermedio que se cree chico explota), elige nested loop creyendo que hay pocas filas, o asigna poca memoria.
- Filtro dinámico: después de construir la tabla hash con los 10.000 usuarios de AR, el motor empuja al scan de `orders` un filtro con los `user_id` que existen en el hash (*join filter pushdown*, parecido a un bloom filter). Así descarta en el scan las órdenes que no van a matchear y solo suben 16.437 filas.
- Qué hacer ante una mala estimación: mirar estimado vs. real en cada operador; actualizar estadísticas donde existan (`ANALYZE` en Postgres); reescribir para que el filtro sea estimable; materializar un intermedio para que su tamaño sea conocido; en último caso, hints si el motor los soporta. Y medir antes y después.
- **L4:** distingue "estimación mala" de "plan malo" y explica el filtro dinámico.

## Recursos

- CMU 15-445/645 *Intro to Database Systems* (Andy Pavlo): clases de query execution, joins y query optimization.
- Viktor Leis et al., "How Good Are Query Optimizers, Really?" (VLDB 2015).
- P. Griffiths Selinger et al., "Access Path Selection in a Relational Database Management System" (SIGMOD 1979).
- Documentación de DuckDB: "EXPLAIN" y "Profiling".
- Documentación de PostgreSQL: "Using EXPLAIN".
- Documentación de Snowflake: "Query Profile".

## Vehículos tecnológicos

DuckDB (`EXPLAIN` / `EXPLAIN ANALYZE`), PostgreSQL (`EXPLAIN (ANALYZE, BUFFERS)`), Snowflake Query Profile, Spark UI y planes de Spark SQL, Parquet (estadísticas por row group).
