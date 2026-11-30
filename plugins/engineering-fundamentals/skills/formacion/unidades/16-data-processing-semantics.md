---
id: 16
titulo: Data Processing Semantics
modulo: IV — Data & Information Engineering
track: data-platform
prerrequisitos: [13, 15]
curada: true
---

# 16 · Data Processing Semantics

## Por qué importa en la era de la IA

Una IA genera en segundos un pipeline incremental que funciona el día uno. Lo que no garantiza es que el pipeline siga siendo correcto el día que un evento llega dos veces, llega tarde, o hay que reprocesar una semana. Esas propiedades no se ven leyendo el código por encima: hay que saber qué preguntarle.

## Temas

- Batch vs. streaming.
- Incremental processing.
- Change Data Capture.
- Event time vs. processing time.
- Late-arriving data.
- Deduplicación e idempotencia.
- Schema evolution.
- Replay y backfills.

## Criterio de skip (L3)

Puede diseñar un procesamiento incremental correcto frente a duplicados, actualizaciones, fallos y eventos fuera de orden.

## Rúbrica

| Nivel | Evidencia observable |
|-------|----------------------|
| L0 | No distingue carga full de incremental, ni event time de processing time. |
| L1 | Explica qué es idempotencia, CDC y late data, con un ejemplo. |
| L2 | Implementa una carga incremental con watermark o MERGE, pero no anticipa duplicados ni datos tardíos sin que se los señalen. |
| L3 | Identifica sin ayuda por qué un incremental pierde o duplica datos, y propone una corrección verificable (clave de dedup, lookback, MERGE idempotente). Puede razonar un backfill sin romper el estado. |
| L4 | Elige entre estrategias (lookback fijo vs. watermark por partición vs. reprocesamiento completo) según volumen, costo y SLA; explica qué garantías da cada una y cuándo conviene no ser incremental. |

## Preguntas de diagnóstico

1. **(L1)** ¿Qué significa que un proceso sea idempotente? Dame un ejemplo de una carga que no lo es.
   - *Buscar:* "correrlo N veces deja el mismo resultado que correrlo una"; ejemplo tipo `INSERT` sin dedup.
2. **(L2)** Tenés una tabla de eventos con `event_ts` y `loaded_at`. ¿Cuál usás como cursor de un incremental y por qué?
   - *Buscar:* `loaded_at` (o equivalente de ingesta) es monótono respecto de lo que ya procesaste; `event_ts` pierde eventos tardíos. Matiz L3: aún `loaded_at` puede tener problemas si la ingesta no es monótona (cargas paralelas, reloj).
3. **(L3)** Un modelo incremental filtra `where event_ts > (select max(event_ts) from this)`. Los números del día anterior siempre quedan un 2% abajo respecto de un recálculo full. ¿Qué pasa y cómo lo arreglás?
   - *Buscar:* eventos tardíos con `event_ts` menor al máximo ya cargado quedan afuera para siempre. Fix: lookback (`> max - interval`) + MERGE con clave única para no duplicar, o cursor por tiempo de ingesta.
4. **(L3)** Tenés que reprocesar los últimos 30 días de un modelo incremental por un bug en la lógica. ¿Qué hacés y qué puede salir mal?
   - *Buscar:* borrar o sobrescribir el rango con lógica nueva de forma atómica (delete+insert por partición, o MERGE), cuidar dependencias downstream, no duplicar, ver si el estado acumulado (ej. "primer evento del usuario") depende de datos fuera del rango.
5. **(L4)** ¿Cuándo no harías un modelo incremental?
   - *Buscar:* volumen chico donde full refresh es barato; lógica con estado global (rankings, primeras ocurrencias) donde el incremental es frágil; costo de mantenimiento vs. ahorro de cómputo.
6. **(L4)** Un productor agrega un campo nuevo y renombra otro. ¿Cómo debería reaccionar el pipeline y quién decide?
   - *Buscar:* compatibilidad hacia atrás/adelante, contratos, agregar es seguro y renombrar es breaking, falla ruidosa vs. silenciosa, contrato explícito con el productor.

## Ejercicios

### E1 — Reasoning: el incremental que pierde datos

Tabla `events(event_id, user_id, event_ts, loaded_at)`. El modelo incremental corre cada hora:

```sql
insert into fct_events
select * from events
where event_ts > (select coalesce(max(event_ts), '1970-01-01') from fct_events);
```

Secuencia de cargas en `events`:

| Corrida | Filas que llegan (event_id, event_ts) |
|---------|---------------------------------------|
| 10:00 | (1, 09:10), (2, 09:40) |
| 11:00 | (3, 10:20), (4, 09:55) |
| 12:00 | (3, 10:20) ← duplicado reenviado por el productor, (5, 11:30) |

**Pregunta:** ¿qué filas tiene `fct_events` después de la corrida de las 12:00? ¿Qué propiedades fallan?

#### Clave

