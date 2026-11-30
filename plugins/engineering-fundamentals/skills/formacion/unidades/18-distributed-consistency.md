---
id: 18
titulo: Distributed State & Consistency
modulo: V — Distributed Systems
track: data-platform
prerrequisitos: [11, 17]
curada: false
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

### E1 — Reasoning: partición de red

Un cluster de 5 nodos con un líder se parte en dos: 2 nodos (incluido el líder actual) de un lado, 3 del otro. Usa un protocolo de consenso con mayoría (tipo Raft). Pedir que describa qué pasa en cada lado durante la partición, qué escrituras se confirman y qué pasa al reconectarse.

- *Qué buscar:* el lado de 3 elige un nuevo líder y sigue aceptando escrituras; el viejo líder no logra mayoría y no puede confirmar escrituras; al reconectarse, el viejo líder ve un término mayor, pasa a seguidor y descarta lo no confirmado. Nunca hay dos líderes confirmando en el mismo término.

### E2 — Diagnosis: el lock que no protege [sin IA]

Dar este pseudocódigo de un job que corre en varias instancias:

```text
if redis.set("lock:job", instance_id, nx=True, ex=30):
    rows = db.read_pending()
    process(rows)          # a veces tarda 45 s
    db.mark_done(rows)
    redis.delete("lock:job")
```

Pedir qué puede salir mal y cómo corregirlo.

- *Qué buscar:* si `process` tarda más que el TTL, otra instancia toma el lock y procesa los mismos registros; además el `delete` final puede borrar el lock de otra instancia. Correcciones: borrar solo si el valor es propio (atómicamente), fencing token verificado en la escritura, o hacer el procesamiento idempotente / reclamar filas con una actualización condicional en la base.

### E3 — Implementation: réplica con lag

En el sandbox, simular un primario y una réplica (dos diccionarios o dos bases SQLite) con replicación asíncrona y un lag configurable. Implementar un cliente con read-your-writes: después de escribir, recuerda la versión y solo lee de la réplica si ya la alcanzó. Se puede usar IA.

- *Qué buscar:* entiende qué garantía implementó y cuál no (por ejemplo, otro cliente puede seguir leyendo viejo); test que lo demuestre.

### E4 — Defense: elegir consistencia

Dar tres casos: saldo de una billetera, contador de likes y catálogo de comercios mostrado en una app. Pedir qué modelo de consistencia elegiría para cada uno y qué costo acepta.

- *Qué buscar:* saldo con consistencia fuerte o transacciones (y aceptar menor disponibilidad o mayor latencia); likes eventual con merge (contadores CRDT o agregación); catálogo eventual con lag acotado. Justifica en términos del costo de un error para el negocio.

## Recursos

- Martin Kleppmann, *Designing Data-Intensive Applications* — capítulos de replicación, particionado, transacciones y consistencia y consenso.
- Leslie Lamport, "Time, Clocks, and the Ordering of Events in a Distributed System" (Communications of the ACM, 1978).
- Diego Ongaro y John Ousterhout, "In Search of an Understandable Consensus Algorithm" (USENIX ATC, 2014).
- Eric Brewer, "CAP Twelve Years Later: How the 'Rules' Have Changed" (IEEE Computer, 2012).
- Martin Kleppmann, "How to do distributed locking" (blog, 2016).
- Análisis de Jepsen (jepsen.io).

## Vehículos tecnológicos

PostgreSQL y MySQL con réplicas de lectura, DynamoDB y Cassandra (quorums configurables), ZooKeeper y etcd (coordinación y elección de líder), Redis como lock (y sus límites), Kafka (replicación de particiones e ISR).
