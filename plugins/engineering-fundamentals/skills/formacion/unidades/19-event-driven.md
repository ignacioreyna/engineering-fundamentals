---
id: 19
titulo: Event-Driven Architecture
modulo: V — Distributed Systems
track: data-platform
prerrequisitos: [08, 18]
curada: false
---

# 19 · Event-Driven Architecture

## Por qué importa en la era de la IA

Un consumidor de Kafka o SQS generado por IA suele funcionar en el camino feliz. Las preguntas que importan quedan afuera: ¿qué pasa si el consumidor se cae después de procesar y antes de confirmar? ¿Y si dos eventos del mismo usuario llegan en distinto orden? Diseñar comunicación asíncrona correcta exige saber qué garantías da realmente el sistema y cuáles hay que construir.

## Temas

- Queues, topics y event logs.
- Producers y consumers.
- Delivery guarantees.
- Ordering guarantees.
- Retries y dead-letter queues.
- Event sourcing.
- Outbox pattern.
- Consumer idempotency.

## Criterio de skip (L3)

Puede diseñar una comunicación asíncrona tolerante a fallos sin asumir garantías que el sistema no proporciona.

## Rúbrica

| Nivel | Evidencia observable |
|-------|----------------------|
| L0 | Asume que cada mensaje llega exactamente una vez y en orden; no distingue cola de log. |
| L1 | Distingue cola (el mensaje se consume y desaparece) de log (se retiene y se relee por offset); explica at-most-once, at-least-once y exactly-once. |
| L2 | Implementa un consumidor que funciona, pero no anticipa duplicados, reordenamientos o mensajes venenosos sin que se los señalen. |
| L3 | Dado un flujo productor → broker → consumidor, identifica dónde se pierden o duplican mensajes según cuándo se confirma (commit de offset, ack) y propone una corrección verificable: consumidor idempotente, outbox, partición por clave para orden, DLQ con reintentos acotados. |
| L4 | Elige entre colas, logs, event sourcing o llamadas síncronas según acoplamiento, orden y reprocesamiento; explica qué significa realmente "exactly-once" en Kafka y dónde termina esa garantía. |

## Preguntas de diagnóstico

1. **(L1)** ¿Qué diferencia hay entre una cola (SQS, RabbitMQ) y un log de eventos (Kafka)?
   - *Buscar:* en la cola el mensaje se borra al confirmarse y lo procesa un consumidor; en el log se retiene por tiempo/tamaño, varios grupos de consumidores leen independientemente y se puede releer desde un offset.
2. **(L2)** Un consumidor confirma el offset y después procesa el mensaje. ¿Qué garantía tiene? ¿Y si procesa y después confirma?
   - *Buscar:* confirmar antes → at-most-once (si se cae después de confirmar, el mensaje se pierde); procesar antes → at-least-once (si se cae antes de confirmar, se reprocesa → duplicados).
3. **(L3)** Un servicio guarda una orden en su base y después publica `OrderCreated`. A veces hay órdenes sin evento. ¿Por qué y cómo lo resolvés?
   - *Buscar:* dual write no atómico: si el proceso cae entre el commit y la publicación, el evento se pierde. Outbox: escribir el evento en una tabla dentro de la misma transacción y publicarlo con un relay o CDC. El relay es at-least-once → consumidores idempotentes.
4. **(L3)** Los eventos `UserUpdated` de un mismo usuario a veces se aplican en distinto orden. ¿Qué revisás?
   - *Buscar:* Kafka ordena solo dentro de una partición: la clave de partición tiene que ser el `user_id`; reintentos del productor sin idempotencia pueden reordenar; consumidores con procesamiento paralelo dentro de una partición. Defensa adicional: versión en el evento y descartar versiones viejas.
5. **(L4)** Un mensaje malformado hace fallar al consumidor una y otra vez. ¿Qué diseño proponés?
   - *Buscar:* reintentos acotados con backoff; DLQ para no bloquear la partición o la cola; distinguir errores transitorios de permanentes; alerta y proceso para reinyectar desde la DLQ; en logs ordenados, trade-off entre saltear (pierde orden) y bloquear.
6. **(L4)** ¿Qué garantiza el "exactly-once" de Kafka y qué no?
   - *Buscar:* producción idempotente y transacciones que hacen atómico leer-procesar-escribir **dentro de Kafka**; no cubre efectos externos (escribir en una base, llamar a una API). Para eso: idempotencia del lado del efecto o guardar offset y resultado en la misma transacción.

## Ejercicios

### E1 — Reasoning: dónde se pierde o duplica

Dar este consumidor de una cola con visibility timeout de 30 s:

```text
loop:
  msg = queue.receive()
  charge_customer(msg.order_id, msg.amount)   # llama a un proveedor de pagos, a veces tarda 40 s
  queue.delete(msg)
```

Pedir qué pasa cuando el pago tarda 40 s, y qué pasa si el proceso muere entre `charge_customer` y `delete`.

- *Qué buscar:* a los 30 s el mensaje vuelve a ser visible y otro consumidor cobra de nuevo; si muere antes del delete, también se reprocesa. Correcciones: idempotency key hacia el proveedor (order_id), registro de cobros procesados, extender el visibility timeout mientras se procesa.

### E2 — Diagnosis: consumidor no idempotente [sin IA]

Un consumidor de `PaymentApproved` hace `UPDATE balances SET amount = amount + :x WHERE user_id = :u`. Tras un rebalanceo del consumer group, algunos saldos quedan inflados. Pedir causa y corrección.

- *Qué buscar:* rebalanceo + at-least-once → reprocesamiento de mensajes ya aplicados; la operación no es idempotente. Fix: tabla de eventos procesados (event_id único) en la misma transacción que el update, o modelar el saldo como suma de movimientos con clave única.

### E3 — Implementation: outbox

En el sandbox, con SQLite, implementar un servicio que crea órdenes y una tabla `outbox` escrita en la misma transacción, más un relay que lee la outbox y "publica" a un archivo o a una cola en memoria, marcando lo publicado. Simular una caída del relay después de publicar y antes de marcar. Se puede usar IA.

- *Qué buscar:* demuestra que no se pierden eventos y que sí puede haber duplicados; consumidor de prueba que deduplica por id de evento.

### E4 — Defense: ¿evento o llamada síncrona?

Un servicio de onboarding necesita que, al registrarse un usuario, se cree su billetera, se le envíe un email y se actualice un modelo analítico. Pedir qué haría síncrono y qué asíncrono, y qué pasa si cada consumidor falla.

- *Qué buscar:* la billetera puede ser parte del flujo crítico (síncrono o con garantía fuerte); email y analítica asíncronos vía evento; contrato del evento versionado; cada consumidor idempotente y con DLQ; quién se entera si un consumidor queda atrasado.

## Recursos

- Jay Kreps, "The Log: What every software engineer should know about real-time data's unifying abstraction" (2013).
- Martin Kleppmann, *Designing Data-Intensive Applications* — capítulo de procesamiento de streams.
- Ben Stopford, *Designing Event-Driven Systems* (O'Reilly/Confluent, 2018).
- Gregor Hohpe y Bobby Woolf, *Enterprise Integration Patterns*.
- Martin Fowler, "What do you mean by 'Event-Driven'?" (2017).
- Documentación de Apache Kafka: semántica de entrega.

## Vehículos tecnológicos

Apache Kafka (particiones, consumer groups, producer idempotente, transacciones), Amazon SQS y SNS (visibility timeout, DLQ, colas FIFO), EventBridge, RabbitMQ, Debezium para outbox vía CDC.
