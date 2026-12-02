---
id: 22
titulo: Observability & Operations
modulo: VI — Infrastructure & Platform Engineering
track: data-platform
prerrequisitos: [20, 21]
curada: true
---

# 22 · Observability & Operations

## Por qué importa en la era de la IA

Cuando el código lo escribió en parte una IA, nadie en el equipo tiene el modelo mental completo de cada línea. En un incidente, leer el código no alcanza: hace falta preguntarle al sistema en producción qué está pasando. Saber qué señales emitir, cómo leerlas y cómo no confundir correlación con causa es lo que permite operar software que uno no escribió entero.

## Temas

- Logs, metrics y traces.
- SLIs, SLOs y SLAs.
- Error budgets.
- Alerting.
- Incident management.
- Root cause analysis.
- Capacity planning.

## Criterio de skip (L3)

Puede diagnosticar un incidente utilizando señales de observabilidad y no solamente inspeccionando código.

## Rúbrica

| Nivel | Evidencia observable |
|-------|----------------------|
| L0 | Para investigar un problema, solo lee código o "prueba a ver si se arregla". No distingue logs, métricas y traces. |
| L1 | Explica qué aporta cada señal y qué son SLI, SLO, SLA y error budget. |
| L2 | Arma un dashboard o una alerta con ayuda; en un incidente sigue la primera hipótesis plausible (el último deploy) sin descartarla con datos. |
| L3 | Formula hipótesis y las descarta con señales (segmenta por versión, por instancia, por tiempo), llega a la causa raíz y no al primer sospechoso. Calcula un error budget y lee percentiles en vez de promedios. |
| L4 | Diseña SLOs a partir de lo que le importa al usuario, alertas por burn rate sobre síntomas, y un proceso de incidente y postmortem sin culpables; decide cuándo gastar el error budget en velocidad. |

## Preguntas de diagnóstico

1. **(L1)** ¿Qué diferencia hay entre un SLI, un SLO y un SLA?
   - *Buscar:* SLI = la medición (por ejemplo, % de requests exitosos en < 300 ms); SLO = el objetivo interno sobre ese SLI; SLA = compromiso contractual con consecuencias, normalmente más laxo que el SLO.
2. **(L2)** ¿Por qué se mira p99 y no el promedio de latencia?
   - *Buscar:* el promedio esconde la cola; una minoría de requests muy lentos impacta a usuarios reales (y a los que hacen muchas requests). El promedio puede verse bien con un p99 inaceptable.
3. **(L3)** Tenés el p99 de cada una de 10 instancias. ¿Cómo calculás el p99 global?
   - *Buscar:* no se puede promediando percentiles. Hace falta la distribución: histogramas agregables (buckets) o los datos crudos.
4. **(L3)** Subió la tasa de error justo después de un deploy. ¿Cómo confirmás o descartás que fue el deploy, sin hacer rollback a ciegas?
   - *Buscar:* segmentar errores por versión (canary vs. estable), mirar si el inicio coincide al minuto, qué error es, si hubo otros cambios en la ventana (jobs, tráfico, dependencias). El rollback es mitigación válida, pero no confirma causa.
5. **(L4)** ¿Por qué alertar por burn rate del error budget y no por "error rate > 1%"?
   - *Buscar:* un umbral fijo dispara por picos irrelevantes o no dispara ante degradaciones lentas; el burn rate mide qué tan rápido se consume el presupuesto y permite alertas rápidas (consumo alto en ventana corta) y lentas (consumo moderado sostenido), con menos ruido.
6. **(L4)** ¿Qué SLOs le pondrías a un pipeline batch diario que alimenta un dashboard de negocio?
   - *Buscar:* SLIs de frescura (datos disponibles antes de cierta hora), completitud (filas/particiones esperadas vs. llegadas) y corrección (tests de calidad); no "el job no falló", porque un job puede terminar ok con datos vacíos.

## Ejercicios

### E1 — Diagnosis: alerta de latencia y errores en la API

Escribir en el sandbox `generar_incidente.py` y correrlo. Genera `requests.csv`, `app.log`, `jobs.log` y `db_metrics.csv` para una hora de tráfico de una API.

