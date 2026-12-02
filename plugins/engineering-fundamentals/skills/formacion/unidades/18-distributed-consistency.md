---
id: 18
titulo: Distributed State & Consistency
modulo: V — Distributed Systems
track: data-platform
prerrequisitos: [11, 17]
curada: true
---

# 18 · Distributed State & Consistency

## Por qué importa en la era de la IA

Las garantías de consistencia son de lo que más se asume sin verificar. Una IA puede escribir código que lee de una réplica justo después de escribir en el primario, o un lock distribuido sin fencing, y el código se ve impecable. Saber qué garantías da realmente cada sistema ante fallos parciales es lo que permite detectarlo.

## Temas

- Replicación y sharding.
- CAP theorem.
- Consistency models.
- Quorums.
- Consensus.
- Leader election.
- Distributed coordination.
- Distributed transactions.

## Criterio de skip (L3)

Puede razonar sobre el comportamiento de un sistema ante fallos parciales y particiones de red.

## Rúbrica

| Nivel | Evidencia observable |
|-------|----------------------|
| L0 | Asume que lo que se escribió se lee inmediatamente en cualquier nodo; no conoce replicación ni sharding. |
| L1 | Explica replicación vs. sharding, enuncia CAP y distingue consistencia fuerte de eventual con un ejemplo. |
| L2 | Reconoce un problema de consistencia cuando se lo describen (lectura desactualizada de una réplica), pero no anticipa cuándo ocurre ni qué garantía falta. |
| L3 | Ante un escenario con fallo parcial (réplica con lag, partición de red, líder que se cae a mitad de una escritura), describe qué puede observar cada cliente, qué garantía se rompe (read-your-writes, linearizabilidad, monotonic reads) y propone un mecanismo que la restaure (quorum, leer del líder, fencing token). |
| L4 | Elige el modelo de consistencia según el dominio y su costo en latencia y disponibilidad; explica por qué no implementaría consenso propio y qué delegaría en un sistema probado (ZooKeeper, etcd, una base con transacciones). |

## Preguntas de diagnóstico

1. **(L1)** ¿Qué diferencia hay entre replicación y sharding? ¿Qué problema resuelve cada uno?
   - *Buscar:* replicación = copias de los mismos datos (disponibilidad, escalar lecturas); sharding = repartir datos distintos entre nodos (escalar escritura y volumen). Se combinan.
2. **(L2)** ¿Qué dice realmente el teorema CAP? ¿Por qué "elegí 2 de 3" es una simplificación engañosa?
   - *Buscar:* ante una partición de red, un sistema tiene que elegir entre consistencia (linearizable) y disponibilidad; sin partición no hay que elegir. Las particiones no son opcionales. Matiz L4: PACELC (latencia vs. consistencia sin partición).
3. **(L3)** Un usuario cambia su email, la app redirige a su perfil y ve el email viejo. La app escribe al primario y lee de réplicas. ¿Qué pasa y cómo lo arreglás?
   - *Buscar:* lag de replicación rompe read-your-writes. Opciones: leer del primario después de una escritura propia (o por un tiempo), leer de una réplica que esté al menos en la posición de la escritura (LSN/timestamp), sticky session al primario.
4. **(L3)** N = 3 réplicas, W = 2, R = 1. ¿Se puede leer un valor viejo? ¿Y con R = 2?
   - *Buscar:* con R + W = 3 ≤ N el quorum de lectura puede no solaparse con el de escritura → sí. Con R = 2, R + W > N → se solapan en al menos un nodo; con versionado se obtiene el último valor (con matices ante fallos concurrentes y sloppy quorums).
5. **(L4)** Un proceso toma un lock distribuido con TTL, sufre una pausa de GC más larga que el TTL y después escribe en el storage. ¿Qué puede salir mal y cómo se previene?
   - *Buscar:* el lock venció y otro proceso lo tomó; ambos escriben. Fencing token: número monotónico entregado con el lock que el storage verifica y rechaza si es viejo. El lock solo no alcanza.
