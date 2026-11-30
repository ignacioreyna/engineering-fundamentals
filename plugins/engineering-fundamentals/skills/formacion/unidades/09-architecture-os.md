---
id: 9
titulo: Computer Architecture & Operating Systems
modulo: III — Computer Systems
track: core
prerrequisitos: [02]
curada: false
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

### E1 — Reasoning: recorrido por filas vs. por columnas

Dar una matriz de 10.000 × 10.000 `float64` en C (o NumPy, con un loop en Numba o C) y dos loops que suman todos los elementos: uno recorre por filas y otro por columnas. Pedir que prediga cuál es más rápido y por cuánto **antes** de medirlo. Después medir en el sandbox.

- *Qué buscar:* el layout row-major hace que el recorrido por filas use líneas de caché completas y el prefetcher; por columnas, cada acceso salta 80 KB. La diferencia suele ser de varias veces. L3: lo explica por la jerarquía de memoria, no por "el orden del loop".

### E2 — Diagnosis: el ETL que muere por memoria

Un ETL en Python lee una tabla con `cursor.fetchall()`, construye una lista de diccionarios, la transforma y la escribe a Parquet. Con 2 millones de filas anda; con 20 millones el proceso desaparece sin traceback. Pedir diagnóstico y fix.

- *Qué buscar:* `fetchall` + lista de dicts mantiene todo en memoria con overhead por objeto; el proceso lo mata el OOM killer (por eso no hay traceback); fix con lectura por batches (`fetchmany`, cursor server-side) y escritura incremental (row groups). Pedir cómo lo verificaría (RSS a lo largo del tiempo).

### E3 — Implementation: medir syscalls

En el sandbox, escribir dos versiones de un programa que copia un archivo de 500 MB: una leyendo de a 1 byte (o línea) sin buffer y otra con buffers de 1 MB. Medir tiempo y contar syscalls (`strace -c` en Linux, `dtruss` o `time` en macOS). Se puede usar IA.

- *Qué buscar:* puede explicar la diferencia en términos de cantidad de syscalls y cambios de contexto usuario/kernel, no solo "uno es más rápido".

### E4 — Defense: ¿más RAM o más CPU?

Un job batch diario tarda 3 horas en una máquina de 4 vCPU y 16 GB. El equipo propone pasar a 16 vCPU. Pedir que defina qué datos necesita antes de aceptar, y bajo qué condiciones la propuesta no mejora nada.

- *Qué buscar:* primero medir utilización (CPU, memoria, I/O wait); si el job es single-thread o I/O-bound, más vCPU no ayuda; si hace swapping, la palanca es memoria; cita Amdahl o la parte secuencial del job.

## Recursos

- Randal E. Bryant y David R. O'Hallaron, *Computer Systems: A Programmer's Perspective* (CS:APP).
- Remzi H. Arpaci-Dusseau y Andrea C. Arpaci-Dusseau, *Operating Systems: Three Easy Pieces* (libre online).
- Ulrich Drepper, "What Every Programmer Should Know About Memory" (2007).
- Brendan Gregg, *Systems Performance: Enterprise and the Cloud* (2.ª edición).

## Vehículos tecnológicos

Linux (`top`, `vmstat`, `iostat`, `strace`, `/proc`), cgroups y límites de contenedores en Docker/Kubernetes, JVM (heap, GC), CPython (GIL, recolector por conteo de referencias), Parquet y lectura por chunks.