```python
import csv
import random
from datetime import datetime, timedelta

random.seed(42)
START = datetime(2026, 3, 10, 13, 30)
DEPLOY = datetime(2026, 3, 10, 13, 55)
BATCH_START = datetime(2026, 3, 10, 14, 0)
BATCH_END = datetime(2026, 3, 10, 14, 25)
PODS = [f"api-{i}" for i in range(10)]
POOL_MAX = 50

with open("requests.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["ts", "pod", "version", "latency_ms", "status", "error"])
    for minute in range(60):
        t0 = START + timedelta(minutes=minute)
        in_batch = BATCH_START <= t0 < BATCH_END
        for _ in range(600):
            ts = t0 + timedelta(seconds=random.random() * 60)
            pod = random.choice(PODS)
            version = "v2.3" if pod == "api-9" and ts >= DEPLOY else "v2.2"
            latency = random.lognormvariate(4.0, 0.4)
            status, error = 200, ""
            if in_batch:
                latency += random.expovariate(1 / 400)
                if random.random() < 0.15:
                    latency, status, error = 2000 + random.random() * 50, 503, "timeout acquiring db connection"
            w.writerow([ts.isoformat(timespec="seconds"), pod, version, round(latency, 1), status, error])

with open("app.log", "w") as f:
    for pod in PODS:
        f.write(f"{START.isoformat()} INFO {pod} started version=v2.2\n")
    f.write(f"{DEPLOY.isoformat()} INFO api-9 started version=v2.3\n")
    for minute in range(35):
        ts = DEPLOY + timedelta(minutes=minute)
        f.write(f"{ts.isoformat()} WARN api-9 deprecated config key 'cache.ttl' (use 'cache.ttl_seconds')\n")

with open("jobs.log", "w") as f:
    f.write(f"{BATCH_START.isoformat()} INFO reporte-diario started pool=api-db connections=40\n")
    f.write(f"{BATCH_END.isoformat()} INFO reporte-diario finished rows=18234112\n")

with open("db_metrics.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["minute", "pool_in_use", "pool_max", "db_cpu_pct", "api_cpu_pct"])
    for minute in range(60):
        t0 = START + timedelta(minutes=minute)
        in_batch = BATCH_START <= t0 < BATCH_END
        pool = POOL_MAX if in_batch else random.randint(8, 14)
        db_cpu = random.randint(70, 85) if in_batch else random.randint(20, 30)
        api_cpu = random.randint(25, 35)
        w.writerow([t0.isoformat(timespec="minutes"), pool, POOL_MAX, db_cpu, api_cpu])
```

**Enunciado para la persona** (sin mostrarle el generador, que delata la causa): "A las 14:05 alerta el p99 de la API y la tasa de error. A las 13:55 se hizo un deploy canary de la v2.3. El on-call propone rollback. Tenés los cuatro archivos en el sandbox. ¿Hacés rollback? ¿Cuál es la causa raíz? Mostrá la evidencia." Puede usar IA para analizar los archivos; lo que se evalúa es el razonamiento.

#### Clave

Resultados verificados con `seed(42)`:

- Errores y p99 empiezan a las **14:00**, no a las 13:55: entre 13:55 y 13:59 la tasa de error es 0% y el p99 ronda 130-150 ms. A las 14:00 la tasa de error salta a ~16% y el p99 a ~2045 ms; a las 14:25 vuelve a 0% sin ningún rollback.
- Tasa de error por versión entre 14:00 y 14:25: **v2.2 15,5%** (13.435 requests) y **v2.3 13,2%** (1565 requests). Si el deploy fuera la causa, la v2.3 fallaría mucho más que la v2.2; fallan parecido.
- Único error: `timeout acquiring db connection`. `db_metrics.csv`: `pool_in_use` = 50 = `pool_max` entre 14:00 y 14:24; CPU de la base 70-85% (normal: 20-30%); CPU de la API sin cambios.
- `jobs.log`: `reporte-diario` arranca a las 14:00 tomando 40 conexiones del pool `api-db` y termina a las 14:25.
- Causa raíz: el job batch comparte el pool de conexiones (y la base) con la API y lo agota. El `WARN deprecated config key` de la v2.3 es ruido.
- Rollback: no resuelve nada (la v2.2 falla igual). Mitigación: limitar o mover el job. Fix: pool separado para el batch, réplica de lectura para reportes, o límite de conexiones por cliente.
- **L3:** segmenta por versión y por minuto, descarta el deploy con datos y llega al pool. **L4:** además propone una alerta sobre saturación del pool (señal de causa, útil para diagnóstico) sin reemplazar la alerta por síntoma, y una acción de postmortem sobre cómo se agendan jobs que comparten recursos.

**Repregunta:** en la misma ventana la v2.3 hubiera tenido 40% de error y la v2.2 15%. ¿Cambia la conclusión? → **Esperado:** hay dos problemas. El pool explica el 15% de base en ambas versiones; el exceso de la v2.3 sobre ese baseline sí es atribuible al deploy. El rollback del canary es correcto, pero no resuelve el 15%. Comparar contra el baseline concurrente, no contra cero.

### E2 — Reasoning: error budget [sin IA]

Servicio con SLO de disponibilidad de **99,9%** medido por requests en una ventana de **30 días**. Tráfico uniforme de **2.000.000 requests/día**. La tasa de error de fondo es **0,02%**. Hubo un incidente de **45 minutos** con **20%** de errores.

1. ¿Cuántos requests fallidos permite el error budget en 30 días?
2. ¿Qué porcentaje del budget consumió el incidente? ¿Y el error de fondo en los 30 días?
3. ¿A qué burn rate se consumió el budget durante el incidente? A ese ritmo, ¿en cuánto tiempo se agota el budget completo?
4. Si el SLO se midiera por tiempo, ¿cuántos minutos de caída total permite 99,9% en 30 días?

