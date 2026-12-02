---
id: 12
titulo: Performance Engineering
modulo: III — Computer Systems
track: core
prerrequisitos: [09, 10]
curada: true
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

### E1 — Diagnosis: `find_new_users` [sin IA]

Escribir en el sandbox y pedir que explique por qué escala mal, **antes** de correrlo:

```python
def find_new_users(today, known):
    new = []
    for u in today:
        if u not in known:
            new.append(u)
    return new
```

Datos: `today` y `known` son listas de 10.000, 20.000 y 40.000 ids. **Preguntas:** ¿cómo crece el tiempo? ¿Cómo lo arreglás? ¿Y si `known` viniera de una query SQL?

#### Clave

- `u not in known` sobre una lista es O(m) y está dentro de un loop de n → O(n·m), cuadrático si son del mismo tamaño. Duplicar n cuadruplica el tiempo.
- Medido en el sandbox (Python 3.12): con lista, 0,56 s, 2,17 s y 8,55 s para 10k, 20k y 40k; con `known` convertido a `set`, menos de 1 ms en los tres casos. Los valores absolutos dependen de la máquina; la proporción (×4 al duplicar) no.
- Fix: `known = set(known)` antes del loop (búsqueda O(1) en promedio).
- Si `known` viene de la base: no traer la tabla a memoria, resolverlo con un anti-join en SQL (`not exists` o `left join ... where k.id is null`).
- **L3:** identifica el O(n²) sin correrlo, lo confirma con la proporción de tiempos y aplica el `set`. **L4:** propone el anti-join, considera la memoria del `set` y cuándo conviene ordenar y hacer merge.

**Repregunta:** si `known` tuviera siempre 100 ids y `today` creciera a 1 millón, ¿sigue siendo cuadrático? → **Esperado:** no: es O(n·m) con m constante, o sea lineal en n. Medido (Python 3.12): 0,13 s, 0,26 s y 0,54 s para 250k, 500k y 1M; con `set`, ~25 veces menos y también lineal. La complejidad depende de qué crece, no de la forma del código.

### E2 — Reasoning: percentiles de una muestra de latencias

Una muestra de 1.000 latencias: 980 valores equiespaciados entre 20 y 40 ms y 20 valores equiespaciados entre 2.000 y 3.000 ms (en numpy: `np.concatenate([np.linspace(20, 40, 980), np.linspace(2000, 3000, 20)])`).

**Antes de calcular**, estimar el promedio, p50, p95, p98 y p99. Después calcularlos con `np.percentile` (interpolación lineal por defecto). ¿Qué reportarías y a quién?

#### Clave

- Calculado: promedio **79,4 ms**; p50 **30,2 ms**; p95 **39,4 ms**; p98 **79,2 ms**; p99 **2.474,2 ms**.
- El promedio (79 ms) no describe a nadie: ningún request tardó eso. El p98 tampoco: cae en el hueco entre 40 ms y 2.000 ms, y la interpolación inventa un valor que no existe. Cerca de un hueco, los percentiles son inestables.
- El 2% de los requests tarda 2-3 s. Eso es lo que sufre el usuario y lo que el promedio esconde.
- Reportar p50 y p99 (o la fracción de requests por encima de un umbral, por ejemplo "2% tarda más de 1 s"), no el promedio.
- **L3:** estima bien el orden de magnitud de cada percentil antes de calcular y explica por qué el promedio engaña. **L4:** lee la bimodalidad como dos poblaciones (cache miss, camino frío, un endpoint distinto) y propone investigar la causa en vez de resumir; sabe que los percentiles no se pueden promediar entre hosts o ventanas.

**Repregunta:** si las lentas fueran 5 en vez de 20 (995 rápidas entre 20 y 40 ms), ¿cuánto da el p99? → **Esperado:** ~39,9 ms (calculado con numpy 2.5.5): el 1% son 10 valores y solo 5 son lentos, así que el p99 cae en la población rápida y esconde la cola. Hace falta p99,9 (~2.750 ms), el máximo o la fracción por encima de un umbral.

### E3 — Implementation: optimizar con método

En el sandbox, generar un log de 200.000 líneas:

```python
import random
random.seed(42)
ips = [f"10.0.{random.randint(0,255)}.{random.randint(0,255)}" for _ in range(20000)]
with open("access.log", "w") as f:
    for i in range(200000):
        ip = random.choice(ips); st = random.choice([200, 200, 200, 200, 404, 500])
        f.write(f'{ip} - - [30/Nov/2026:10:{i%60:02d}:00] "GET /api/v1/items/{i%997} HTTP/1.1" {st} {random.randint(100,5000)}\n')
```

