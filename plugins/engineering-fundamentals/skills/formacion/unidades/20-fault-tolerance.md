---
id: 20
titulo: Reliability & Fault Tolerance
modulo: V — Distributed Systems
track: data-platform
prerrequisitos: [19]
curada: true
---

# 20 · Reliability & Fault Tolerance

## Por qué importa en la era de la IA

Pedirle a una IA "agregá reintentos" devuelve un loop con `try/except` que pasa los tests. Que ese loop multiplique cobros, sature una base caída o esconda un fallo que debería haberse propagado depende de decisiones que el código generado no explica. Diseñar para el fallo es decidir qué se repite, cuántas veces, con qué espera y qué pasa con los datos a mitad de camino.

## Temas

- Failure modes.
- Partial failures.
- Exponential backoff y jitter.
- Circuit breakers.
- Graceful degradation.
- Checkpointing y recovery.
- Availability.
- RPO y RTO.

## Criterio de skip (L3)

Puede diseñar un sistema que se recupere de fallos previsibles sin comprometer la integridad de los datos.

## Rúbrica

| Nivel | Evidencia observable |
|-------|----------------------|
| L0 | Trata los fallos como excepcionales; no distingue un timeout de un error definitivo. |
| L1 | Explica backoff, jitter, circuit breaker, RPO y RTO con un ejemplo. |
| L2 | Agrega reintentos con backoff a un cliente, pero no evalúa si la operación es idempotente ni el efecto de los reintentos sobre el sistema caído. |
| L3 | Detecta sin ayuda que un timeout no implica que la operación no se aplicó, propone idempotencia para que el reintento sea seguro, acota la amplificación de reintentos y diseña un checkpoint que no pierde ni duplica trabajo. |
| L4 | Elige entre fallar rápido, degradar o reintentar según el costo de cada modo de fallo; dimensiona RPO/RTO contra requerimientos y costo, y explica qué fallos el diseño no cubre (por ejemplo, errores lógicos que se replican). |

## Preguntas de diagnóstico

1. **(L1)** ¿Qué diferencia hay entre RPO y RTO? Dame un ejemplo con números.
   - *Buscar:* RPO = cuántos datos se pueden perder (ventana hacia atrás desde el fallo); RTO = cuánto tarda en volver el servicio. Ejemplo coherente (backup diario → RPO de hasta 24 h).
2. **(L2)** ¿Por qué se agrega jitter al backoff exponencial?
   - *Buscar:* sin jitter, clientes que fallaron juntos reintentan juntos (picos sincronizados, thundering herd); el jitter reparte los reintentos en el tiempo.
3. **(L3)** Un cliente llama a un servicio de pagos, recibe timeout y reintenta. ¿Qué puede salir mal y cómo lo evitás?
   - *Buscar:* el timeout no dice si el cobro se aplicó; reintentar puede cobrar dos veces. Idempotency key generada por el cliente y deduplicada en el servidor.
4. **(L3)** Un job batch procesa 10 millones de registros y se cae en el registro 7 millones. ¿Cómo lo diseñarías para retomar sin perder ni duplicar?
   - *Buscar:* checkpoint del avance confirmado *después* de que la salida es durable, y escritura idempotente (por clave) o checkpoint y salida en la misma transacción. Señala el orden incorrecto (checkpoint antes de escribir → pérdida).
5. **(L4)** Tres capas de servicios reintentan cada una 3 veces. ¿Qué problema ves y cómo lo resolverías?
   - *Buscar:* amplificación multiplicativa (4³ = 64 intentos al fondo). Reintentar en una sola capa, presupuestos de reintento (retry budget), circuit breaker, propagar deadlines.
6. **(L4)** Tenés una réplica sincrónica en otra zona. ¿Eso reemplaza los backups?
   - *Buscar:* no; la réplica copia también los errores lógicos (un `DROP TABLE` o un `UPDATE` sin `WHERE`). Los backups/PITR cubren la corrupción lógica; la réplica cubre la falla física.

## Ejercicios

### E1 — Diagnosis: cliente de pagos con reintentos

En el sandbox, `retry.py`:

