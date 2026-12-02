---
id: 9
titulo: Computer Architecture & Operating Systems
modulo: III — Computer Systems
track: core
prerrequisitos: [02]
curada: true
---

# 09 · Computer Architecture & Operating Systems

## Por qué importa en la era de la IA

La IA escribe código que compila y pasa los tests, pero no ve dónde corre: no sabe que el dataset no entra en memoria, que el contenedor tiene un límite de 512 MB o que el proceso pasa el 90% del tiempo esperando disco. Quien entiende qué recursos consume un programa puede leer ese código y anticipar el OOM o el cuello de botella antes de producción.

## Temas

- CPU, memoria y almacenamiento.
- Memory hierarchy y caching.
- Stack y heap.
- Procesos y threads.
- Scheduling.
- File systems.
- I/O y system calls.
- Memory management y garbage collection.

## Criterio de skip (L3)

Puede explicar qué recursos consume un programa durante su ejecución e identificar sus posibles bottlenecks.

## Rúbrica

| Nivel | Evidencia observable |
|-------|----------------------|
| L0 | No distingue memoria de disco como recursos de un programa en ejecución; trata "lento" como un único problema. |
| L1 | Explica la jerarquía registros → caché → RAM → disco → red con órdenes de magnitud aproximados; distingue proceso de thread y stack de heap. |
| L2 | Usa `top`/`htop`, `ps` o un monitor de recursos para ver CPU y memoria de un proceso, pero necesita ayuda para interpretar qué limita al programa. |
| L3 | Dado un programa y su comportamiento (uso de CPU, RSS, I/O wait), identifica sin ayuda si está limitado por CPU, memoria o I/O, explica por qué (patrón de acceso, carga completa en memoria, syscalls por registro) y propone un cambio verificable. |
| L4 | Razona trade-offs entre modelos (procesos vs. threads, mmap vs. read, buffer grande vs. streaming, GC generacional vs. manejo manual) según el workload, y explica cómo un runtime (JVM, CPython, contenedor con cgroups) cambia el análisis. |

## Preguntas de diagnóstico

1. **(L1)** ¿Cuál es la diferencia entre un proceso y un thread? ¿Qué comparten los threads de un mismo proceso?
   - *Buscar:* proceso con espacio de memoria propio; threads comparten heap, código y file descriptors, cada uno con su stack y registros.
2. **(L1)** Ordená por latencia típica: leer de RAM, leer de caché L1, leer de SSD, round-trip de red dentro de un datacenter. ¿Cuánto difieren aproximadamente?
   - *Buscar:* L1 (~1 ns) < RAM (~100 ns) < SSD (decenas a cientos de µs) ≈ round-trip en datacenter (~0,5 ms). Importan los órdenes de magnitud, no los números exactos.
3. **(L2)** Un script Python lee un CSV de 8 GB con `f.readlines()` en una máquina de 4 GB de RAM. ¿Qué pasa y cómo lo cambiás?
   - *Buscar:* carga todo en memoria (y como objetos Python ocupa más que el archivo), swapping u OOM kill; iterar línea a línea o por chunks.
4. **(L3)** Un job muestra 15% de CPU y mucho tiempo en estado de I/O wait. ¿Qué hipótesis tenés y cómo las verificás?
   - *Buscar:* limitado por I/O (disco o red), no por CPU; lecturas chicas y muchas syscalls, almacenamiento lento o remoto; verificar con `iostat`/`vmstat`, `strace -c` o un profiler, y probar buffers más grandes o lectura en batch.
5. **(L3)** Un servicio en un contenedor con límite de 1 GB muere con exit code 137 cada tantas horas, aunque el heap de la aplicación parece estable. ¿Qué mirás?
   - *Buscar:* 137 = SIGKILL, típicamente del OOM killer por el límite del cgroup; la memoria del proceso no es solo el heap (stacks de threads, buffers nativos, caché del runtime, memoria que el GC no devuelve al SO); mirar RSS vs. límite del contenedor a lo largo del tiempo.
6. **(L4)** ¿Cuándo preferís paralelizar con procesos en vez de threads?
   - *Buscar:* aislamiento de fallas, evitar el GIL de CPython en trabajo CPU-bound, costo de memoria y de comunicación (serialización entre procesos) vs. memoria compartida; dependencia del runtime.

## Ejercicios

### E1 — Reasoning: filas vs. columnas [sin IA]

```python
import time
import numpy as np

n = 5000
a = np.random.default_rng(0).random((n, n))  # float64, orden C (row-major)

def by_rows(a):
    return sum(a[i, :].sum() for i in range(a.shape[0]))

def by_cols(a):
    return sum(a[:, j].sum() for j in range(a.shape[1]))

for f in (by_rows, by_cols):
    t = time.perf_counter(); f(a); print(f.__name__, round(time.perf_counter() - t, 3), "s")
print("stride bytes:", a.strides)
```

Antes de correrlo: ¿cuál de las dos funciones es más rápida y por cuánto, aproximadamente? ¿Por qué? Después medir en el sandbox (`uv run -p 3.12 --with numpy==2.5.5 python rowcol.py`).

