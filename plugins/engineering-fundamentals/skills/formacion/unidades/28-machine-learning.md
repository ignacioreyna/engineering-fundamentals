---
id: 28
titulo: Machine Learning Fundamentals
modulo: VII — Mathematical & Analytical Thinking
track: complementaria
prerrequisitos: [26]
curada: true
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

### E1 — Reasoning: modelo de otorgamiento de préstamos [sin IA]

Dataset de préstamos con target `default` (sí/no), para un modelo que decide si otorgar el préstamo al momento de la solicitud. Features: `ingreso_declarado`, `antiguedad_laboral`, `cantidad_consultas_bureau_30d`, `dias_de_mora_max`, `monto_solicitado`. La feature `dias_de_mora_max` da por sí sola AUC 0,98. **¿Qué pasa, cómo lo verificás y qué hacés con las demás features?**

#### Clave

- Target leakage: los días de mora se observan *después* de otorgar el préstamo, que es justamente lo que el modelo tiene que predecir. En producción, al momento de decidir, esa feature no existe (o vale 0 para todos).
- Verificación: para cada feature, establecer en qué momento se calcula respecto del momento de predicción (point-in-time correctness). Una métrica "demasiado buena" es una señal de alarma, no un logro.
- Las demás: `cantidad_consultas_bureau_30d` también puede filtrar si la ventana de 30 días se calcula hacia adelante o incluye consultas posteriores a la solicitud. Hay que revisarla igual.
- **L3:** identifica el leakage, explica por qué el modelo fallaría en producción y propone la verificación temporal.
- **L4:** generaliza a un proceso: construir las features con un "as of" explícito (feature store o snapshots point-in-time) y validar con un split temporal; revisa todas las features, no solo la sospechosa.

**Repregunta:** si el modelo no decide el otorgamiento sino que predice, para un préstamo ya otorgado con 30 días de vida, si va a terminar en default, ¿`dias_de_mora_max` sigue siendo leakage? → **Esperado:** depende de cómo se calcula: la mora máxima observada hasta el día 30 es legítima, porque existe al momento de predecir; la mora máxima de toda la vida del préstamo sigue siendo leakage. El leakage no es una propiedad de la feature, sino de cuándo se calcula respecto del momento de predicción.

### E2 — Diagnosis: clasificador con selección de features

Este código evalúa un clasificador sobre un dataset de 200 filas y 5.000 features. Los datos son ruido puro: las features y el target son aleatorios e independientes.

```python
import numpy as np
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score

rng = np.random.default_rng(0)
X = rng.normal(size=(200, 5000))
y = rng.integers(0, 2, size=200)

X_sel = SelectKBest(f_classif, k=20).fit_transform(X, y)
score = cross_val_score(LogisticRegression(max_iter=1000), X_sel, y, cv=5).mean()
print(f"accuracy: {score:.3f}")
```

1. Antes de correrlo: ¿qué accuracy debería dar un modelo sobre ruido puro?
2. Correrlo (`uv run -p 3.12 --with numpy==2.5.5 --with scikit-learn==1.9.1 python`). ¿Qué da y por qué?
3. Corregirlo y mostrar el resultado corregido.

#### Clave

- Sobre ruido puro, lo esperable es ≈ 0,5.
- El código imprime ≈ 0,795 (numpy 2.5.5, scikit-learn 1.9.1). La selección de features se hizo con *todo* el dataset, incluidas las filas que después usa cada fold como test. Entre 5.000 features aleatorias, algunas correlacionan con `y` por azar en estas 200 filas; el selector elige esas, y la validación cruzada mide un patrón que solo existe en esta muestra.
- Corrección: meter la selección dentro del pipeline para que se ajuste solo con el train de cada fold:
  ```python
  from sklearn.pipeline import make_pipeline
  pipe = make_pipeline(SelectKBest(f_classif, k=20), LogisticRegression(max_iter=1000))
  score = cross_val_score(pipe, X, y, cv=5).mean()   # ≈ 0,510
  ```
- **L3:** predice ≈ 0,5, encuentra la causa y corrige con un pipeline.
- **L4:** generaliza: todo lo que "aprende" de los datos (escalado, imputación, target encoding, oversampling, selección de hiperparámetros) va dentro del fold; para elegir hiperparámetros y además estimar desempeño hace falta validación cruzada anidada o un test set intocado.

