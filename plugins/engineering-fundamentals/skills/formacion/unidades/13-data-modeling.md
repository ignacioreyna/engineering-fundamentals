---
id: 13
titulo: Data Modeling & Relational Theory
modulo: IV — Data & Information Engineering
track: data-platform
prerrequisitos: [1]
curada: true
---

# 13 · Data Modeling & Relational Theory

## Por qué importa en la era de la IA

Una IA escribe un SQL sintácticamente impecable sobre cualquier esquema. Lo que no sabe es si ese join multiplica filas, si la dimensión que usa cambió en el tiempo o si el grano de la tabla permite responder la pregunta. Los errores de modelado no fallan: devuelven números plausibles y equivocados. Detectarlos requiere pensar en conjuntos, cardinalidades y grano, no en sintaxis.

## Temas

- Teoría de conjuntos.
- Álgebra relacional.
- Cardinalidad.
- Normalización y desnormalización.
- Constraints.
- Entity-relationship modeling.
- Dimensional modeling.
- Temporal data modeling.

## Criterio de skip (L3)

Puede diseñar un modelo de datos consistente con un dominio de negocio y sus patrones de acceso.

## Rúbrica

| Nivel | Evidencia observable |
|-------|----------------------|
| L0 | No distingue entidad de relación ni sabe qué es una clave primaria o foránea. No puede decir qué representa una fila de una tabla. |
| L1 | Explica claves, cardinalidades (1:1, 1:N, N:M), normalización y la diferencia entre hechos y dimensiones, con ejemplos. |
| L2 | Diseña un esquema razonable para un dominio simple, pero no declara el grano ni anticipa fan-out o cambios históricos hasta que se los señalan. |
| L3 | Declara el grano de cada tabla, predice la cardinalidad de un join antes de ejecutarlo, detecta sin ayuda fan-out y joins temporales incorrectos, y elige cómo historizar un atributo (SCD1 vs SCD2) según la pregunta de negocio. Respalda el modelo con constraints o tests. |
| L4 | Justifica cuándo normalizar y cuándo desnormalizar según motor, patrones de acceso y quién consume; diseña para la evolución del dominio (nuevos atributos, cambios de grano) y explica el costo de cada decisión. |

## Preguntas de diagnóstico

1. **(L1)** ¿Qué es el grano de una tabla de hechos? Dame el grano de una tabla de transacciones de pago.
   - *Buscar:* "qué representa una fila"; "una fila por transacción" (o por intento, por ítem), dicho explícitamente.
2. **(L2)** Tenés `orders` y `order_items` (1:N). ¿Cuántas filas devuelve el join? ¿Qué pasa con `sum(orders.shipping_cost)` después del join?
   - *Buscar:* tantas filas como ítems (de órdenes que tengan ítems); el costo de envío se suma una vez por ítem, queda inflado.
3. **(L3)** Un reporte de ventas por categoría de comercio cambia los números de meses pasados cada vez que un comercio cambia de rubro. ¿Qué está pasando y qué opciones tenés?
   - *Buscar:* la dimensión guarda solo el valor actual (SCD1), así que la historia se reescribe. Opciones: SCD2 con vigencias y join temporal, o snapshotear el atributo en el hecho. Elegir según si la pregunta es "como era" o "como es hoy".
4. **(L3)** ¿Por qué un `NOT IN (subquery)` puede devolver cero filas cuando esperás muchas?
   - *Buscar:* si la subquery devuelve algún `NULL`, `x NOT IN (..., NULL)` evalúa a `NULL` para todos los `x` que no están, por la lógica de tres valores. Usar `NOT EXISTS`.
5. **(L4)** En un warehouse columnar, ¿armarías una tabla ancha desnormalizada (one big table) o un esquema estrella para consumo de analistas? ¿De qué depende?
   - *Buscar:* columnar tolera tablas anchas (solo lee columnas usadas); OBT simplifica el consumo y evita joins mal hechos, pero duplica atributos, complica la historización y acopla el modelo a un caso de uso. La estrella separa responsabilidades y conformidad de dimensiones. Depende de quién consume, volatilidad de atributos y cuántos casos de uso comparten dimensiones.
6. **(L4)** ¿Qué constraints declararías en un warehouse que no las hace cumplir (por ejemplo, Snowflake no aplica PK ni FK)? ¿Para qué sirven igual?
   - *Buscar:* documentan intención; algunos optimizadores las usan como hints (con `RELY`); hay que verificarlas con tests (unicidad, not null, relaciones) porque el motor no lo hace.

## Ejercicios