#### Clave

1. 2.000.000 × 30 = 60.000.000 requests; 0,1% → **60.000** requests fallidos.
2. Requests en 45 min = 2.000.000 / 1440 × 45 = 62.500; 20% → 12.500 fallidos = **20,8%** del budget. Fondo: 60.000.000 × 0,0002 = 12.000 = **20%** del budget. Total ≈ 40,8%: queda ~59%.
3. Burn rate = tasa de error / tasa permitida = 20% / 0,1% = **200x**. Budget completo en 30 días / 200 = **3,6 horas** (216 min). Verificación: 216 min × 1388,9 req/min × 0,2 ≈ 60.000.
4. 30 × 24 × 60 × 0,001 = **43,2 minutos**.
- **L4:** conecta con alertas multiventana (por ejemplo, alertar si en 1 h se consume el 2% del budget, que equivale a burn rate 14,4 para una ventana de 30 días) y con la política de qué se hace cuando el budget se agota (congelar features, priorizar confiabilidad).

**Repregunta:** el incidente hubiera sido de 45 minutos con 100% de error. ¿Qué parte del budget consume y a qué burn rate? → **Esperado:** 62.500 fallidos = **104%** del budget: agotado solo con el incidente. Burn rate 1000x; a ese ritmo el budget completo dura 43,2 minutos, lo mismo que la caída total que permite el SLO por tiempo (punto 4).

### E3 — Reasoning: latencias y percentiles

100 requests: 98 tardan 50 ms y 2 tardan 5000 ms.

1. Calculá promedio, p50, p95 y p99 (nearest-rank).
2. Dos instancias reportan p99 de 100 ms y 900 ms, con el mismo tráfico. ¿El p99 global es 500 ms?

#### Clave

1. Promedio = (98 × 50 + 2 × 5000) / 100 = **149 ms**. Ordenados, p50 = valor 50 = **50 ms**; p95 = valor 95 = **50 ms**; p99 = valor 99 = **5000 ms**. El promedio no describe a ningún request real; p95 dice "todo bien" y p99 muestra el problema.
2. No. El p99 global depende de las distribuciones completas, no de los p99 por instancia; puede estar en cualquier punto entre ambos según la forma de cada distribución. Para agregar hacen falta histogramas con buckets comunes (o datos crudos).
- **L3:** calcula bien y rechaza el promedio de percentiles con argumento.

**Repregunta:** de los 100 requests, solo 1 tarda 5000 ms y 99 tardan 50 ms. ¿Cuánto dan promedio y p99? → **Esperado:** promedio 99,5 ms y p99 (nearest-rank, valor 99) = **50 ms** (verificado). Con exactamente 1% de lentos, el p99 no los ve: hace falta p99.9 o el máximo. Un percentil solo mira lo que está por debajo de su rango.

### E4 — Defense: SLOs de un pipeline de datos

Un pipeline diario carga ventas a un modelo que alimenta un dashboard que el equipo comercial abre a las 09:00. Hoy la única alerta es "el DAG falló".

Diseñá: SLIs, SLOs, alertas (qué dispara, a quién, con qué urgencia) y qué se revisa en el postmortem si un día el dashboard muestra ventas en cero.

#### Clave

- SLIs: **frescura** (hora en que la partición del día queda disponible), **completitud** (filas del día vs. esperado según historia, o reconciliación contra la fuente), **corrección** (tests de calidad: unicidad, nulos, montos no negativos).
- SLO ejemplo: datos del día anterior disponibles antes de las 08:30 en 99% de los días hábiles del trimestre; completitud ≥ 99,5% vs. fuente.
- "El DAG falló" no alcanza: un job puede terminar ok con cero filas (fuente vacía, filtro roto). Alertar por síntoma (datos no frescos o incompletos a las 08:00, con margen para actuar antes de las 09:00).
- Postmortem sin culpables: cronología, por qué ninguna señal lo detectó antes que el usuario, acción que agregue esa señal.
- **L4:** discute qué hacer cuando se viola el SLO (avisar a consumidores, banner en el dashboard) y el costo de alertas ruidosas.

## Recursos

- Betsy Beyer et al., *Site Reliability Engineering* (O'Reilly, disponible gratis en sre.google).
- Betsy Beyer et al., *The Site Reliability Workbook* (O'Reilly, disponible gratis en sre.google), incluye alertas sobre SLOs con burn rate.
- Charity Majors, Liz Fong-Jones y George Miranda, *Observability Engineering* (O'Reilly).
- Brendan Gregg, "The USE Method" (brendangregg.com).
- Gil Tene, charla "How NOT to Measure Latency".

## Vehículos tecnológicos

Prometheus y Grafana, Datadog, OpenTelemetry, CloudWatch, PagerDuty, Elementary/dbt tests (observabilidad de datos), DuckDB o pandas para analizar logs localmente.
