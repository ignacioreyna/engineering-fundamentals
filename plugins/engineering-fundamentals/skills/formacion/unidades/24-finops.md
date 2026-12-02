---
id: 24
titulo: Resource Economics & FinOps
modulo: VI — Infrastructure & Platform Engineering
track: data-platform
prerrequisitos: [12, 21]
curada: true
---

# 24 · Resource Economics & FinOps

## Por qué importa en la era de la IA

Producir una solución cuesta cada vez menos; ejecutarla en la nube sigue costando lo mismo, y los modelos de IA suman un costo variable nuevo (tokens por request). Un pipeline generado en una tarde puede costar miles de dólares por mes sin que nadie lo note hasta la factura. Estimar el costo de una arquitectura antes de construirla, y medirlo contra el valor que genera, es parte del diseño.

## Temas

- Unit economics.
- Cost models.
- Resource allocation.
- Elasticity.
- Capacity vs. demand.
- Cost-performance trade-offs.
- Total Cost of Ownership.

## Criterio de skip (L3)

Puede estimar y justificar el costo de una arquitectura en función de su workload y del valor que genera.

## Rúbrica

| Nivel | Evidencia observable |
|-------|----------------------|
| L0 | No sabe cómo se cobra lo que usa; el costo es "problema de otro". |
| L1 | Explica modelos de cobro (por hora, por request, por dato escaneado, por crédito) y qué es costo unitario y TCO. |
| L2 | Lee una factura o un reporte de costos con ayuda; propone ahorros sin cuantificarlos ni ver el efecto en performance. |
| L3 | Estima el costo de una arquitectura a partir del workload (con supuestos explícitos), identifica los drivers principales y propone optimizaciones cuantificadas contra su impacto en performance o confiabilidad. |
| L4 | Razona en unit economics (costo por cliente, por transacción, por consulta) contra el valor; incluye costos ocultos en el TCO (operación, personas, lock-in) y decide cuándo una optimización no vale su complejidad. |

## Preguntas de diagnóstico

1. **(L1)** ¿Qué es un costo unitario? Dame un ejemplo para una plataforma de datos.
   - *Buscar:* costo total dividido por una unidad que refleja valor o demanda (costo por query, por GB procesado, por dashboard activo, por cliente). Sirve para comparar en el tiempo independientemente del crecimiento.
2. **(L2)** Un warehouse se cobra por tiempo encendido. ¿Qué factores determinan el costo de un job que corre ahí?
   - *Buscar:* tamaño del warehouse, duración, tiempo mínimo facturable y auto-suspend, concurrencia (si comparte con otros jobs), si el tiempo de espera también se factura.
3. **(L3)** Duplicar el tamaño de un warehouse duplica el costo por hora. ¿Duplica el costo del job?
   - *Buscar:* depende: si el job escala bien y tarda la mitad, el costo queda igual y baja la latencia; si no escala (cuello de botella en I/O, un solo hilo, skew), sube el costo sin ganancia. Medirlo.
4. **(L3)** El costo de la plataforma subió 40% en un trimestre. ¿Cómo investigás si es un problema?
   - *Buscar:* separar volumen (más demanda, más usuarios) de eficiencia (mismo volumen, más costo); normalizar por una unidad; atribuir por servicio, equipo o workload; encontrar los movers principales antes de optimizar.
5. **(L4)** ¿Cuándo conviene comprar capacidad reservada o un compromiso anual?
   - *Buscar:* demanda base estable y predecible; el descuento contra el riesgo de sobrecompromiso; cubrir la base con reserva y los picos con on-demand.
6. **(L4)** ¿Qué entra en el TCO de operar una herramienta open source vs. pagar el servicio gestionado equivalente?
   - *Buscar:* infraestructura, horas de operación (upgrades, incidentes, seguridad), conocimiento concentrado en pocas personas, costo de oportunidad, lock-in en ambas direcciones.

## Ejercicios

Todos los precios de este set son **hipotéticos**: sirven para razonar, no reflejan la tarifa de ningún proveedor.

### E1 — Reasoning: estimar antes de construir [sin IA]

Un dashboard se refresca cada 15 minutos durante 12 horas al día. Cada refresh ejecuta una query que tarda 90 segundos en un warehouse que cuesta 4 USD por hora encendido. El warehouse se cobra por segundo, se prende solo al llegar una query y se apaga después de 60 segundos sin actividad.

Pedir:

