---
id: 12
titulo: Performance Engineering
modulo: III — Computer Systems
track: core
prerrequisitos: [09, 10]
curada: false
---

# 12 · Performance Engineering

## Por qué importa en la era de la IA

Pedirle a una IA que "optimice esto" produce cambios plausibles que muchas veces no tocan el cuello de botella real, o lo empeoran. Optimizar bien es un método: medir, formular una hipótesis, predecir el impacto, cambiar una cosa y volver a medir. Ese método es lo que permite evaluar si una optimización propuesta, venga de quien venga, sirve.

## Temas

- CPU-bound vs. I/O-bound workloads.
- Profiling.
- Benchmarking.
- Latency percentiles.
- Resource utilization.
- Memory leaks.
- Bottleneck analysis.
- Optimización basada en evidencia.

## Criterio de skip (L3)

Puede identificar por qué un programa es lento, formular hipótesis, medirlas y optimizarlo sin recurrir a cambios arbitrarios.

## Rúbrica

| Nivel | Evidencia observable |
|-------|----------------------|
| L0 | Optimiza por intuición (cambiar estructuras o librerías al azar); no mide antes ni después. |
| L1 | Explica la diferencia entre CPU-bound e I/O-bound, qué es un profiler y por qué el promedio de latencia engaña frente a los percentiles. |
| L2 | Corre un profiler y lee el resultado, pero le cuesta pasar del reporte a una hipótesis, o mide con benchmarks poco confiables (una sola corrida, sin calentar caché). |
| L3 | Ante un programa lento, mide un baseline, ubica el cuello de botella con un profiler o con métricas de utilización, predice el impacto de un cambio, lo aplica aislado y confirma con medición; distingue mejora real de ruido. |
| L4 | Decide cuándo no vale la pena optimizar (costo de complejidad vs. ganancia, Amdahl), diseña benchmarks representativos de producción, y razona sobre colas de latencia (p99, p999) y su efecto en sistemas con fan-out. |

## Preguntas de diagnóstico

1. **(L1)** ¿Por qué el promedio de latencia es una mala métrica para un servicio? ¿Qué usarías?
   - *Buscar:* la distribución tiene cola larga; el promedio esconde a los usuarios lentos. Percentiles (p50, p95, p99) y, si se puede, el máximo.
2. **(L2)** ¿Cómo distinguís si un programa es CPU-bound o I/O-bound?
   - *Buscar:* utilización de CPU del proceso cerca del 100% de un núcleo (o de todos los que usa) vs. baja CPU con tiempo esperando; profiler que muestra tiempo en cómputo vs. en llamadas bloqueantes; prueba de cambiar uno de los recursos.
3. **(L3)** Una función tarda 1 s con 10.000 elementos y 4 s con 20.000. ¿Qué te dice eso y qué buscarías en el código?
   - *Buscar:* duplicar n cuadruplica el tiempo → O(n²); buscar loops anidados o búsquedas lineales dentro de un loop (`x in lista`), concatenaciones repetidas.
4. **(L3)** Un servicio Java aumenta su memoria lentamente durante días hasta reiniciarse. ¿Cómo confirmás si es un leak y cómo lo ubicás?
   - *Buscar:* memoria que crece después de GC completos (no solo heap en uso); heap dumps en dos momentos y comparar qué objetos crecen; causas típicas: cachés sin límite, listeners no removidos, colecciones estáticas.
5. **(L4)** Un endpoint hace fan-out a 50 servicios en paralelo, cada uno con p99 de 100 ms. ¿Qué esperás del p99 del endpoint?
   - *Buscar:* la probabilidad de que al menos una de 50 llamadas caiga en su 1% lento es ~40% (1 − 0,99⁵⁰), así que la latencia de cola individual pasa a ser la latencia típica del endpoint. Mitigaciones: hedged requests, timeouts, reducir fan-out.
6. **(L4)** ¿Cuándo no optimizarías algo que el profiler marca como el 30% del tiempo?
   - *Buscar:* si el tiempo total ya cumple el objetivo; si el costo de complejidad o mantenimiento supera el beneficio; si es un job que corre una vez por día y el ahorro absoluto es chico.

## Ejercicios

### E1 — Diagnosis: la búsqueda cuadrática [sin IA]

Escribir en el sandbox y pedir que explique por qué escala mal, antes de correrlo:

```python
def find_new_users(today, known):
    new = []
    for u in today:
        if u not in known:
            new.append(u)
    return new
```

Medido con `known` como lista: ~0,7 s con 10.000 elementos, ~2,7 s con 20.000, ~11 s con 40.000. Con `known` como `set`, menos de 2 ms en todos los casos.

- *Qué buscar:* `in` sobre una lista es O(n) dentro de un loop O(n) → O(n²); el patrón de los tiempos (×4 al duplicar n) lo confirma; fix con `set`. Variación: "¿y si `known` viene de una query SQL?" (hacer el anti-join en la base).

### E2 — Reasoning: percentiles

Dar una muestra de 1.000 latencias donde 980 están entre 20 y 40 ms y 20 entre 2 y 3 s. Pedir que estime promedio, p50, p95 y p99 antes de calcularlos, y que diga cuál reportaría a quién.

- *Qué buscar:* el promedio (~80 ms) no describe a nadie; p50 y p95 bajos, p99 en segundos; la cola es lo que el usuario sufre.

### E3 — Implementation: optimizar con método

Dar un script lento (por ejemplo, que parsea un log grande con regex compiladas en cada línea, acumula en strings y hace lookups lineales). Pedir que lo optimice usando IA libremente, pero entregando: baseline, perfil (`cProfile` o `py-spy`), hipótesis con impacto predicho, cambios de a uno y medición después de cada cambio.

- *Qué buscar:* las hipótesis salen del perfil y no de la intuición; mide más de una corrida; reporta hipótesis que resultaron falsas.

### E4 — Defense: el cluster más grande

Un equipo propone duplicar el tamaño de un warehouse o cluster porque "las queries están lentas". Pedir qué evidencia pediría antes y en qué casos duplicar no mejoraría nada.

- *Qué buscar:* separar tiempo en cola, compilación y ejecución; si hay spill a disco, más memoria ayuda; si el problema es un join explosivo o falta de pruning, más recursos solo lo hacen más caro; medir costo por query además de latencia.

## Recursos

- Brendan Gregg, *Systems Performance: Enterprise and the Cloud* (2.ª edición).
- Brendan Gregg, "The USE Method" (brendangregg.com).
- Jeffrey Dean y Luiz André Barroso, "The Tail at Scale" (Communications of the ACM, 2013).
- Documentación de Python: `cProfile` y `timeit`; documentación de `py-spy`.

## Vehículos tecnológicos

`cProfile`, `py-spy`, `perf`, flame graphs, JFR/async-profiler para la JVM, query profiles de Snowflake o Spark UI, métricas de latencia en Datadog/Prometheus.
