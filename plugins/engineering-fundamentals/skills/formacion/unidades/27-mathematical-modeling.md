---
id: 27
titulo: Mathematical Modeling & Simulation
modulo: VII — Mathematical & Analytical Thinking
track: complementaria
prerrequisitos: [26]
curada: true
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
| L3 | Modela un problema operativo concreto eligiendo la representación adecuada, explicita supuestos, verifica el modelo contra un caso conocido y hace análisis de sensibilidad sobre el parámetro más incierto. |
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

### E1 — Reasoning: worker con cola M/M/1 [sin IA]

Un worker procesa tareas a una tasa de 10 por minuto (tiempo de servicio exponencial) y llegan 8 por minuto (Poisson). Modelo M/M/1.

1. Calcular utilización, tiempo promedio en el sistema, tiempo promedio en cola y cantidad promedio de tareas en el sistema.
2. **Antes de calcular**, predecir qué pasa con el tiempo en el sistema si la llegada sube a 9,5 por minuto. Después calcularlo.

Fórmulas M/M/1: ρ = λ/μ; W = 1/(μ − λ); Wq = ρ/(μ − λ); L = λ·W.

#### Clave

- λ = 8: ρ = 0,8; W = 0,5 min; Wq = 0,4 min; L = 4 tareas (Lq = 3,2).
- λ = 9,5: ρ = 0,95; W = 2 min; Wq = 1,9 min; L = 19 tareas.
- Un aumento de carga del 19% cuadruplica el tiempo en el sistema: W crece como 1/(μ − λ) y explota cerca de ρ = 1.
- **L3:** calcula bien y explica la no linealidad; la predicción intuitiva suele ser "un 20% más".
- **L4:** cuestiona los supuestos (llegadas en ráfagas o batch, servicio no exponencial, que empeoran la cola), traduce a una regla de capacidad (operar con margen, por ejemplo por debajo de 70-80% de utilización) y propone medir λ y μ reales antes de confiar en el modelo.

**Repregunta:** con λ = 9,5 y la misma tasa de servicio, si el tiempo de servicio fuera constante (M/D/1) en lugar de exponencial, ¿la cola es mayor, igual o menor? → **Esperado:** menor: la variabilidad del servicio alimenta la cola. Por Pollaczek-Khinchine, Wq = ρ/(2μ(1−ρ)) = 0,95 min, la mitad que en M/M/1 (1,9 min). Pero sigue explotando cerca de ρ = 1: bajar la variabilidad no reemplaza el margen de capacidad.

### E2 — Implementation: churn como cadena de Markov

Modelo mensual con dos estados: un usuario activo sigue activo con probabilidad 0,8 y pasa a inactivo con 0,2; uno inactivo vuelve a activo con 0,3 y sigue inactivo con 0,7. En el sandbox (`uv run -p 3.12 --with numpy==2.5.5 python`):

1. Calcular la proporción de activos a largo plazo, analíticamente y simulando 100.000 usuarios durante 50 meses.
2. Partiendo de 100% activos, ¿cuántos meses tarda la proporción en quedar a menos de 1 punto del valor de largo plazo?
3. ¿Qué supuesto del modelo pondrías primero a prueba con datos reales, y cómo?

#### Clave

- Distribución estacionaria: activos = 0,3 / (0,2 + 0,3) = 0,6.
- Simulación (`default_rng(7)`, 100.000 usuarios, 50 meses, numpy 2.5.5): ≈ 0,602.
- Evolución desde 100% activos: 0,8; 0,7; 0,65; 0,625; 0,6125; 0,6063… La distancia al 0,6 se reduce a la mitad cada mes (el segundo autovalor de la matriz es 1 − 0,2 − 0,3 = 0,5). Queda a menos de 1 punto en el mes 6.
- **L3:** calcula la estacionaria y la convergencia, y explica por qué se reduce a la mitad.
- **L4:** cuestiona la falta de memoria (un usuario inactivo hace 1 mes no vuelve con la misma probabilidad que uno inactivo hace 12). Propone validarlo midiendo la tasa de reactivación por antigüedad de la inactividad; si cae con el tiempo, agregar estados ("inactivo 1 mes", "inactivo 2+").

### E3 — Diagnosis: la simulación del SLA