6. **(L4)** Necesitás que una operación actualice datos en dos servicios con bases distintas. ¿Two-phase commit, saga u otra cosa?
   - *Buscar:* 2PC bloquea si el coordinador falla y acopla disponibilidad; saga con compensaciones acepta estados intermedios visibles; outbox para publicar cambios de forma atómica con la escritura local. Elegir según qué inconsistencia temporal tolera el negocio.

## Ejercicios

### E1 — Reasoning: partición de red con consenso [sin IA]

Un cluster de 5 nodos con consenso por mayoría (tipo Raft) se parte en dos: 2 nodos, incluido el líder actual, de un lado y 3 del otro. Los clientes siguen mandando escrituras a ambos lados.

**Preguntas:** ¿qué pasa en cada lado durante la partición? ¿Qué escrituras se confirman? ¿Qué pasa al reconectarse? ¿Puede un cliente leer un dato viejo del líder original?

#### Clave

- **Lado de 3:** deja de recibir heartbeats, uno de sus nodos inicia una elección con un término mayor y gana con 3 de 5 votos. Acepta y **confirma** escrituras (3 es mayoría).
- **Lado de 2:** el líder viejo sigue creyéndose líder, pero no puede replicar a la mayoría. Sus escrituras quedan **sin confirmar**; los clientes reciben timeout o error, no un OK.
- **Al reconectarse:** el líder viejo ve un término mayor, pasa a seguidor y descarta las entradas no confirmadas de su log, reemplazándolas por las del nuevo líder. Nunca hay dos líderes confirmando en el mismo término.
- **Lecturas:** si el líder viejo responde lecturas desde su estado local, puede devolver datos viejos durante la partición. Para lecturas linealizables tiene que confirmar que sigue siendo líder (consultar a la mayoría, o leases con supuestos de reloj).
- **L3:** describe ambos lados correctamente y explica por qué nunca se confirman escrituras en el lado minoritario. **L4:** detecta el problema de lecturas desde un líder viejo y cómo se resuelve.

**Repregunta:** la partición deja tres grupos aislados de 2, 2 y 1 nodos. ¿Qué pasa? → **Esperado:** ningún grupo tiene mayoría (3 de 5): nadie puede elegir líder ni confirmar escrituras, y el cluster queda sin escrituras hasta que se reconecte. Es la elección de consistencia sobre disponibilidad: es preferible no responder a confirmar algo que otra mayoría podría contradecir.

### E2 — Diagnosis: job con lock en Redis

Un job corre en varias instancias:

```text
if redis.set("lock:job", instance_id, nx=True, ex=30):
    rows = db.read_pending()
    process(rows)          # a veces tarda 45 s
    db.mark_done(rows)
    redis.delete("lock:job")
```

**Preguntas:** ¿qué puede salir mal? Armá una línea de tiempo concreta. ¿Cómo lo corregís?

#### Clave

Línea de tiempo (simulada en el sandbox con reloj lógico):
- t=0: A toma el lock (TTL 30 s) y lee los pendientes `r1, r2`.
- t=31: el lock venció; B lo toma, lee los **mismos** `r1, r2` y los procesa.
- t=45: A termina y escribe `r1, r2` otra vez → **4 escrituras en vez de 2**.
- t=45: A hace `delete` y borra **el lock de B**.
- t=46: C toma el lock mientras B todavía cree que lo tiene.

Correcciones:
- **Liberar solo si el lock es propio**, de forma atómica: comparar el valor y borrar en una operación (en Redis, un script Lua). Evita el `delete` ajeno, pero no la doble ejecución.
- **Fencing token:** un número creciente entregado con el lock, que el storage verifica y rechaza si es viejo. En la simulación, las escrituras de A (token 1) se rechazan después de las de B (token 2).
- **No depender del lock para la corrección:** reclamar filas con una actualización condicional en la base (`update ... set owner = :me where id = :id and status = 'pending'`) y hacer el procesamiento idempotente.
- Renovar el TTL no alcanza: una pausa (GC, VM congelada) más larga que el TTL reproduce el problema.
- **L3:** encuentra la doble ejecución y el `delete` ajeno con una línea de tiempo concreta. **L4:** propone fencing o reclamo condicional, y explica por qué un lock con TTL solo es una optimización y no garantiza exclusión mutua.

