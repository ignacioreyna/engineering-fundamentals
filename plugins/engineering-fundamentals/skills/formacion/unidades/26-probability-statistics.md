---
id: 26
titulo: Probability & Statistics
modulo: VII — Mathematical & Analytical Thinking
track: complementaria
prerrequisitos: []
curada: false
---

# 26 · Probability & Statistics

## Por qué importa en la era de la IA

Una IA produce en segundos un análisis con p-values, intervalos y gráficos prolijos. Lo que no hace sola es decidir si la conclusión se sostiene: si la muestra está sesgada, si la diferencia es ruido, si la correlación tiene una causa común. Cuanto más barato es generar análisis, más valor tiene poder descartar los que no prueban nada.

## Temas

- Probabilidad condicional.
- Distribuciones.
- Esperanza y varianza.
- Sampling.
- Correlación vs. causalidad.
- Intervalos de confianza.
- Statistical significance.

## Criterio de skip (L3)

Puede interpretar evidencia estadística y distinguir una conclusión válida de una inferencia injustificada.

## Rúbrica

| Nivel | Evidencia observable |
|-------|----------------------|
| L0 | Confunde P(A\|B) con P(B\|A); lee un promedio sin preguntarse por la dispersión. |
| L1 | Explica probabilidad condicional, varianza, qué es un intervalo de confianza y por qué correlación no implica causalidad. |
| L2 | Calcula una probabilidad con Bayes o un intervalo con una fórmula dada, pero no detecta solo un sesgo de muestreo o un confusor. |
| L3 | Detecta sin ayuda base rate fallacy, Simpson, sesgo de selección o múltiples comparaciones en un análisis concreto, y dice qué evidencia faltaría para sostener la conclusión. |
| L4 | Diseña cómo obtener evidencia válida (experimento, tamaño de muestra, métrica primaria definida de antemano) y explica los trade-offs entre rigor, tiempo y costo de equivocarse. |

## Preguntas de diagnóstico

1. **(L1)** ¿Qué diferencia hay entre P(fraude | alerta) y P(alerta | fraude)? ¿Cuál le importa al equipo que revisa alertas?
   - *Buscar:* la primera es la precisión de las alertas, la segunda la sensibilidad del detector; al que revisa le importa la primera.
2. **(L2)** Un dashboard muestra que el tiempo promedio de respuesta bajó de 300 ms a 280 ms. ¿Qué más necesitás saber antes de decir que mejoró?
   - *Buscar:* dispersión y tamaño de muestra, percentiles (el promedio esconde la cola), si cambió la mezcla de requests.
3. **(L3)** Los usuarios que usan la feature X tienen 2x de retención. Producto propone forzar X a todos. ¿Qué objetás?
   - *Buscar:* selección/confusor (los usuarios comprometidos usan más features), causalidad inversa; propuesta: experimento aleatorizado o al menos controlar por actividad previa.
4. **(L3)** Un análisis prueba 20 segmentos y reporta que en uno la diferencia es significativa con p = 0,03. ¿Qué pensás?
   - *Buscar:* múltiples comparaciones: con 20 pruebas a α = 0,05 se espera ~1 falso positivo por azar; corrección (Bonferroni, FDR) o hipótesis definida antes.
5. **(L4)** Te piden un A/B test para un cambio en el checkout. ¿Qué definís antes de lanzarlo?
   - *Buscar:* métrica primaria y guardrails, efecto mínimo detectable, tamaño de muestra/duración, unidad de aleatorización, no mirar y cortar antes (peeking), qué decisión se toma con cada resultado.
6. **(L4)** ¿Cuándo preferís no hacer un test estadístico y decidir igual?
   - *Buscar:* cambio barato de revertir, efecto obvio o volumen insuficiente para detectar algo; el costo de esperar vs. el costo de equivocarse.

## Ejercicios

### E1 — Reasoning: la alerta de fraude

Un detector marca el 99% de las transacciones fraudulentas y da falso positivo en el 5% de las legítimas. El 1% de las transacciones es fraude. **¿Qué proporción de las alertas son fraude real?** Responder antes de calcular con una estimación intuitiva, y después calcularlo.

**Qué buscar:** P(fraude | alerta) = 0,99·0,01 / (0,99·0,01 + 0,05·0,99) = 1/6 ≈ 16,7%. L3 explica por qué es tan bajo (la base de legítimas es 99 veces mayor) y qué implica operativamente (5 de cada 6 alertas son ruido).

### E2 — Diagnosis: la versión que "convierte mejor"

Conversión por versión de la app, separada por tipo de usuario:

| Versión | Usuarios nuevos | Usuarios recurrentes | Total |
|---------|-----------------|----------------------|-------|
| A | 81/87 (93%) | 192/263 (73%) | 273/350 (78%) |
| B | 234/270 (87%) | 55/80 (69%) | 289/350 (83%) |

Alguien concluye: "B convierte mejor, migremos todos a B". **¿Qué pasa?**

**Qué buscar:** paradoja de Simpson. A gana en ambos segmentos pero pierde en el total porque B tiene muchos más usuarios nuevos, que convierten más. La comparación válida es dentro de cada segmento (o ajustada por mezcla); además, la asignación no fue aleatoria.

### E3 — Implementation: ¿es significativo?

Un A/B test con 10.000 usuarios por brazo: control 500 conversiones, variante 560. En el sandbox, calcular la diferencia, un test de dos proporciones y un intervalo de confianza del 95% para la diferencia. Después, simular con Monte Carlo: si las dos versiones tuvieran la misma tasa real (5,3%), ¿con qué frecuencia aparece una diferencia de 60 o más?

**Qué buscar:** z ≈ 1,89, p ≈ 0,058 (dos colas); el intervalo incluye el 0. No es significativo al 5%, pero tampoco prueba que no haya efecto. La simulación debe coincidir aproximadamente con el p-value. L4: discute si el test tenía potencia para detectar un efecto de ese tamaño.

### E4 — Defense: el informe de la IA

Le pedís a una IA que analice si un cambio de precios afectó la retención. Devuelve: "La retención subió 4 puntos tras el cambio (p < 0,01), lo que confirma el impacto positivo". **¿Qué preguntas hacés antes de aceptarlo?**

**Qué buscar:** comparación antes/después sin grupo de control (estacionalidad, otras releases), cómo se definió retención y si cambió la cohorte, si se probaron varias métricas y se reportó la que dio, tamaño del efecto vs. significancia.

## Recursos

- Alex Reinhart, *Statistics Done Wrong*.
- David Freedman, Robert Pisani, Roger Purves, *Statistics*.
- Ron Kohavi, Diane Tang, Ya Xu, *Trustworthy Online Controlled Experiments*.
- Judea Pearl, Dana Mackenzie, *The Book of Why*.

## Vehículos tecnológicos

Python (`scipy.stats`, `numpy`), notebooks, SQL para agregaciones, herramientas de experimentación (feature flags con A/B), Amplitude u otras de product analytics.