```python
import random


class PaymentService:
    def __init__(self, timeout_rate):
        self.charges = []
        self.timeout_rate = timeout_rate

    def charge(self, order_id, amount):
        self.charges.append((order_id, amount))
        if random.random() < self.timeout_rate:
            raise TimeoutError("la respuesta no llegó")
        return "ok"


def pay(service, order_id, amount, max_retries=3):
    for attempt in range(max_retries + 1):
        try:
            return service.charge(order_id, amount)
        except TimeoutError:
            if attempt == max_retries:
                raise


random.seed(7)
service = PaymentService(timeout_rate=0.3)
failed = 0
for order_id in range(1000):
    try:
        pay(service, order_id, 100)
    except TimeoutError:
        failed += 1

print("ordenes:", 1000)
print("cobros:", len(service.charges))
print("ordenes reportadas como fallidas:", failed)
```

**Antes de ejecutarlo:** ¿cuántos cobros esperás, aproximadamente? ¿Qué les pasa a las órdenes reportadas como fallidas? Después, corregilo para que haya exactamente un cobro por orden aunque el servicio siga perdiendo respuestas.

#### Clave

- El cobro se registra *antes* de que se pierda la respuesta: cada timeout es un cobro aplicado que el cliente cree fallido.
- Intentos esperados por orden = 1 + 0,3 + 0,3² + 0,3³ ≈ 1,417 → **~1417 cobros** esperados. Con `seed(7)` la salida es `cobros: 1472` y `ordenes reportadas como fallidas: 12`. El valor esperado de fallidas es 1000 × 0,3⁴ ≈ 8.
- Las órdenes "fallidas" se cobraron **4 veces** y el sistema le dice al usuario que el pago falló: el peor caso.
- Fix: idempotency key (acá alcanza `order_id`) que el servidor usa para deduplicar: si ya cobró esa key, devuelve el resultado anterior sin volver a cobrar. Tiene que ser el servidor: el cliente no puede saber si el cobro se aplicó.
- **L3:** predice que hay más cobros que órdenes y explica por qué, sin ejecutar. **L4:** además nota que las órdenes reportadas como fallidas son las más cobradas, y discute dónde vive la tabla de deduplicación y cuánto tiempo se retienen las keys.

**Repregunta:** si el timeout ocurriera *antes* de que el servicio registre el cobro (la request se pierde de ida), ¿cuántos cobros habría y alcanza con que el cliente reintente? → **Esperado:** con `seed(7)`, `cobros: 988` y 12 fallidas, un cobro por orden como máximo (verificado). Pero el cliente ve el mismo `TimeoutError` en ambos casos y no puede saber cuál ocurrió, así que la idempotency key del lado del servidor sigue siendo necesaria.

### E2 — Reasoning: reintentos en una cadena de servicios [sin IA]

Arquitectura: `API → servicio A → servicio B → base de datos`. La API, A y B reintentan cada una hasta 3 veces (4 intentos en total) cuando su dependencia falla, con backoff exponencial sin jitter (esperas de 1 s, 2 s y 4 s). La base se cae. Entran 50 requests por segundo de usuarios.

1. ¿Cuántos intentos le llegan a la base por cada request de usuario?
2. ¿Cuántos intentos por segundo recibe la base mientras está caída?
3. 1000 clientes fallan en el mismo instante t = 0. ¿Cuándo reintentan, sin jitter? ¿Qué cambia con full jitter?
4. ¿Qué cambiarías en el diseño?

#### Clave

Supuestos: tres capas que reintentan (API, A y B), 4 intentos por capa (el original más 3 reintentos), y cada intento de una capa dispara la cadena completa hacia abajo. La unidad 11 (E4) usa 3 intentos por capa en total, por eso allí da 3³ = 27.

1. 4 × 4 × 4 = **64** intentos a la base por request de usuario.
2. 50 × 64 = **3200 intentos/s**: la caída se vuelve una carga 64 veces mayor justo cuando la base intenta recuperarse.
3. Sin jitter, los 1000 reintentan juntos en t = 1 s, t = 3 s y t = 7 s (esperas acumuladas): picos de 1000 requests simultáneos. Con full jitter (espera uniforme entre 0 y el tope del backoff), el primer reintento se reparte en el intervalo [0, 1 s], y así con los siguientes: misma cantidad de intentos, sin picos sincronizados.
4. Reintentar en una sola capa (típicamente la más cercana a la dependencia) y que las demás fallen rápido; retry budget (por ejemplo, reintentos ≤ 10% de los requests); circuit breaker para dejar de llamar a una base caída; propagar el deadline del usuario para no reintentar trabajo que ya nadie espera.
- **L3:** calcula 64 y 3200 y explica los picos. **L4:** propone al menos dos mecanismos del punto 4 y explica el trade-off (un solo nivel de reintento reduce resiliencia ante fallos transitorios en capas intermedias).

