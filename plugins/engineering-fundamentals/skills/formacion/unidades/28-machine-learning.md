---
id: 28
titulo: Machine Learning Fundamentals
modulo: VII — Mathematical & Analytical Thinking
track: complementaria
prerrequisitos: [26]
curada: false
---

# 28 · Machine Learning Fundamentals

## Por qué importa en la era de la IA

Entrenar un modelo hoy es una línea de código o un prompt. Lo que define si sirve es lo de alrededor: si la validación es honesta, si hay leakage, si la métrica representa el problema de negocio y si el mundo va a seguir pareciéndose a los datos de entrenamiento. Un ingeniero de datos suele estar en la mejor posición para detectar esos problemas, porque conoce de dónde vienen los datos.

## Temas

- Supervised y unsupervised learning.
- Feature engineering.
- Training, validation y testing.
- Overfitting y underfitting.
- Bias-variance trade-off.
- Data leakage.
- Model evaluation.
- Data y concept drift.

## Criterio de skip (L3)

Puede evaluar si un modelo predictivo es adecuado para un problema y si su metodología de validación es confiable.

## Rúbrica

| Nivel | Evidencia observable |
|-------|----------------------|
| L0 | Cree que una accuracy alta en entrenamiento significa que el modelo es bueno. |
| L1 | Explica train/validation/test, overfitting, qué es leakage y la diferencia entre supervisado y no supervisado. |
| L2 | Entrena y evalúa un modelo con un split dado, pero no detecta leakage temporal ni elige la métrica según el problema. |
| L3 | Detecta sin ayuda leakage (temporal, de target, por duplicados), elige split y métrica según el uso real (desbalance, costo de errores) y propone cómo monitorear drift. |
| L4 | Decide si un problema necesita ML o alcanza una regla, compara enfoques por costo de mantenimiento y riesgo, y diseña la evaluación offline/online. |

## Preguntas de diagnóstico

1. **(L1)** ¿Para qué sirve separar validation de test?
   - *Buscar:* validation para elegir modelo/hiperparámetros; test para estimar desempeño final sin haberlo usado para decidir.
2. **(L2)** Un modelo de churn tiene 97% de accuracy y el churn real es del 3%. ¿Es bueno?
   - *Buscar:* un modelo que predice "nadie churnea" tiene 97%; mirar precision/recall, PR-AUC, matriz de confusión.
3. **(L3)** Un modelo de fraude da AUC 0,99 en validación y en producción rinde mucho peor. El split fue aleatorio sobre transacciones de 2 años. ¿Qué sospechás?
   - *Buscar:* leakage temporal (entrena con el futuro), features calculadas con información posterior al evento (ej. "cantidad de contracargos del usuario" total), mismo usuario en train y test.
4. **(L3)** ¿Qué es concept drift y cómo te darías cuenta en producción si las etiquetas llegan con 60 días de demora?
   - *Buscar:* cambia la relación entre features y target; monitorear distribución de features e inputs (data drift) como proxy, distribución de scores, y validar cuando llegan etiquetas.
5. **(L4)** Producto pide "un modelo de ML" para priorizar tickets de soporte. ¿Qué preguntás antes de aceptar?
   - *Buscar:* baseline con reglas, qué decisión se toma con la predicción, costo de cada tipo de error, disponibilidad y calidad de etiquetas, quién mantiene el modelo.

## Ejercicios

### E1 — Reasoning: la feature demasiado buena

Dataset de préstamos con target `default` (sí/no). Una feature, `dias_de_mora_max`, da por sí sola AUC 0,98. **¿Qué pasa y cómo lo verificás?**

**Qué buscar:** target leakage: la mora se observa después de otorgar el préstamo, que es cuando el modelo tendría que decidir. Verificar el momento de cálculo de cada feature respecto del momento de predicción (point-in-time correctness).

### E2 — Diagnosis: el split que miente

En el sandbox, generar un dataset sintético de eventos por usuario con una tendencia temporal (la tasa del target sube con el tiempo) y varias filas por usuario. Entrenar un modelo con split aleatorio y otro con split temporal (entrenar en meses 1-9, testear en 10-12). Comparar métricas y explicar la diferencia.

**Qué buscar:** el split aleatorio sobreestima el desempeño (mismo usuario en ambos lados, información del futuro). L3 elige el split temporal y además agrupa por usuario.

### E3 — Implementation: ¿regla o modelo?

Para un problema de clasificación chico (por ejemplo, detectar transacciones duplicadas o tickets urgentes), construir primero una regla simple y medirla; después un modelo; comparar en el mismo test temporal con la métrica que importa para el negocio.

**Qué buscar:** baseline primero, la misma evaluación para ambos, y una decisión argumentada que incluya costo de mantenimiento, no solo la métrica.

### E4 — Defense: el modelo en producción

Un modelo de scoring lleva un año en producción sin reentrenar. Diseñá cómo detectarías que se degradó y qué harías al detectarlo.

**Qué buscar:** monitoreo de inputs y scores, evaluación cuando llegan etiquetas, umbrales de alerta, política de reentrenamiento, versionado de modelo y datos, rollback.

## Recursos

- Gareth James, Daniela Witten, Trevor Hastie, Robert Tibshirani, *An Introduction to Statistical Learning*.
- Chip Huyen, *Designing Machine Learning Systems*.
- Google, "Rules of Machine Learning" (Martin Zinkevich).
- D. Sculley et al., "Hidden Technical Debt in Machine Learning Systems" (NeurIPS 2015).

## Vehículos tecnológicos

scikit-learn, XGBoost/LightGBM, MLflow, feature stores, SageMaker, Snowflake ML, notebooks.