1. Costo mensual (30 días) y supuestos.
2. Costo si el refresh pasa a cada 5 minutos.
3. ¿A partir de qué frecuencia el warehouse queda prendido todo el horario, y cuánto cuesta entonces?
4. Se suman otros dos dashboards con el mismo horario y frecuencia (15 minutos). ¿Cuánto cuesta ponerlos en el mismo warehouse vs. un warehouse cada uno?

#### Clave

1. 12 h / 15 min = **48 refreshes por día**. Cada uno factura 90 s de query + 60 s hasta el auto-suspend = **150 s**, suponiendo que el warehouse arranca apagado en cada refresh (15 min entre refreshes > 60 s de inactividad). 150 / 3600 × 4 = **0,167 USD por refresh**. Por mes: 48 × 30 × 0,167 = **240 USD**.
2. 144 refreshes por día. Con 300 s entre refreshes, el warehouse sigue apagándose entre uno y otro (está prendido 150 s de cada 300), así que el costo escala lineal: **720 USD** (3x).
3. Cuando el intervalo entre refreshes es menor o igual a 150 s, el warehouse no llega a apagarse: queda prendido las 12 horas. Costo techo: 12 × 4 × 30 = **1440 USD**, sin importar cuántos refreshes más se agreguen.
4. Tres warehouses separados: 3 × 240 = **720 USD**. En el mismo warehouse, si las tres queries arrancan juntas y el warehouse las procesa en paralelo sin alargarse, se factura casi el mismo tiempo encendido: **~240 USD**. Si se degradan por competir por recursos, el costo sube con la duración real. Hay que medirlo.

- **L3:** llega a 240 y 720 explicitando el supuesto del auto-suspend, y entiende por qué el costo sigue el tiempo encendido y no la cantidad de queries. **L4:** encuentra el techo de 1440, ve el efecto de consolidar en el mismo warehouse (y su riesgo de contención), y pregunta si el negocio necesita esa frescura antes de optimizar.

**Repregunta:** con refresh cada 15 minutos, el auto-suspend pasa de 60 s a 10 minutos. ¿Cuánto cuesta por mes? → **Esperado:** cada refresh factura 90 + 600 = 690 s → 0,767 USD; × 48 × 30 = **1104 USD** (4,6 veces más), aunque las queries no cambiaron. El costo lo domina el tiempo ocioso facturado; con refresh cada 5 minutos ya no se apaga nunca y llega al techo de 1440.

### E2 — Diagnosis: costos de warehouses por equipo

Generar el CSV en el sandbox con este script (datos sintéticos, determinísticos):

```python
import csv
import random
from datetime import date, timedelta

random.seed(7)
inicio = date(2026, 9, 1)
TARIFA = {"WH_S": 2.0, "WH_M": 4.0, "WH_L": 8.0}  # USD por hora, hipotéticas

with open("costos.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["fecha", "equipo", "job", "warehouse", "horas", "usd", "filas_millones"])
    for d in range(60):
        fecha = inicio + timedelta(days=d)
        filas = 400 * (1 + 0.012 * d) * random.uniform(0.97, 1.03)
        horas = filas / 50
        w.writerow([fecha, "producto", "ingesta_eventos", "WH_M", round(horas, 3), round(horas * TARIFA["WH_M"], 2), round(filas, 1)])
        wh, h = ("WH_S", 3.0) if fecha < date(2026, 10, 1) else ("WH_L", 2.0)
        w.writerow([fecha, "finanzas", "modelo_ventas", wh, h, h * TARIFA[wh], 0])
        w.writerow([fecha, "negocio", "dashboards_bi", "WH_S", 6.0, 6.0 * TARIFA["WH_S"], 0])
        w.writerow([fecha, "plataforma", "mantenimiento", "WH_S", 4.0, 4.0 * TARIFA["WH_S"], 0])
```

Contexto para la persona (sin mostrarle el script): "la factura de octubre subió más de un 30% respecto de septiembre; finanzas pide bajar el tamaño de todos los warehouses". Pedir que investigue con DuckDB o pandas y diga qué pasó y qué recomienda.

#### Clave

Números verificados corriendo el script con Python 3.12 y DuckDB 2.0.1:

- Septiembre: **1900 USD**. Octubre (30 días, 1 al 30): **2551 USD**. Suba: **651 USD, +34,3%**.
- `ingesta_eventos` sube 351 USD (**54% de la suba**), pero las filas procesadas suben **31,3%** y su costo por millón de filas es **0,08 USD en ambos meses**. Es crecimiento de demanda, no ineficiencia.
- `modelo_ventas` sube de 180 a 480 USD: 300 USD (**46% de la suba**) con el mismo volumen. Pasó de `WH_S` 3 h/día (6 USD/día) a `WH_L` 2 h/día (16 USD/día): corre un tercio menos de tiempo pero cuesta 2,7 veces más.
- `dashboards_bi` y `mantenimiento` no cambian.
- **Recomendación esperable:** no achicar todo. Para `modelo_ventas`, preguntar por qué se movió (¿necesitaba terminar antes por un SLA?) y, si no hay razón, volver a `WH_S` o probar `WH_M`. Para la ingesta, el costo sigue al volumen: la conversación es sobre el valor de ese volumen, no sobre eficiencia.
- **L3:** normaliza por volumen antes de concluir, separa crecimiento de ineficiencia y encuentra el cambio de warehouse con fecha. **L4:** cuantifica la parte de cada causa, cuestiona la propuesta de finanzas con evidencia y pregunta por el trade-off tiempo vs. costo de `modelo_ventas` en vez de asumir que fue un error.

**Repregunta:** si `modelo_ventas` vuelve a `WH_S` en octubre, ¿cuánto queda la suba y qué la explica? → **Esperado:** 2551 − 300 = 2251 USD, **+18,5%** sobre 1900 (verificado). Lo que queda es la ingesta, que creció con el volumen a costo unitario constante: no hay más eficiencia para ganar ahí sin bajar demanda.

### E3 — Implementation: costo unitario

Con los datos de E2 (o con datos reales si se tienen), construir un indicador de costo unitario mensual y un gráfico de su evolución diaria. Elegir la unidad y justificarla.

#### Clave

- Unidad razonable para la ingesta: **USD por millón de filas ingeridas**. Da **0,08** en septiembre y en octubre: la ingesta escala lineal y su eficiencia no cambió aunque su costo total subió 31%.
- Unidad de plataforma: costo total / millones de filas = **0,1357** en septiembre y **0,1387** en octubre. Sube poco porque el volumen creció, pero la suba que queda viene íntegramente de `modelo_ventas`.
- Para `modelo_ventas`, sin volumen asociado, la unidad natural es **USD por corrida**: 6 → 16.
- Lo que se espera que la persona muestre: el costo total puede subir mientras el unitario queda estable (crecimiento sano) y el unitario puede subir sin que cambie el volumen (ineficiencia). Por eso el costo total solo no alcanza para decidir.
- **L3:** elige una unidad ligada a la demanda, la calcula bien y la interpreta. **L4:** discute los límites de la unidad elegida (filas no es valor de negocio; una unidad como "costo por consulta de usuario" o "por cliente activo" conecta mejor con el valor) y cómo atribuir costos compartidos.

### E4 — Defense: optimizar o no

Un job cuesta 300 USD por mes. Una refactorización de dos semanas de una persona lo bajaría a 100 USD por mes, pero agrega un componente que hay que mantener (estimado en 2 horas por mes). Suponé un costo cargado hipotético de 6000 USD por mes por persona (160 horas). ¿Lo hacés?

#### Clave

- Costo de la refactorización: medio mes de una persona ≈ **3000 USD**.
- Ahorro bruto: **200 USD por mes**. Payback sin mantenimiento: **15 meses**.
- Mantenimiento: 2 h × 37,5 USD/h = **75 USD por mes**. Ahorro neto **125 USD por mes** → payback **24 meses**.
- Si el job va a triplicar su costo (900 → 300 USD con la refactorización), el ahorro sube a 600 USD por mes y el payback baja a **~5,7 meses** (con mantenimiento).
- Puntos que una buena respuesta cubre: la decisión depende de la trayectoria del job (crece, se mantiene, se apaga), del costo de oportunidad (qué no se hace en esas dos semanas) y del riesgo del componente nuevo. Con los números actuales, probablemente no; si el job crece, sí. También vale buscar una optimización más barata antes (cambiar el tamaño del warehouse, un filtro incremental).
- **L3:** hace la cuenta con mantenimiento y llega a un payback concreto. **L4:** convierte la respuesta en una regla condicionada (a partir de qué crecimiento conviene), incluye el costo de oportunidad y propone una alternativa más barata o un punto de revisión.

## Recursos

- J.R. Storment y Mike Fuller, *Cloud FinOps* (O'Reilly).
- FinOps Foundation, FinOps Framework (finops.org).
- AWS Well-Architected Framework, Cost Optimization Pillar.
- Documentación de costos del warehouse que se use (por ejemplo, Snowflake: modelo de créditos y `WAREHOUSE_METERING_HISTORY`).

## Vehículos tecnológicos

AWS Cost Explorer y Cost and Usage Report, Snowflake (créditos, resource monitors), BigQuery (on-demand vs. slots), Kubecost, precios por token de APIs de LLMs.