**Repregunta:** se reemplaza Redis por un lock de etcd o ZooKeeper, que usan consenso. ¿Queda resuelto? → **Esperado:** no por sí solo. El consenso hace que el estado del lock sea correcto, pero el cliente puede seguir creyendo que lo tiene después de que su lease venció (pausa de GC, red lenta) y escribir igual. Sigue haciendo falta que el storage verifique un fencing token; estos sistemas lo facilitan (revisión de etcd, zxid de ZooKeeper), pero alguien tiene que chequearlo.

### E3 — Implementation: simular quorums

En el sandbox, simular N réplicas con versiones. Una escritura llega solo a W réplicas al azar (las demás quedan con la versión vieja). Una lectura consulta R réplicas al azar y devuelve la versión más alta. Medir la tasa de lecturas viejas, justo después de una escritura, para (N, W, R) = (3, 2, 1), (3, 2, 2), (3, 1, 1), (5, 2, 2) y (5, 3, 3). Se puede usar IA.

#### Clave

- Resultados (200.000 pruebas por caso): (3, 2, 1) → **0,333**; (3, 2, 2) → **0**; (3, 1, 1) → **~0,667**; (5, 2, 2) → **0,30**; (5, 3, 3) → **0**.
- Fórmula exacta: probabilidad de que las R réplicas leídas caigan todas fuera de las W escritas = C(N−W, R) / C(N, R). Por ejemplo, (3, 2, 1) → 1/3; (5, 2, 2) → 3/10.
- Con R + W > N los conjuntos siempre se solapan → 0 lecturas viejas en este modelo.
- Supuesto del modelo: se mide justo después de la escritura, antes de que la replicación en background ponga al día al resto.
- **L3:** implementa, obtiene los números y explica R + W > N. **L4:** nombra lo que el modelo no captura: sloppy quorums y hinted handoff, escrituras concurrentes que necesitan versionado (relojes vectoriales, o last-write-wins con riesgo por relojes desfasados), y que R + W > N no da linearizabilidad por sí solo.

### E4 — Defense: elegir consistencia

Tres casos: el saldo de una billetera, un contador de likes y el catálogo de comercios mostrado en una app. **Pedir qué modelo de consistencia elegiría para cada uno y qué costo acepta.**

#### Clave

Una buena respuesta cubre:
- **Saldo:** consistencia fuerte o transacciones; no se puede gastar dos veces el mismo saldo. Costo aceptado: mayor latencia y menor disponibilidad ante particiones (mejor rechazar una operación que aceptar un doble gasto).
- **Likes:** consistencia eventual. Contadores que se fusionan (CRDT tipo G-Counter o agregación periódica). Un conteo levemente atrasado no le cuesta nada al negocio.
- **Catálogo:** eventual, con lag acotado y conocido (caché con TTL, réplicas de lectura). Read-your-writes solo para quien edita el catálogo.
- El criterio es el **costo de un error para el negocio**, no una preferencia técnica.
- **L3:** elige bien los tres y justifica con el costo del error. **L4:** baja la elección a mecanismos concretos (transacción, CRDT, TTL, sesión) y reconoce casos mixtos (por ejemplo, el saldo mostrado puede ser eventual, pero el débito no).

## Recursos

- Martin Kleppmann, *Designing Data-Intensive Applications* — capítulos de replicación, particionado, transacciones y consistencia y consenso.
- Leslie Lamport, "Time, Clocks, and the Ordering of Events in a Distributed System" (Communications of the ACM, 1978).
- Diego Ongaro y John Ousterhout, "In Search of an Understandable Consensus Algorithm" (USENIX ATC, 2014).
- Eric Brewer, "CAP Twelve Years Later: How the 'Rules' Have Changed" (IEEE Computer, 2012).
- Martin Kleppmann, "How to do distributed locking" (blog, 2016).
- Análisis de Jepsen (jepsen.io).

## Vehículos tecnológicos

PostgreSQL y MySQL con réplicas de lectura, DynamoDB y Cassandra (quorums configurables), ZooKeeper y etcd (coordinación y elección de líder), Redis como lock (y sus límites), Kafka (replicación de particiones e ISR).