### E1 — Reasoning: órdenes con ítems y pagos

```sql
-- orders: (1, cliente 100), (2, cliente 200), (3, cliente 300)
-- order_items (order_id, sku, amount): (1,A,10), (1,B,20), (1,C,30), (2,D,50), (3,E,15)
-- payments (order_id, method, amount): (1,card,40), (1,qr,20), (2,qr,50)

select o.order_id, count(*) as n, sum(i.amount) as items_total, sum(p.amount) as paid_total
from orders o
join order_items i on i.order_id = o.order_id
join payments p on p.order_id = o.order_id
group by o.order_id;
```

**Pregunta:** antes de ejecutar, ¿qué filas y valores devuelve? ¿Qué está mal y cómo se escribe bien?

#### Clave

- Orden 1: 3 ítems × 2 pagos = 6 filas. `items_total` = 60 × 2 = **120**; `paid_total` = 60 × 3 = **180**. Orden 2: 1 × 1 → n = 1, 50 y 50. Orden 3 **no aparece** (no tiene pagos, inner join la descarta).
- Resultado: `(1, 6, 120, 180)`, `(2, 1, 50, 50)`. Verificado con DuckDB 2.0.1.
- Problema: dos relaciones 1:N independientes (ítems y pagos) unidas por la misma clave producen un producto cartesiano por orden (fan-out, también llamado *chasm trap*).
- Fix: agregar cada relación a grano orden antes de unir, y usar `left join` si se quieren las órdenes sin pagos:

```sql
with i as (select order_id, sum(amount) items_total from order_items group by 1),
     p as (select order_id, sum(amount) paid_total from payments group by 1)
select o.order_id, i.items_total, coalesce(p.paid_total, 0) as paid_total
from orders o
left join i using (order_id)
left join p using (order_id);
-- (1, 60, 60), (2, 50, 50), (3, 15, 0)
```

- **L3** requiere predecir los números (o al menos el 6 y la duplicación en ambas sumas) y notar que la orden 3 desaparece.

**Repregunta:** alguien propone dejar la query como está y cambiar a `sum(distinct i.amount)` y `sum(distinct p.amount)`; con estos datos da `(1, 6, 60, 60)` y `(2, 1, 50, 50)`. ¿Queda bien? → **Esperado:** no, acierta por casualidad: `distinct` colapsa montos iguales, no filas repetidas. Si la orden 1 tuviera dos pagos de 30, `paid_total` daría 30 en vez de 60 (verificado con DuckDB 2.0.1). El fix es agregar cada relación a grano orden antes del join.

### E2 — Diagnosis: ventas por rubro con dimensión SCD2 [sin IA]

```sql
-- dim_merchant (SCD2): merchant_id, category, valid_from, valid_to
--   (7, 'gastronomia',  2024-01-01, 2024-06-01)
--   (7, 'supermercado', 2024-06-01, 9999-12-31)
--   (8, 'farmacia',     2024-01-01, 9999-12-31)
-- fct_tx: (1, merchant 7, 2024-03-10, 100), (2, merchant 7, 2024-07-15, 200), (3, merchant 8, 2024-05-01, 50)

select d.category, sum(f.amount)
from fct_tx f
join dim_merchant d using (merchant_id)
group by d.category;
```

El total de ventas del reporte da 650, pero la suma de `fct_tx` es 350. **¿Qué pasa y cómo se corrige?**

#### Clave

- La dimensión tiene una fila por versión. Joinear solo por `merchant_id` cruza cada transacción del comercio 7 con sus 2 versiones: gastronomía 300, supermercado 300, farmacia 50 → 650.
- Fix: join temporal por vigencia, con intervalo semiabierto para no matchear dos versiones en la fecha de corte:

```sql
join dim_merchant d
  on d.merchant_id = f.merchant_id
 and f.tx_date >= d.valid_from
 and f.tx_date <  d.valid_to
-- gastronomia 100, supermercado 200, farmacia 50
```

- Alternativa: resolver la clave sustituta de la versión (`merchant_sk`) al cargar el hecho y joinear por esa clave.
- **L3:** identifica las versiones múltiples y escribe el join temporal. **L4:** además menciona el intervalo semiabierto (con `<=` en ambos extremos, la fecha de corte matchea dos versiones), un test de que el join no cambia el conteo del hecho, y la opción de clave sustituta.