**Repregunta:** se agrega una cuarta capa entre B y la base, con la misma política. ¿Cuántos intentos por request y por segundo? → **Esperado:** 4⁴ = 256 por request y 50 × 256 = 12.800/s. La amplificación es exponencial en la cantidad de capas que reintentan, no lineal: por eso la solución es reintentar en una sola capa, no bajar un poco los reintentos de cada una.

### E3 — Implementation: job con checkpoint

En el sandbox, escribir un job que procese 10.000 registros (por ejemplo, de un CSV generado) y escriba el resultado en SQLite. Requisitos:

1. Se puede matar en cualquier momento (`kill -9` o una excepción aleatoria con probabilidad 0,001 por registro).
2. Al relanzarlo, retoma y termina.
3. El resultado final tiene exactamente 10.000 filas, sin duplicados ni faltantes, sin importar cuántas veces se mató.
4. Un test que lo demuestre: correrlo en loop hasta terminar, con fallos inyectados, y verificar contra el resultado esperado.

Se puede usar IA. La Defense: ¿en qué orden se escriben la salida y el checkpoint, y por qué?

#### Clave

- Tres diseños válidos: (a) salida y checkpoint en la **misma transacción** de SQLite (commit por lote); (b) salida idempotente (`INSERT OR REPLACE` / upsert por id) y checkpoint después del commit de la salida; (c) sin checkpoint explícito: derivar el avance de la salida (`max(id)` ya escrito).
- Errores típicos: checkpoint antes de escribir la salida → si muere en el medio, se pierden registros; salida no idempotente con checkpoint después → si muere entre ambos, se duplica el lote.
- El test tiene que inyectar fallos *entre* escribir la salida y el checkpoint; si no, no prueba el caso que importa.
- Commit por lote (por ejemplo, de 500) en vez de por registro: trade-off entre trabajo repetido al retomar y costo de cada commit.

### E4 — Defense: RPO y RTO

Una base Postgres de un servicio interno tiene backup completo diario a las 02:00. Restaurarlo tarda 3 horas. Un martes a las 17:30 se rompe el disco.

1. ¿Cuántos datos se pierden y cuánto tarda en volver el servicio, como mínimo?
2. El negocio pide RPO de 15 minutos y RTO de 1 hora. ¿Qué cambiás?
3. Con tu propuesta, alguien corre por error `DELETE FROM orders` a las 11:00. ¿Qué pasa?

#### Clave

1. Se pierden 15 h 30 min de datos (de 02:00 a 17:30). RTO ≥ tiempo de detección + 3 h de restore + verificación.
2. RPO 15 min: archivado continuo de WAL (PITR) o replicación; con replicación asincrónica el RPO baja a segundos; con sincrónica, a cero a costa de latencia en cada escritura. RTO 1 h: un restore de 3 h no alcanza; hace falta una réplica lista para promover (failover en minutos) o un restore más rápido (backups incrementales, snapshots). Ensayar el restore: un RTO que nunca se probó es una hipótesis.
3. La réplica aplica el `DELETE` en segundos: no sirve. Hace falta PITR para restaurar al estado de las 10:59 (en una instancia aparte, para recuperar las filas sin pisar lo escrito después). Es el argumento de por qué la réplica no reemplaza al backup.
- **L4:** dimensiona el costo de cada opción (réplica sincrónica en otra zona vs. asincrónica vs. solo PITR) contra el requerimiento, y pregunta si el RPO/RTO pedido se justifica para un servicio interno.

## Recursos

- Michael T. Nygard, *Release It!*, 2.ª edición (Pragmatic Bookshelf).
- Betsy Beyer et al., *Site Reliability Engineering* (O'Reilly, disponible gratis en sre.google).
- Marc Brooker, "Exponential Backoff And Jitter" (AWS Architecture Blog).
- Marc Brooker, "Timeouts, retries, and backoff with jitter" (Amazon Builders' Library).
- Brandur Leach, "Designing robust and predictable APIs with idempotency" (blog de Stripe).

## Vehículos tecnológicos

Librerías de retry (tenacity en Python, resilience4j en Java), AWS SDK (retry modes con jitter), Postgres (WAL, PITR, replicación), Airflow y Step Functions (reintentos de tareas), Spark (checkpointing en Structured Streaming), Kafka (offsets como checkpoint).
