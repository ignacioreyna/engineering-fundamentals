---
id: 10
titulo: Concurrency & Parallelism
modulo: III — Computer Systems
track: core
prerrequisitos: [09]
curada: false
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

### E1 — Diagnosis: el retiro doble [sin IA]

Escribir en el sandbox y pedir que prediga la salida antes de correrlo:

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

Imprime -60 de forma reproducible (el `sleep` amplía la ventana entre el chequeo y la escritura). Pedir: por qué, y una corrección.

- *Qué buscar:* identificar check-then-act como sección crítica; lock que cubra chequeo y escritura juntos. Repregunta de profundidad: "¿y si saco el `sleep`, el bug desaparece?" (no: la ventana se achica pero la race sigue; el GIL no hace atómica la secuencia).

### E2 — Reasoning: dos locks

Dos funciones: `transfer(a, b)` toma `lock_a` y después `lock_b`; `transfer(b, a)` toma `lock_b` y después `lock_a`. Corren concurrentemente miles de veces. Pedir qué puede pasar, en qué interleaving, y cómo evitarlo sin un lock global.

- *Qué buscar:* deadlock por espera circular; orden global de adquisición (por id de cuenta) o `try_lock` con timeout y reintento.

### E3 — Implementation: productor/consumidor con backpressure

En el sandbox, implementar un productor rápido y un consumidor lento (asyncio o threads) conectados por una cola. Primero sin límite y midiendo memoria; después con `maxsize`. Se puede usar IA.

- *Qué buscar:* puede explicar qué pasa con la memoria en cada versión, dónde se bloquea el productor con la cola acotada y qué alternativa hay si el productor no puede bloquearse (descartar, muestrear, persistir).

### E4 — Defense: paralelizar un job

Un job procesa 10.000 archivos de forma secuencial en 2 horas. Pedir una propuesta para bajarlo y su defensa: ¿threads, procesos o async? ¿Cuántos workers? ¿Qué pasa si un archivo falla a mitad?

- *Qué buscar:* depende de si es CPU-bound o I/O-bound (y del GIL en CPython); límite por recursos compartidos (disco, API, base); idempotencia por archivo para reintentar; cita la parte secuencial (listar, consolidar).

## Recursos

- Remzi H. Arpaci-Dusseau y Andrea C. Arpaci-Dusseau, *Operating Systems: Three Easy Pieces* — parte de concurrencia (libre online).
- Allen B. Downey, *The Little Book of Semaphores* (libre online).
- Brian Goetz et al., *Java Concurrency in Practice*.
- Gene M. Amdahl, "Validity of the single processor approach to achieving large scale computing capabilities" (AFIPS, 1967).
- Documentación de Python: `threading`, `multiprocessing`, `asyncio` y `concurrent.futures`.

## Vehículos tecnológicos

Python (`threading`, `asyncio`, GIL, `multiprocessing`), Java (`java.util.concurrent`), Go (goroutines y channels), colas de mensajes (SQS, Kafka), pools de conexiones a bases de datos.
