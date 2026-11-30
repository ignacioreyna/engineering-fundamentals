---
id: 24
titulo: Resource Economics & FinOps
modulo: VI — Infrastructure & Platform Engineering
track: data-platform
prerrequisitos: [12, 21]
curada: false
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

### E1 — Reasoning: estimar antes de construir

Un dashboard se refresca cada 15 minutos durante 12 horas al día. Cada refresh ejecuta una query que tarda 90 segundos en un warehouse que cuesta 4 USD por hora, con cobro por segundo y un mínimo de 60 segundos por arranque, y auto-suspend a los 60 segundos de inactividad.

Pedir: costo mensual (30 días), qué supuestos se hicieron, y cómo cambia si el refresh pasa a cada 5 minutos.

**Qué buscar:** cálculo explícito de refreshes por día (48), tiempo facturado por refresh (90 s de query + 60 s de auto-suspend = 150 s, si cada refresh arranca el warehouse desde cero), costo por refresh (150/3600 × 4 ≈ 0,167 USD), mensual (48 × 30 × 0,167 ≈ 240 USD). A 5 minutos: 144 refreshes por día; el warehouse todavía se suspende entre refreshes (150 s encendido de cada 300 s), así que el costo escala lineal, 3 veces (~720 USD). Por debajo de 150 s entre refreshes quedaría encendido todo el horario (12 h × 4 USD × 30 = 1440 USD, el techo). Conviene revisar si el negocio necesita esa frescura. L3 si explicita supuestos y se da cuenta del efecto del auto-suspend.

### E2 — Diagnosis: la factura que subió

Generar en el sandbox un CSV de costos diarios por servicio y por equipo de 60 días, donde el total sube 35% en el último mes pero la mitad del aumento viene de más volumen (más filas procesadas) y la otra mitad de un solo job que cambió de warehouse. Incluir una columna de volumen.

**Qué buscar:** normaliza por volumen antes de concluir, separa crecimiento de ineficiencia, encuentra el job movido. Penalizar "hay que bajar el tamaño de todo" sin evidencia.

### E3 — Implementation: costo unitario

Con los datos de E2 (o del sistema real de la persona, si tiene acceso), construir un costo unitario mensual (por ejemplo, costo por millón de filas procesadas o por consulta) y un gráfico de su evolución.

**Qué buscar:** elige una unidad que refleje valor o demanda y la justifica; muestra que el costo total puede subir mientras el unitario baja (y viceversa).

### E4 — Defense: optimizar o no

Un job cuesta 300 USD por mes. Una refactorización que llevaría dos semanas de una persona lo bajaría a 100 USD por mes, pero agrega un componente nuevo que hay que mantener. ¿Lo hacés?

**Qué buscar:** compara ahorro anual contra costo de la persona y costo de mantenimiento; considera costo de oportunidad (qué otra cosa no se hace); pregunta si el job va a crecer (el ahorro escala) o a desaparecer. L4 si la decisión depende explícitamente de esas variables y no de una regla.

## Recursos

- J.R. Storment y Mike Fuller, *Cloud FinOps* (O'Reilly).
- FinOps Foundation, FinOps Framework (finops.org).
- AWS Well-Architected Framework, Cost Optimization Pillar.
- Documentación de costos del warehouse que se use (por ejemplo, Snowflake: modelo de créditos y `WAREHOUSE_METERING_HISTORY`).

## Vehículos tecnológicos

AWS Cost Explorer y Cost and Usage Report, Snowflake (créditos, resource monitors), BigQuery (on-demand vs. slots), Kubecost, precios por token de APIs de LLMs.
