---
id: 10
titulo: Concurrency & Parallelism
modulo: III — Computer Systems
track: core
prerrequisitos: [09]
curada: true
---

# 10 · Concurrency & Parallelism

## Por qué importa en la era de la IA

Los bugs de concurrencia son de los que la IA introduce con más facilidad y los tests detectan con menos probabilidad: el código parece correcto, pasa en la corrida local y falla una vez cada mil en producción. Revisar código concurrente generado exige saber buscar estado compartido, check-then-act y orden de adquisición de locks, porque leerlo por encima no alcanza.

## Temas

- Concurrencia, paralelismo y asincronismo.
- Race conditions.
- Locks, mutexes y semáforos.
- Deadlocks y starvation.
- Thread safety.
- Shared memory y message passing.
- Backpressure.
- Ley de Amdahl.

## Criterio de skip (L3)

Puede identificar problemas de concurrencia y diseñar mecanismos de sincronización adecuados.

## Rúbrica

| Nivel | Evidencia observable |
|-------|----------------------|
| L0 | Usa "concurrente" y "paralelo" como sinónimos; no sabe qué es una race condition. |
| L1 | Distingue concurrencia (estructura) de paralelismo (ejecución simultánea) y de asincronismo; define race condition y deadlock con un ejemplo. |
| L2 | Agrega un lock cuando se le señala la sección crítica, pero no la encuentra solo o protege de más (lock alrededor de todo, incluido I/O). |
| L3 | Encuentra sin ayuda la race condition o el deadlock en un fragmento de código, explica el interleaving que lo produce y propone una corrección mínima verificable (lock acotado, orden global de locks, operación atómica, cola). |
| L4 | Elige entre memoria compartida con locks, message passing, inmutabilidad o un único dueño del estado según el problema; razona backpressure y límites de escalado con Amdahl; explica el modelo de su runtime (GIL, event loop, memory model de la JVM). |

## Preguntas de diagnóstico

1. **(L1)** ¿Cuál es la diferencia entre concurrencia, paralelismo y asincronismo? Dame un ejemplo de algo concurrente que no es paralelo.
   - *Buscar:* concurrencia = varias tareas en progreso con ejecución intercalada; paralelismo = ejecución simultánea en varios núcleos; asincronismo = no bloquear esperando un resultado. Ejemplo: event loop de un solo thread atendiendo muchas conexiones.
2. **(L2)** ¿Qué condiciones tienen que darse para que haya un deadlock?
   - *Buscar:* las cuatro de Coffman: exclusión mutua, hold and wait, sin expropiación, espera circular. Romper cualquiera lo evita; en la práctica, orden global de adquisición.
3. **(L3)** Dos threads ejecutan `if saldo >= monto: saldo -= monto` sobre la misma cuenta con saldo 100 y monto 80. ¿Qué resultados son posibles y por qué?
   - *Buscar:* 20 (uno pasa, otro no) o -60 (ambos chequean antes de que cualquiera descuente). Check-then-act no atómico; la sección crítica es el chequeo más la escritura.
4. **(L3)** Un proceso consume mensajes de una cola y por cada uno llama a una API externa. Pasan de 1 thread a 64 y el throughput mejora poco, mientras la API empieza a devolver 429. ¿Qué pasa?
   - *Buscar:* el cuello está en el servicio externo, no en el consumidor; sin backpressure ni límite de concurrencia se satura la API; limitar concurrencia (semáforo, rate limiter) y reintentos con backoff.
5. **(L4)** Un job tiene un 20% de trabajo secuencial. ¿Cuál es el speedup máximo con infinitos núcleos? ¿Qué harías con esa información?
   - *Buscar:* Amdahl: 1 / 0,2 = 5x. Atacar la parte secuencial antes de agregar núcleos; costo de agregar paralelismo vs. ganancia marginal.
6. **(L4)** ¿Cuándo preferís message passing sobre memoria compartida con locks?
   - *Buscar:* un único dueño del estado elimina locks y hace el razonamiento local; costo de copiar/serializar; colas acotadas dan backpressure natural; memoria compartida cuando el volumen hace prohibitiva la copia.

## Ejercicios

### E1 — Diagnosis: retiros concurrentes sobre una cuenta [sin IA]

Escribir en el sandbox y pedir que prediga la salida **antes** de correrlo:

```python
import threading, time

balance = 100

def withdraw(amount):
    global balance
    if balance >= amount:
        time.sleep(0.001)
        balance -= amount

threads = [threading.Thread(target=withdraw, args=(80,)) for _ in range(2)]
for t in threads: t.start()
for t in threads: t.join()
print(balance)
```

