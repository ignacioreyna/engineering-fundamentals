---
id: 26
titulo: Probability & Statistics
modulo: VII — Mathematical & Analytical Thinking
track: complementaria
prerrequisitos: []
curada: true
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

### E1 — Reasoning: la alerta de fraude [sin IA]

Un detector marca el 99% de las transacciones fraudulentas y da falso positivo en el 5% de las legítimas. El 1% de las transacciones es fraude.

1. Antes de calcular, estimar a ojo: ¿qué proporción de las alertas son fraude real?
2. Calcularlo.
3. Si una campaña de prevención baja el fraude al 0,1% y el detector no cambia, ¿qué pasa con esa proporción?

#### Clave

- P(fraude | alerta) = 0,99·0,01 / (0,99·0,01 + 0,05·0,99) = 1/6 ≈ 16,7%. Cinco de cada seis alertas son ruido.
- Con prevalencia 0,1%: 0,99·0,001 / (0,99·0,001 + 0,05·0,999) ≈ 1,9%.
- Por qué es tan bajo: hay 99 legítimas por cada fraude, así que un 5% de falsos positivos sobre una base enorme supera a los verdaderos positivos.
- **L3:** calcula bien y explica el rol de la tasa base (la estimación intuitiva suele rondar el 90-99%; que haya fallado la intuición no resta, siempre que explique por qué).
- **L4:** saca consecuencias: la precisión de un detector no es una propiedad fija, depende de la prevalencia (una precisión medida en un período no se traslada a otro); propone ajustar el umbral, una segunda etapa de revisión o medir el costo de cada tipo de error.

**Repregunta:** con prevalencia del 1%, si el detector baja los falsos positivos al 0,1% (sin cambiar la sensibilidad), ¿qué proporción de alertas es fraude? → **Esperado:** 0,99·0,01 / (0,99·0,01 + 0,001·0,99) ≈ 90,9%. Lo que hundía la precisión era la tasa de falsos positivos relativa a la prevalencia: con falsos positivos 10 veces más raros que el fraude, la mayoría de las alertas pasa a ser real.

### E2 — Diagnosis: conversión por versión de la app

Conversión por versión de la app, separada por tipo de usuario. La versión se eligió por fecha de instalación, no al azar.

| Versión | Usuarios nuevos | Usuarios recurrentes | Total |
|---------|-----------------|----------------------|-------|
| A | 81/87 (93%) | 192/263 (73%) | 273/350 (78%) |
| B | 234/270 (87%) | 55/80 (69%) | 289/350 (83%) |

Alguien concluye: "B convierte mejor, migremos todos a B". **¿Qué pasa?**

#### Clave

- Paradoja de Simpson: A gana en los dos segmentos (93% vs. 87% en nuevos, 73% vs. 69% en recurrentes) y pierde en el total (78% vs. 83%).
- Causa: la mezcla. B tiene 270 de 350 usuarios nuevos (77%) y A solo 87 (25%); los nuevos convierten más que los recurrentes en cualquier versión, así que el total de B sube por composición, no por la versión.
- La comparación razonable es dentro de cada segmento, o ajustando por la mezcla (estandarizar a una composición común).
- **L3:** identifica Simpson y explica el mecanismo con los números.
- **L4:** además señala que la asignación no fue aleatoria: aun dentro de cada segmento puede haber confusores (quien instaló en cierta fecha difiere en otras cosas). Propone un experimento aleatorizado, o al menos un análisis estratificado declarando sus límites.

**Repregunta:** si las dos versiones tuvieran la misma mezcla (por ejemplo 50% nuevos y 50% recurrentes) con las mismas tasas por segmento, ¿qué muestra el total? → **Esperado:** A gana también en el total (≈83,1% vs. ≈77,7%). La paradoja necesita que la composición difiera entre grupos; con la misma mezcla, el total respeta el orden de los segmentos.

### E3 — Implementation: ¿es significativo?

Un A/B test con 10.000 usuarios por brazo: control 500 conversiones, variante 560. En el sandbox (`uv run -p 3.12 --with numpy==2.5.5 --with scipy==1.18.1 python`):

1. Calcular la diferencia de tasas, un test z de dos proporciones (dos colas) y un intervalo de confianza del 95% para la diferencia.
2. Simular con Monte Carlo: si las dos versiones tuvieran la misma tasa real (5,3%), ¿con qué frecuencia aparece una diferencia absoluta de 60 conversiones o más?
3. Si el efecto real fuera exactamente +0,6 puntos, ¿qué probabilidad tenía este test de detectarlo (potencia, α = 0,05)?

#### Clave

- Diferencia: 5,6% − 5,0% = 0,6 puntos.
- Test z con proporción combinada: z ≈ 1,89, p ≈ 0,058. No significativo al 5%.
- IC 95% (error estándar sin combinar): aproximadamente [−0,02; +1,22] puntos. Incluye el 0.
- Monte Carlo (200.000 simulaciones, `default_rng(42)`, numpy 2.5.5): ≈ 0,061 de las veces aparece |diferencia| ≥ 60. Coincide con el p-value, como debe.
- Potencia para detectar +0,6 puntos con 10.000 por brazo: ≈ 47%. Para 80% de potencia harían falta ≈ 21.900 usuarios por brazo.
- **L3:** números correctos e interpretación correcta: "no significativo" no es "no hay efecto"; el intervalo es compatible tanto con cero como con un efecto de más de 1 punto.
- **L4:** señala que el test estaba subdimensionado para el efecto que se buscaba, y que la decisión debería haberse tomado antes (tamaño de muestra y efecto mínimo relevante definidos de antemano, sin mirar resultados a mitad de camino).

### E4 — Defense: el informe de la IA

Le pedís a una IA que analice si un cambio de precios afectó la retención. Devuelve: "La retención a 30 días subió 4 puntos tras el cambio (p < 0,01), lo que confirma el impacto positivo del nuevo precio". **¿Qué preguntás antes de aceptarlo y qué análisis pedirías en su lugar?**

#### Clave

Una buena respuesta cubre la mayoría de estos puntos:

- **Diseño:** es una comparación antes/después sin grupo de control. Estacionalidad, otras releases, campañas o cambios de mix en el mismo período pueden explicar los 4 puntos.
- **Definición y cohortes:** cómo se definió retención y si las cohortes son comparables (el nuevo precio puede haber cambiado quién se registra: selección).
- **Múltiples comparaciones:** cuántas métricas o ventanas se probaron antes de reportar esta.
- **Efecto vs. significancia:** p < 0,01 no dice nada del tamaño ni de la relevancia; pedir el intervalo de confianza.
- **Causalidad:** "confirma" es injustificado con datos observacionales.
- **Alternativa:** experimento aleatorizado si es posible; si no, diferencias en diferencias contra un grupo no expuesto, o series temporales con contrafáctico, declarando supuestos.
- **L4:** prioriza qué preguntar primero (el diseño invalida todo lo demás) y propone cómo verificar la respuesta de la IA en lugar de solo desconfiar.

## Recursos

- Alex Reinhart, *Statistics Done Wrong*.
- David Freedman, Robert Pisani, Roger Purves, *Statistics*.
- Ron Kohavi, Diane Tang, Ya Xu, *Trustworthy Online Controlled Experiments*.
- Judea Pearl, Dana Mackenzie, *The Book of Why*.

## Vehículos tecnológicos

Python (`scipy.stats`, `numpy`), notebooks, SQL para agregaciones, herramientas de experimentación (feature flags con A/B), Amplitude u otras de product analytics.