Y este script lento:

```python
import re, sys
def parse(path):
    seen = []
    report = ""
    errors = 0
    for line in open(path):
        m = re.compile(r'^(\S+) .* "(\w+) (\S+) [^"]*" (\d{3}) (\d+)$').match(line)
        if not m: continue
        ip, status = m.group(1), int(m.group(4))
        if ip not in seen:
            seen.append(ip)
        if status >= 500:
            errors += 1
            report += f"{ip} {m.group(3)}\n"
    return len(seen), errors, len(report)
print(parse(sys.argv[1]))
```

Optimizarlo usando IA libremente, pero entregando: baseline medido, perfil, hipótesis con impacto predicho, cambios **de a uno** con medición después de cada uno, y cuáles hipótesis resultaron falsas.

#### Clave

Medido en el sandbox (Python 3.12, mejor de 3 corridas):

| Cambio aislado | Tiempo |
|----------------|--------|
| Baseline | 11,7 s |
| Precompilar la regex fuera del loop | 11,6 s |
| `"".join(partes)` en vez de `report +=` | 11,4 s |
| `seen` como `set` | 0,15 s |
| Los tres juntos | 0,12 s |

- Dos de las tres hipótesis "obvias" son falsas en la práctica:
  - `re` cachea los patrones compilados, así que `re.compile` dentro del loop es un lookup barato (~0,1 s en el perfil).
  - CPython optimiza `str +=` en el lugar cuando hay una sola referencia. Igual `join` es lo idiomático, porque esa optimización no está garantizada en otras implementaciones.
- El cuello real es `ip not in seen` sobre una lista que llega a ~17.000 elementos.
- **Trampa del profiler:** `cProfile` atribuye ~12 s de *tottime* a `parse` y casi nada a otras funciones, porque `in` sobre una lista no es una llamada a función. Un profiler por función no lo muestra; hace falta uno por línea (por ejemplo `line_profiler`) o razonar sobre el código.
- Resultado esperado: el mismo output `(17228, 33334, 1000952)` en todas las versiones. Optimizar sin verificar que el resultado no cambió no cuenta.
- **L3:** llega al `set` con evidencia, mide cada cambio por separado y verifica el output. **L4:** reporta las hipótesis falsas y por qué fallaron, entiende la limitación del profiler por función y no aplica cambios que no movieron la aguja solo porque "deberían" ayudar.

### E4 — Defense: el cluster más grande

Un equipo propone duplicar el tamaño de un warehouse o cluster porque "las queries están lentas". **Preguntas:** ¿qué evidencia pedís antes? ¿En qué casos duplicar no mejora nada? ¿Cómo lo probarías barato?

#### Clave

Una buena respuesta cubre:
- **Descomponer el tiempo:** cola (esperando recursos), compilación y ejecución. Si el tiempo está en cola, el problema es concurrencia: más clusters en paralelo (escalar horizontal), no uno más grande.
- **Spill a disco** (memoria insuficiente): ahí un tamaño mayor sí ayuda.
- **Mal pruning, joins que explotan filas o full scans:** más recursos solo lo hacen más caro. Se arregla la query o el layout.
- **Costo:** si el precio por hora escala linealmente con el tamaño, duplicar solo es neutro en costo si el tiempo baja a la mitad. Medir costo por query, no solo latencia.
- **Experimento barato:** correr las queries lentas representativas una vez en el tamaño mayor y comparar tiempo × costo antes de cambiar el default.
- **L3:** pide la descomposición del tiempo y distingue spill de mal pruning. **L4:** razona el costo marginal (tiempo × precio), propone el experimento y distingue escalar vertical de horizontal según la causa.

## Recursos

- Brendan Gregg, *Systems Performance: Enterprise and the Cloud* (2.ª edición).
- Brendan Gregg, "The USE Method" (brendangregg.com).
- Jeffrey Dean y Luiz André Barroso, "The Tail at Scale" (Communications of the ACM, 2013).
- Documentación de Python: `cProfile` y `timeit`; documentación de `py-spy`.

## Vehículos tecnológicos

`cProfile`, `py-spy`, `perf`, flame graphs, JFR/async-profiler para la JVM, query profiles de Snowflake o Spark UI, métricas de latencia en Datadog/Prometheus.