Un pipeline tiene 3 etapas secuenciales e independientes; cada una dura en promedio 10 minutos con distribución exponencial. El SLA es de 45 minutos. Alguien estimó la probabilidad de cumplirlo así:

```python
import numpy as np

rng = np.random.default_rng(1)
N = 1_000_000
stage = rng.exponential(10, N)   # duración de una etapa, media 10 min
total = 3 * stage                # tres etapas secuenciales
print(f"P(total <= 45) = {(total <= 45).mean():.3f}")
```

Imprime `P(total <= 45) = 0.777`. **¿Es correcto? Si no, qué está mal, cuánto da bien y cómo lo verificás de forma independiente.**

#### Clave

- Está mal. `3 * stage` usa la misma duración para las tres etapas: modela etapas perfectamente correlacionadas, no independientes. La media coincide (30 min) pero la varianza es 9σ² en vez de 3σ², así que la cola es más pesada y la probabilidad de cumplir sale baja.
- Corrección: `total = rng.exponential(10, (N, 3)).sum(axis=1)` da ≈ 0,826.
- Verificación analítica: la suma de 3 exponenciales independientes de media 10 es Erlang(3, 1/10). P(T ≤ 45) = 1 − e^(−4,5)·(1 + 4,5 + 4,5²/2) ≈ 0,826. La versión con bug también tiene forma cerrada: P(3X ≤ 45) = 1 − e^(−1,5) ≈ 0,777.
- **L3:** encuentra el bug, explica el efecto sobre la varianza y verifica con la fórmula.
- **L4:** observa que en la realidad las etapas suelen estar correlacionadas (un día de mucho volumen hace lentas a las tres), así que la verdad está entre los dos extremos. Propone modelar la correlación explícitamente, por ejemplo con un factor diario común: con un factor lognormal de media 1 y σ = 0,3 multiplicando las tres etapas, la probabilidad baja a ≈ 0,818 (`default_rng(1)`). Y propone calibrarlo con duraciones históricas.

**Repregunta:** si el SLA fuera de 20 minutos (por debajo de la media de 30), ¿el código con bug sobreestima o subestima la probabilidad de cumplir? → **Esperado:** la sobreestima: con el bug P(3X ≤ 20) = 1 − e^(−2/3) ≈ 0,487, y la correcta (Erlang) es 1 − e^(−2)·(1 + 2 + 2) ≈ 0,323. Más varianza engorda las dos colas: por encima de la media baja la probabilidad, por debajo la sube. El bug no tiene un signo fijo; depende de dónde cae el SLA.

### E4 — Defense: el modelo de capacidad

Te entregan una planilla que proyecta el costo de cómputo de los próximos 12 meses como "crecimiento lineal del 5% mensual" sobre el valor actual, y concluye que en un año el costo será 1,6 veces el actual. **Criticala y proponé un modelo mejor sin hacerlo más complejo de lo necesario.**

#### Clave

Una buena respuesta cubre:

- **Error de cálculo:** un 5% mensual compuesto da 1,05¹² ≈ 1,80, no 1,6 (1,6 es sumar 12 veces el 5% del valor inicial). La planilla mezcla crecimiento lineal y porcentual.
- **Un solo número es frágil:** presentar escenarios. Con 3%, 5% y 7% mensual el factor anual es ≈ 1,43, 1,80 y 2,25; la sensibilidad a la tasa es grande.
- **Supuestos sin explicitar:** qué impulsa el costo (volumen de datos, cantidad de usuarios, jobs nuevos), estacionalidad, cambios de precio del proveedor, optimizaciones planificadas.
- **Modelo mejor y simple:** costo = driver × costo unitario, proyectando el driver (con su propia incertidumbre) y el costo unitario por separado; rango en lugar de punto.
- **L4:** dice qué dato mediría primero para reducir la incertidumbre que más pesa, y cuándo recalibrar el modelo contra la realidad.

## Recursos

- Mor Harchol-Balter, *Performance Modeling and Design of Computer Systems: Queueing Theory in Action*.
- Neil Gunther, *Guerrilla Capacity Planning*.
- Allen Downey, *Think Stats* y *Modeling and Simulation in Python*.
- Donella Meadows, *Thinking in Systems*.

## Vehículos tecnológicos

Python (`numpy`, `simpy`, `scipy.optimize`), planillas para modelos chicos, herramientas de load testing para validar modelos de colas, métricas reales de producción como input.