Pedir: qué imprime, por qué y una corrección.

#### Clave

- Imprime **-60**, siempre (verificado: 200 de 200 corridas). Los dos threads pasan el `if` antes de que cualquiera reste: check-then-act no atómico. El `sleep` ensancha la ventana entre el chequeo y la escritura.
- **Corrección:** un lock que cubra el chequeo y la escritura juntos. Con esto imprime 20 siempre:

```python
lock = threading.Lock()

def withdraw(amount):
    global balance
    with lock:
        if balance >= amount:
            time.sleep(0.001)
            balance -= amount
```

- **L3:** explica el interleaving y pone el lock alrededor del chequeo y la escritura (no solo de la resta).
- **L4:** responde la repregunta sin apoyarse en el GIL, y menciona cómo se resuelve el mismo problema en otro contexto: en una base, `UPDATE cuentas SET balance = balance - 80 WHERE id = 1 AND balance >= 80` hace atómico el check-then-act.

**Repregunta:** ¿y si saco el `sleep`, el bug desaparece? → **Esperado:** no; la race sigue, solo se achica la ventana. Con dos threads y un retiro, en CPython con GIL no se reprodujo en 20.000 corridas (el primer thread termina antes de que arranque el segundo); con 4 threads sincronizados por una barrera y 50.000 retiros cada uno, apareció en 20 de 20 corridas con Python 3.13 free-threaded. Que no se reproduzca no prueba que sea correcto.

### E2 — Reasoning: dos locks

```python
import threading, time, sys

class Account:
    def __init__(self, id, balance):
        self.id, self.balance, self.lock = id, balance, threading.Lock()

def transfer(src, dst, amount):
    with src.lock:
        time.sleep(0.001)            # ensancha la ventana
        with dst.lock:
            src.balance -= amount
            dst.balance += amount

def transfer_ordered(src, dst, amount):
    first, second = sorted((src, dst), key=lambda a: a.id)
    with first.lock:
        time.sleep(0.001)
        with second.lock:
            src.balance -= amount
            dst.balance += amount

def run(fn):
    a, b = Account(1, 1000), Account(2, 1000)
    def loop(x, y):
        for _ in range(100):
            fn(x, y, 1)
    ts = [threading.Thread(target=loop, args=(a, b), daemon=True),
          threading.Thread(target=loop, args=(b, a), daemon=True)]
    for t in ts: t.start()
    for t in ts: t.join(timeout=3)
    alive = any(t.is_alive() for t in ts)
    return "COLGADO (deadlock)" if alive else f"terminó: a={a.balance} b={b.balance}"

print("transfer:", run(transfer))
print("transfer_ordered:", run(transfer_ordered))
```

Antes de correrlo (solo con `transfer`): ¿qué pasa? ¿En qué interleaving? Proponer un fix que no use un lock global.

#### Clave

- Con `transfer`, el programa **se cuelga** (verificado: los threads siguen vivos a los 3 s). El thread 1 toma el lock de `a` y espera el de `b`; el thread 2 toma el de `b` y espera el de `a`. Es espera circular: se cumplen las cuatro condiciones de Coffman.
- **Fix:** orden global de adquisición, por ejemplo por id de cuenta, como en `transfer_ordered`. Verificado: termina siempre y los saldos cierran (a=1000, b=1000 tras 100 transferencias en cada sentido).
- **Alternativa:** `lock.acquire(timeout=...)` y reintentar con backoff. Evita el cuelgue, pero puede caer en livelock y es más difícil de razonar.
- **L3:** identifica el deadlock y el interleaving, y propone el orden global.
- **L4:** explica que un lock global también funciona pero serializa todas las transferencias, incluidas las que no comparten cuentas, y cómo se detecta un deadlock en producción (thread dump, `py-spy dump`).

**Repregunta:** con `transfer` sin cambios, ¿qué pasa si los dos threads transfieren siempre de `a` a `b` (el mismo sentido)? → **Esperado:** no hay deadlock: los dos toman los locks en el mismo orden (`a` y después `b`), así que no hay espera circular. Termina con a=800 y b=1200 (verificado, 5 de 5 corridas). El deadlock no lo causan los dos locks sino el orden opuesto.

### E3 — Implementation: productor/consumidor con backpressure

IA permitida. En el sandbox, con asyncio: un productor que genera 2.000 ítems lo más rápido que puede y un consumidor que tarda ~1 ms por ítem, conectados por una `asyncio.Queue`. Medir el tamaño máximo que alcanza la cola y el tiempo total, primero sin límite y después con `maxsize=100`. Explicar.