**Repregunta:** si en lugar de seleccionar features se estandariza todo `X` con `StandardScaler` antes de `cross_val_score` (sin selección), ¿el accuracy sobre ruido se infla igual? → **Esperado:** no de forma material: da ≈ 0,535, compatible con azar. El escalado no mira `y`, así que no filtra información del target; sigue siendo mala práctica (va dentro del fold, porque usa medias y desvíos del test), pero el sesgo grande del original venía de elegir features usando el target.

### E3 — Implementation: dos esquemas de split

En el sandbox (`uv run -p 3.12 --with numpy==2.5.5 --with scikit-learn==1.9.1 python`), generar un dataset sintético de 12 meses con 3.000 eventos por mes, dos features `x1`, `x2` normales estándar y el mes como feature. El target se genera con logit = w·x1 + 0,8·x2, donde w = 1,5 en los meses 1 a 9 y w = −0,5 en los meses 10 a 12 (en el mes 10 cambia una política y se invierte la relación). Para que los números sean comparables, generarlo exactamente así:

```python
rng = np.random.default_rng(3)
n = 3000
mes = np.repeat(np.arange(1, 13), n)
x1 = rng.normal(size=12 * n)
x2 = rng.normal(size=12 * n)
w = np.where(mes <= 9, 1.5, -0.5)
p = 1 / (1 + np.exp(-(w * x1 + 0.8 * x2)))
y = (rng.random(12 * n) < p).astype(int)
X = np.column_stack([x1, x2, mes])
```

Usar `HistGradientBoostingClassifier(random_state=0)` y `roc_auc_score`.

1. Entrenar y evaluar con split aleatorio 75/25 (`train_test_split(X, y, test_size=0.25, random_state=0)`). Reportar AUC.
2. Entrenar en meses 1 a 9 y evaluar en 10 a 12. Reportar AUC.
3. Explicar la diferencia y cuál de las dos cifras le reportarías a quien va a usar el modelo.

#### Clave

- Split aleatorio: AUC ≈ 0,807. Split temporal: AUC ≈ 0,473 (peor que tirar una moneda). Verificado con numpy 2.5.5 y scikit-learn 1.9.1.
- El split aleatorio mete filas de los meses 10 a 12 en el train: el modelo aprende la relación nueva usando el mes como feature. En producción nunca se tienen datos del futuro, así que esa cifra es inalcanzable.
- La cifra honesta es la temporal: evalúa como se va a usar el modelo (entrenar con el pasado, predecir el futuro).
- **L3:** implementa ambos splits, obtiene la diferencia y elige el temporal con la justificación correcta.
- **L4:** agrega que, si hay varias filas por entidad (usuario, comercio), además hay que agrupar por entidad; propone backtesting con ventanas móviles en lugar de un único corte, y observa que un cambio de régimen como este requiere monitoreo y reentrenamiento, no un mejor split.

### E4 — Defense: el modelo en producción

Un modelo de scoring de riesgo lleva un año en producción sin reentrenar. Las etiquetas reales (si el cliente pagó o no) llegan 90 días después de cada predicción. **Diseñá cómo detectarías que se degradó y qué harías al detectarlo.**

#### Clave

Una buena respuesta cubre:

- **Señales tempranas (sin etiquetas):** drift en la distribución de las features de entrada y de los scores (por ejemplo PSI o tests de distribución contra la ventana de entrenamiento), tasa de nulos o valores fuera de rango, cambios en la proporción de decisiones.
- **Señales con etiquetas:** cuando llegan, desempeño por cohorte de predicción (AUC, calibración); aceptar que hay 90 días de ceguera y usar proxies (mora temprana) si existen.
- **Umbrales y alertas** acordados de antemano, con dueño.
- **Respuesta:** reentrenar con datos recientes, validado con split temporal contra el modelo vigente (champion/challenger); rollback si empeora; versionado de modelo, datos y código de features.
- **Política explícita:** reentrenamiento periódico o por disparador, y qué decisiones pasan a revisión humana mientras tanto.
- **L4:** distingue data drift de concept drift (el primero se ve en las features, el segundo solo con etiquetas) y dimensiona el costo de equivocarse en cada dirección para fijar umbrales.

## Recursos

- Gareth James, Daniela Witten, Trevor Hastie, Robert Tibshirani, *An Introduction to Statistical Learning*.
- Chip Huyen, *Designing Machine Learning Systems*.
- Google, "Rules of Machine Learning" (Martin Zinkevich).
- D. Sculley et al., "Hidden Technical Debt in Machine Learning Systems" (NeurIPS 2015).

## Vehículos tecnológicos

scikit-learn, XGBoost/LightGBM, MLflow, feature stores, SageMaker, Snowflake ML, notebooks.