- Tras 10:00: {1, 2}. max = 09:40.
- Tras 11:00: entran 3 (10:20) y 4 (09:55), ambos > 09:40. {1, 2, 3, 4}. max = 10:20.
- Tras 12:00: el duplicado de 3 tiene event_ts = 10:20, que **no** es > 10:20 → no entra. 5 entra. {1, 2, 3, 4, 5}.
- Resultado correcto *por casualidad*. Falla de fondo: si el evento 4 hubiera llegado a las 12:00 (después de que max fuera 10:20) se perdía para siempre (late data). Y el dedup depende de que el duplicado tenga exactamente el mismo `event_ts`; si el productor reenvía con un ts distinto, duplica. No es idempotente si la misma corrida se ejecuta dos veces con datos nuevos parcialmente cargados.
- **L3** requiere ver ambos problemas (late data y dedup accidental) sin pistas.

### E2 — Diagnosis: MERGE que duplica [sin IA]

```sql
merge into dim_users t
using (
  select user_id, email, updated_at
  from raw_users
  where updated_at > (select max(updated_at) from dim_users)
) s
on t.user_id = s.user_id
when matched then update set email = s.email, updated_at = s.updated_at
when not matched then insert (user_id, email, updated_at) values (s.user_id, s.email, s.updated_at);
```

En `raw_users` (CDC) un mismo `user_id` puede aparecer varias veces en el rango (varios updates entre corridas). **¿Qué pasa y cómo lo arreglás?**

#### Clave

- Con varias filas de origen por `user_id` hay dos casos. Si el usuario ya existe en destino, varias filas matchean la misma fila: en Snowflake el MERGE falla por defecto (`ERROR_ON_NONDETERMINISTIC_MERGE = TRUE`) y, si ese parámetro está desactivado, aplica una de las versiones de forma no determinística. Si el usuario todavía no existe, todas las filas caen en `not matched` y se insertan duplicados, en cualquier motor.
- Fix: deduplicar la fuente quedándose con la última versión por clave: `qualify row_number() over (partition by user_id order by updated_at desc) = 1`.
- Segundo problema (L3+): el filtro `updated_at > max(updated_at)` tiene el mismo riesgo de late data que E1. Además, si `raw_users` trae deletes (CDC con op = 'D'), el MERGE no los maneja.
- **L3:** ve el problema de múltiples filas por clave y propone el dedup. **L4:** además señala el filtro y los deletes.

### E3 — Implementation: incremental correcto

En el sandbox, con DuckDB (`uv run --with duckdb python`):

1. Crear `events` con duplicados y eventos tardíos (usar las filas de E1 y agregar el evento 6 con `event_ts` = 09:00 que llega en la corrida de las 13:00).
2. Implementar una carga incremental que: (a) no pierda eventos tardíos de hasta 6 horas, (b) no duplique aunque el productor reenvíe, (c) sea idempotente (correrla dos veces seguidas no cambia el resultado).
3. Escribir un test que lo demuestre comparando contra un recálculo full.

Se puede usar IA libremente. Lo que se evalúa es la Defense: ¿por qué 6 horas? ¿qué pasa con un evento que llega a las 7 horas? ¿cómo te enterarías?

#### Clave

- Solución de referencia: cursor por `loaded_at` o lookback sobre `event_ts` (`>= max(event_ts) - interval 6 hour`) + MERGE/`insert ... where not exists` por `event_id`, o `delete+insert` de la ventana.
- Test: correr la carga incremental corrida por corrida, luego un full refresh, y comparar con `except` en ambos sentidos.
- Respuesta esperada a "7 horas": se pierde; detectarlo con un control de reconciliación (conteo incremental vs. full sobre una ventana más amplia, periódico) o con una métrica de lag de `loaded_at - event_ts`.

### E4 — Defense: backfill con estado

Tenés `fct_first_purchase(user_id, first_purchase_ts)` construido incrementalmente. Se descubre que durante 10 días se descartaron compras de una app por un bug en el filtro. Hay que corregir.

**Preguntas:** ¿alcanza con reprocesar esos 10 días? ¿Qué otros modelos se ven afectados? ¿Cómo lo validás?

#### Clave

- No alcanza: un usuario cuya primera compra real estaba en los 10 días tiene hoy un `first_purchase_ts` posterior (incorrecto), y uno sin otras compras no aparece. El modelo tiene estado global: o se recalcula completo, o se recalcula el subconjunto de usuarios afectados con todo su historial.
- Downstream: cualquier modelo que use primera compra (cohortes, CAC, retención) también se corrige.
- Validación: comparar contra recálculo full para una muestra de usuarios afectados; conteo de usuarios por fecha de primera compra antes y después.

## Recursos

- Martin Kleppmann, *Designing Data-Intensive Applications* — capítulos de procesamiento batch y de streams.
- Tyler Akidau, Slava Chernyak, Reuven Lax, *Streaming Systems* (O'Reilly).
- Tyler Akidau, "The world beyond batch: Streaming 101" y "Streaming 102" (O'Reilly Radar).
- Documentación de dbt sobre modelos incrementales y estrategias (`merge`, `delete+insert`, `microbatch`).

## Vehículos tecnológicos

dbt (modelos incrementales), Snowflake/BigQuery `MERGE`, Debezium (CDC), Kafka, Spark Structured Streaming, Apache Flink, DuckDB para practicar localmente.