#### Clave

- `by_rows` es más rápida, varias veces. En una medición en una laptop: ~0,01-0,02 s contra ~0,07 s. El número exacto depende de la máquina; el orden no. Las dos hacen las mismas sumas y la misma cantidad de llamadas.
- **Por qué:** NumPy guarda la matriz en orden C (row-major); `a.strides` es `(40000, 8)`. Una fila son 40 KB contiguos: cada línea de caché de 64 bytes trae 8 valores útiles y el prefetcher anticipa los siguientes. Una columna salta 40.000 bytes entre elementos: de cada línea de caché se usan 8 bytes y el resto se descarta.
- **L3:** predice el ganador y lo explica por el layout en memoria y las líneas de caché, no por "el orden del loop".
- **L4:** conecta el principio con otras escalas: almacenamiento columnar vs. por filas, o por qué con una matriz en orden Fortran (`order="F"`, column-major) el resultado se invierte.

**Repregunta:** ¿y con una matriz de 500×500 en vez de 5000×5000? → **Esperado:** la diferencia casi desaparece (medido con numpy 2.5.5: 0,30 ms contra 0,33 ms, ~1,1x; con 5000×5000, ~8x). Son 2 MB: la matriz entera entra en caché y el costo de las 500 llamadas a `.sum()` domina. El layout importa cuando los datos no entran en caché.

### E2 — Diagnosis: ETL de SQLite a Parquet

Un ETL lee una tabla de SQLite y la escribe a Parquet:

```python
import sqlite3, resource, sys
import pyarrow as pa, pyarrow.parquet as pq
cur = sqlite3.connect("events.db").cursor()
cur.execute("select id, user_id, kind, amount, ts from events")
cols = [d[0] for d in cur.description]
rows = [dict(zip(cols, r)) for r in cur.fetchall()]          # todo en memoria
rows = [{**r, "amount_usd": r["amount"] / 1000} for r in rows]
pq.write_table(pa.Table.from_pylist(rows), "out_naive.parquet")
rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
print("peak RSS MB:", round(rss / (1024 * 1024 if sys.platform == "darwin" else 1024)))
```

Con 2 millones de filas (una base de ~95 MB) anda. Con 20 millones, en una máquina de 16 GB, el proceso desaparece sin traceback y el job termina con exit code 137. Pedir diagnóstico, cómo confirmarlo y un fix.

Para reproducir en el sandbox, esta base de prueba tiene 2 millones de filas:

```python
import sqlite3, os
if os.path.exists("events.db"): os.remove("events.db")
db = sqlite3.connect("events.db")
db.execute("create table events (id integer primary key, user_id int, kind text, amount real, ts text)")
db.executemany("insert into events (user_id, kind, amount, ts) values (?,?,?,?)",
               ((i % 50000, "purchase", i * 0.5, "2026-11-30T10:00:00") for i in range(2_000_000)))
db.commit()
```

#### Clave

- **Medido con 2M filas:** pico de memoria (`ru_maxrss`) de ~1,5 GB para ~95 MB de datos en disco, más de 10x. `fetchall` materializa todas las filas como tuplas, la lista de dicts suma un dict por fila, la segunda comprensión crea otra lista completa mientras la primera sigue viva, y `from_pylist` construye además la tabla Arrow. Con 20M filas escala a ~15 GB: no entra en 16 GB.
- **Exit 137** = 128 + 9 (SIGKILL): lo mató el OOM killer del kernel. Por eso no hay traceback: el proceso no llega a ejecutar nada más. Se confirma con los logs del kernel (`dmesg`: "Out of memory: Killed process") o, en Kubernetes, con `OOMKilled` en el estado del pod; y midiendo el RSS a lo largo de la corrida.
- **Fix:** leer y escribir por lotes, con `fetchmany` y un `ParquetWriter` que escribe un row group por lote:

```python
import sqlite3, resource, sys
import pyarrow as pa, pyarrow.parquet as pq
cur = sqlite3.connect("events.db").cursor()
cur.execute("select id, user_id, kind, amount, ts from events")
cols = [d[0] for d in cur.description]
writer = None
while batch := cur.fetchmany(50_000):                          # de a un lote
    rows = [{**dict(zip(cols, r)), "amount_usd": r[3] / 1000} for r in batch]
    table = pa.Table.from_pylist(rows)
    writer = writer or pq.ParquetWriter("out_batches.parquet", table.schema)
    writer.write_table(table)                                  # un row group por lote
writer.close()
rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
print("peak RSS MB:", round(rss / (1024 * 1024 if sys.platform == "darwin" else 1024)))
```

Medido: pico de ~140 MB con el mismo resultado (2M filas), y el pico ya no crece con el tamaño de la tabla.
- **L3:** explica el crecimiento de memoria y el exit 137, y propone procesar por lotes.
- **L4:** dimensiona el tamaño del lote (memoria vs. cantidad de row groups y overhead) y cuestiona si la transformación debería hacerse en Python o en el motor (SQL que haga la cuenta y un export nativo a Parquet).

