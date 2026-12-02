---
id: 19
titulo: Event-Driven Architecture
modulo: V — Distributed Systems
track: data-platform
prerrequisitos: [08, 18]
curada: true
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

### E1 — Reasoning: consumidor de cobros sobre una cola [sin IA]

Consumidor de una cola con visibility timeout de 30 s:

```text
loop:
  msg = queue.receive()
  charge_customer(msg.order_id, msg.amount)   # llama a un proveedor de pagos, a veces tarda 40 s
  queue.delete(msg)
```

**Preguntas:** ¿qué pasa cuando el pago tarda 40 s? ¿Y si el proceso muere entre `charge_customer` y `delete`? ¿Hay algún caso donde se pierda un cobro?

#### Clave

- **Pago de 40 s:** a los 30 s el mensaje vuelve a ser visible y otro consumidor lo recibe y **cobra de nuevo**. Cuando el primero termina, su `delete` puede fallar o borrar con un handle vencido.
- **Muerte entre cobro y delete:** el mensaje reaparece y se cobra otra vez. Es at-least-once: el duplicado es el comportamiento esperado, no un bug de la cola.
- **¿Se pierde algo?** Con este orden (procesar y después borrar), no. Si se borrara antes de procesar, una caída después del borrado perdería el cobro (at-most-once).
- **Correcciones:**
  - idempotency key hacia el proveedor (`order_id`), para que el segundo cobro sea un no-op;
  - registro local de cobros procesados;
  - extender el visibility timeout mientras se procesa, o fijarlo por encima del peor caso.
- **L3:** encuentra los dos caminos de duplicación y propone la idempotency key. **L4:** explica por qué ajustar el timeout no alcanza solo (siempre puede haber una pausa más larga) y que la idempotencia del efecto externo es la defensa real.

**Repregunta:** se sube el visibility timeout a 120 s y el pago sigue tardando 40 s. ¿Desaparece el riesgo de doble cobro? → **Esperado:** no. Desaparece el camino del procesamiento lento, pero si el proceso muere entre `charge_customer` y `delete` el mensaje reaparece y se cobra de nuevo. Lo que elimina el duplicado es la idempotencia del cobro, no el timeout.

### E2 — Diagnosis: consumidor de saldos en un consumer group

Consumidor de eventos `PaymentApproved` en un consumer group:

```python
for msg in consumer:
    db.execute("update balances set amount = amount + ? where user_id = ?",
               (msg.amount, msg.user_id))
    db.commit()
    # el offset se confirma automáticamente cada 5 s
```

Llegan 10 eventos de 100 cada uno, alternados entre `u1` y `u2` (`e0`..`e9`; los impares son de `u1`). Hay un rebalanceo justo después de procesar `e7`, y el último offset confirmado era el de `e4`: `e5`, `e6` y `e7` se reentregan. **Preguntas:** ¿qué saldos quedan? ¿Por qué? ¿Cómo lo corregís?

#### Clave

- Esperado: `u1` = 500, `u2` = 500. Obtenido (simulado en el sandbox con SQLite): **`u1` = 700, `u2` = 600**. Se reaplicaron `e5` y `e7` (de `u1`) y `e6` (de `u2`).
- Causa: entrega at-least-once (el offset confirmado va atrasado respecto de lo procesado) más una operación **no idempotente** (`amount + x`).
- Fix verificado: tabla `processed(event_id primary key)` escrita **en la misma transacción** que el update; si el insert viola la clave, el evento ya se aplicó y se saltea. Resultado: 500 / 500.
- Alternativas: guardar el offset en la misma base y transacción que el efecto, o modelar el saldo como suma de movimientos con `event_id` único.
- **L3:** calcula los saldos, identifica at-least-once más no idempotencia y propone la tabla de procesados en la misma transacción. **L4:** explica por qué la tabla de procesados fuera de la transacción no alcanza (una caída entre ambas escrituras) y qué pasa si el mismo evento llega a dos consumidores a la vez.

