---
id: 27
titulo: Mathematical Modeling & Simulation
modulo: VII — Mathematical & Analytical Thinking
track: complementaria
prerrequisitos: [26]
curada: false
---

# 27 · Mathematical Modeling & Simulation

## Por qué importa en la era de la IA

Una IA puede escribir una simulación en minutos. Lo difícil es decidir qué modelar, qué supuestos son razonables y cuándo el resultado depende más de un supuesto que del sistema. Un modelo simple y explícito sirve para razonar capacidad, colas y costos antes de construir, y para discutir con números en vez de intuiciones.

## Temas

- Modelado de estados y transiciones.
- Cadenas de Markov.
- Monte Carlo.
- Optimización.
- Queueing theory.
- Sensitivity analysis.
- Model assumptions.

## Criterio de skip (L3)

Puede representar un problema real mediante un modelo matemático y evaluar sus limitaciones.

## Rúbrica

| Nivel | Evidencia observable |
|-------|----------------------|
| L0 | No reconoce que un problema operativo (colas, capacidad, churn) admite un modelo cuantitativo. |
| L1 | Explica qué es una cadena de Markov, la ley de Little y una simulación Monte Carlo. |
| L2 | Aplica una fórmula conocida (M/M/1, Little) o una simulación dada, pero no cuestiona los supuestos. |
| L3 | Modela un problema real eligiendo la representación adecuada, explicita supuestos, verifica el modelo contra un caso conocido y hace análisis de sensibilidad sobre el parámetro más incierto. |
| L4 | Decide cuánto modelo hace falta (cuenta en servilleta vs. simulación), identifica cuándo un supuesto invalida la conclusión y comunica el resultado como rango, no como número exacto. |

## Preguntas de diagnóstico

1. **(L1)** ¿Qué dice la ley de Little? Dame un ejemplo con un sistema que conozcas.
   - *Buscar:* L = λ·W (elementos en el sistema = tasa de llegada × tiempo en el sistema); vale en estado estacionario sin supuestos de distribución.
2. **(L2)** Un servicio recibe 8 requests/s y procesa 10/s (M/M/1). ¿Cuánto tarda en promedio un request y cuántos hay en el sistema?
   - *Buscar:* W = 1/(μ−λ) = 0,5 s; L = ρ/(1−ρ) = 4. Coherente con Little: 8 × 0,5 = 4.
3. **(L3)** En el mismo servicio la carga sube a 9,5 requests/s (+19%). ¿Cuánto sube la latencia promedio? ¿Qué te dice eso sobre operar al 95% de utilización?
   - *Buscar:* W = 1/(10−9,5) = 2 s, 4x. La latencia crece de forma no lineal cerca de ρ = 1; margen de capacidad.
4. **(L3)** Querés estimar la probabilidad de que un pipeline de varias etapas termine antes del SLA. ¿Cómo lo modelás y qué supuesto es el más peligroso?
   - *Buscar:* Monte Carlo sobre distribuciones de duración por etapa (idealmente empíricas); supuesto peligroso: independencia entre etapas (un día de mucho volumen hace lentas todas).
5. **(L4)** Tu modelo de capacidad dice que alcanzan 4 nodos. ¿Cómo lo presentás y qué harías antes de confiar?
   - *Buscar:* rango y sensibilidad (qué pasa con +30% de carga o con colas pesadas), validar contra datos reales, identificar el supuesto que más mueve el resultado.

## Ejercicios

### E1 — Reasoning: la cola que explota

Un worker procesa tareas a 10 por minuto (exponencial) y llegan 8 por minuto (Poisson). Calcular utilización, tiempo promedio en el sistema y en cola. Después predecir, **antes de calcular**, qué pasa con el tiempo en el sistema si la llegada sube a 9,5 por minuto.

**Qué buscar:** ρ = 0,8; W = 0,5 min; Wq = 0,4 min; L = 4. Con λ = 9,5: W = 2 min (4x por +19% de carga). L3 explica la no linealidad y cuestiona si las llegadas son realmente Poisson (picos, batch).

### E2 — Implementation: churn como cadena de Markov

Modelo mensual con dos estados: un usuario activo sigue activo con probabilidad 0,8 y pasa a inactivo con 0,2; uno inactivo vuelve a activo con 0,3 y sigue inactivo con 0,7. En el sandbox: calcular la proporción de activos en el largo plazo (analítica y simulando), y cuántos meses tarda en estabilizarse partiendo de 100% activos.

**Qué buscar:** distribución estacionaria activos = 0,3/(0,2+0,3) = 0,6. L3 cuestiona el supuesto de falta de memoria (un usuario inactivo hace 1 mes no se comporta igual que uno inactivo hace 12) y propone cómo validarlo con datos.

### E3 — Implementation: ¿llega al SLA?

Un pipeline tiene 3 etapas secuenciales; cada una dura en promedio 10 minutos con distribución exponencial. SLA: 45 minutos. Estimar con Monte Carlo la probabilidad de cumplirlo y compararla con el resultado analítico (suma de exponenciales = Erlang). Después, repetir suponiendo que las etapas están correlacionadas (por ejemplo, un factor de volumen diario que multiplica las tres).

**Qué buscar:** P(T ≤ 45) ≈ 0,826 (analítico: 1 − e^(−4,5)·(1 + 4,5 + 4,5²/2)). Con correlación positiva la varianza del total crece y la probabilidad de violar el SLA cambia aunque la media sea la misma. L3 elige y justifica el modelo de correlación.

### E4 — Defense: el modelo de capacidad

Te entregan una planilla que proyecta costo de cómputo de los próximos 12 meses como "crecimiento lineal del 5% mensual" sobre el valor actual. **Criticala y proponé un modelo mejor sin hacerlo más complejo de lo necesario.**

**Qué buscar:** el 5% compuesto no es lineal (1,05¹² ≈ 1,80), supuestos no explicitados (drivers de costo, eventos estacionales, cambios de precio), presentar escenarios o rangos, análisis de sensibilidad sobre la tasa de crecimiento.

## Recursos

- Mor Harchol-Balter, *Performance Modeling and Design of Computer Systems: Queueing Theory in Action*.
- Neil Gunther, *Guerrilla Capacity Planning*.
- Allen Downey, *Think Stats* y *Modeling and Simulation in Python*.
- Donella Meadows, *Thinking in Systems*.

## Vehículos tecnológicos

Python (`numpy`, `simpy`, `scipy.optimize`), planillas para modelos chicos, herramientas de load testing para validar modelos de colas, métricas reales de producción como input.