**Repregunta:** con el fix por lotes, si la tabla pasa de 2 a 6 millones de filas, ¿cómo cambia el pico de memoria? ¿Y si el lote pasa de 50.000 a 500.000? → **Esperado:** con más filas no cambia (medido con pyarrow 26.0.1: 142 MB con 2M y 140 MB con 6M); con lotes 10 veces más grandes sube a ~790 MB. El pico depende del tamaño del lote, no del de la tabla.

### E3 — Implementation: medir syscalls

IA permitida. En el sandbox, escribir una función que copie un archivo con `os.read` y `os.write` usando un tamaño de buffer configurable y que cuente las llamadas a `read`. Copiar un archivo de 5 MB (`head -c 5000000 /dev/urandom > blob.bin`) con buffers de 1 byte, 4 KB y 1 MB. Medir el tiempo y explicar los resultados.

#### Clave

Referencia (verificada; la copia queda idéntica al original):

```python
import os, time, sys

def copy(src, dst, bufsize):
    reads = 0
    fin = os.open(src, os.O_RDONLY)
    fout = os.open(dst, os.O_WRONLY | os.O_CREAT | os.O_TRUNC)
    while chunk := os.read(fin, bufsize):
        reads += 1
        os.write(fout, chunk)
    reads += 1  # la última lectura devuelve 0 bytes (EOF)
    os.close(fin); os.close(fout)
    return reads

for bufsize in (1, 4096, 1024 * 1024):
    t = time.perf_counter()
    reads = copy(sys.argv[1], "copy.bin", bufsize)
    print(f"buf={bufsize:>8} read()={reads:>9} write()={reads-1:>9} t={time.perf_counter()-t:.3f}s")
```

Medición en una laptop, archivo de 5 MB:

| Buffer | Llamadas a `read()` | Tiempo |
|--------|---------------------|--------|
| 1 byte | 5.000.001 | ~23 s |
| 4 KB | 1.222 | ~0,01 s |
| 1 MB | 6 | ~0,002 s |

- La cantidad de syscalls es tamaño / buffer, más una lectura final que devuelve EOF. Cada syscall implica una transición usuario-kernel con un costo fijo; con 1 byte, ese costo fijo domina todo.
- Parte del costo con 1 byte es el loop de Python (una iteración del intérprete por byte). Separarlo es parte de un buen análisis: medir el loop sin la syscall, o contar syscalls con `strace -c` (Linux) o `dtruss` (macOS, requiere permisos elevados).
- En el día a día no se ve porque `open()` de Python y la libc usan un buffer interno: `f.read(1)` no hace una syscall por byte.
- **L3:** explica la diferencia por cantidad de syscalls y costo fijo por llamada.
- **L4:** identifica el overhead del intérprete como factor confusor y conecta con el mismo principio en otros niveles: batching de requests HTTP, de inserts en una base o de mensajes a una cola.

### E4 — Defense: ¿más CPU?

Un job batch diario tarda 3 horas en una máquina de 4 vCPU y 16 GB. El equipo propone pasar a 16 vCPU. Durante la corrida, `top` muestra el proceso Python al ~100% de CPU, la máquina al ~25% de CPU total, 6 GB de RAM usados, sin swap y con I/O wait cercano a 0.

Pedir: qué concluye, si aprueba la propuesta y qué haría en su lugar.

#### Clave

Puntos que una buena respuesta cubre:

- Un proceso al 100% con la máquina al 25% (4 vCPU) es un solo núcleo saturado: el job es CPU-bound y single-thread. Memoria y disco no son el cuello de botella.
- 16 vCPU no mejoran nada sin cambiar el código: el job seguiría usando un núcleo, y la máquina cuesta del orden de 4 veces más.
- Qué hacer: perfilar (`cProfile`, `py-spy`) para encontrar dónde se va el CPU; mejorar el algoritmo o vectorizar; si el trabajo es particionable, paralelizar con procesos (por el GIL). Recién ahí más vCPU tiene sentido, con el techo que pone la parte secuencial (Amdahl).
- Si no tuviera estas métricas, pediría: utilización por núcleo, memoria y swap, I/O wait, y si el tiempo creció con el volumen de datos.
- **L3:** lee las métricas y rechaza la propuesta con fundamento.
- **L4:** compara costos (instancia más grande vs. horas de ingeniería), propone un experimento barato (perfilar una corrida) y anticipa qué cambia si el volumen crece 10x.

## Recursos

- Randal E. Bryant y David R. O'Hallaron, *Computer Systems: A Programmer's Perspective* (CS:APP).
- Remzi H. Arpaci-Dusseau y Andrea C. Arpaci-Dusseau, *Operating Systems: Three Easy Pieces* (libre online).
- Ulrich Drepper, "What Every Programmer Should Know About Memory" (2007).
- Brendan Gregg, *Systems Performance: Enterprise and the Cloud* (2.ª edición).

## Vehículos tecnológicos

Linux (`top`, `vmstat`, `iostat`, `strace`, `/proc`), cgroups y límites de contenedores en Docker/Kubernetes, JVM (heap, GC), CPython (GIL, recolector por conteo de referencias), Parquet y lectura por chunks.