**Repregunta:** sin el fix, el último offset confirmado era el de `e2` y el rebalanceo ocurre después de procesar `e9`. ¿Qué saldos quedan? → **Esperado:** se reentregan `e3`..`e9`: `u1` = 900 (reaplica `e3`, `e5`, `e7`, `e9`) y `u2` = 800 (reaplica `e4`, `e6`, `e8`); verificado con SQLite. El error crece con el atraso del commit del offset respecto de lo procesado, no con la cantidad de eventos.

### E3 — Implementation: outbox

En el sandbox, con SQLite: un servicio crea 5 órdenes. Implementar dos versiones:

1. **Dual write:** commit de la orden y después "publicar" el evento a una cola en memoria. Simular que el proceso muere después del commit de la orden 3 y antes de publicar.
2. **Outbox:** la orden y una fila en `outbox` en la misma transacción, más un relay que lee la outbox, publica y marca como publicado. Simular que el relay muere después de publicar el evento 3 y antes de marcarlo, y después se reinicia.

Comparar órdenes, eventos publicados y lo que ve un consumidor que deduplica por id. Se puede usar IA.

#### Clave

- **Dual write** (verificado): 5 órdenes, eventos publicados `[1, 2, 4, 5]` → **la orden 3 no tiene evento** y nada lo va a recuperar.
- **Outbox** (verificado): la cola recibe `[1, 2, 3, 3, 4, 5]`. No se pierde nada, pero el 3 se publica dos veces. El consumidor que deduplica por `event_id` procesa `[1, 2, 3, 4, 5]`.
- Conclusión: el outbox cambia "puede perderse" por "puede duplicarse", así que los consumidores tienen que ser idempotentes (E2).
- **L3:** implementa ambas versiones, muestra la pérdida del dual write y el duplicado del outbox, y deduplica en el consumidor. **L4:** discute el relay por polling vs. CDC (por ejemplo Debezium leyendo el log de la base), el orden por agregado, y la limpieza de la tabla outbox.

### E4 — Defense: ¿evento o llamada síncrona?

Al registrarse un usuario, un servicio de onboarding tiene que crear su billetera, enviarle un email de bienvenida y actualizar un modelo analítico. **Pedir qué haría síncrono y qué asíncrono, y qué pasa si cada parte falla.**

#### Clave

Una buena respuesta cubre:
- **Billetera:** parte del flujo crítico. Si el usuario no puede operar sin ella, se crea de forma síncrona o con una garantía fuerte (misma transacción, o saga con compensación), y el registro no se confirma como completo si falla.
- **Email y analítica:** asíncronos, vía un evento `UserRegistered` publicado con outbox. Que fallen no debe impedir el registro.
- **Contrato del evento:** versionado, con los campos que los consumidores necesitan y sin acoplarlos al modelo interno.
- **Consumidores** idempotentes, con reintentos acotados y DLQ.
- **Observabilidad:** quién se entera si un consumidor queda atrasado (lag del consumer group, edad del mensaje más viejo).
- **L3:** separa crítico de no crítico y justifica qué pasa ante cada falla. **L4:** elige el mecanismo de consistencia para la billetera, diseña el contrato del evento y define cómo se detecta y recupera un consumidor atrasado.

## Recursos

- Jay Kreps, "The Log: What every software engineer should know about real-time data's unifying abstraction" (2013).
- Martin Kleppmann, *Designing Data-Intensive Applications* — capítulo de procesamiento de streams.
- Ben Stopford, *Designing Event-Driven Systems* (O'Reilly/Confluent, 2018).
- Gregor Hohpe y Bobby Woolf, *Enterprise Integration Patterns*.
- Martin Fowler, "What do you mean by 'Event-Driven'?" (2017).
- Documentación de Apache Kafka: semántica de entrega.

## Vehículos tecnológicos

Apache Kafka (particiones, consumer groups, producer idempotente, transacciones), Amazon SQS y SNS (visibility timeout, DLQ, colas FIFO), EventBridge, RabbitMQ, Debezium para outbox vía CDC.