#### Clave

Referencia (verificada):

```python
import asyncio, time

async def main(maxsize):
    q = asyncio.Queue(maxsize=maxsize)
    peak = 0
    async def producer():
        nonlocal peak
        for i in range(2000):
            await q.put(i)                  # con maxsize, se bloquea si la cola está llena
            peak = max(peak, q.qsize())
            await asyncio.sleep(0)          # productor rápido
        await q.put(None)
    async def consumer():
        while (item := await q.get()) is not None:
            await asyncio.sleep(0.001)      # consumidor lento: ~1 ms por ítem
    t = time.perf_counter()
    await asyncio.gather(producer(), consumer())
    print(f"maxsize={maxsize:>3} pico de cola={peak:>4} tiempo total={time.perf_counter()-t:.2f}s")

asyncio.run(main(0))     # 0 = sin límite
asyncio.run(main(100))
```

Medido: sin límite, la cola llega a ~1.950 ítems (casi todo lo producido queda esperando); con `maxsize=100`, el pico es 100. El tiempo total es casi el mismo en los dos casos (~2,3-2,4 s), porque lo domina el consumidor.

- La cola sin límite no acelera nada: solo mueve la espera a memoria. Con un productor que no termina (un stream), la memoria crece sin cota hasta el OOM.
- Con la cola acotada, `await q.put()` bloquea al productor cuando la cola está llena, y el productor queda frenado al ritmo del consumidor. Eso es backpressure.
- Si el productor no puede frenarse (eventos que llegan de afuera), las alternativas son descartar, muestrear, agregar consumidores, o persistir en algo durable (un log como Kafka) y consumir a su ritmo.
- **L3:** explica las dos mediciones y dónde se bloquea el productor.
- **L4:** elige entre las alternativas según el costo de perder un ítem, y dice cómo se monitorea (tamaño de la cola, lag del consumidor).

### E4 — Defense: paralelizar un job

Un job procesa 10.000 archivos de forma secuencial y tarda 2 horas. Perfilado: por archivo, 0,6 s esperando la descarga desde S3 y 0,09 s de CPU parseando en Python. Además hay 5 minutos secuenciales en total, entre listar al principio y consolidar al final.

Pedir: ¿threads, procesos o async? ¿Cuánto se puede ganar como máximo? ¿Qué pasa si un archivo falla a mitad de camino?

#### Clave

Cuentas (verificadas): 10.000 × 0,69 s = 6.900 s, más 300 s secuenciales = 7.200 s = 2 horas.

- **Techo por Amdahl:** los 300 s secuenciales no se paralelizan. Speedup máximo: 7.200 / 300 = 24x; no baja de 5 minutos ni con infinitos workers.
- **Threads o async en CPython:** las descargas se solapan, pero el parseo queda serializado por el GIL. Piso: 10.000 × 0,09 = 900 s, más 300 s = 20 minutos, por más threads que se agreguen.
- **Procesos** (o threads para descargar y procesos para parsear): con 32 workers, 6.900 / 32 + 300 ≈ 516 s ≈ 8,6 minutos, si S3 y la red sostienen 32 descargas en paralelo.
- **Cuántos workers:** los limita el recurso compartido (ancho de banda, límites de requests de S3, memoria por worker), no la cantidad de núcleos.
- **Fallos:** el procesamiento por archivo tiene que ser idempotente (salida por archivo, escrita de forma atómica) para poder reintentar solo los fallidos, y hay que registrar qué archivos terminaron para retomar.
- **L3:** identifica la mezcla de I/O y CPU, el piso por el GIL y el techo por la parte secuencial.
- **L4:** propone medir antes de fijar el número de workers, y atacar también la parte secuencial (listar en paralelo por prefijo, consolidar de forma incremental).

## Recursos

- Remzi H. Arpaci-Dusseau y Andrea C. Arpaci-Dusseau, *Operating Systems: Three Easy Pieces* — parte de concurrencia (libre online).
- Allen B. Downey, *The Little Book of Semaphores* (libre online).
- Brian Goetz et al., *Java Concurrency in Practice*.
- Gene M. Amdahl, "Validity of the single processor approach to achieving large scale computing capabilities" (AFIPS, 1967).
- Documentación de Python: `threading`, `multiprocessing`, `asyncio` y `concurrent.futures`.

## Vehículos tecnológicos

Python (`threading`, `asyncio`, GIL, `multiprocessing`), Java (`java.util.concurrent`), Go (goroutines y channels), colas de mensajes (SQS, Kafka), pools de conexiones a bases de datos.