**Repregunta:** con el join temporal ya corregido, la versión 'supermercado' del comercio 7 empieza el 2024-07-01 (queda un hueco de un mes) y hay una transacción de 80 el 2024-06-15. ¿Qué da el reporte? → **Esperado:** la transacción desaparece sin error: el reporte suma 350 y el hecho 430 (verificado con DuckDB 2.0.1). Un hueco pierde filas y un solapamiento las duplica; por eso el test es "cada hecho matchea exactamente una versión" (o un `left join` con miembro desconocido que haga visible el hueco).

### E3 — Implementation: modelo dimensional de pagos

En el sandbox, con DuckDB (`uv run -p 3.12 --with duckdb==2.0.1 python`). Dominio: una billetera digital donde usuarios pagan en comercios con QR o tarjeta; algunos pagos tienen una promoción aplicada (como máximo una); los comercios cambian de rubro y de plan comercial con el tiempo.

1. Declarar el grano de cada tabla en un comentario.
2. Crear el modelo (hechos y dimensiones) con datos sintéticos.
3. Responder con SQL: (a) monto pagado por rubro de comercio *según el rubro vigente al momento del pago*, (b) porcentaje de pagos con promoción por mes, (c) cantidad de usuarios que pagaron en más de 3 comercios distintos en un mes.
4. Escribir tests: unicidad de clave del hecho, que todo pago matchee exactamente una versión de comercio, y que la suma del hecho no cambie al joinear dimensiones.

Se puede usar IA libremente. Lo que se evalúa es la Defense: ¿por qué ese grano? ¿qué pasa si mañana un pago puede tener dos promociones?

#### Clave

- Referencia: `fct_payments` con grano **una fila por pago**; `dim_user`; `dim_merchant` SCD2 (rubro y plan con `valid_from`/`valid_to`); `dim_promotion`; `promotion_id` nullable en el hecho (la relación es 0..1); `dim_date` opcional en DuckDB.
- (a) requiere join temporal (ver E2) o clave sustituta. (b) es `avg(case when promotion_id is not null then 1 else 0 end)` por mes. (c) `count(distinct merchant_id) > 3` agrupando por usuario y mes.
- Tests: `count(*) = count(distinct payment_id)`; para cada pago, exactamente una versión vigente; `sum(amount)` igual antes y después de los joins.
- Dos promociones por pago: la FK en el hecho deja de alcanzar. Opciones: tabla puente `payment_promotion` (con factor de asignación si hay que repartir el descuento) o un hecho de grano pago-promoción. Lo importante es que la persona note que cambia la cardinalidad y que las sumas por promoción pueden duplicar el monto del pago.

### E4 — Defense: normalizar o no

Un equipo propone reemplazar el esquema estrella de pagos por una única tabla ancha con ~150 columnas (atributos de usuario, comercio, promoción y dispositivo copiados en cada pago), para que los analistas "no tengan que hacer joins". El warehouse es columnar.

**Preguntas:** ¿qué ganás y qué perdés? ¿Qué pasa con los atributos que cambian en el tiempo? ¿Cómo decidirías?

#### Clave

- Gana: consultas simples, menos joins mal hechos (E1, E2), buen rendimiento en columnar porque solo se leen las columnas usadas y la compresión absorbe la repetición.
- Pierde: cada atributo copiado queda congelado al valor de cuando se cargó la fila (o hay que reescribir la historia con un full refresh); cambiar un atributo implica reconstruir la tabla; dimensiones no conformadas entre distintas tablas anchas (el "rubro" de un modelo no coincide con el de otro); mayor costo de recomputo.
- Atributos que cambian: hay que decidir explícitamente si la tabla muestra el valor al momento del hecho o el actual; mezclar ambos sin documentarlo es el error típico.
- Decisión razonable: mantener la estrella como capa de modelo (fuente de verdad, dimensiones conformadas) y exponer tablas anchas como capa de consumo derivada para casos de uso concretos. **L4** pide esta distinción entre modelo y consumo, no un "sí" o "no" absoluto.

## Recursos

- Ralph Kimball y Margy Ross, *The Data Warehouse Toolkit* (3ra edición).
- C. J. Date, *SQL and Relational Theory* (O'Reilly).
- Martin Kleppmann, *Designing Data-Intensive Applications* — capítulo sobre modelos de datos y lenguajes de consulta.
- Richard T. Snodgrass, *Developing Time-Oriented Database Applications in SQL* (disponible gratis en el sitio del autor).
- Documentación de dbt sobre snapshots (SCD2).

## Vehículos tecnológicos

SQL (DuckDB, Postgres, Snowflake), dbt (modelos, tests, snapshots), herramientas de diagramado ER (dbdiagram, Mermaid `erDiagram`), Data Vault como alternativa de modelado de integración.
